#!/usr/bin/env python3
"""Validate named reviews and freeze a private receipt for a local, allowlisted GitHub candidate."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import sys
import tempfile
import time
import zipfile

if __package__:
    from . import review_relay, review_queue
else:
    import review_relay
    import review_queue

HEADINGS = ["Claims and scope", "Adversarial checks", "Limitations and open questions"]
PRIVATE = re.compile(r"(?i)/(?:root|workspace|home|mnt|tmp|Users|private|var|opt|scratch)/|(?:^|\s)(?:Agent|Reviewer|Verdict):|"
                     r"(?:inbox|outbox|evidence|audit[0-9]+)/|stress-review\.md|history\.jsonl")
PLACEHOLDER = re.compile(r"(?i)\b(?:TODO|TBD|FIXME|placeholder)\b|待填|待补")


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def require(ok, message):
    if not ok:
        raise ValueError(message)


def read(path: Path) -> bytes:
    require(path.is_file() and not path.is_symlink(), f"missing or unsafe file: {path}")
    data = path.read_bytes()
    require(data.strip(), f"empty file: {path}")
    return data


def validate_checklist(data: bytes, source_hash: str, red_hash: str) -> None:
    text = data.decode("utf-8").replace("\r\n", "\n")
    require(not PRIVATE.search(text) and not PLACEHOLDER.search(text), "private marker or placeholder in checklist")
    require(text.startswith("# Stress tests for ") and text.splitlines()[0][19:].strip(), "missing title")
    for name, expected in (("Source", source_hash), ("Red-team", red_hash)):
        found = re.findall(rf"^{name} SHA256: (.*)$", text, re.M)
        require(re.fullmatch("[a-f0-9]{64}", expected) and found == [expected], f"{name} hash mismatch")
    sections = re.split(r"^## (.+)$", text, flags=re.M)
    require(sections[1::2] == HEADINGS, "missing or unordered checklist headings")
    bodies = [" ".join(body.split()) for body in sections[2::2]]
    require(len({s.casefold() for s in bodies}) == 3, "repeated sections")
    for label, body in zip(HEADINGS, bodies):
        require(len(body) >= 80 and len(set(body.casefold())) > 8, f"insufficient material: {label}")


def validate_review(data: bytes, checklist_hash: str, source_hash: str, manifest_hash: str) -> str:
    return _review_fields(data, checklist_hash, source_hash, [f"Manifest SHA256: {manifest_hash}"])


def _review_fields(data, checklist_hash, source_hash, extra_headers):
    lines = data.decode("utf-8").strip().splitlines()
    header = [f"Checklist SHA256: {checklist_hash}", f"Source SHA256: {source_hash}",
              *extra_headers, "Verdict: PASS", ""]
    require(len(lines) == len(header) + 4 and re.fullmatch(r"Agent: \S+", lines[0]),
            "expected a named checklist review with Manifest SHA256 before Verdict")
    require(lines[1:-3] == header, "unsigned or stale checklist review or manifest")
    answers = set()
    for field, line in zip(("Checks", "Boundaries", "Risks"), lines[-3:]):
        answer = " ".join(line.removeprefix(field + ": ").split()).casefold()
        require(line.startswith(field + ": ") and len(answer) >= 30 and len(set(answer)) > 8
                and not PLACEHOLDER.search(answer), f"incomplete review: {field}")
        answers.add(answer)
    require(len(answers) == 3, "duplicated review text")
    return lines[0][7:]


def _reviewed_snapshot(root, project, state):
    folder = root / project
    src = root.parent / project
    require(state["stage"] == "AUTHOR_REVIEW", f"{project} has not passed review")
    actors = json.loads(read(folder / "roles.json"))
    require(actors == state["agents"] and set(actors) == set(review_queue.ROLES)
            and len({a.casefold() for a in actors.values()}) == 3, "role mismatch")
    number = state["round"]
    paper = read(folder / "snapshots" / f"{number}.tex")
    sha = digest(paper)
    require(state["sha256"] == sha, "snapshot digest mismatch")
    reports = {}
    for role in review_queue.ROLES:
        key = f"{number}-{role}"
        report = read(folder / "evidence" / (key + ".md"))
        require(read(folder / "inbox" / (key + ".md")) == report, f"altered inbox: {key}")
        item = state["accepted"][key]
        verdict = "READY" if role == "write" else "PASS"
        header = [f"SHA256: {sha}", f"Agent: {actors[role]}", f"Verdict: {verdict}", ""]
        raw = report.decode().splitlines()
        require(raw[0].lower() == header[0].lower() and raw[1:4] == header[1:]
                and (item["sha256"], item["agent"], item["verdict"], item["digest"])
                == (sha, actors[role], verdict, digest(report)), f"inconsistent review: {key}")
        reports[role] = digest(report)
    return folder, src, paper, sha, number, actors, reports


def reviewed_source(root, project, filename):
    state = review_queue.inspect(root / project, project)
    reviewed = _reviewed_snapshot(root, project, state)
    _, src, paper, *_ = reviewed
    require(read(src / filename) == paper, "stale source or snapshot")
    return reviewed


def _release_files(folder, src, filename, paper, checklist):
    files = {filename: paper, "STRESS_TESTS.md": checklist}
    assets = folder / "assets.json"
    if assets.exists() or assets.is_symlink():
        extras = json.loads(read(assets))
        require(isinstance(extras, dict), "expected a checker name to SHA256 mapping")
        for name, expected in extras.items():
            require(re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]*\.py", name), "only named checker scripts allowed")
            code = read(src / name)
            require(digest(code) == expected, f"unreviewed checker: {name}")
            files[name] = code
    return files


def _manifest(project, number, reports, files):
    return dict(project=project, round=number, reports=reports,
                files={name: digest(data) for name, data in files.items()})


def _encoded(record):
    return (json.dumps(record, indent=2, sort_keys=True) + "\n").encode()


def _approval(folder, manifest, actors, filename):
    feedback = read(folder / "stress-review.md")
    files = manifest["files"]
    version = digest(_encoded(manifest))
    if len(feedback.decode().strip().splitlines()) == 8:
        # Replay only an exact historical receipt, never infer approval of new attachments.
        actor = _review_fields(feedback, files["STRESS_TESTS.md"], files[filename], [])
        require(actor in {actors["verify"], actors["redteam"]}, "independent checklist reviewer required")
        legacy = dict(manifest, reviewer=actor, review_sha256=digest(feedback))
        archived = review_relay.DEFAULT_ROOT.parent
        require(any(path.is_file() and read(path) == _encoded(legacy)
                    for path in (archived / batch / manifest["project"] / "stress-receipt.json"
                                 for batch in ("audit7", "audit8", "audit9", "scout8/audit"))),
                "legacy review does not match an archived receipt; re-review the manifest")
        return legacy
    reviewer = validate_review(feedback, files["STRESS_TESTS.md"], files[filename], version)
    require(reviewer in {actors["verify"], actors["redteam"]}, "independent checklist reviewer required")
    return dict(manifest, reviewer=reviewer, review_sha256=digest(feedback), manifest_sha256=version)


def inspect_project(root, project, filename):
    folder, src, paper, sha, number, actors, reports = reviewed_source(root, project, filename)
    checklist = read(src / "STRESS_TESTS.md")
    validate_checklist(checklist, sha, reports["redteam"])
    files = _release_files(folder, src, filename, paper, checklist)
    receipt = _approval(folder, _manifest(project, number, reports, files), actors, filename)
    for name, data in files.items():
        text = data.decode()
        require(not PRIVATE.search(text) and not any("/" in a and a.casefold() in text.casefold()
                                                     for a in actors.values()), f"private marker in {name}")
    for dest in re.findall(r"\]\(([^)\n]+)\)", checklist.decode()):
        require(dest.startswith(("https://", "#")) or dest.split("#")[0] in files, f"unbundled link: {dest}")
    return receipt, files


def run(root: Path, action: str, output: Path | None):
    records = {}
    payload = {}
    for project, filename in review_relay.manuscripts(root).items():
        receipt, files = inspect_project(root, project, filename)
        path = root / project / "stress-receipt.json"
        encoded = _encoded(receipt)
        if action != "sign":
            require(read(path) == encoded, f"stale receipt: {project}")
        records[path] = encoded
        payload.update({f"{project}/{name}": data for name, data in files.items()})
    if action == "sign":
        for path, data in records.items():
            review_queue._save(path, data)
    if action == "export":
        require(output is not None and output.suffix.lower() == ".zip", "use --output NEW.zip")
        with tempfile.NamedTemporaryFile(dir=output.parent) as tmp:
            with zipfile.ZipFile(tmp, "w") as archive:
                for name, data in sorted(payload.items()):
                    archive.writestr(zipfile.ZipInfo(name), data, compress_type=zipfile.ZIP_DEFLATED)
            tmp.flush()
            os.fsync(tmp.fileno())
            with zipfile.ZipFile(tmp) as archive:
                require({n: archive.read(n) for n in archive.namelist()} == payload, "archive mismatch")
            os.link(tmp.name, output)
    for name, data in payload.items():
        print(digest(data), name)


def dispatch(root, project, filename, *, watch=False):
    """Issue one live release task. Never create either reviewer's prose."""
    folder = root / project
    status = folder / "status.json"
    if not status.is_file():
        waiting = {"project": project, "stage": "awaiting_manuscript"}
        if folder.is_dir():
            review_queue._save(folder / "release-task.json", review_queue._json(waiting))
        return waiting
    state = review_queue.inspect(folder, project)
    if state["stage"] != "AUTHOR_REVIEW":
        task = {"project": project, "stage": "awaiting_manuscript", "round": state["round"]}
        if state["stage"] == "ESCALATED":
            task["stage"] = "ESCALATED"
    else:
        _, src, paper, sha, number, actors, reports = _reviewed_snapshot(root, project, state)
        source = read(src / filename)
        if source != paper:
            # A writer may atomically replace the source just before the queue reopens.
            unsigned = not any(os.path.lexists(folder / name)
                               for name in ("stress-review.md", "stress-receipt.json"))
            require(watch and unsigned and digest(source) != sha, "stale source or snapshot")
            task = dict(project=project, round=number, stage="awaiting_manuscript", reason="source_changed")
            review_queue._save(folder / "release-task.json", review_queue._json(task))
            return task
        task = dict(project=project, round=number, source_sha256=sha, redteam_sha256=reports["redteam"])
        checklist = src / "STRESS_TESTS.md"
        try:
            data = read(checklist)
            validate_checklist(data, sha, reports["redteam"])
        except ValueError as exc:
            task.update(stage="write_checklist", agent=actors["write"], reason=str(exc),
                        destination=f"../../{project}/STRESS_TESTS.md",
                        task="Write the public checklist for this source and red-team record. Include "
                             "named claims, adversarial examples, test outcomes, limitations and remaining questions.")
        else:
            task["checklist_sha256"] = digest(data)
            files = _release_files(folder, src, filename, paper, data)
            manifest = _manifest(project, number, reports, files)
            task.update(manifest_sha256=digest(_encoded(manifest)), files=manifest["files"])
            try:
                agent = _approval(folder, manifest, actors, filename)["reviewer"]
            except ValueError as exc:
                task.update(stage="independent_review", agent=actors["redteam"], reason=str(exc),
                            destination="stress-review.md",
                            task="Read the source, reports, checklist and all listed assets independently. "
                                 "Insert 'Manifest SHA256: <manifest_sha256>' between Source SHA256 and Verdict. "
                                 "Write concrete Checks, Boundaries and Risks. Attest PASS only if satisfied.")
            else:
                receipt, _ = inspect_project(root, project, filename)
                raw = _encoded(receipt)
                review_queue._save(folder / "stress-receipt.json", raw)
                task.update(stage="signed", agent=agent)
    review_queue._save(folder / "release-task.json", review_queue._json(task))
    return task


def dispatch_loop(args):
    root = args.root.resolve()
    deadline = time.monotonic() + args.timeout
    previous = None
    while True:
        tasks = {}
        for key, filename in review_relay.manuscripts(root).items():
            try:
                tasks[key] = dispatch(root, key, filename, watch=args.watch)
            except (OSError, ValueError, TypeError, KeyError, AttributeError, IndexError) as exc:
                tasks[key] = {"project": key, "stage": "ERROR", "reason": str(exc)}
                try:
                    review_queue._save(root / key / "release-task.json", review_queue._json(tasks[key]))
                except OSError as save_error:
                    print(f"cannot persist task for {key}: {save_error}", file=sys.stderr)
        if previous != tasks:
            print(json.dumps(tasks, sort_keys=True), flush=True)
            previous = tasks
        stages = {item["stage"] for item in tasks.values()}
        if not args.watch or stages <= {"signed", "ERROR", "ESCALATED"}:
            return 1 if "ERROR" in stages else 3 if "ESCALATED" in stages else 0
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            print("release tasks still pending", file=sys.stderr)
            return 124
        time.sleep(min(remaining, args.interval))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("dispatch", "sign", "check", "export"))
    parser.add_argument("--root", type=Path, default=review_relay.DEFAULT_ROOT)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--watch", action="store_true", help="poll release tasks until independently reviewed")
    parser.add_argument("--interval", type=review_relay.positive_seconds, default=1)
    parser.add_argument("--timeout", type=review_relay.positive_seconds, default=900)
    args = parser.parse_args(argv)
    if args.watch and args.action != "dispatch":
        parser.error("--watch is only available with dispatch")
    if (args.action == "export") != bool(args.output):
        parser.error("export requires --output NEW.zip; other actions take no output")
    try:
        if args.action == "dispatch":
            return dispatch_loop(args)
        run(args.root.resolve(), args.action, args.output)
    except (ValueError, OSError, TypeError, AttributeError, IndexError, KeyError, zipfile.BadZipFile) as exc:
        print(f"stress-release: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

"""Independent paper candidates. No gate credit transfers between projects."""
import argparse
import fcntl
import hashlib
import json
import os
from pathlib import Path
import tempfile

if __package__:
    from . import ar, lineage, paper_review, speed_validation as validation
else:
    import ar, lineage, paper_review, speed_validation as validation

PRIORITY = tuple(filter(None, (s.strip() for s in os.getenv("AR_PAPER_PRIORITY", "").split(","))))
INVALID = (OSError, ValueError, KeyError, TypeError, AttributeError, IndexError)
require = validation.require


def enabled():
    return (ar.AR / "require_paper_flow").is_file()


def rank(p):
    pid = p.get("paper_parent", p["id"])
    return PRIORITY.index(pid) if pid in PRIORITY else len(PRIORITY) + int(not p.get("paper_parent"))


def _candidate(pid):
    return ar.read_json(ar.rundir(pid) / "scout_candidate.json") or {}


def _branch(p):
    candidate = _candidate(p["id"])
    return bool(p.get("paper_parent") or p.get("l4_parent") or candidate.get("paper_parent")
                or candidate.get("l4_parent"))


def _narrow_gaps(p, rep):
    if rep.get("status") != "PROVED" or not (ar.AR / "require_l4_review").is_file():
        return []
    import l4_flow
    # Require an actual missing obligation. Do not expose the reviewer's opinion or
    # silently turn an inconclusive scope review into a standalone-paper proposal.
    card = l4_flow.previous_objection(p) or {}
    rows = card.get("scope_checks", [])
    if not any(row.get("status") == "MISSING" and row.get("obligation", "").strip() for row in rows):
        return []
    return list(dict.fromkeys(row["obligation"] for row in rows
                             if row["status"] in {"MISSING", "UNCLEAR"} and row["obligation"].strip()))


def eligible(p, kind):
    if not enabled() or p.get("paper_child") or p.get("parked_by_user") or p.get("paper_parent"):
        return False
    if kind == "speed":
        return validation.eligible(p) and not _branch(p) and validation.state(p) == "VALIDATED"
    if kind != "partial" or p["stage"] != "GATE1_MVP" or not ar.is_high(p) or _branch(p):
        return False
    d = ar.rundir(p["id"])
    rep = ar.read_json(d / "prove_report.json") or {}
    wc = ar.read_json(d / "weight_check.json") or {}
    return (wc.get("verdict") == "L3_READY" and ar.is_pass(p["gates"]["G0"])
            and bool(rep.get("main_claims")) and (rep.get("status") == "PARTIAL" or bool(_narrow_gaps(p, rep)))
            and not lineage.stale(ar, p) and not p.get("verification_disputed")
            and all(ok for _, ok in lineage.run_status(ar, p, "G1"))
            and not any(ar.evidence.report_errors(ar, p["id"], r, data)
                        for r, data in [("weigh", wc), ("prove", rep)]))


def encode(obj):
    return (json.dumps(obj, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode()


def fingerprint(files):
    return lineage.fingerprint({k: hashlib.sha256(v).hexdigest() for k, v in files.items()})


def snapshot(p, kind):
    pid = p["id"]
    d = ar.rundir(pid)
    names = ["scout_candidate.json", "G0_DIRECTOR_NOTE.md", "CONTINUATION.md", "precedent_query.txt",
             "precedent_report.json", "literature_evidence.md", "literature_review.json", "literature_receipt.json"]
    if kind == "speed":
        names += ["speedtest_report.json", "speedtest_work", "priority_review.json", "priority_receipt.json",
                  "priority_evidence.md", "speed_review.json", "speed_validation.json", "speed_validation_receipt.json"]
    else:
        names += ["prove_report.json", "PROOF_NOTE.md", "prove_work", "weight_check.json"]
    entries = {}
    for name in names:
        path = d / name
        if path.is_dir():
            for k, v in validation.files(path).items():
                if "__pycache__" not in Path(k).parts and not k.endswith(".pyc"):
                    entries[name + "/" + k] = v
        elif path.exists() or path.is_symlink():
            entries[name] = validation.read(path)
    if kind == "partial" and "prove_report.json" in entries:
        # Keep the signed proof unchanged. The independent review supplies the missing cases.
        gaps = _narrow_gaps(p, json.loads(entries["prove_report.json"]))
        if gaps:
            entries["scope_gaps.json"] = encode(gaps)
    entries["manifest.json"] = encode(dict(project_id=pid, kind=kind, digest=fingerprint(entries),
                                           scope=p.get("evidence_versions", {}).get("G0")))
    return fingerprint(entries), entries


def write_files(root, files):
    for k, raw in files.items():
        path = root / k
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("xb") as handle:
            handle.write(raw)


def frozen(p, key):
    return ar.rundir(p["id"]) / "paper_candidates" / key


def validate(root, pid, record):
    key = record["snapshot"]
    require(fingerprint(validation.files(root / "inputs")) == key, "changed proof snapshot")
    body = validation.read(root / "decision.json")
    require(hashlib.sha256(body).hexdigest() == record["digest"], "changed paper review")
    data = json.loads(body)
    verdict = paper_review.validate(pid, record["kind"], key, root / "inputs", data)
    require(verdict == record["verdict"], "inconsistent verdict")
    return data


def _review_key(entries):
    # The assessor never sees weight metadata. Keep all proof files, G0 evidence and gaps.
    return fingerprint({k: v for k, v in entries.items() if k not in {"manifest.json", "weight_check.json"}})


def needs(p, kind):
    if not eligible(p, kind) or stopped(p["id"]):
        return False
    records = p.get("paper_decisions", [])
    if kind == "partial" and approved(p):
        return False
    key, entries = snapshot(p, kind)
    review_key = _review_key(entries) if kind == "partial" and records else None
    for record in reversed(records):
        if record["snapshot"] == key:
            return False
        if (kind != "partial" or record.get("kind") != kind
                or record.get("scope") != p.get("evidence_versions", {}).get("G0")
                or record.get("review_inputs", review_key) != review_key):
            continue
        # Historical decisions need no migration. Compare the stored inputs and leave the
        # original decision bound to its own exact snapshot, including the old weight report.
        prior = frozen(p, record["snapshot"])
        try:
            previous = validation.files(prior / "inputs")
            if _review_key(previous) == review_key:
                validate(prior, p["id"], record)
                return False
        except INVALID:
            continue
    return True


def approved(p):
    return next((r for r in reversed(p.get("paper_decisions", []))
                 if r["kind"] == "partial" and r["verdict"] == "ADMIT"
                 and r.get("scope") == p.get("evidence_versions", {}).get("G0")), None)


def current_record(p):
    records = p.get("paper_decisions", [])
    if not records:
        return None
    if records[-1]["kind"] == "partial":
        return approved(p) or next((r for r in reversed(records) if r.get("scope") == p.get("evidence_versions", {}).get("G0")), None)
    key, _ = snapshot(p, "speed")
    return next((r for r in reversed(records) if r["snapshot"] == key), None)


def status(p):
    if p.get("paper_child"):
        return {"paper": "REGISTERED", "paper_child": p["paper_child"]}
    try:
        if needs(p, "speed" if p.get("stage") == "PARKED_BLOCKED" else "partial"):
            return {"paper": "PENDING"}
        if record := current_record(p):
            data = validate(frozen(p, record["snapshot"]), p["id"], record)
            return {"paper": data["verdict"], "paper_next_step": data["next_step"]}
    except INVALID:
        return {"paper": "INVALID"}
    return {}


def stopped(pid):
    ids = {pid, "_dir_" + pid, "_review_" + pid}
    path = ar.AR / "autopilot_exclude.txt"
    return (any((ar.AR / n).exists() for n in ("autopilot_stop", "autopilot_pause"))
            or bool(ids.intersection(ar.read_json(ar.AR / "autopilot_hold.json") or {}))
            or (path.exists() and bool(ids.intersection(s.strip() for s in path.read_text().splitlines()))))


def run(pid):
    with ar.reg_lock():
        ar.get(ar.load_reg(), pid)
    with (ar.rundir(pid) / ".paper.lock").open("ab") as fd:
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            return
        return _review(pid)


def _review(pid):
    with ar.reg_lock():
        p = ar.get(ar.load_reg(), pid)
        kind = "speed" if p["stage"] == "PARKED_BLOCKED" else "partial"
        if stopped(pid) or not needs(p, kind):
            return
        key, entries = snapshot(p, kind)
        root = frozen(p, key)
        root.parent.mkdir(exist_ok=True)
        if not root.exists():
            with tempfile.TemporaryDirectory(dir=root.parent) as tmp:
                write_files(Path(tmp) / "inputs", entries)
                Path(tmp).rename(root)
        require(validation.files(root / "inputs") == entries, "bad snapshot")
    decision = root / "decision.json"
    data = (json.loads(validation.read(decision)) if decision.exists()
            else paper_review.review(pid, kind, key, root / "inputs"))
    with ar.reg_lock():
        reg = ar.load_reg()
        p = ar.get(reg, pid)
        if stopped(pid) or not needs(p, kind) or snapshot(p, kind)[0] != key:
            ar.log("paper_stale", pid, snapshot=key)
            return
        require(validation.files(root / "inputs") == entries, "snapshot modified")
        verdict = paper_review.validate(pid, kind, key, root / "inputs", data)
        if not decision.exists():
            write_files(root, {"decision.json": encode(data)})
        require(validation.read(decision) == encode(data), "inconsistent paper decision")
        record = dict(kind=kind, snapshot=key, digest=lineage.digest(decision), verdict=verdict,
                      next_step=data["next_step"], ts=ar.now())
        if kind == "partial":
            record["scope"] = p["evidence_versions"]["G0"]
            record["review_inputs"] = _review_key(entries)
        p.setdefault("paper_decisions", []).append(record)
        ar.save_reg(reg)
        ar.log("paper_decision", pid, **{k: v for k, v in record.items() if k != "ts"})
        print(verdict, data["next_step"])


def child_ok(p, report=None):
    try:
        record = p["paper_record"]
        d = ar.rundir(p["id"])
        data = validate(d / "paper_source", p["paper_parent"], record)
        candidate = ar.read_json(d / "scout_candidate.json")
        return (data["verdict"] == "ADMIT" and candidate["problem_statement"] == data["statement"]
                and candidate["paper_claims"] == data["claims"]
                and (not report or report.get("status") != "PROVED"
                     or set(data["claims"]) <= set(report["main_claims"])))
    except INVALID:
        return False


def register(p, record, rows):
    pid = p["id"]
    key = record["snapshot"]
    source = frozen(p, key)
    data = validate(source, pid, record)
    require(data["verdict"] == "ADMIT", "expected positive review")
    require(not _branch(p), "cannot split a child project")
    statement = " ".join(data["statement"].split())
    for q in rows:
        if q["id"] == pid and record["kind"] == "speed":
            continue  # The validated speed result intentionally re-registers its own target once.
        other = _candidate(q["id"])
        require(pid not in (q.get("paper_parent"), other.get("paper_parent")), "existing paper child")
        require(statement != " ".join((other.get("problem_statement") or "").split()),
                "theorem already registered as " + q["id"])
    child_id = "paper-" + pid[:36].rstrip("-") + "-" + key[:12]
    child = dict(id=child_id, paper_parent=pid, paper_record=record, title_short=data["title"],
                 domain=p.get("domain", "Mathematics"), track="high", stage="SCOUT", target_venue="TBD",
                 gates={g: "PENDING" for g in ar.GATES}, next_action="Run fresh precedent search",
                 notes="Independent theorem. The parent retains its own scope and gate history.",
                 created_utc=ar.now())
    candidate = dict(problem_statement=data["statement"], paper_claims=data["claims"],
                     expected_level="L3", origin="paper_review", paper_parent=pid,
                     open_status="Independent registration. Check all prior results from scratch.")
    note = ("# Independent theorem\n\n" + data["statement"] +
            "\n\nRequired claims\n" + "\n".join("- " + c for c in data["claims"]) +
            "\n\nDo not claim any unregistered case of the parent problem.\n")
    files = {"scout_candidate.json": encode(candidate), "G0_DIRECTOR_NOTE.md": note.encode(),
             "precedent_query.txt": (data["query"].strip() + "\n").encode()}
    files.update({"paper_source/" + k: v for k, v in validation.files(source).items()})
    target = ar.rundir(child_id)
    if target.exists():
        require(validation.files(target) == files, "conflicting pre-existing child")
    else:
        with tempfile.TemporaryDirectory(dir=target.parent) as temp:
            write_files(Path(temp), files)
            validate(Path(temp) / "paper_source", pid, record)
            Path(temp).rename(target)
    return child


def admit(blocked):
    if not enabled():
        return None
    busy = set(blocked)
    for name in blocked:
        for prefix in ("_dir_", "_review_", "director-", "coldaudit-"):
            busy.add(name.removeprefix(prefix))
    with ar.reg_lock():
        reg = ar.load_reg()
        rows = reg["projects"]
        active = [p for p in rows if ar.in_wip(p)]
        limit = int(reg.get("wip_limit", 3))
        if len(active) > limit or not limit:
            return None
        for p in sorted(rows, key=rank):
            pid = p["id"]
            if (pid in busy or p.get("paper_child") or p.get("paper_parent") or p.get("parked_by_user")
                    or not p.get("paper_decisions") or p["stage"] in {"KILLED", "READY_FOR_AUTHOR"}
                    or stopped(pid)):
                continue
            record = current_record(p)
            if not record or record["verdict"] != "ADMIT":
                continue
            if record["kind"] == "speed":
                if not eligible(p, "speed") or snapshot(p, "speed")[0] != record["snapshot"]:
                    continue
            elif (p["stage"] not in ar.ACTIVE or not ar.is_pass(p["gates"]["G0"])
                  or p.get("verification_disputed") or lineage.stale(ar, p)):
                continue
            victim = None
            if len(active) == limit:
                if sum(bool(q.get("paper_parent")) for q in active) >= min(4, limit):
                    continue
                idle = [q for q in active if q["id"] not in busy | {pid} and q["stage"] in {"SCOUT", "GATE1_MVP"}
                        and not q.get("paper_parent") and not q.get("parked_by_user")
                        and not q.get("paper_child")
                        and not any(x["verdict"] == "ADMIT" for x in q.get("paper_decisions", []))
                        and q.get("last_runs", {}).get("prove", {}).get("status") != "PROVED"
                        and not stopped(q["id"])]
                proof = p.get("last_runs", {}).get("prove", {})
                if (not idle and record["kind"] == "partial" and p["stage"] == "GATE1_MVP"
                        and ar.proof_stop(p)
                        and (proof.get("status") in {"PARTIAL", "FAILED"} or _narrow_gaps(p, proof))):
                    # A capped parent can yield its own slot, even with WIP = 1.
                    idle.append(p)
                if not idle:
                    continue
                victim = max(idle, key=lambda q: (q.get("g1_stall", 0), q["stage"] == "SCOUT",
                                                  q.get("g1_rounds", 0)))
            try:
                child = register(p, record, rows)
            except INVALID as exc:
                if record.get("admission_error") != str(exc):
                    record["admission_error"] = str(exc)
                    ar.save_reg(reg)
                    ar.log("paper_admission_error", pid, error=str(exc))
                continue
            require(not any(q["id"] == child["id"] for q in rows), "duplicate paper project")
            if victim:
                victim.update(stage="RESERVE", next_action="Resume at next vacancy", deferred_for=child["id"])
            rows.append(child)
            p["paper_child"] = child["id"]
            ar.save_reg(reg)
            ar.log("paper_registered", pid, child=child["id"], snapshot=record["snapshot"],
                   deferred=victim["id"] if victim else None)
            return child["id"]
    return None


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--project", required=True)
    run(parser.parse_args().project)

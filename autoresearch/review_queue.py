"""Local, single-step review queues. Agents supply reports, never executable commands."""
from __future__ import annotations

import fcntl
import hashlib
import json
import os
import re
import tempfile
from pathlib import Path

ROLES = ("write", "verify", "redteam")
REVIEWS = ("PASS", "REVISE", "BLOCK")
TASKS = {
    "write": "Prepare the source, address any previous reviews, and attest its new SHA256.",
    "verify": "Independently verify every claim against the snapshot, citing exact locations.",
    "redteam": "Attack the snapshot independently. Seek counterexamples without reading prior reviews.",
}


def _hash(data):
    return hashlib.sha256(data).hexdigest()


def _read(path):
    try:
        return path.read_bytes()
    except FileNotFoundError:
        return b""


def _json(obj):
    return (json.dumps(obj, ensure_ascii=False, sort_keys=True) + "\n").encode()


def _save(path, data):
    """Replace complete files, including the small per-project journal."""
    if _read(path) == data:
        return
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as stream:
        tmp = Path(stream.name)
        try:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        except BaseException:
            tmp.unlink(missing_ok=True)
            raise
    try:
        os.replace(tmp, path)
    finally:
        tmp.unlink(missing_ok=True)


def _archive(path, data):
    if path.exists() and path.read_bytes() != data:
        raise ValueError(f"Conflicting archived evidence: {path}")
    _save(path, data)


def _load(directory, project):
    journal = _read(directory / "history.jsonl")
    status = directory / "status.json"
    if not journal:
        if status.exists():
            raise ValueError(f"Missing journal for {status}")
        return journal, dict(project=project, round=1, stage="write", sha256="", reason="",
                             revisions=0, agents={}, verdicts={}, accepted={}, snapshot="", versions=[])
    # Journal is committed first. An interrupted status refresh is repaired on the next tick.
    state = json.loads(journal.splitlines()[-1])
    if (not isinstance(state, dict) or state.get("project") != project
            or state.get("stage") not in (*ROLES, "AUTHOR_REVIEW", "ESCALATED")):
        raise ValueError(f"Invalid journal in {directory}")
    for name, record in state["accepted"].items():
        path = directory / "evidence" / f"{name}.md"
        if _hash(_read(path)) != record["digest"]:
            raise ValueError(f"Altered evidence: {path}")
    for version in state["versions"]:
        path = directory / version["snapshot"]
        if _hash(_read(path)) != version["sha256"]:
            raise ValueError(f"Altered snapshot: {path}")
    return journal, state


def inspect(directory: Path, project: str) -> dict:
    """Read a committed state only if its projection and archived files agree."""
    directory = Path(directory)
    status = directory / "status.json"
    if not (directory / ".lock").exists():
        raise ValueError(f"Missing queue lock for {status}")
    with (directory / ".lock").open("rb") as lock:
        fcntl.flock(lock, fcntl.LOCK_SH)
        try:
            journal, state = _load(directory, project)
            if not journal or json.loads(status.read_bytes()) != state:
                raise ValueError("Status does not match committed history")
            return state
        except (KeyError, TypeError, AttributeError, ValueError) as exc:
            raise ValueError(f"Invalid queue state at {status}: {exc}") from exc


def _assign(directory, state):
    path = directory / "roles.json"
    if not path.exists():
        return
    roles = json.loads(path.read_bytes())
    if (not isinstance(roles, dict) or set(roles) != set(ROLES)
            or not all(isinstance(a, str) and re.fullmatch(r"\S+", a) for a in roles.values())
            or len({a.casefold() for a in roles.values()}) != len(ROLES)
            or any(roles[k] != v for k, v in state["agents"].items())):
        raise ValueError(f"Invalid or conflicting roles: {path}")
    state["agents"] = roles
    state["pinned"] = True


def _issue(directory, source, state):
    role = state["stage"]
    if role not in ROLES:
        return
    name = f"{state['round']}-{role}"
    out = directory / "outbox" / f"{name}.json"
    inbox = f"inbox/{name}.md"
    order = dict(project=state["project"], round=state["round"], role=role,
                 agent=state["agents"].get(role), task=TASKS[role], inbox=inbox,
                 source=str(source.resolve()), snapshot=state["snapshot"],
                 sha256=state["sha256"], verdicts=["READY"] if role == "write" else list(REVIEWS),
                 format="SHA256: <hex>\nAgent: <id>\nVerdict: <verdict>\n\n<body, at least 40 characters>")
    if role == "write":
        order["excluded_sha256"] = [v["sha256"] for v in state["versions"]]
        order["feedback"] = [f"evidence/{key}.md" for key in state["accepted"]
                             if key in {f"{state['round']-1}-verify", f"{state['round']-1}-redteam"}]
    elif out.exists():
        # Never move the timestamp used to reject premature reviews.
        return
    elif (directory / inbox).exists():
        # A pre-filled verdict cannot become timely just by touching the file.
        order["premature_digest"] = _hash(_read(directory / inbox))
    _save(out, _json(order))


def _next_round(state, reason):
    state.update(round=state["round"] + 1, stage="write", reason=reason, snapshot="", verdicts={})


def _check(directory, state, data):
    role = state["stage"]
    name = f"{state['round']}-{role}"
    if role != "write":
        order = directory / "outbox" / f"{name}.json"
        report = directory / "inbox" / f"{name}.md"
        if not order.exists() or not report.exists() or report.stat().st_mtime_ns < order.stat().st_mtime_ns:
            return "invalid_premature"
        ticket = json.loads(order.read_bytes())
        if ticket.get("premature_digest") == _hash(data):
            return "invalid_premature"
        if (ticket.get("sha256"), ticket.get("role"), ticket.get("round")) != (
                state["sha256"], role, state["round"]):
            raise ValueError(f"Conflicting order: {order}")
    try:
        text = data.decode("utf-8").replace("\r\n", "\n")
    except UnicodeDecodeError:
        return "invalid_encoding"
    match = re.fullmatch(r"SHA256: ([a-fA-F0-9]{64})\nAgent: (\S+)\nVerdict: ([A-Z]+)\n\n(.+)", text, re.S)
    if not match:
        return "invalid_format"
    sha, agent, verdict, body = match.groups()
    if sha.lower() != state["sha256"]:
        return "invalid_sha256"
    if verdict not in (("READY",) if role == "write" else REVIEWS):
        return "invalid_verdict"
    if (state["agents"].get(role, agent) != agent
            or any(a.casefold() == agent.casefold() and r != role for r, a in state["agents"].items())):
        return "invalid_agent"
    normalized = " ".join(body.split())
    if len(normalized) < 40:
        return "invalid_body"
    signature = _hash(normalized.casefold().encode())
    if any(entry["body"] == signature for entry in state["accepted"].values()):
        return "invalid_duplicate"
    return dict(agent=agent, verdict=verdict, digest=_hash(data), body=signature, sha256=sha.lower())


def _advance(directory, source, state, limit):
    role = state["stage"]
    if role == "ESCALATED":
        return
    manuscript = _read(source)
    sha = _hash(manuscript) if manuscript.strip() else ""
    if role != "write" and sha != state["sha256"]:
        if "BLOCK" in state["verdicts"].values():
            state.update(stage="ESCALATED", reason="blocked")
            return
        if state["revisions"] >= limit:
            state.update(stage="ESCALATED", reason="revision_limit")
            return
        state["revisions"] += 1
        _next_round(state, "source_changed")
        role = "write"
    state["sha256"] = sha
    if role == "AUTHOR_REVIEW":
        return
    if not sha:
        state["reason"] = "awaiting_source"
        return
    if role == "write" and any(v["sha256"] == sha for v in state["versions"]):
        state["reason"] = "awaiting_revision"
        return
    name = f"{state['round']}-{role}"
    report = _read(directory / "inbox" / f"{name}.md")
    if not report:
        state["reason"] = f"awaiting_{role}"
        return
    result = _check(directory, state, report)
    if isinstance(result, str):
        state["reason"] = result
        return
    if _read(source) != manuscript:
        state["reason"] = "source_changed"
        return
    if role == "write":
        # A writer can deliver a ready manuscript before the first polling cycle.
        _issue(directory, source, state)
        state["snapshot"] = f"snapshots/{state['round']}.tex"
        _archive(directory / state["snapshot"], manuscript)
        state["versions"].append(dict(snapshot=state["snapshot"], sha256=sha))
    _archive(directory / "evidence" / f"{name}.md", report)
    state["accepted"][name] = result
    state["agents"][role] = result["agent"]
    state["verdicts"][role] = result["verdict"]
    if role != "redteam":
        stage = "verify" if role == "write" else "redteam"
        state.update(stage=stage, reason=f"awaiting_{stage}")
    elif "BLOCK" in state["verdicts"].values():
        state.update(stage="ESCALATED", reason="blocked")
    elif "REVISE" not in state["verdicts"].values():
        state.update(stage="AUTHOR_REVIEW", reason="reviews_passed")
    elif state["revisions"] >= limit:
        state.update(stage="ESCALATED", reason="revision_limit")
    else:
        state["revisions"] += 1
        _next_round(state, "awaiting_revision")


def tick(root: Path, projects: dict[str, Path], *, max_revisions=3) -> dict[str, dict]:
    """Consume at most one report per project. Concurrent callers serialize per project."""
    if not isinstance(max_revisions, int) or max_revisions < 0:
        raise ValueError("max_revisions must be a nonnegative integer")
    results = {}
    for project, source in projects.items():
        if not re.fullmatch(r"[\w-][\w.-]*", project):
            raise ValueError(f"Invalid project name: {project!r}")
        directory = Path(root) / project
        directory.mkdir(parents=True, exist_ok=True)
        with (directory / ".lock").open("a") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            for sub in ("inbox", "outbox", "snapshots", "evidence"):
                (directory / sub).mkdir(exist_ok=True)
            journal, state = _load(directory, project)
            _assign(directory, state)
            _advance(directory, Path(source), state, max_revisions)
            line = _json(state)
            if not journal.endswith(line):
                _save(directory / "history.jsonl", journal + line)
            _issue(directory, Path(source), state)
            _save(directory / "status.json", line)
            results[project] = state
    return results

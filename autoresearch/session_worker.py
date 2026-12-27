"""File-backed rendezvous for worker_runner and live session agents on Linux.

Only 'offer' writes the runner's staging file. Agents claim the next eligible
job, read its prompt, and submit a separate JSON file. Agent names denote
cooperative workers, not authentication, model identity or sandbox isolation.
"""
from __future__ import annotations

import argparse
from contextlib import contextmanager
import hashlib
import json
import math
import os
from pathlib import Path
import re
import sqlite3
import sys
import tempfile
import time
import uuid

if __package__:
    from . import review_seats, session_publish
else:
    import review_seats, session_publish

POLL = 0.25
REVIEW_ROLES = {
    "paper_review", "policy_review", "literature", "l4_topic", "l4_upgrade", "l4_overlap", "speed_validation",
    "custom", "priority", "verify", "redteam", "redteam2", "scope", "weigh", "calibrate",
    "referee", "referee_draft", "director",
}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def strict(raw):
    def reject(x):
        raise ValueError(f"nonfinite number: {x}")

    def unique(items):
        obj = dict(items)
        require(len(items) == len(obj), "duplicate JSON keys")
        return obj

    return json.loads(raw, parse_constant=reject, object_pairs_hook=unique)


def identity(pid):
    # A queue may survive the Python process or the entire workspace reboot.
    try:
        fields = Path(f"/proc/{pid}/stat").read_text().rsplit(")", 1)[1].split()
        if fields[0] != "Z":
            return [fields[1], fields[19], Path("/proc/sys/kernel/random/boot_id").read_text().strip()]
    except (OSError, IndexError):
        pass
    return None


def queue(root):
    root.mkdir(mode=0o700, parents=True, exist_ok=True)
    db = sqlite3.connect(root / "jobs.sqlite", timeout=15, isolation_level=None)
    db.executescript("""
    CREATE TABLE IF NOT EXISTS jobs(
      ticket TEXT PRIMARY KEY, project TEXT, role TEXT, stage TEXT,
      agent TEXT, lease_until REAL, deadline REAL, owner INTEGER,
      origin TEXT, details TEXT, response BLOB);
    CREATE TABLE IF NOT EXISTS assignments(
      ticket TEXT, agent TEXT, project TEXT, role TEXT, started REAL,
      PRIMARY KEY(ticket,agent));
    CREATE TABLE IF NOT EXISTS deliveries(ticket TEXT PRIMARY KEY, output TEXT UNIQUE);
    CREATE INDEX IF NOT EXISTS stage ON jobs(stage);
    CREATE INDEX IF NOT EXISTS assigned ON assignments(agent,project);
    """)
    db.row_factory = sqlite3.Row
    review_seats.init(db)
    return db


@contextmanager
def tx(db):
    db.execute("BEGIN IMMEDIATE")
    try:
        now = time.time()
        for row in db.execute("SELECT * FROM jobs WHERE stage IN ('pending','claimed','submitted')").fetchall():
            key = (row["ticket"],)
            if now >= row["deadline"] or identity(row["owner"]) != strict(row["origin"]):
                db.execute("UPDATE jobs SET stage='expired' WHERE ticket=?", key)
            elif row["stage"] == "claimed" and now >= row["lease_until"]:
                db.execute("UPDATE jobs SET stage='pending',agent=NULL,lease_until=NULL WHERE ticket=?", key)
        yield now
        db.commit()
    except BaseException:
        db.rollback()
        raise


def group(role, project):
    if role == "director":
        return project.removeprefix("director-")
    if role == "scout_high" and project.startswith("scout-"):
        return "refill/" + project.split("-", 2)[-1]
    if role == "triage":
        return "refill/" + project.removeprefix("triage-")
    return project


def review_conflicts(root, project, cwd):
    # Review workspaces can be frozen inputs or empty scratch directories.
    # An L4 extension usually records only its parent, not the original round.
    runs = root.parent / "autoresearch" / "runs"
    related = []
    seen = set()
    while project:
        require(isinstance(project, str) and Path(project).name == project and project != "..",
                "invalid review project")
        require(project not in seen, "cyclic review lineage")
        source = runs / project / "scout_candidate.json"
        if not seen and not source.is_file():
            source = Path(cwd) / "scout_candidate.json"
        seen.add(project)
        if not source.is_file():
            break
        card = strict(source.read_bytes())
        require(isinstance(card, dict), "invalid scout candidate")
        if card.get("round"):
            require(isinstance(card["round"], str), "invalid scout round")
            related.append("refill/" + card["round"].lower())
        project = card.get("paper_parent") or card.get("l4_parent")
        if project:
            related.append(project)
    return list(dict.fromkeys(related))


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def describe(row):
    return {k: row[k] for k in ("ticket", "project", "role", "stage", "agent", "lease_until", "deadline")}


def status(db):
    counts = {}
    with tx(db):
        tickets = [describe(r) for r in db.execute("SELECT * FROM jobs ORDER BY rowid")]
        seats = review_seats.status(db)
    for job in tickets:
        stage = job["stage"]
        counts[stage] = counts.get(stage, 0) + 1
    return dict(counts=counts, tickets=tickets, review_seats=seats)


def offer(db, root, args):
    binding = review_seats.offer_binding(root, args)
    if (review_seats.enabled(root.parent / "autoresearch")
            and args.role not in review_seats.MODELS and args.model == "primary-reasoner"):
        # A requested route, not a receipt. The supervisor must still pin the spawn.
        args.model = review_seats.model_policy.FLAGSHIP
    if (root / "cli.enabled").is_file():
        require(args.model == review_seats.model_policy.requested(args.role), "wrong CLI model")
        require(args.effort in ("low", "medium", "high", "xhigh", "max", "ultra"),
                "unsupported CLI reasoning effort")
    require(args.schema and args.out, "schema and output required")
    require(args.timeout > 0 and math.isfinite(args.timeout), "invalid timeout")
    owner = os.getpid()
    origin = identity(owner)
    require(origin, "Linux procfs required for live offers")
    output = Path(args.out).absolute()
    session_publish.check_path(output)
    schema = Path(args.schema).resolve()
    require(not output.exists(), "staged output already exists")
    ticket = uuid.uuid4().hex
    prompt = root / (ticket + ".md")
    raw = sys.stdin.buffer.read()
    require(raw.strip(), "empty task")
    prompt.write_bytes(raw)
    meta = dict(cwd=str(Path(args.cwd).resolve()), model=args.model, sandbox=args.sandbox,
                effort=args.effort, search=args.search, prompt_file=str(prompt), prompt_sha256=digest(raw),
                schema=str(schema), schema_sha256=digest(schema.read_bytes()), backend="session-agent")
    if token := os.environ.get("AR_DISPATCH_ID"):
        meta["dispatch_id"] = token
    meta.update(binding)
    if binding.get("review_run"):
        meta["cold_fingerprint"] = session_publish.fingerprint(
            session_publish.snapshot(Path(meta["cwd"]), ["."]))
    if args.sandbox == "workspace-write":
        session_publish.prepare(root, ticket, meta, args.project, args.role, output)
    if args.role in REVIEW_ROLES or args.role in {"prove", "speedtest"}:
        related = review_conflicts(root, group(args.role, args.project), args.cwd)
        card = root.parent / "autoresearch/runs" / args.project / "scout_candidate.json"
        parent = strict(card.read_bytes()) if card.is_file() else {}
        if args.role in REVIEW_ROLES or parent.get("paper_parent") or parent.get("l4_parent"):
            meta["related"] = related
    with tx(db) as now:
        db.execute("""INSERT INTO jobs(ticket,project,role,stage,deadline,owner,origin,details)
                      VALUES(?,?,?,'pending',?,?,?,?)""",
                   (ticket, args.project, args.role, now+args.timeout, owner,
                    json.dumps(origin), json.dumps(meta)))
    while True:
        stage = db.execute("SELECT stage FROM jobs WHERE ticket=?", (ticket,)).fetchone()[0]
        if stage == "pending" and review_seats.blocked(meta, args.role):
            # A supervisor cancels any live reservation. Do not interrupt a
            # claimed review or excuse an earlier unsuccessful assignment.
            with tx(db):
                changed = db.execute("""UPDATE jobs SET stage='deferred'
                    WHERE ticket=? AND stage='pending'
                    AND NOT EXISTS (SELECT 1 FROM assignments WHERE ticket=?)
                    AND NOT EXISTS (SELECT 1 FROM review_seats WHERE ticket=? AND cancelled IS NULL)""",
                                     (ticket, ticket, ticket)).rowcount
            require(not changed, "review deferred: model unavailable")
        if stage == "submitted" or time.time() >= now+args.timeout:
            with tx(db):
                job = db.execute("SELECT * FROM jobs WHERE ticket=?", (ticket,)).fetchone()
                if job["stage"] == "submitted":
                    submitted = strict(job["details"])
                    if job["role"] == "speed_validation" and submitted.get("work"):
                        session_publish.validation_scripts(root, job, submitted, output)
                    elif submitted.get("work"):
                        db.execute("INSERT INTO deliveries VALUES(?,?)", (ticket, str(output)))
                    session_publish.check_path(output)
                    output.parent.mkdir(parents=True, exist_ok=True)
                    # Link a complete file or fail if the destination was reused.
                    with tempfile.NamedTemporaryFile(dir=output.parent) as tmp:
                        tmp.write(job["response"])
                        tmp.flush()
                        os.fsync(tmp.fileno())
                        os.link(tmp.name, output)
                    db.execute("UPDATE jobs SET stage='delivered' WHERE ticket=?", (ticket,))
                    return
            raise ValueError("offer elapsed")
        require(stage != "expired", "offer expired")
        time.sleep(POLL)


def claim(db, args, lease):
    require(math.isfinite(args.wait) and args.wait >= 0, "invalid wait")
    deadline = time.monotonic() + args.wait
    while True:
        with tx(db) as now:
            cli = args.agent.startswith("cli_")
            if cli and not review_seats.cli_available(db, args.agent):
                return {"ticket": None}
            busy = db.execute("SELECT 1 FROM jobs WHERE stage='claimed' AND agent=?", (args.agent,)).fetchone()
            require(not busy, "agent already has an open claim")
            for job in db.execute("SELECT * FROM jobs WHERE stage='pending' ORDER BY rowid"):
                # Short leases are not valid work for the background CLI. Do not
                # take ownership and turn a stale offer into a global failure.
                if cli and min(job["deadline"] - now, lease) <= 45:
                    continue
                if not review_seats.eligible(db, job, args.agent):
                    continue
                key = job["ticket"]
                project = group(job["role"], job["project"])
                meta = strict(job["details"])
                if review_seats.blocked(meta, job["role"]):
                    continue
                # A reissued literature review needs a fresh reader even with a new ticket.
                conflict = db.execute("""SELECT 1 FROM assignments WHERE agent=?
                        AND (ticket=? OR (project=? AND (role<>? OR role IN ('literature','l4_overlap','speed_validation','paper_review','policy_review'))))""",
                                      (args.agent, key, project, job["role"]))
                if conflict.fetchone() or any(db.execute(
                        "SELECT 1 FROM assignments WHERE agent=? AND project=?", (args.agent, linked)).fetchone()
                        for linked in meta.get("related", [])):
                    continue
                # Existing tickets record their ancestors. Compare in reverse
                # as well, even if the parent offer predates the child.
                if job["role"] in REVIEW_ROLES | {"prove", "speedtest"}:
                    previous = db.execute("""SELECT j.details FROM assignments a
                        JOIN jobs j ON j.ticket=a.ticket WHERE a.agent=?""", (args.agent,))
                    if any(project in strict(row[0]).get("related", []) for row in previous):
                        continue
                db.execute("INSERT INTO assignments VALUES(?,?,?,?,?)", (key, args.agent, project, job["role"], now))
                number = db.execute("SELECT COUNT(*) FROM assignments WHERE ticket=?", (key,)).fetchone()[0]
                meta["claim"] = session_publish.attempt(Path(meta["prompt_file"]).parent, job, meta, number)
                db.execute("UPDATE jobs SET stage='claimed',agent=?,lease_until=?,details=? WHERE ticket=?",
                           (args.agent, min(job["deadline"], now+lease), json.dumps(meta), key))
                row = db.execute("SELECT * FROM jobs WHERE ticket=?", (key,)).fetchone()
                meta.pop("work", None)
                attempt = meta.pop("claim")
                return {**describe(row), **meta, **attempt}
        if time.monotonic() >= deadline:
            return {"ticket": None}
        time.sleep(POLL)


def owned(db, args):
    job = db.execute("SELECT * FROM jobs WHERE ticket=? AND agent=? AND stage='claimed'",
                     (args.ticket, args.agent)).fetchone()
    require(job is not None, "not an active claim by this agent")
    require(review_seats.eligible(db, job, args.agent), "invalid review seat")
    return job


def reject_format(db, job, args, meta, raw, path, rule):
    """One fresh CLI attempt on the same live offer. Never publish invalid bytes."""
    root = Path(meta["prompt_file"]).parent
    if (not args.agent.startswith("cli_") or not (root / "cli.enabled").is_file()
            or job["role"] in review_seats.MODELS or meta.get("review_run")
            or meta["model"] != review_seats.model_policy.FLAGSHIP):
        raise ValueError(f"invalid response at {path}: {rule}")
    record = dict(agent=args.agent, sha256=digest(raw), file=meta["claim"]["response_file"],
                  path=path[:160], rule=rule)
    with tx(db) as now:
        current = owned(db, args)
        require(current["details"] == job["details"] and current["response"] is None, "claim changed")
        failures = meta.setdefault("format_rejections", [])
        failures.append(record)
        retry = len(failures) == 1 and job["deadline"] > now + 145
        stage = "pending" if retry else "expired"
        meta.pop("claim")
        db.execute("""UPDATE jobs SET stage=?,agent=NULL,lease_until=NULL,details=?
                      WHERE ticket=?""", (stage, json.dumps(meta), args.ticket))
    return dict(ticket=args.ticket, stage=stage, rejected_format=record)


def submit(db, args):
    import jsonschema
    with tx(db):
        job = owned(db, args)
        meta = strict(job["details"])
    claim_meta = meta.get("claim")
    answer = Path(args.file).absolute()
    require(claim_meta and str(answer) == claim_meta["response_file"], "use this claim's response_file")
    session_publish.check_path(answer)
    require(answer.is_file() and answer.stat().st_nlink == 1, "invalid response file")
    raw = answer.read_bytes()
    schema = Path(meta["schema"]).read_bytes()
    require(digest(schema) == meta["schema_sha256"], "schema changed")
    require(digest(Path(meta["prompt_file"]).read_bytes()) == meta["prompt_sha256"], "prompt changed")
    if meta.get("work"):
        require(digest(Path(claim_meta["prompt_file"]).read_bytes()) == claim_meta["prompt_sha256"],
                "claim prompt changed")
    spec = strict(schema)
    validator = jsonschema.validators.validator_for(spec)
    validator.check_schema(spec)
    try:
        data = strict(raw)
    except ValueError:
        return reject_format(db, job, args, meta, raw, "$", "json")
    if isinstance(data, dict) and "project_id" in data:
        require(data["project_id"] == group(job["role"], job["project"]), "project mismatch")
    try:
        validator(spec).validate(data)
    except jsonschema.ValidationError as exc:
        return reject_format(db, job, args, meta, raw, exc.json_path, str(exc.validator))
    require(isinstance(data, dict), "JSON object required")
    if job["role"] == "paper_review" and "snapshot" in data:
        # Let the owner repair an incomplete evidence table during this lease.
        # The scheduler validates the frozen version again after delivery.
        if __package__:
            from . import paper_review
        else:
            import paper_review
        try:
            paper_review.validate(job["project"], data["kind"], data["snapshot"], Path(meta["cwd"]), data)
        except paper_review.QueryFormatError:
            return reject_format(db, job, args, meta, raw, "$.query", "public_title_words")
    result = dict(ticket=args.ticket, stage="submitted", sha256=digest(raw))
    if meta.get("work"):
        root = Path(meta["prompt_file"]).parent
        meta["receipt"] = result["receipt"] = session_publish.seal(root, job, meta, data, raw)
    with tx(db):
        current = owned(db, args)
        require(job["details"] == current["details"], "claim changed")
        db.execute("UPDATE jobs SET stage='submitted', response=?, details=? WHERE ticket=?",
                   (raw, json.dumps(meta), args.ticket))
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    cmds = p.add_subparsers(dest="cmd", required=True)
    task = cmds.add_parser("offer")
    for field in ("role", "project", "model", "schema", "out", "cwd"):
        task.add_argument("--"+field, required=True)
    task.add_argument("--timeout", required=True, type=float)
    task.add_argument("--sandbox", default="read-only")
    task.add_argument("--effort", default="unspecified")
    task.add_argument("--search", default="0")
    cmds.add_parser("status")
    for name in ("claim", "submit", "renew"):
        sub = cmds.add_parser(name)
        sub.add_argument("--agent", required=True)
        if name == "claim":
            sub.add_argument("--wait", type=float, default=0)
        else:
            sub.add_argument("--ticket", required=True)
        if name == "submit":
            sub.add_argument("--file", required=True)
    args = p.parse_args()
    try:
        require(os.environ.get("AR_SESSION_QUEUE"), "set AR_SESSION_QUEUE")
        root = Path(os.environ["AR_SESSION_QUEUE"])
        require(root.is_absolute(), "use absolute AR_SESSION_QUEUE")
        lease = int(os.getenv("AR_SESSION_LEASE", "600"))
        require(lease > 0, "invalid lease")
        if hasattr(args, "agent"):
            args.agent = args.agent.casefold().removeprefix("/root/")
            require(re.fullmatch(r"[a-z0-9_-]+", args.agent), "invalid agent name")
        root = root.resolve()
        db = queue(root)
        if args.cmd == "offer":
            offer(db, root, args)
            return 0
        if args.cmd == "claim":
            result = claim(db, args, lease)
        elif args.cmd == "submit":
            result = submit(db, args)
        elif args.cmd == "renew":
            with tx(db) as now:
                row = owned(db, args)
                limit = min(row["deadline"], now+lease)
                db.execute("UPDATE jobs SET lease_until=? WHERE ticket=?", (limit,args.ticket))
                result = dict(ticket=args.ticket, lease_until=limit)
        else:
            result = status(db)
        print(json.dumps(result, ensure_ascii=False))
        return 0
    except (ValueError, OSError, sqlite3.Error) as exc:
        print(str(exc), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())

"""Supervisor-witnessed, one-ticket cold reviews in a cooperative session queue.

With autoresearch/require_review_seats enabled, inspect the scheduler's pending
reviews with "status". Before spawning, reserve --ticket T --agent NAME
--model MODEL. Start that fresh task with the specified model, fork_turns=none
and the ordinary SESSION_POOL instruction. Only after a successful spawn,
confirm with those same arguments and --agent-id ID from the platform.
On failure, cancel --ticket T --agent NAME and leave the job pending. Never
substitute another model or reuse an agent. Use the engine's AR_SESSION_QUEUE.

This records a supervisor's observation, not provider authentication. As with
the queue, collaborators must not impersonate another task or edit the DB.
Keep session/jobs.sqlite with the engine for G2 receipt revalidation.
"""
from __future__ import annotations

import argparse
from contextlib import closing
import hashlib
import json
import os
from pathlib import Path
import re
import sqlite3
import sys
import time

if __package__:
    from . import model_policy
else:
    import model_policy

MODELS = model_policy.REVIEWS
DEFERRED = 75


def enabled(ar):
    return (ar / "require_review_seats").is_file()


def unavailable(ar, role):
    return role in MODELS and enabled(ar) and (ar / ("unavailable-" + MODELS[role])).is_file()


def blocked(meta, role):
    return bool(meta.get("review_run") and unavailable(
        Path(meta["prompt_file"]).parent.parent / "autoresearch", role))


def deferred(ar, project, role, run_id, rc=None):
    """A failed offer can be retried as capacity loss only before any claim."""
    if role not in MODELS or not enabled(ar):
        return False
    url = (ar.parent / "session/jobs.sqlite").resolve().as_uri() + "?mode=ro"
    try:
        with closing(sqlite3.connect(url, uri=True)) as db:
            rows = db.execute("""SELECT j.details, j.stage, j.deadline FROM jobs j
              WHERE j.project=? AND j.role=? AND j.stage IN ('pending','expired','deferred')
              AND NOT EXISTS (SELECT 1 FROM assignments a WHERE a.ticket=j.ticket)
              ORDER BY j.rowid DESC""", (project, role))
            for raw, stage, deadline in rows:
                meta = json.loads(raw)
                if meta.get("review_run") == run_id and meta.get("model") == MODELS[role]:
                    return (stage == "deferred" or rc == 124 or time.time() >= deadline
                            or unavailable(ar, role))
    except (ValueError, OSError, sqlite3.Error, TypeError):
        pass
    return False


def require(ok, message):
    if not ok:
        raise ValueError(message)


def init(db):
    db.executescript("""
    CREATE TABLE IF NOT EXISTS review_seats(
        agent TEXT PRIMARY KEY, ticket TEXT NOT NULL, model TEXT NOT NULL,
        run_id TEXT NOT NULL, reserved REAL NOT NULL, agent_id TEXT UNIQUE,
        confirmed REAL, cancelled REAL);
    CREATE UNIQUE INDEX IF NOT EXISTS review_active ON review_seats(ticket)
        WHERE cancelled IS NULL;
    CREATE UNIQUE INDEX IF NOT EXISTS review_run ON review_seats(run_id)
        WHERE cancelled IS NULL;
    """)


def offer_binding(root, args):
    """Only the orchestrator's per-run, isolated read-only audit is eligible."""
    model_policy.check_model(args.role, args.model)
    if args.role not in MODELS:
        return {}
    ar = root.parent / "autoresearch"
    if not enabled(ar):
        require(args.role != "redteam2", "session workers cannot attest a different model for redteam2")
        return {}
    require(args.model == MODELS[args.role], "wrong review model")
    folder = ar / "runs" / args.project
    work = Path(args.cwd).resolve()
    run_id = work.name
    stem = "redteam" if args.role == "redteam" else "redteam_b"
    require(args.sandbox == "read-only" and re.fullmatch("[0-9a-f]{32}", run_id)
            and work.is_dir() and work.parent == folder / "cold_audit"
            and Path(args.out).absolute() == folder / f".{stem}_{run_id}.json",
            "review requires an isolated ar.py cold audit and matching run")
    return {"review_run": run_id}


def eligible(db, job, agent):
    """Reserved names can never return to ordinary work, even after expiry."""
    seat = db.execute("SELECT * FROM review_seats WHERE agent=?", (agent,)).fetchone()
    if job["role"] not in MODELS:
        return seat is None
    meta = json.loads(job["details"])
    if "review_run" not in meta:
        # A pre-upgrade offer cannot turn into a dedicated review in flight.
        ar = Path(meta["prompt_file"]).parent.parent / "autoresearch"
        return seat is None and job["role"] == "redteam" and not enabled(ar)
    return bool(seat and seat["cancelled"] is None and seat["agent_id"] and seat["confirmed"]
                and seat["ticket"] == job["ticket"] and seat["run_id"] == meta["review_run"]
                and seat["model"] == meta["model"] == MODELS[job["role"]])


def cli_available(db, agent):
    """Count tickets once, including reservations and manual work, under the writer lock."""
    limit = min(20, int(os.environ.get("AR_CLI_LIMIT", 20)))
    n = db.execute("""SELECT count(*) FROM jobs j LEFT JOIN review_seats r
                      ON j.ticket=r.ticket AND r.cancelled IS NULL
                      WHERE j.stage IN ('claimed','submitted') OR
                      (j.stage='pending' AND r.agent IS NOT NULL AND r.agent<>?)""",
                   (agent,)).fetchone()[0]
    return n < limit


def register(db, args, now):
    """Run under the same immediate transaction as claim and lease expiry."""
    ticket, agent = args.ticket, args.agent.casefold().removeprefix("/root/")
    require(re.fullmatch("[a-z0-9_-]+", agent), "invalid agent name")
    job = db.execute("SELECT * FROM jobs WHERE ticket=? AND stage='pending'", (ticket,)).fetchone()
    require(job and job["role"] in MODELS, "pending review ticket required")
    meta = json.loads(job["details"])
    require(meta.get("review_run") and meta.get("model") == MODELS[job["role"]], "unbound review")
    if args.cmd == "cancel":
        change = db.execute("""UPDATE review_seats SET cancelled=?
            WHERE ticket=? AND agent=? AND cancelled IS NULL""", (now, ticket, agent))
        require(change.rowcount == 1, "no matching reservation")
    else:
        require(not blocked(meta, job["role"]), "model unavailable")
        require(args.model == meta["model"], "wrong review model")
        require(not db.execute("SELECT 1 FROM assignments WHERE agent=?", (agent,)).fetchone(),
                "review needs a fresh agent")
        if args.cmd == "reserve":
            if agent.startswith("cli_"):
                require(cli_available(db, agent), "no free CLI slot")
                require(job["deadline"] - now > 140, "review deadline too close")
            db.execute("""INSERT INTO review_seats(agent,ticket,model,run_id,reserved)
                          VALUES(?,?,?,?,?)""", (agent, ticket, args.model, meta["review_run"], now))
        else:
            require(args.agent_id.strip() and args.agent_id != agent, "platform agent ID required")
            change = db.execute("""UPDATE review_seats SET confirmed=?, agent_id=?
                WHERE ticket=? AND agent=? AND model=? AND run_id=?
                AND cancelled IS NULL AND confirmed IS NULL""",
                                (now, args.agent_id.strip(), ticket, agent, args.model, meta["review_run"]))
            require(change.rowcount == 1, "no matching unconfirmed reservation")
    return dict(db.execute("SELECT * FROM review_seats WHERE agent=?", (agent,)).fetchone())


def status(db):
    rows = db.execute("""SELECT j.ticket,j.role,j.stage,j.details,r.agent,r.agent_id,r.confirmed,
        EXISTS(SELECT 1 FROM assignments a WHERE a.ticket=j.ticket AND a.agent=r.agent) AS previously_claimed
        FROM jobs j LEFT JOIN review_seats r ON j.ticket=r.ticket AND r.cancelled IS NULL
        WHERE j.role IN ('redteam','redteam2') AND j.stage IN ('pending','claimed','submitted')
        ORDER BY j.rowid""")
    pending = []
    for row in rows:
        entry = dict(row)
        meta = json.loads(entry.pop("details"))
        entry["model"] = meta["model"]
        if not meta.get("review_run") or meta["model"] != MODELS[row["role"]]:
            entry["blocked"] = "unbound review"
            entry["next_action"] = "blocked"
        elif row["stage"] != "pending":
            entry["next_action"] = "await_submission" if row["stage"] == "claimed" else "await_delivery"
        elif blocked(meta, row["role"]):
            entry["blocked"] = "model unavailable"
            entry["next_action"] = "blocked"
        elif row["previously_claimed"]:
            entry["next_action"] = "check_exit_then_cancel_and_replace"
        elif not row["agent"]:
            entry["next_action"] = "reserve"
        elif not row["confirmed"]:
            entry["next_action"] = "confirm_spawn_or_cancel"
        else:
            entry["next_action"] = "await_claim"
        pending.append(entry)
    return pending


def _delivery(ar, project, role, run_id):
    url = (ar.parent / "session/jobs.sqlite").resolve().as_uri() + "?mode=ro"
    with closing(sqlite3.connect(url, uri=True)) as db:
        db.row_factory = sqlite3.Row
        row = db.execute("""SELECT j.*,s.agent_id,s.model,s.reserved,s.confirmed,a.started
            FROM review_seats s JOIN jobs j USING(ticket,agent)
            JOIN assignments a USING(ticket,agent,project,role)
            WHERE s.run_id=? AND s.cancelled IS NULL AND j.project=? AND j.role=?
            AND j.stage='delivered' AND s.reserved<=s.confirmed AND s.confirmed<=a.started""",
                         (run_id, project, role)).fetchone()
        require(row and eligible(db, row, row["agent"]), "missing confirmed review delivery")
        meta = json.loads(row["details"])
        require(meta["review_run"] == run_id and meta["sandbox"] == "read-only"
                and meta["backend"] == "session-agent", "wrong review delivery")
        return dict(project=project, role=role, run_id=run_id, prompt_sha256=meta["prompt_sha256"],
                    report_digest=hashlib.sha256(row["response"]).hexdigest(),
                    **{k: row[k] for k in ("ticket", "agent", "agent_id", "model",
                                           "reserved", "confirmed", "started")})


def receipt(ar, project, role, run_id, staged):
    """Return receipt for last_runs only after an exact delivered-byte match."""
    try:
        result = _delivery(ar, project, role, run_id)
        require(result["report_digest"] == hashlib.sha256(staged.read_bytes()).hexdigest(),
                "review response differs from queue delivery")
        return result
    except (OSError, sqlite3.Error, KeyError, TypeError) as exc:
        raise ValueError(f"cannot verify review delivery: {exc}") from exc


def valid(ar, project, role, record):
    try:
        result = _delivery(ar, project, role, record["run_id"])
        return (record.get("review_seat") == result and record.get("model") == result["model"]
                and record.get("report_digest") == result["report_digest"])
    except (ValueError, OSError, sqlite3.Error, KeyError, TypeError):
        return False


def independent(a, b):
    left, right = a.get("review_seat"), b.get("review_seat")
    return (isinstance(left, dict) and isinstance(right, dict)
            and left.get("role") == "redteam" and right.get("role") == "redteam2"
            and left.get("project") == right.get("project")
            and all(left.get(k) and right.get(k) and left[k] != right[k]
                    for k in ("ticket", "run_id", "agent", "agent_id", "model")))


def main():
    if __package__:
        from . import session_worker
    else:
        import session_worker

    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="cmd", required=True)
    commands.add_parser("status")
    for cmd in ("reserve", "confirm", "cancel"):
        sub = commands.add_parser(cmd)
        sub.add_argument("--ticket", required=True)
        sub.add_argument("--agent", required=True)
        if cmd != "cancel":
            sub.add_argument("--model", required=True)
        if cmd == "confirm":
            sub.add_argument("--agent-id", required=True)
    args = parser.parse_args()
    try:
        root = Path(os.environ.get("AR_SESSION_QUEUE", ""))
        require(root.is_absolute() and enabled(root.parent / "autoresearch"),
                "absolute AR_SESSION_QUEUE and require_review_seats required")
        with closing(session_worker.queue(root)) as db, session_worker.tx(db) as now:
            result = status(db) if args.cmd == "status" else register(db, args, now)
        print(json.dumps(result))
        return 0
    except (ValueError, sqlite3.Error, OSError) as exc:
        print(str(exc), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())

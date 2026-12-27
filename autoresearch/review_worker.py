#!/usr/bin/env python3
"""Wait for a local review task, or deliver an existing report without replacing any evidence."""
from __future__ import annotations

import argparse
import fcntl
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time

if __package__:
    from . import review_queue
    from .review_relay import DEFAULT_ROOT, manuscripts, TERMINAL, positive_seconds
else:
    import review_queue
    from review_relay import DEFAULT_ROOT, manuscripts, TERMINAL, positive_seconds


def get_ticket(root: Path, project: str, agent: str, number: int):
    """Expose only this worker's open ticket, never another reviewer's verdict."""
    files = manuscripts(root)
    if project not in files:
        raise ValueError(f"unknown project {project}")
    base = root / project
    roles = json.loads((base / "roles.json").read_text(encoding="utf-8"))
    assigned = [key for key, value in roles.items() if value == agent]
    if len(assigned) != 1 or assigned[0] not in ("write", "verify", "redteam"):
        raise ValueError("expected exactly one assignment for this agent")
    role = assigned[0]
    status_path = base / "status.json"
    if not status_path.exists():
        return None
    state = review_queue.inspect(base, project)
    if roles != state["agents"]:
        raise ValueError("role mapping changed after dispatch")
    if state["stage"] not in {"write", "ESCALATED"}:
        src = root.parent / project / files[project]
        if not src.is_file() or hashlib.sha256(src.read_bytes()).hexdigest() != state["sha256"]:
            return None
    if state["stage"] in TERMINAL:
        return {"project": project, "stage": state["stage"]}
    current = state["round"]
    if state["stage"] == role and state.get("reason", "").startswith("invalid_"):
        path = base / "inbox" / f"{current}-{role}.md"
        if path.exists():
            raise ValueError(f"{path}: {state['reason']}, correct the rejected report")
    if current < number or state["stage"] != role:
        return None
    name = f"{current}-{role}"
    request = base / "outbox" / (name + ".json")
    if not request.is_file():
        return None
    data = json.loads(request.read_text(encoding="utf-8"))
    if (data["project"], data["round"], data["role"], data["agent"]) != (project, current, role, agent):
        raise ValueError("ticket does not match the open assignment")
    target = base / "inbox" / (name + ".md")
    if target.exists():
        return None
    manuscript = root.parent / project / files[project]
    if role != "write":
        manuscript = base / "snapshots" / f"{current}.tex"
        digest = hashlib.sha256(manuscript.read_bytes()).hexdigest()
        if digest != data["sha256"] or digest != state["sha256"]:
            raise ValueError("snapshot hash does not match ticket")
    return {"project": project, "round": current, "role": role, "agent": agent,
            "source": str(manuscript), "ticket": str(request), "deliver": str(target),
            "sha256": data.get("sha256") if role != "write" else None}


def deliver(ticket: dict, body: str, verdict: str, sha256: str) -> None:
    """Bind to the version attested by the worker, never silently to the latest revision."""
    if not isinstance(body, str) or len(" ".join(body.split())) < 40:
        raise ValueError("include at least 40 characters of substantive evidence")
    allowed = {"READY"} if ticket["role"] == "write" else {"PASS", "REVISE", "BLOCK"}
    if verdict not in allowed:
        raise ValueError(f"expected one of {sorted(allowed)}")
    raw = Path(ticket["source"]).read_bytes()
    if not raw.strip() or hashlib.sha256(raw).hexdigest() != sha256:
        raise ValueError("source is empty or no longer matches reviewed SHA256")
    header = f"SHA256: {sha256}\nAgent: {ticket['agent']}\nVerdict: {verdict}\n\n"
    path = Path(ticket["deliver"])
    state = review_queue.inspect(path.parent.parent, ticket["project"])
    if (state["round"], state["stage"]) != (ticket["round"], ticket["role"]):
        raise ValueError("ticket is no longer active")
    if ticket["role"] == "write" and any(v["sha256"] == sha256 for v in state["versions"]):
        raise ValueError("revision needs a new source hash")
    signature = hashlib.sha256(" ".join(body.split()).casefold().encode()).hexdigest()
    if any(item["body"] == signature for item in state["accepted"].values()):
        raise ValueError("duplicate report body")
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent) as report:
        report.write(header + body.strip() + "\n")
        report.flush()
        os.fsync(report.fileno())
        os.link(report.name, path)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("wait", "send", "run"))
    parser.add_argument("project")
    parser.add_argument("agent", help="assigned local ID from roles.json")
    parser.add_argument("--root", type=Path, default=DEFAULT_ROOT)
    parser.add_argument("--round", type=int, default=1, help="wait from this round, or send only to this round")
    parser.add_argument("--timeout", type=positive_seconds, default=900)
    parser.add_argument("--body", type=Path, help="review text without the three header lines")
    parser.add_argument("--verdict", choices=("READY", "PASS", "REVISE", "BLOCK"))
    parser.add_argument("--sha256", help="exact SHA256 read and reviewed by this worker")
    parser.add_argument("--stay", action="store_true", help="wait for further revisions after AUTHOR_REVIEW")
    parser.add_argument("--once", action="store_true", help="return after delivering one local backend report")
    parser.add_argument("--backend", nargs=argparse.REMAINDER, help="explicit local worker command, must be last")
    args = parser.parse_args(argv)
    if args.once and (args.action != "run" or args.stay):
        parser.error("--once requires run without --stay")
    if (args.action == "run") != bool(args.backend):
        parser.error("only run takes --backend PROGRAM [ARG ...], and requires it")
    if args.round < 1 or (args.action == "send" and not (args.body and args.sha256 and args.verdict)):
        parser.error("use a positive round and specify --body --sha256 --verdict for send")
    try:
        deadline = time.monotonic() + args.timeout
        while True:
            ticket = get_ticket(args.root.resolve(), args.project, args.agent, args.round)
            if args.action == "send":
                if not ticket or ticket.get("round") != args.round:
                    raise ValueError("no unfilled ticket for this round and worker")
                deliver(ticket, args.body.read_text(encoding="utf-8"), args.verdict, args.sha256)
                print(ticket["deliver"])
                return 0
            if ticket and ticket.get("stage") == "AUTHOR_REVIEW" and args.stay:
                ticket = None
            if ticket and args.action == "run" and ticket.get("role"):
                src = args.root.resolve() / args.project
                with (src / (ticket["role"] + ".worker.lock")).open("a") as lock:
                    fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
                    if ticket != get_ticket(args.root.resolve(), args.project, args.agent, args.round):
                        continue
                    # Keep the lock in the local worker too. If this supervisor is
                    # interrupted a replacement cannot race its surviving child.
                    if time.monotonic() >= deadline:
                        return 124
                    job = subprocess.run(args.backend, input=json.dumps(ticket), text=True,
                                         pass_fds=(lock.fileno(),),
                                         stdout=subprocess.PIPE, timeout=max(0.01, deadline-time.monotonic()),
                                         check=True)
                    result = json.loads(job.stdout)
                    if ticket != get_ticket(args.root.resolve(), args.project, args.agent, args.round):
                        raise ValueError("ticket changed while worker was active")
                    deliver(ticket, result["body"], result["verdict"], result["sha256"])
                    print(ticket["deliver"], flush=True)
                    if args.once:
                        return 0
                    args.round = ticket["round"] + 1
                continue
            if ticket:
                print(json.dumps(ticket, ensure_ascii=False))
                return 3 if ticket.get("stage") == "ESCALATED" else 0
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                print("No open ticket yet. No report submitted.", file=sys.stderr)
                return 124
            time.sleep(min(1, remaining))
    except subprocess.TimeoutExpired:
        print("worker timed out, no result accepted for this ticket", file=sys.stderr)
        return 124
    except (OSError, ValueError, TypeError, AttributeError, KeyError, subprocess.CalledProcessError) as exc:
        print(f"review-worker: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())

"""Run the original scheduler in continuous or bounded mode with live, pull-based session workers."""
from __future__ import annotations

import argparse
from collections import Counter
from datetime import datetime, timezone
import fcntl
import importlib.util
import hashlib
import json
import os
from pathlib import Path
import shlex
import subprocess
import sys

HERE = Path(__file__).resolve().parent
PYTHON = [sys.executable, "-B"]
FIELDS = "role project model out schema cwd timeout sandbox effort search".split()
DEPLOYED = ("venue_benchmark", "model_policy", "codex_autopilot", "refill_capacity", "check_latex", "session_publish", "paper_flow", "paper_review", "progress_review", "bundle_evidence", "review_seats", "policy_review",
            "ar", "autopilot", "autodirector", "autoscout", "evidence", "lineage",
            "worker_runner", "session_worker", "literature_review", "speed_review", "priority_review", "review_routes", "stress_release", "precedent_gate",
            "l4_screen", "l4_flow", "l4_overlap", "literature_recall", "speed_validation", "track_budget", "autopilot_process")
ASSETS = ("venue_tiers.json", *(str(f.relative_to(HERE)) for pattern in ("schemas/*.json", "prompts/*.md")
                              for f in sorted(HERE.glob(pattern))))


def backend(engine):
    cmd = PYTHON + [str(engine / "autoresearch/session_worker.py"), "offer"]
    for key in FIELDS:
        cmd.extend(["--" + key, "{" + key + "}"])
    return dict(os.environ, AR_SESSION_QUEUE=str(engine / "session"),
                AUTORESEARCH_WORKER_CMD=shlex.join(cmd))


def read(path, default=None):
    return json.loads(path.read_bytes()) if path.is_file() else default


def busy(lock):
    if not lock.is_file():
        return False
    with lock.open("rb") as fd:
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            return True
    return False


def mismatches(ar):
    return [x for x in DEPLOYED if not (ar / f"{x}.py").is_file() or
            (ar / f"{x}.py").read_bytes() != (HERE / f"{x}.py").read_bytes()] + [
            x for x in ASSETS if not (ar / x).is_file() or (ar / x).read_bytes() != (HERE / x).read_bytes()]


def inspect(engine):
    ar = engine / "autoresearch"
    reg = read(ar / "registry.json")
    jobs = json.loads(subprocess.check_output(
        PYTHON + [str(HERE / "session_worker.py"), "status"], env=backend(engine)))
    alive = [t for t in jobs["tickets"] if t["stage"] in ("pending", "claimed", "submitted")]
    seats = jobs["review_seats"] if (ar / "require_review_seats").is_file() else []
    by_ticket = {seat["ticket"]: seat for seat in seats}
    for ticket in alive:
        if ticket["ticket"] in by_ticket:
            ticket["review_seat"] = by_ticket[ticket["ticket"]]
    claimed = [t for t in alive if t["stage"] == "claimed"]
    occupancy = {"registered_job_cap": reg.get("max_jobs"), "wip_limit": reg["wip_limit"],
                 "ordinary_pending": sum(t["stage"] == "pending" and "review_seat" not in t for t in alive),
                 "wip": sum(p["stage"] in {"SCOUT", "GATE1_MVP", "GATE2_VERIFY",
                            "GATE3_CALIBRATE", "GATE4_DRAFT"} for p in reg["projects"]),
                 "claimed_agents": len({t["agent"] for t in claimed}),
                 "claimed_roles": dict(Counter(t["role"] for t in claimed)),
                 "claimed_registry_projects": len({t["project"] for t in claimed}
                                                  & {p["id"] for p in reg["projects"]})}
    queue = engine / "session"
    occupancy["cli"] = dict(enabled=(queue / "cli.enabled").is_file(),
                            running=busy(queue / "cli.lock"),
                            blocked=(queue / "cli.blocked").is_file(),
                            paused=(queue / "cli.pause").is_file() or (queue / "paused").is_file(),
                            claimed=sum((t.get("agent") or "").startswith("cli_") for t in claimed),
                            delivered=sum(t["stage"] == "delivered" and
                                          (t.get("agent") or "").startswith("cli_") for t in jobs["tickets"]))
    if (ar / "require_l4_review").is_file():
        occupancy["tracks"] = read(ar / "autopilot_state.json", {}).get("_tracks", {})
    if (ar / "require_review_seats").is_file():
        if __package__:
            from . import review_seats
        else:
            import review_seats
        occupancy["unavailable_reviews"] = {role: model for role, model in review_seats.MODELS.items()
                                             if review_seats.unavailable(ar, role)}
        occupancy["review_models"] = dict(review_seats.MODELS)
        occupancy["ordinary_model"] = review_seats.model_policy.FLAGSHIP
        waiting = {p["id"]: route for p in reg["projects"]
                   if (route := review_seats.model_policy.wait_route(p)) is not None}
    else:
        waiting = {}
    occupancy["policy_wait"] = {p["id"]: p["policy_wait"] for p in reg["projects"]
                                if p["stage"] == "PARKED_POLICY" and p.get("policy_wait")}
    occupancy["rolling_refill"] = dict(enabled=(queue/"rolling_refill.enabled").is_file(),
                                        running=busy(queue/"rolling_refill.lock"))
    occupancy["review_wait"] = waiting
    occupancy["wip"] -= len(waiting)
    review_status = {}
    if (ar / "require_priority_review").is_file() and (ar / "review_routes.py").is_file():
        # Run the deployed module in its own process so file roots match the engine.
        review_status = json.loads(subprocess.check_output(PYTHON + [str(ar / "review_routes.py")]))
    return dict(engine=str(engine), occupancy=occupancy, scheduler=busy(ar / "autopilot.lock"), reviews=review_status,
                cycle=busy(engine / "session/cycle.lock"), assessing=busy(ar / "continuations.lock"),
                projects={p["id"]: p["stage"] for p in reg["projects"]},
                wip_limit=reg["wip_limit"], code_drift=mismatches(ar),
                crossref_backoff=read(ar / "runs/_crossref_backoff.json"),
                holds=read(ar / "autopilot_hold.json", {}), counts=jobs["counts"], active=alive)


def scheduler_command(ar, jobs, launches, excluded, continuous, existing_only=False):
    args = PYTHON + [str(ar / "autopilot.py"), "--jobs", str(jobs), "--poll", "2",
                     "--exclude", ",".join(excluded)]
    if existing_only:
        return args + ["--no-refill"]
    if continuous:
        return args + ["--forever", "--rolling-window", str(launches)]
    return args + ["--max-launches", str(launches)]


def run(engine, jobs, launches, continuous=False, existing_only=False):
    if existing_only and continuous:
        raise ValueError("existing-only requires a finite cycle")
    ar = engine / "autoresearch"
    q = engine / "session"
    if existing_only and (busy(q / "rolling_refill.lock") or (q / "rolling_refill.enabled").exists()):
        raise RuntimeError("Disable rolling refill and let its workers drain first")
    paused = q / "paused"
    if paused.exists():
        print("Session paused. Leaving the queue untouched.")
        return 2
    logdir = q / "logs"
    for d in (logdir, q / "reports"):
        d.mkdir(parents=True, exist_ok=True)
    with (q / "cycle.lock").open("ab") as fd:
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            print("A session cycle is already running. Service its existing tickets.")
            return 2
        if paused.exists():
            print("Session paused. Leaving the queue untouched.")
            return 2
        state = inspect(engine)
        if paused.exists():
            print("Session paused during preflight.")
            return 2
        if state["scheduler"] or state["assessing"] or state["active"]:
            print("Existing work in flight. Service its existing tickets.")
            return 2
        cap = state["occupancy"]["registered_job_cap"]
        if cap is not None:
            jobs = min(jobs, int(cap))
        if jobs <= 0:
            raise SystemExit("Registry job cap is zero.")
        if state["code_drift"]:
            raise SystemExit("Engine code differs from tested tree: " + ", ".join(state["code_drift"]))
        if not importlib.util.find_spec("requests"):
            raise SystemExit("Use the engine Python environment with requirements.txt installed.")
        (ar / "require_literature_review").touch(exist_ok=True)
        (ar / "require_priority_review").touch(exist_ok=True)
        (ar / "require_paper_flow").touch(exist_ok=True)
        (ar / "require_review_seats").touch(exist_ok=True)
        (ar / "require_l4_review").touch(exist_ok=True)
        env = backend(engine)
        batch = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S.%fZ")
        events = logdir / (batch + ".jsonl")

        def event(step, **data):
            rec = dict(ts=datetime.now(timezone.utc).isoformat(), step=step, **data)
            with events.open("a") as out:
                out.write(json.dumps(rec, ensure_ascii=False) + "\n")
            print(json.dumps(rec, ensure_ascii=False), flush=True)

        event("start", jobs=jobs, continuous=continuous, existing_only=existing_only, max_launches=None if continuous or existing_only else launches,
              window=launches if continuous else None,
              version={n: hashlib.sha256((ar / (n+".py")).read_bytes()).hexdigest() for n in DEPLOYED})
        if __package__:
            from . import literature_recall
        else:
            import literature_recall
        if paused.exists():
            event("paused", before="literature_recall")
            return 2
        recalled = literature_recall.audit(engine, apply=True)
        if recalled:
            event("literature_recall", conflicts=recalled)
        if paused.exists():
            event("paused", before="assessment")
            return 2
        portfolio = HERE.parent / "research-review/correction/portfolio.json"
        if portfolio.exists() or portfolio.is_symlink() or (ar / "runs/_continuations").exists():
            proc = subprocess.run(PYTHON + [str(HERE / "continuations.py"), "status" if existing_only else "run", "--engine", str(engine),
                                            "--jobs", str(min(jobs, 4))], env=env, stdout=subprocess.PIPE)
            if proc.returncode not in (0, 1) or not proc.stdout:
                event("assessment_interrupted", code=proc.returncode)
                return proc.returncode or 1
            report = json.loads(proc.stdout)
            if set(report["projects"]) != set(read(HERE.parent / "research-review/correction/portfolio.json")):
                raise RuntimeError("incomplete portfolio decision")
            assessment_exit = proc.returncode
        else:
            report = {"projects": {}, "exclude": []}
            assessment_exit = 0
        event("route", **report)
        # Hold invalid decisions out of this wave without starving unrelated projects.
        args = scheduler_command(ar, jobs, launches, report["exclude"], continuous, existing_only)
        if paused.exists():
            event("paused", before="scheduler")
            return 2
        if continuous and (q / "rolling_refill.enabled").is_file():
            with (logdir / "rolling-refill.jsonl").open("ab") as out:
                subprocess.Popen(PYTHON + [str(HERE / "session_refill.py"), "--engine", str(engine),
                                          "--jobs", str(jobs)], env=env, cwd=engine, stdin=subprocess.DEVNULL,
                                 stdout=out, stderr=subprocess.STDOUT, start_new_session=True)
        rc = subprocess.call(args, env=env, cwd=engine)
        event("drained", scheduler_exit=rc, assessment_exit=assessment_exit,
              projects=inspect(engine)["projects"])
        return rc or assessment_exit


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["run", "status"])
    parser.add_argument("--engine", type=Path, required=True)
    parser.add_argument("--board", action="store_true", help="refresh the shared project list on status")
    parser.add_argument("--jobs", type=int, default=20, choices=range(1, 21))
    budget = parser.add_mutually_exclusive_group()
    budget.add_argument("--max-launches", type=int, help="drain and exit after N launches")
    budget.add_argument("--existing-only", action="store_true", help="Use only registered projects and exit at idle")
    budget.add_argument("--continuous", action="store_true", help="keep scheduling across windows")
    parser.add_argument("--window", type=int, default=20, help="continuous-mode reporting interval in launches")
    a = parser.parse_args()
    engine = a.engine.resolve()
    launches = a.window if a.continuous else (20 if a.max_launches is None else a.max_launches)
    if launches < 1 or not (engine / "autoresearch/registry.json").is_file():
        parser.error("expected a positive launch budget and an initialized engine")
    if a.action == "status":
        state = inspect(engine)
        if a.board:
            import session_board
            (engine / "session").mkdir(exist_ok=True)
            session_board.save(engine / "session/research-status.md", state,
                               read(engine / "autoresearch/registry.json"),
                               read(HERE.parent / "research-review/correction/portfolio.json", {}))
        print(json.dumps(state, ensure_ascii=False, indent=2))
        return 0
    return run(engine, a.jobs, launches, a.continuous, a.existing_only)


if __name__ == "__main__":
    raise SystemExit(main())

"""Offline Linux smoke test for the original scheduler and session transport.

From the project root, install requirements.txt and run
    python -B tests/smoke_session_relay.py

Only programs, prompts and schemas are copied. Temporary registries, staged
outputs, session queues and synthetic responses are discarded on exit.
A successful run reports seven delivered jobs and zero admissions. The
cycle guard uses another queue. No live agent, model CLI or login is needed.
"""
from __future__ import annotations

import argparse
from contextlib import contextmanager
import json
import math
import os
from pathlib import Path
import shutil
import signal
import subprocess
import sys
import tempfile
import time

SOURCE = Path(__file__).resolve().parents[1] / "autoresearch"
PYTHON = [sys.executable, "-B"]
PROJECT = "synthetic-stall"
FAILED = dict(project_id=PROJECT, status="FAILED", proof_note_path="", main_claims=[],
              genuinely_new_idea=False, open_gaps=["Unresolved synthetic example."],
              dependencies=[], suggested_checks=[])
PARK = dict(project_id=PROJECT, diagnosis="No new idea", decision="PARK",
            reason="Two attempts without progress", brief="", command=[], accept_level="", human_note="")
SCOUT = dict(domain="fixture", searches_performed=[], candidates=[], rejected=[])


def read(path):
    return json.loads(path.read_bytes())


def prepare(root):
    ar = root / "autoresearch"
    ar.mkdir()
    for file in [*SOURCE.glob("*.py"), SOURCE / "venue_tiers.json"]:
        shutil.copyfile(file, ar / file.name)
    for folder in ("schemas", "prompts", "templates"):
        shutil.copytree(SOURCE / folder, ar / folder)
    p = dict(id=PROJECT, stage="SCOUT", title_short="Synthetic offline test", track="standard",
             domain="analysis", gates=dict.fromkeys(("G0", "G1", "G2", "G3", "G4"), "PENDING"))
    registry = dict(projects=[p], wip_limit=1, max_jobs=3, default_worker_model="session-fixture")
    (ar / "registry.json").write_text(json.dumps(registry))
    folder = ar / "runs" / PROJECT
    folder.mkdir(parents=True)
    precedent = dict(project_id=PROJECT, query="synthetic offline test",
                     crossref=dict(status="ok", items=[dict(title="Synthetic fixture only")]),
                     open_problems_nla=dict(status="ok"))
    (folder / "precedent_report.json").write_text(json.dumps(precedent))
    return ar


@contextmanager
def running(cmd, root, env, **kwargs):
    """Let Autopilot stop its separate worker groups before removing the tree."""
    log = root / "process.log"
    with log.open("w") as output:
        proc = subprocess.Popen(cmd, cwd=root, env=env, stdout=output, stderr=subprocess.STDOUT,
                                start_new_session=True, **kwargs)
        try:
            yield proc
        except BaseException:
            print(log.read_text(errors="replace")[-4000:], file=sys.stderr)
            raise
        finally:
            if proc.poll() is None:
                proc.terminate()
                try:
                    proc.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    # Each direct scheduler job has its own process group.
                    children = Path(f"/proc/{proc.pid}/task/{proc.pid}/children")
                    if children.exists():
                        for child in children.read_text().split():
                            try:
                                os.killpg(int(child), signal.SIGKILL)
                            except ProcessLookupError:
                                pass
                    proc.kill()
                    proc.wait(timeout=5)


class Fixture:
    def __init__(self, root, deadline):
        self.root = root
        self.ar = prepare(root)
        self.deadline = deadline
        self.responses = {}
        # Use exactly the command template used by the live cycle.
        sys.path.insert(0, str(SOURCE))
        try:
            from session_cycle import backend
        finally:
            sys.path.pop(0)
        self.env = dict(backend(root), AR_SESSION_LEASE="60", PYTHONDONTWRITEBYTECODE="1")

    def remaining(self):
        seconds = self.deadline - time.monotonic()
        if seconds <= 0:
            raise TimeoutError("session smoke deadline reached")
        return seconds

    def call(self, tool, *args, rc=0):
        result = subprocess.run([*PYTHON, self.ar / tool, *args], cwd=self.root, env=self.env,
                                capture_output=True, text=True, timeout=min(self.remaining(), 15))
        assert result.returncode == rc, (args, result.returncode, result.stdout, result.stderr)
        return result.stdout

    def worker(self, *args):
        job = json.loads(self.call("session_worker.py", *args))
        if args[0] == "claim" and job["ticket"]:
            self.responses[job["ticket"]] = Path(job["response_file"])
        return job

    def submit(self, agent, ticket, report, rc=0):
        answer = self.responses[ticket]
        answer.write_text(json.dumps(report))
        result = self.call("session_worker.py", "submit", "--agent", agent, "--ticket", ticket,
                           "--file", answer, rc=rc)
        if rc == 0:
            accepted = json.loads(result)
            assert accepted["ticket"] == ticket and accepted["stage"] == "submitted"

    def relay(self):
        self.call("ar.py", "advance", PROJECT)
        registry = self.ar / "registry.json"
        assert read(registry)["projects"][0]["stage"] == "GATE1_MVP"
        cmd = [*PYTHON, self.ar / "autopilot.py", "--jobs", "3", "--poll", ".05", "--min-free-gb", "0"]
        roles = ["prove", "prove", "director", "scout_high", "scout_high", "scout_high"]
        agents = ["writer", "writer", "director", "one", "two", "three"]
        replies = [FAILED, FAILED, PARK, SCOUT, SCOUT, SCOUT]
        tickets = []
        with running(cmd, self.root, self.env) as proc:
            for index, (expected, agent, report) in enumerate(zip(roles, agents, replies)):
                # No project or role specified by the claimant.
                job = self.worker("claim", "--agent", agent, "--wait", "10")
                assert job.get("role") == expected, (index, job, self.worker("status"))
                ticket = job["ticket"]
                assert ticket not in tickets
                tickets.append(ticket)
                if index == 0:
                    self.submit("other", ticket, report, rc=1)
                    self.submit(agent, ticket, dict(report, project_id="wrong"), rc=1)
                    self.submit(agent, ticket, dict(report, status="invalid"), rc=1)
                    prompt = Path(job["prompt_file"])
                    assert prompt.resolve().is_relative_to(self.root)
                    raw = prompt.read_bytes()
                    prompt.write_bytes(raw + b" changed")
                    self.submit(agent, ticket, report, rc=1)
                    prompt.write_bytes(raw)
                    self.worker("renew", "--agent", agent, "--ticket", ticket)
                if index == 2:
                    assert read(registry)["projects"][0]["g1_failures"] == 2
                if index == 3:
                    assert read(registry)["projects"][0]["stage"] == "PARKED_BLOCKED"
                self.submit(agent, ticket, report)
                if index == 1:
                    self.submit(agent, ticket, report, rc=1)
            assert proc.wait(timeout=min(self.remaining(), 12)) == 0

        jobs = self.worker("status")
        assert jobs["counts"] == {"delivered": 6}, jobs
        assert [j["ticket"] for j in jobs["tickets"]] == tickets
        assert len({j["project"] for j in jobs["tickets"][3:6]}) == 3
        projects = read(registry)["projects"]
        assert len(projects) == 1 and projects[0]["stage"] == "PARKED_BLOCKED"
        assert projects[0]["gates"]["G1"] == "PENDING"
        events = [json.loads(line) for line in (self.ar / "history.jsonl").read_bytes().splitlines()]
        proofs = [r["summary"] for r in events if r["event"] == "run" and r["role"] == "prove"]
        assert len(proofs) == len({r["run_id"] for r in proofs}) == 2
        assert all(r["status"] == "FAILED" for r in proofs)
        assert sum(r["event"] == "director_disposition" for r in events) == 1
        assert read(self.ar / "autopilot_state.json")["_refill"]["phase"] is None
        print("synthetic relay: delivered=6 prove=2 director=1 parked=1 scout=3 triage=0 admitted=0")

    def cycle_guard(self):
        # Keep the offer live without holding a scheduler, continuation or cycle lock.
        out = self.root / "result.json"
        cmd = [*PYTHON, self.ar / "session_worker.py", "offer", "--role", "prove", "--project", PROJECT,
               "--model", "fixture", "--out", out, "--schema", self.ar / "schemas/prove_report.schema.json",
               "--timeout", "60", "--cwd", self.root]
        prompt = self.root / "prompt.txt"
        prompt.write_text("Synthetic cycle guard test")
        with prompt.open() as stream, running(cmd, self.root, self.env, stdin=stream) as proc:
            while not (jobs := self.worker("status"))["tickets"]:
                assert proc.poll() is None
                time.sleep(.05)
            ticket = jobs["tickets"][0]["ticket"]

            def blocked(stage):
                old = self.worker("status")
                assert old["counts"] == {stage: 1}
                self.call("session_cycle.py", "run", "--engine", self.root, rc=2)
                assert self.worker("status") == old
                assert not list((self.root / "session/logs").glob("*.jsonl"))

            blocked("pending")
            assert self.worker("claim", "--agent", "writer")["ticket"] == ticket
            blocked("claimed")
            # Freeze only this fixture's offer so it cannot drain the submitted state.
            proc.send_signal(signal.SIGSTOP)
            try:
                self.submit("writer", ticket, FAILED)
                blocked("submitted")
            finally:
                proc.send_signal(signal.SIGCONT)
            assert proc.wait(timeout=min(self.remaining(), 5)) == 0
            assert read(out) == FAILED
            assert self.worker("status")["counts"] == {"delivered": 1}
        print("cycle guard: pending=blocked claimed=blocked submitted=blocked duplicate_tickets=0")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--timeout", type=float, default=90, help="total test deadline in seconds")
    args = parser.parse_args()
    if not sys.platform.startswith("linux") or not __debug__:
        parser.error("Linux with procfs and enabled assertions required")
    if not math.isfinite(args.timeout) or args.timeout <= 0:
        parser.error("use a finite positive timeout")
    # External timeout tools send SIGTERM. Unwind the temporary process trees too.
    signal.signal(signal.SIGTERM, signal.default_int_handler)
    deadline = time.monotonic() + args.timeout
    for test in (Fixture.cycle_guard, Fixture.relay):
        with tempfile.TemporaryDirectory(prefix="session relay ") as folder:
            test(Fixture(Path(folder).resolve(), deadline))


if __name__ == "__main__":
    try:
        main()
    except (TimeoutError, subprocess.TimeoutExpired) as exc:
        print(f"Session relay timed out ({exc})", file=sys.stderr)
        sys.exit(124)
    except KeyboardInterrupt:
        sys.exit(130)

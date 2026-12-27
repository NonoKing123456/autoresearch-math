"""Offline integration checks for the Linux scheduler, live queue and parked proof routing."""
from contextlib import contextmanager, redirect_stdout
import fcntl
import io
import json
import os
from pathlib import Path
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import unittest

from autoresearch import review_routes, session_cycle, stress_release

if __package__:
    from . import test_stress_release as fixture
else:
    import test_stress_release as fixture


PYTHON = [sys.executable, "-B"]
DETAIL = "Synthetic offline response for a disposable queue."


def read(path):
    return json.loads(path.read_bytes())


@unittest.skipUnless(sys.platform.startswith("linux"), "Linux queue uses procfs")
class RollingRelay(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory(prefix="rolling relay "))).resolve()
        self.ar = self.root / "autoresearch"
        self.ar.mkdir()
        source = Path(__file__).resolve().parents[1] / "autoresearch"
        for module in [*source.glob("*.py"), source / "venue_tiers.json"]:
            shutil.copyfile(module, self.ar / module.name)
        for name in ("prompts", "schemas", "templates"):
            shutil.copytree(source / name, self.ar / name)
        self.env = dict(session_cycle.backend(self.root), PYTHONDONTWRITEBYTECODE="1", AR_SESSION_LEASE="120")
        self.registry = self.ar / "registry.json"
        self.history = self.ar / "history.jsonl"
        self.output = self.root / "console.log"
        # Disable unrelated discovery so this test never requests network access.
        self.registry.write_text(json.dumps(dict(projects=[], wip_limit=0, max_jobs=2)))
        self.history.touch()
        self.reload = self.ar / "autopilot_reload"

    def portfolio(self):
        signed = fixture.ReleaseTest()
        self.addCleanup(signed.doCleanups)
        signed.setUp()
        with redirect_stdout(io.StringIO()):
            stress_release.run(signed.root, "sign", None)
        review = self.root / "research-review"
        shutil.copytree(signed.root.parent, review)
        (review / "correction").mkdir()
        item = dict(audit="review", paper="study", title="Synthetic test", domain="analysis", notes=[])
        (review / "correction/portfolio.json").write_text(json.dumps({"baseline": item}))

    def parked(self, pid, reason=review_routes.PROOF_PARK, **fields):
        reg = read(self.registry)
        p = dict(id=pid, title_short="Test " + pid, track="high", stage="PARKED_BLOCKED",
                 gates={f"G{i}": "PENDING" for i in range(5)})
        p.update(fields)
        reg["projects"].append(p)
        self.registry.write_text(json.dumps(reg))
        self.event(pid, reason)
        d = self.ar / "runs" / pid
        (d / "speedtest_work").mkdir(parents=True)
        (d / "speedtest_work/NOTE.md").write_text(DETAIL)
        (d / "G0_DIRECTOR_NOTE.md").write_text("Synthetic target for a local test.")
        report = dict(project_id=pid, status="PROVED", main_claims=["Synthetic claim"], open_gaps=[])
        (d / "speedtest_report.json").write_text(json.dumps(report))
        return d

    def event(self, pid, reason):
        row = dict(event="director_disposition", project=pid, stage="PARKED_BLOCKED", reason=reason)
        if reason.startswith("literature_review="):
            row = dict(event="set", project=pid, changes={"stage": {"new": "PARKED_BLOCKED"}}, reason=reason)
        with self.history.open("a") as history:
            history.write(json.dumps(row) + "\n")

    def call(self, module, *args, rc=0):
        result = subprocess.run([*PYTHON, self.ar / module, *args], cwd=self.root, env=self.env,
                                timeout=18, text=True, capture_output=True)
        self.assertEqual(result.returncode, rc, result.stdout + result.stderr)
        return result.stdout

    def worker(self, *args):
        return json.loads(self.call("session_worker.py", *args))

    def claim(self, agent, role):
        job = self.worker("claim", "--agent", agent, "--wait", "12")
        self.assertEqual(job.get("role"), role, (job, self.output.read_text()))
        return job

    def submit(self, job, verdict):
        stamp = read(Path(job["schema"]))["properties"]["snapshot"]["const"]
        answer = dict(project_id=job["project"], snapshot=stamp, verdict=verdict)
        if job["role"] == "weigh":
            answer.update(action="WAIT", projected_level_as_is="L1", projected_venue_as_is="fixture",
                          gaps_to_L3=[DETAIL], next_target="", comparable_l3_papers=[], confidence="LOW",
                          justification=DETAIL * 2, source=DETAIL, source_location="page 1",
                          first_kill_test="", precedent_query="")
        elif job["role"] == "custom":
            answer.update(original_target=DETAIL, attacked_lemmas=[DETAIL], boundary_cases=[DETAIL],
                          open_gaps=[] if verdict == "SUPPORTED" else [DETAIL], reasoning=DETAIL)
        else:
            self.assertEqual(job["role"], "priority")
            claim = dict(number=1, statement=DETAIL, original_comparison=DETAIL, strongest_comparison=DETAIL,
                         strongest_locator="", equivalence_test=DETAIL, classification="UNCERTAIN", delta=DETAIL)
            answer.update(original_target=DETAIL, searches=[], sources=[], claims=[claim], difficulty=DETAIL,
                          limitations=DETAIL, next_step=DETAIL)
        path = Path(job["response_file"])
        path.write_text(json.dumps(answer))
        receipt = self.worker("submit", "--agent", job["agent"], "--ticket", job["ticket"], "--file", path)
        self.assertEqual(receipt["stage"], "submitted")

    @contextmanager
    def running(self, *args):
        with self.output.open("w") as stream:
            proc = subprocess.Popen([*PYTHON, self.ar / args[0], *args[1:]], cwd=self.root, env=self.env,
                                    stdout=stream, stderr=subprocess.STDOUT, start_new_session=True)
            try:
                yield proc
                self.assertEqual(proc.wait(timeout=15), 0, self.output.read_text())
            finally:
                if proc.poll() is None:
                    # Autopilot stops its own detached worker groups on SIGTERM.
                    os.killpg(proc.pid, signal.SIGTERM)
                    proc.wait(timeout=10)

    def test_continuous_overlap_reload_and_resume(self):
        self.portfolio()
        self.parked("slow", review_routes.LEGACY_PARK)
        fast = self.parked("fast", "literature_review=WAIT")
        self.parked("manual", parked_by_user=True)
        self.parked("excluded")
        (self.ar / "autopilot_exclude.txt").write_text("excluded\n")
        before = self.registry.read_bytes()
        base = ("session_cycle.py", "run", "--engine", self.root, "--jobs", "2")
        cmd = (*base, "--continuous", "--window", "2")
        with self.running(*cmd) as proc:
            self.submit(self.claim("weigher", "weigh"), "EXTEND")
            jobs = [self.claim(agent, "custom") for agent in ("one", "two")]
            by_pid = {job["project"]: job for job in jobs}
            self.assertEqual(set(by_pid), {"fast", "slow"})
            self.call(*cmd, rc=2)
            self.submit(by_pid["fast"], "SUPPORTED")
            priority = self.claim("independent", "priority")
            self.assertEqual(priority["project"], "fast")
            self.assertEqual(self.worker("status")["counts"], {"delivered": 2, "claimed": 2})
            self.assertIn("WINDOW 2:", self.output.read_text())
            self.reload.touch()
            deadline = time.monotonic() + 8
            while self.reload.exists() and time.monotonic() < deadline:
                time.sleep(.05)
            self.assertFalse(self.reload.exists())
            self.assertIsNone(proc.poll())
            self.submit(priority, "INCONCLUSIVE")
            self.submit(by_pid["slow"], "SUPPORTED")
        self.assertIn("RELOAD requested: draining 2 jobs", self.output.read_text())
        self.assertEqual(self.worker("status")["counts"], {"delivered": 4})
        self.assertTrue((fast / "priority_receipt.json").is_file())
        self.assertFalse((self.ar / "runs/slow/priority_receipt.json").exists())
        # Resume only the unfinished review. A cached INCONCLUSIVE is still a valid receipt.
        with self.running(*base, "--max-launches", "1"):
            slow = self.claim("another", "priority")
            self.assertEqual(slow["project"], "slow")
            self.submit(slow, "INCONCLUSIVE")
        self.assertEqual(self.worker("status")["counts"], {"delivered": 5})
        self.assertEqual(self.registry.read_bytes(), before)
        self.assertEqual(self.output.read_text().count("START _review_"), 1)
        events = [json.loads(line) for path in (self.root / "session/logs").glob("*.jsonl")
                  for line in path.read_text().splitlines()]
        self.assertEqual([e["step"] for e in events].count("drained"), 2)
        self.assertFalse(any(e["step"] == "speed_review" for e in events))

    def test_one_launch_budget_and_cached_rescan(self):
        (self.ar / "require_priority_review").touch()
        valid = self.parked("valid", "literature_review=PRIOR_FOUND")
        self.parked("user", parked_by_user=True)
        self.parked("overridden", blocker=review_routes.PROOF_PARK)
        self.event("overridden", "different reason")
        self.parked("excluded")
        self.parked("continuation", stage="PARKED_CONTINUATION")
        self.parked("past", gates={"G0": "PASS"})
        self.parked("partial")
        (self.ar / "runs/partial/speedtest_report.json").write_text('{"status":"PARTIAL"}')
        (self.ar / "autopilot_exclude.txt").write_text("excluded\n")
        before = self.registry.read_bytes()
        base = ("autopilot.py", "--jobs", "2", "--no-refill", "--poll", ".05", "--min-free-gb", "0")
        fd = os.open(valid, os.O_RDONLY | os.O_DIRECTORY)
        try:
            fcntl.flock(fd, fcntl.LOCK_EX)
            self.assertNotIn("START ", self.call(*base, "--max-launches", "1"))
        finally:
            os.close(fd)
        for role, verdict in (("custom", "SUPPORTED"), ("priority", "INCONCLUSIVE")):
            with self.running(*base, "--max-launches", "1"):
                job = self.claim(role, role)
                self.assertEqual(job["project"], "valid")
                self.submit(job, verdict)
            self.assertEqual(self.output.read_text().count("START "), 1)
        self.assertNotIn("START ", self.call(*base))
        self.assertEqual(self.worker("status")["counts"], {"delivered": 2})
        (valid / "priority_evidence.md").write_text("Additional synthetic reference.")
        with self.running(*base):
            job = self.claim("second", "priority")
            self.assertEqual(job["project"], "valid")
            self.submit(job, "INCONCLUSIVE")
        self.assertEqual(self.worker("status")["counts"], {"delivered": 3})
        self.assertEqual(self.registry.read_bytes(), before)
        (valid / "speedtest_work/NOTE.md").write_text("Changed proof invalidates both reviews.")
        with self.running(*base):
            self.submit(self.claim("fresh", "custom"), "REVISE")
        self.assertEqual(self.worker("status")["counts"], {"delivered": 4})
        self.assertEqual(json.loads(self.call("review_routes.py"))["valid"]["proof"], "REVISE")
        self.assertEqual(self.registry.read_bytes(), before)

    def test_mixed_or_invalid_budgets_rejected_before_work(self):
        self.call("autopilot.py", "--rolling-window", "1", "--max-launches", "1", rc=2)
        self.call("autopilot.py", "--rolling-window", "0", rc=2)
        for flags in (("--continuous", "--max-launches", "1"), ("--continuous", "--window", "0")):
            self.call("session_cycle.py", "run", "--engine", self.root, *flags, rc=2)
        self.assertFalse((self.root / "session").exists())
        self.assertFalse((self.ar / "autopilot.log").exists())

    def seed_new_claim(self):
        d = self.parked("newpark", stage="SCOUT")
        self.history.write_text("")
        (self.ar / "require_priority_review").touch()
        precedent = dict(project_id="newpark", query="synthetic test",
                         crossref=dict(status="ok", items=[dict(title="Synthetic source")]),
                         open_problems_nla=dict(status="ok"))
        (d / "precedent_report.json").write_text(json.dumps(precedent))

    def test_director_parking_does_not_end_bounded_no_refill_early(self):
        self.seed_new_claim()
        with self.running("autopilot.py", "--jobs", "1", "--no-refill", "--poll", ".05",
                          "--min-free-gb", "0", "--max-launches", "1"):
            job = self.claim("first", "custom")
            self.assertEqual(job["project"], "newpark")
            self.submit(job, "SUPPORTED")
        self.assertEqual(self.worker("status")["counts"], {"delivered": 1})
        self.assertEqual(json.loads(self.call("review_routes.py"))["newpark"],
                         {"proof": "SUPPORTED", "priority": "PENDING"})

    def test_new_speed_claim_is_parked_and_reviewed_without_a_human_task(self):
        self.seed_new_claim()
        with self.running("autopilot.py", "--jobs", "1", "--no-refill", "--poll", ".05",
                          "--min-free-gb", "0", "--forever", "--rolling-window", "1"):
            job = self.claim("first", "custom")
            self.assertEqual(job["project"], "newpark")
            self.submit(job, "SUPPORTED")
            deadline = time.monotonic() + 8
            while time.monotonic() < deadline:
                if self.worker("status")["counts"].get("pending"):
                    break
                time.sleep(.05)
            self.assertEqual(self.worker("status")["counts"], {"delivered": 1, "pending": 1})
            self.assertEqual(self.worker("claim", "--agent", "first"), {"ticket": None})
            priority = self.claim("independent", "priority")
            self.assertEqual(priority["project"], "newpark")
            self.reload.touch()
            self.submit(priority, "INCONCLUSIVE")
        project, = read(self.registry)["projects"]
        self.assertEqual((project["stage"], project["gates"]["G0"]), ("PARKED_BLOCKED", "PENDING"))
        self.assertEqual(project["blocker"], review_routes.PROOF_PARK)
        self.assertFalse((self.ar / "runs/HUMAN_TODO.md").exists())
        self.assertEqual(self.worker("status")["counts"], {"delivered": 2})

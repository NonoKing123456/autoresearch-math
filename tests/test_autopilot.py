import contextlib
import copy
from collections import Counter
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import time
from types import SimpleNamespace
import unittest
from unittest.mock import patch


AR = Path(__file__).resolve().parents[1] / "autoresearch"
sys.path.insert(0, str(AR))
import autopilot
from autopilot_process import external_busy, instance_lock, linux_available_gb


class AutopilotTest(unittest.TestCase):
    def setUp(self):
        temp = self.enterContext(tempfile.TemporaryDirectory())
        self.root = Path(temp)
        for name in ("STATE", "HOLD", "LOG", "LOCK", "RELOAD", "EXCL_FILE"):
            self.enterContext(patch.object(autopilot, name, self.root / name))
        self.enterContext(contextlib.redirect_stdout(io.StringIO()))

    def scheduler(self, jobs=1):
        scheduler = autopilot.Scheduler(SimpleNamespace(
            jobs=jobs, exclude="", max_launches=None, min_free_gb=0, forever=False, no_refill=True, poll=0.01,
        ))
        self.addCleanup(lambda: [autopilot.stop_process(job.proc) for job in scheduler.running.values()])
        return scheduler

    def wait(self, scheduler):
        deadline = time.monotonic() + 5
        while scheduler.running and time.monotonic() < deadline:
            scheduler.reap()
            time.sleep(0.01)
        self.assertFalse(scheduler.running)

    def test_director_bench_reads_array_and_checks_membership(self):
        d = autopilot.autodirector
        project = dict(id="alpha", stage="GATE3_CALIBRATE", gates=dict(G0="PASS", G1="PASS", G2="PASS"))
        cmd = ["bench", "alpha", "--tag", "simax", "--issn", "0895-4798", "--query", "Stiefel metrics"]
        self.assertEqual(d.queued_command(project, cmd), cmd)
        self.assertIsNone(d.queued_command(project, cmd[:5]+["unknown"]+cmd[6:]))
        with patch.object(d.ar, "AR", self.root):
            for value in ({}, ["not a row"]):
                (self.root/"venue_tiers.json").write_text(json.dumps(value))
                with self.assertRaises(ValueError):
                    d.queued_command(project, cmd)

    def test_reap_isolates_failed_completion(self):
        scheduler = self.scheduler(jobs=2)
        for key in ("broken","healthy"):
            self.assertTrue(scheduler.launch(key, "step", [[sys.executable,"-c","pass"]], self.root))
        def complete(jid, label):
            if jid == "broken":
                raise AttributeError("invalid record")
            return True
        with patch.object(scheduler, "complete", side_effect=complete):
            self.wait(scheduler)
        self.assertEqual(scheduler.fails["broken"], 1)
        self.assertEqual(scheduler.fails["healthy"], 0)

    def test_argv_runs_without_shell_and_failed_step_stops_chain(self):
        scheduler = self.scheduler()
        output = self.root / "path with 'quote'"
        write = "import pathlib, sys; pathlib.Path(sys.argv[1]).write_text(sys.argv[2])"
        first = [sys.executable, "-c", write, str(output), 'a && $b "c"']
        fail = [sys.executable, "-c", "raise SystemExit(4)"]
        skip = [sys.executable, "-c", write, str(output), "unexpected"]
        self.assertTrue(scheduler.launch("project", "step", [first, fail, skip], self.root))
        self.assertFalse(scheduler.launch("other", "step", [skip], self.root))
        self.wait(scheduler)
        self.assertEqual(output.read_text(), 'a && $b "c"')
        self.assertEqual(scheduler.fails["project"], 1)

    def test_refill_queues_all_buckets_and_obeys_job_cap(self):
        scheduler = self.scheduler()
        reg = {"projects": [], "wip_limit": 3, "max_jobs": 99}
        buckets = [("one", "One"), ("two", "Two")]
        code = "from pathlib import Path; import sys; Path(sys.argv[1]).touch()"

        def reports(rd):
            return {p.stem.removeprefix("scout_"): {} for p in rd.glob("scout_*.json")}

        with contextlib.ExitStack() as stack:
            for name, value in {
                "pick_buckets": lambda _reg, _recent: buckets,
                "new_round_dir": lambda: self.root,
                "scout_task": lambda _reg, _bucket: "fake task",
                "scout_cmd": lambda rd, b: [sys.executable, "-c", code, str(rd / f"scout_{b[0]}.json")],
                "valid_scout_reports": reports,
                "triage_task": lambda *_args: "fake triage",
                "triage_cmd": lambda rd: [sys.executable, "-c", code, str(rd / "triage.json")],
                "read_triage": lambda rd: {"candidates": []} if (rd / "triage.json").exists() else None,
                "create_projects": lambda *_args: [],
            }.items():
                stack.enter_context(patch.object(autopilot.autoscout, name, value))
            stack.enter_context(patch.object(autopilot.ar, "load_reg", return_value=reg))
            scheduler.external = Counter(["existing"])
            scheduler.refill(reg, set(), {})
            self.assertFalse(scheduler.running)
            scheduler.external.clear()
            for jid in ("_scout_one", "_scout_two", "_triage"):
                scheduler.refill(reg, set(), {})
                self.assertEqual(set(scheduler.running), {jid})
                self.wait(scheduler)
            scheduler.refill(reg, set(), {})
        self.assertEqual(set(reports(self.root)), {"one", "two"})
        self.assertIsNone(scheduler.state["_refill"]["phase"])

    def test_quick_solved_g0_holds_even_with_old_queued_command(self):
        p = {"id": "quick", "stage": "SCOUT"}
        st = {"quick": {"director_next": ["set", "quick", "--gate", "G0=PASS"]}}
        with patch.object(autopilot.ar, "suggest", return_value="speed test solved it"), patch.object(
            autopilot.ar, "rundir", return_value=self.root
        ), patch.object(autopilot.ar, "current_gate", return_value="G0"):
            self.assertIsNone(autopilot.plan(p, st, preview=True))
            self.assertFalse(autopilot.HOLD.exists())
            self.assertIsNone(autopilot.plan(p, st))
        self.assertIn("human review", json.loads(autopilot.HOLD.read_text())["quick"]["why"])

    def test_second_instance_never_clears_exclusions(self):
        autopilot.EXCL_FILE.write_text("example\n")
        with instance_lock(autopilot.LOCK) as acquired:
            self.assertTrue(acquired)
            self.assertEqual(autopilot.main(["--ensure"]), 0)
            self.assertEqual(autopilot.main([]), 0)
        self.assertEqual(autopilot.EXCL_FILE.read_text(), "example\n")
        self.assertFalse(autopilot.STATE.exists())

    @unittest.skipUnless(sys.platform.startswith("linux"), "Linux process group behavior")
    def test_timeout_stops_the_worker_and_its_descendants(self):
        scheduler = self.scheduler()
        marker = self.root / "descendant finished"
        child_id = self.root / "child pid"
        child = "import sys, time; from pathlib import Path; time.sleep(0.7); Path(sys.argv[1]).touch()"
        worker = (
            "import subprocess, sys, time; from pathlib import Path; "
            "child = subprocess.Popen([sys.executable, '-c', sys.argv[1], sys.argv[2]]); "
            "Path(sys.argv[3]).write_text(str(child.pid)); time.sleep(10)"
        )
        scheduler.launch("project", "prove", [[sys.executable, "-c", worker, child, str(marker), str(child_id)]], self.root)
        deadline = time.monotonic() + 3
        while not child_id.exists() and time.monotonic() < deadline:
            time.sleep(0.01)
        self.assertTrue(child_id.exists())
        with patch.object(autopilot, "MAX_JOB_S", 0):
            scheduler.reap()
        self.assertFalse(scheduler.running)
        self.assertEqual(scheduler.fails["project"], 1)
        path = Path("/proc") / child_id.read_text() / "stat"
        deadline = time.monotonic() + 2
        while path.exists() and time.monotonic() < deadline:
            try:
                if path.read_text().split(") ", 1)[1].startswith("Z "):
                    break
            except FileNotFoundError:
                break
            time.sleep(0.01)
        else:
            self.assertFalse(path.exists())
        self.assertFalse(marker.exists())

    def test_scheduler_reloads_registry_after_director_parks(self):
        scheduler = self.scheduler()
        project = {"id": "stalled", "stage": "GATE1_MVP"}
        registry = {"projects": [project]}
        scheduler.state["stalled"] = {"director_rounds": autopilot.autodirector.MAX_ROUNDS}
        autopilot.hold("stalled", "fixture")
        with (
            patch.object(autopilot.ar, "load_reg", side_effect=lambda: copy.deepcopy(registry)),
            patch.object(autopilot.ar, "suggest", return_value="ar.py run stalled prove"),
            patch.object(autopilot.autodirector, "park", side_effect=lambda *_a, **_kw: project.update(stage="PARKED_BLOCKED")),
            patch.object(autopilot, "external_busy", return_value=[]),
            patch.object(autopilot, "plan", side_effect=lambda p, _st: None if p["stage"] == "PARKED_BLOCKED"
                         else ("prove", [[sys.executable, "-c", "raise SystemExit(1)"]])),
            patch.object(scheduler, "launch") as launched,
        ):
            self.assertEqual(scheduler.run(), 0)
            launched.assert_not_called()
        self.assertNotIn("stalled", json.loads(autopilot.HOLD.read_text()))

    @unittest.skipUnless(sys.platform.startswith("linux"), "Linux process discovery")
    def test_distinct_external_workers_for_one_project_fill_two_slots(self):
        ar_dir = self.root / "with space"
        ar_dir.mkdir()
        runner = ar_dir / "worker_runner.py"
        runner.write_text("import time; time.sleep(30)")
        command = [sys.executable, str(runner), "--project", "existing"]
        first = subprocess.Popen(command, start_new_session=True)
        self.addCleanup(autopilot.stop_process, first)
        second = subprocess.Popen(command, start_new_session=True)
        self.addCleanup(autopilot.stop_process, second)
        scheduler = self.scheduler(jobs=2)
        scheduler.external = Counter(external_busy(ar_dir, set()))
        self.assertEqual(scheduler.external["existing"], 2)
        self.assertFalse(scheduler.capacity())
        self.assertEqual(external_busy(ar_dir, {first.pid}), ["existing"])
        self.assertNotIn("existing", external_busy(self.root, set()))

    def test_memory_accounts_for_parent_cgroup_limit(self):
        proc = self.root / "proc"
        cg = self.root / "cgroup"
        (proc / "self").mkdir(parents=True)
        (cg / "parent" / "child").mkdir(parents=True)
        (proc / "meminfo").write_text("MemAvailable: 8388608 kB\n")
        (proc / "self" / "cgroup").write_text("0::/parent/child\n")
        (cg / "parent" / "memory.max").write_text(str(3 * 2**30))
        (cg / "parent" / "memory.current").write_text(str(2**30))
        (cg / "parent" / "child" / "memory.max").write_text("max")
        self.assertEqual(linux_available_gb(proc, cg), 2)


if __name__ == "__main__":
    unittest.main()

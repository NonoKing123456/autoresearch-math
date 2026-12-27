"""Offline regressions for single-owner expansion and suspended refill rounds."""
import contextlib
import io
import json
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_refill import SOURCE, ar, autoscout, candidate, output, selection
import autopilot as ap
import autopilot_process
import refill_capacity as rc


class RepairLoadTest(unittest.TestCase):
    def setUp(self):
        root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.base = root / "autoresearch"
        (root / "session").mkdir()
        (self.base / "runs").mkdir(parents=True)
        self.enterContext(patch.multiple(ar, ROOT=root, AR=self.base, RUNS=self.base / "runs",
                                         REG=self.base / "registry.json", HIST=self.base / "history.jsonl",
                                         SCHEMAS=SOURCE / "schemas"))
        self.enterContext(patch.multiple(ap, AR=self.base, ROOT=root, STATE=self.base/"autopilot_state.json",
                                         LOG=self.base/"autopilot.log", HOLD=self.base/"autopilot_hold.json"))
        self.enterContext(contextlib.redirect_stdout(io.StringIO()))
        self.enterContext(patch.object(ap, "start_process", return_value=object()))
        self.enterContext(patch("subprocess.Popen", side_effect=AssertionError("offline test")))
        self.reg = dict(projects=[], max_jobs=20, wip_limit=20, scout_buckets=["prob","linear","analysis"])
        output(ar.REG, self.reg)
        self.s = ap.Scheduler(SimpleNamespace(jobs=20, exclude="", max_launches=None))
        self.s.save()
        self.request = self.base / "refill_request.json"

    def inspect_expansion(self, busy, *, preview=False):
        state = dict(scheduler=True, cycle=True, code_drift=[], active=list(self.s.running))
        cmd = ["refill_capacity.py", "--engine", str(ar.ROOT)] + (["--preview"] if preview else [])
        with patch.object(rc.session_cycle,"inspect",return_value=state), \
             patch.object(autopilot_process,"external_busy",side_effect=busy), \
             patch.object(sys,"argv",cmd), contextlib.redirect_stdout(io.StringIO()) as stream:
            rc.main()
        return json.loads(stream.getvalue().splitlines()[-1])

    def poll(self):
        self.s.refill(ar.load_reg(),set(),{})

    def finish_scouts(self, with_candidate=False):
        rd = Path(self.s.state["_refill"]["dir"])
        for key, name in self.s.state["_refill"]["buckets"]:
            candidates = [candidate()] if with_candidate and key == "prob" else []
            output(rd / f"scout_{key}.json", dict(domain=name, searches_performed=[],
                                                   candidates=candidates, rejected=[]))
            job = self.s.running.pop("_scout_"+key)
            self.assertEqual(job.label,"scout")
            self.assertTrue(self.s.complete("_scout_"+key, "scout"))
        return rd

    def test_running_cap_and_preview(self):
        self.s.job_limit=4
        self.s.save()
        counts=self.inspect_expansion(lambda *_: list(range(4)),preview=True)
        self.assertEqual((counts["open_slots"],counts["scout_count"]),(0,0))
        self.assertFalse(self.request.exists())
        self.assertFalse(self.inspect_expansion(lambda *_: list(range(4)))["queued"])

    def test_same_three_slots_cannot_be_taken_twice(self):
        self.s.running.update({f"normal-{i}": SimpleNamespace(label="prove") for i in range(17)})
        def interleaved(*args):
            old = list(self.s.running)
            self.poll()  # Native scheduler fills last 3 after expansion sampled occupancy.
            self.assertEqual(len(self.s.running),20)
            return old
        reply = self.inspect_expansion(interleaved)
        self.assertEqual(reply["scout_count"],3)
        self.assertTrue(reply["queued"])
        self.assertTrue(self.request.exists())
        self.assertEqual(self.s.launches,3)
        self.poll()
        self.assertEqual(len(self.s.running),20)
        self.finish_scouts()
        self.poll()
        self.poll()
        self.assertFalse(self.request.exists())
        self.assertEqual(len(self.s.running),20)
        self.assertEqual(self.s.launches,6)
        self.assertTrue((Path(self.s.state["_refill"]["dir"]) / "source_period.txt").is_file())

    def test_three_periods_one_at_a_time_no_empty_triage(self):
        self.assertTrue(self.inspect_expansion(lambda *_: [])["queued"])
        self.assertTrue(self.inspect_expansion(lambda *_: [])["already_pending"])
        periods=set()
        for _ in range(3):
            self.poll()
            self.assertEqual(len(self.s.running),3)
            rd=self.finish_scouts()
            period=(rd/"source_period.txt").read_text()
            self.assertIn(period,(rd/"task_prob.md").read_text())
            periods.add(period)
            self.poll()
            self.assertIsNone(self.s.state["_refill"]["phase"])
            self.assertFalse(self.s.running)
        self.poll()
        self.assertEqual(len(periods),3)
        self.assertEqual(self.s.launches,9)
        self.assertFalse(self.s.running)

    def test_freeze_retry_and_keep_received_triage_until_vacancy(self):
        self.poll()
        self.s.running.clear()  # e.g., owner exited without delivering
        full = dict(self.reg,wip_limit=0)
        output(ar.REG,full)
        self.poll()
        self.assertFalse(self.s.running)
        output(ar.REG,self.reg)
        self.poll()
        rd=self.finish_scouts(with_candidate=True)
        self.poll()
        self.assertEqual(set(self.s.running),{"_triage"})
        output(rd/"triage.json",dict(selected=[selection()],rejected=[],notes="fixture"))
        output(ar.REG,full)
        self.s.running.clear()
        self.assertTrue(self.s.complete("_triage","triage"))
        self.poll()
        self.assertFalse(self.s.running)
        self.assertEqual(self.s.state["_refill"]["phase"],"triage")
        self.assertEqual(ar.load_reg()["projects"],[])
        output(ar.REG,self.reg)
        self.poll()
        self.assertEqual([p["id"] for p in ar.load_reg()["projects"]],["moment-problem"])
        self.assertIsNone(self.s.state["_refill"]["phase"])
        self.assertEqual(self.s.launches,7)


if __name__ == "__main__":
    unittest.main()

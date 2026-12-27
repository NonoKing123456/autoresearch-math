"""Hard pauses must survive cycle restarts and assessment handoffs."""
from contextlib import redirect_stdout
import io
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from autoresearch import literature_recall, session_cycle as cycle


class CyclePauseTest(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        (self.root / "autoresearch").mkdir()
        self.enterContext(patch.object(cycle, "HERE", self.root / "autoresearch"))
        self.manifest = self.root / "research-review/correction/portfolio.json"
        self.manifest.parent.mkdir(parents=True)
        self.manifest.write_text("{}")
        self.queue = self.root / "session"
        self.queue.mkdir()
        self.paused = self.queue / "paused"
        self.enterContext(redirect_stdout(io.StringIO()))
        self.enterContext(patch.object(cycle, "DEPLOYED", ()))
        self.enterContext(patch.object(cycle, "read", return_value={}))
        self.inspect = self.enterContext(patch.object(cycle, "inspect", return_value=dict(
            scheduler=False, assessing=False, active=[], projects={}, code_drift=[],
            occupancy={"registered_job_cap": 2})))
        self.audit = self.enterContext(patch.object(literature_recall, "audit", return_value=[]))
        self.result = subprocess.CompletedProcess([], 0, b'{"projects":{},"exclude":[]}')
        self.assess = self.enterContext(patch.object(cycle.subprocess, "run", return_value=self.result))
        self.schedule = self.enterContext(patch.object(cycle.subprocess, "call", return_value=0))

    def test_paused_before_start_does_not_sweep_or_write(self):
        self.paused.write_text("operator")
        self.assertEqual(cycle.run(self.root, 2, 1), 2)
        self.inspect.assert_not_called()
        self.audit.assert_not_called()
        self.assess.assert_not_called()
        self.schedule.assert_not_called()
        self.assertEqual(list(self.queue.iterdir()), [self.paused])
        self.assertEqual(self.paused.read_text(), "operator")

    def test_pause_during_recall_stops_assessment(self):
        self.audit.side_effect = lambda *a, **kw: self.paused.touch()
        self.assertEqual(cycle.run(self.root, 2, 1), 2)
        self.assess.assert_not_called()
        self.schedule.assert_not_called()
        self.assertTrue(self.paused.exists())
        self.assertFalse(cycle.busy(self.queue / "cycle.lock"))

    def test_pause_during_assessment_stops_scheduler(self):
        def assess(*args, **kwargs):
            self.paused.touch()
            return self.result

        self.assess.side_effect = assess
        self.assertEqual(cycle.run(self.root, 2, 1, continuous=True), 2)
        self.schedule.assert_not_called()
        self.assertTrue(self.paused.exists())
        self.assertFalse(cycle.busy(self.queue / "cycle.lock"))

    def test_normal_handoff(self):
        self.assertEqual(cycle.run(self.root, 2, 1), 0)
        self.assess.assert_called_once()
        self.schedule.assert_called_once()

    def test_new_engine_without_legacy_portfolio(self):
        self.manifest.unlink()
        self.assertEqual(cycle.run(self.root, 2, 1, existing_only=True), 0)
        self.assess.assert_not_called()
        self.schedule.assert_called_once()
        self.assertIn("--no-refill", self.schedule.call_args.args[0])

    def test_legacy_existing_only_uses_status(self):
        self.assertEqual(cycle.run(self.root, 2, 1, existing_only=True), 0)
        self.assertIn("status", self.assess.call_args.args[0])
        self.assertNotIn("run", self.assess.call_args.args[0])

    def test_missing_required_manifest_fails_closed(self):
        self.manifest.unlink()
        (self.root / "autoresearch/runs/_continuations").mkdir(parents=True)
        self.result.returncode = 1
        self.result.stdout = b""
        self.assertEqual(cycle.run(self.root, 2, 1), 1)
        self.schedule.assert_not_called()

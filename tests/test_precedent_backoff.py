"""Offline G0 retries. No quotas, registry entries or network access required."""
from contextlib import redirect_stdout
from email.utils import formatdate
import io
import json
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "autoresearch"))
import ar
import autopilot
import precedent_gate as gate


class BackoffTests(unittest.TestCase):
    def setUp(self):
        self.base = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.enterContext(redirect_stdout(io.StringIO()))
        self.enterContext(patch.object(gate, "SERVICE_DIR", self.base))
        self.enterContext(patch.object(ar, "RUNS", self.base))
        for name in ("HOLD", "LOG", "STATE", "LOCK", "EXCL_FILE", "RELOAD"):
            self.enterContext(patch.object(autopilot, name, self.base/name))
        self.http = Mock(RequestException=OSError)
        self.enterContext(patch.object(gate, "requests", self.http))
        self.clock = self.enterContext(patch.object(gate.time, "time", return_value=1700000000))
        self.scheduler = autopilot.Scheduler(SimpleNamespace(
            jobs=4, exclude="", max_launches=None, min_free_gb=0, forever=False, no_refill=True, poll=0.01))
        self.projects = [dict(id=name, stage="SCOUT", gates={}) for name in ("first", "second")]
        for p in self.projects:
            folder = self.base/p["id"]
            folder.mkdir()
            (folder/"precedent_query.txt").write_text("test query")
        self.reg = {"projects": self.projects}

    def response(self, code=200, after="", items=()):
        response = Mock(status_code=code, headers={"Retry-After": after})
        response.json.return_value = {"message": {"items": list(items)}}
        if code >= 400:
            err = OSError(f"HTTP {code}")
            err.response = response
            response.raise_for_status.side_effect = err
        self.http.get.return_value = response

    def invoke(self, project):
        with patch.object(sys, "argv", ["precedent_gate", "--project", project,
                        "--query", "test query", "--out-dir", str(self.base/project)]):
            return gate.main()

    def test_429_durable_shared_cooldown_retry_and_recovery(self):
        self.response(429, "900")
        self.assertEqual(self.invoke("first"), 75)
        report = json.loads((self.base/"first/precedent_report.json").read_bytes())
        self.assertFalse(ar.evidence._precedent("first", report))
        self.assertEqual(report["crossref"]["http_status"], 429)
        self.assertEqual(gate._backoff()["retry_at"], 1700000900)
        self.clock.return_value += 899
        self.assertEqual(self.invoke("second"), 75)
        self.http.get.assert_called_once()
        with patch.object(self.scheduler, "launch") as launch, patch.object(ar, "load_reg", return_value=self.reg), \
             patch.object(autopilot, "external_busy", return_value=[]):
            self.assertEqual(self.scheduler.run(), 0)
            launch.assert_not_called()
        self.clock.return_value += 1
        self.response(items=[{"title": ["Test paper"]}])
        with patch.object(gate, "query_arxiv", return_value={"status":"ok", "items":[]}), \
             patch.object(gate, "query_open_problems_nla", return_value={"status":"ok", "hits":[]}):
            self.assertEqual(self.invoke("second"), 0)
        self.assertFalse(gate.cooling_down())
        self.assertEqual(gate._backoff(), {})
        self.assertEqual(self.http.get.call_count, 2)

    def test_503_date_and_connection_failure_do_not_spin(self):
        self.response(503, formatdate(self.clock.return_value + 400, usegmt=True))
        self.assertEqual(self.invoke("first"), 75)
        self.assertEqual(gate._backoff()["retry_at"], 1700000400)
        self.clock.return_value += 400
        self.http.get.side_effect = ConnectionError("network down")
        self.assertEqual(self.invoke("second"), 75)
        self.assertEqual(gate._backoff()["retry_at"], 1700001000)
        self.assertEqual(gate._backoff()["attempts"], 2)
        self.assertEqual(self.invoke("first"), 75)
        self.assertEqual(self.http.get.call_count, 2)

    def test_empty_is_not_a_pass_or_global_cooldown(self):
        self.response()
        self.assertEqual(self.invoke("first"), 65)
        self.assertFalse(gate.cooling_down())
        self.assertFalse(ar.evidence._precedent("first", json.loads(
            (self.base/"first/precedent_report.json").read_bytes())))

    def test_one_flight_and_no_global_pause(self):
        runner = self.scheduler
        log = self.base/"job.log"
        log.write_text("Crossref query failed: 503 Service Unavailable")
        def launch(pid, label, commands, logdir, previous):
            runner.running[pid] = autopilot.Job(Mock(poll=lambda:75), log, label, [], 0, previous)
        with patch.object(runner, "launch", side_effect=launch):
            runner.schedule_projects(self.reg, set(), {})
            self.assertEqual(list(runner.running), ["first"])
            with patch.object(autopilot, "stop_process"):
                runner.reap()
            self.assertEqual(runner.paused_until, 0)
            self.assertFalse(runner.fails)
            self.response(429)
            self.assertEqual(self.invoke("first"), 75)
            self.projects.append(dict(id="other", stage="GATE1_MVP", gates={}))
            with patch.object(ar, "suggest", side_effect=lambda p: "ar.py run other prove"
                              if p["id"]=="other" else "ar.py precedent query"):
                runner.schedule_projects(self.reg, set(), {})
            self.assertEqual(list(runner.running), ["other"])

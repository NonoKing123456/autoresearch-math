"""Read-only fixtures for outage accounting and ordinary response quarantine."""
import json
import os
import tempfile
import time
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
from autoresearch import autopilot_process as ap, session_worker as sw, codex_queue as cq

class DispatchRecovery(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory())).resolve()
        self.q = self.root/"session"
        self.db = sw.queue(self.q)
        self.addCleanup(self.db.close)
        self.enterContext(patch.dict(os.environ, AR_CLI_LIMIT="20", AR_SESSION_QUEUE=str(self.q)))
        (self.q/"cli.enabled").touch()
        schema = self.q/"schema"
        schema.write_text(json.dumps({"type":"object", "required":["l5_case"],
            "properties":{"l5_case":{"type":"object","required":["comparison"]}}}))
        prompt = self.q/"p"
        prompt.write_text("fixture")
        self.meta = dict(prompt_file=str(prompt),prompt_sha256=sw.digest(prompt.read_bytes()),
                         schema=str(schema),schema_sha256=sw.digest(schema.read_bytes()),
                         model=cq.model_policy.FLAGSHIP, sandbox="read-only",
                         dispatch_id="dispatch.log",cwd=str(self.root))
        pid=os.getpid()
        self.db.execute("insert into jobs values(?,?,?,'pending',NULL,NULL,?,?,?,?,NULL)",
                        ("a","fixture","l4_topic",time.time()+1000,pid,json.dumps(sw.identity(pid)),json.dumps(self.meta)))

    def claim(self, agent):
        return sw.claim(self.db,SimpleNamespace(agent=agent,wait=0),600)

    def submit(self,item,data):
        path=Path(item["response_file"])
        path.write_bytes(data)
        return sw.submit(self.db,SimpleNamespace(agent=item["agent"],ticket=item["ticket"],file=path))

    def test_bad_shape_retries_once_without_reuse(self):
        item=self.claim("cli_first")
        result=self.submit(item,b'{"l5_case":{}}')
        self.assertEqual(result["stage"],"pending")
        self.assertEqual(result["rejected_format"]["path"],"$.l5_case")
        self.assertIsNone(self.claim("cli_first")["ticket"])
        other=self.claim("cli_second")
        self.assertNotEqual(other["response_file"],item["response_file"])
        self.assertEqual(self.submit(other,b'not json')["stage"],"expired")
        self.assertIsNone(self.claim("cli_third")["ticket"])
        self.assertEqual(Path(item["response_file"]).read_bytes(), b'{"l5_case":{}}')
        self.assertIsNone(self.db.execute("select response from jobs").fetchone()[0])

    def test_paper_query_rejected_locally_other_failures_block(self):
        from autoresearch import paper_review
        self.db.execute("update jobs set role='paper_review'")
        raw = b'{"snapshot":"fixture","kind":"partial","l5_case":{"comparison":"test"}}'
        item = self.claim("cli_first")
        with patch.object(paper_review, "validate", side_effect=paper_review.QueryFormatError()):
            result = self.submit(item, raw)
        self.assertEqual(result["stage"], "pending")
        self.assertEqual(result["rejected_format"]["path"], "$.query")
        self.assertEqual(result["rejected_format"]["rule"], "public_title_words")
        self.assertEqual(Path(item["response_file"]).read_bytes(), raw)
        self.assertIsNone(self.claim("cli_first")["ticket"])
        other = self.claim("cli_second")
        with patch.object(paper_review, "validate", side_effect=ValueError("private search content")):
            with self.assertRaisesRegex(ValueError, "private search content"):
                self.submit(other, raw)
        self.assertEqual(tuple(self.db.execute("select stage,response from jobs").fetchone()), ("claimed", None))
        with patch.object(paper_review, "validate", side_effect=paper_review.QueryFormatError()):
            self.assertEqual(self.submit(other, raw)["stage"], "expired")

    def test_new_worker_and_valid_submission(self):
        self.submit(self.claim("cli_first"), b'{"l5_case":{}}')
        result=self.submit(self.claim("cli_next"),b'{"l5_case":{"comparison":"fixture"}}')
        self.assertEqual(result["stage"],"submitted")

    def test_fail_closed_identity_prompt_and_cold(self):
        item=self.claim("cli_first")
        with self.assertRaisesRegex(ValueError,"project mismatch"):
            self.submit(item,b'{"project_id":"unrelated"}')
        with self.assertRaises(ValueError):
            sw.reject_format(self.db,dict(role="redteam"),SimpleNamespace(agent="cli_first"),self.meta,b'{}',"$","json")
        (self.q/"p").write_text("changed")
        with self.assertRaisesRegex(ValueError,"prompt changed"):
            self.submit(item,b'{}')
        self.assertEqual(self.db.execute("select stage from jobs").fetchone()[0],"claimed")

    def test_lock_and_assignment(self):
        self.assertTrue(ap.cli_offline(self.root))
        with ap.instance_lock(self.q/"cli.lock") as held:
            self.assertTrue(held)
            self.assertFalse(ap.cli_offline(self.root))
            (self.q/"cli.blocked").touch()
            self.assertTrue(ap.cli_offline(self.root))
        self.assertEqual(ap.unclaimed_offer(self.root,"dispatch.log"),"l4_topic")
        self.assertIsNone(ap.unclaimed_offer(self.root,"other.log"))
        self.assertIsNone(ap.unclaimed_offer(self.root,"dispatch.log","weigh"))
        self.claim("cli_first")
        self.db.execute("update jobs set stage='expired'")
        self.assertIsNone(ap.unclaimed_offer(self.root,"dispatch.log"))

    def test_unassigned_timeout_does_not_burn_retries(self):
        from collections import deque
        from unittest.mock import Mock
        from autoresearch import autopilot as scheduler
        for name in ("STATE", "HOLD", "LOG", "RELOAD"):
            self.enterContext(patch.object(scheduler, name, self.root/name))
        self.enterContext(patch.object(scheduler, "ROOT", self.root))
        self.enterContext(patch.object(scheduler,"stop_process"))
        engine = scheduler.Scheduler(SimpleNamespace(exclude="",jobs=20))
        engine.fails["fixture"] = 2
        log=self.root/"dispatch.log"
        log.touch()
        proc=Mock()
        proc.poll.return_value=124
        previous={"launch_hist":[["old","fp"]]}
        def reap():
            engine.running["fixture"]=scheduler.Job(proc,log,"prove",deque(),time.monotonic(),previous)
            engine.reap()
        engine.state["fixture"]={"launch_hist":[["new","fp"]]}
        self.db.execute("update jobs set stage='expired'")
        reap()
        self.assertEqual(engine.fails["fixture"],2)
        self.assertEqual(engine.state["fixture"],previous)
        self.assertFalse(scheduler.HOLD.exists())
        self.db.execute("update jobs set role='weigh'")
        reap()
        self.assertTrue(engine.state["fixture"]["resume_weigh"])
        self.assertEqual(engine.fails["fixture"],2)
        self.db.execute("insert into assignments values ('a','cli_example','fixture','weigh',?)",(time.time(),))
        reap()
        self.assertEqual(engine.fails["fixture"],3)
        self.assertTrue(scheduler.HOLD.exists())

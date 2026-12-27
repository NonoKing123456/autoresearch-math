import sqlite3
import time
import json
import unittest
from autoresearch import codex_queue as cq


class QueueTests(unittest.TestCase):
    def test_only_ordinary_pending(self):
        db = sqlite3.connect(':memory:')
        db.execute("create table jobs(stage,role,details)")
        for name in ("redteam", "redteam2", "verify"):
            db.execute("insert into jobs values('pending',?,?)",
                       (name, json.dumps(dict(model=cq.model_policy.requested(name)))))
        db.execute("insert into jobs values('claimed','prove','{}')")
        self.assertEqual(cq.ordinary_count(db), 1)
        db.execute("insert into jobs values('pending','prove','{}')")
        with self.assertRaises(RuntimeError):
            cq.ordinary_count(db)

    def test_must_fail_closed(self):
        base = dict(model=cq.model_policy.FLAGSHIP, role="verify", sandbox="read-only",
                    lease_until=time.time()+600, deadline=time.time()+1800)
        cq.check(base)
        for change in (dict(role="redteam2"), dict(role="redteam"), dict(model="gpt-5.5"),
                       dict(sandbox="workspace-write"), dict(lease_until=0), dict(review_run="cold")):
            with self.assertRaises(ValueError):
                cq.check({**base, **change})

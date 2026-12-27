"""Offline protocol fixtures. No queue or model access outside these tests."""
import json
from pathlib import Path
import queue
import sqlite3
import tempfile
import unittest
from unittest.mock import patch
import uuid

from autoresearch import codex_cold as cold, codex_queue as cq


class ColdTests(unittest.TestCase):
    def test_identity(self):
        cwd = Path.cwd()
        tid = str(uuid.uuid4())
        r = dict(model='gpt-6.2-astra', modelProvider='openai', thread=dict(id=tid, ephemeral=True),
                 sandbox={'type':'readOnly'}, approvalPolicy='never', cwd=str(cwd))
        self.assertEqual(cold.identity(r, r['model'], cwd), tid)
        for override in [dict(model='gpt-6.3-astra'),dict(modelProvider='local'),
                         dict(thread=dict(id=tid, ephemeral=False)),dict(cwd=str(cwd.parent)),
                         dict(sandbox=dict(type='workspaceWrite')),dict(approvalPolicy='on-request')]:
            with self.assertRaises(ValueError):
                cold.identity({**r, **override}, r['model'], cwd)

    def test_rpc_refuses_redirect_or_approval(self):
        for message in [dict(method='model/rerouted'),dict(method='exec/approve',id=5),
                        dict(method='error'),dict(id=2,error={'code':1}),None]:
            rpc = cold.Server.__new__(cold.Server)
            rpc.inbox = queue.Queue()
            rpc.inbox.put(message)
            with self.assertRaises(ValueError):
                rpc.next(lambda:None)

    def test_only_unreserved_review(self):
        with tempfile.TemporaryDirectory() as tmp:
            db = cold.worker.queue(Path(tmp))
            self.addCleanup(db.close)
            m = cold.seats.MODELS['redteam2']
            for i in range(2):
                meta = dict(prompt_file=str(Path(tmp)/'task'),review_run=str(i),model=m)
                db.execute("insert into jobs(ticket,stage,role,details) values(?, 'pending', 'redteam2', ?)",
                           (str(i),json.dumps(meta)))
            db.execute("insert into review_seats(agent, ticket, run_id, model, reserved) values('other','0','0',?,1)", (m,))
            self.assertEqual([j['ticket'] for j in cold.candidates(db)], ['1'])
            self.assertEqual(cq.ordinary_count(db),0)

    def test_receipt_integrity(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            d = root/'session/cli-reviews'
            d.mkdir(parents=True)
            agent = 'cli_review_' + uuid.uuid4().hex
            proof = dict(agent=agent,agent_id=str(uuid.uuid4()),role='redteam2',
                         project='alpha', ticket='t', model='gpt-6.3-astra',run_id='a',
                         prompt_sha256='h',report_digest='digest')
            response = dict(**proof, ephemeral=True,sandbox="read-only",turn_id="t1",message_id="m1")
            f=d/(agent+'.json')
            db = sqlite3.connect(':memory:')
            self.addCleanup(db.close)
            db.row_factory=sqlite3.Row
            db.execute('create table jobs(ticket,project,agent,role,stage,details)')
            db.execute("insert into jobs values('t','alpha',?,'redteam2','delivered',?)",
                       (agent, json.dumps(dict(review_run='a'))))
            with patch.object(cold.seats,'_delivery',return_value=proof):
                f.write_text(json.dumps(response))
                self.assertEqual(cold.audit(root,db),1)
                for update in [dict(model='gpt-6.2-astra'),dict(ephemeral=False),dict(message_id='t1'),
                               dict(report_digest='other'),dict(agent_id='other'),dict(prompt_sha256='other')]:
                    f.write_text(json.dumps({**response,**update}))
                    with self.assertRaises(ValueError):
                        cold.audit(root,db)

    def test_ordinary_reoffer_without_supervisor(self):
        import os
        import time
        with tempfile.TemporaryDirectory() as tmp:
            db = cold.worker.queue(Path(tmp))
            self.addCleanup(db.close)
            ident = cold.worker.identity(os.getpid())
            db.execute("""INSERT INTO jobs (ticket, stage, role, agent, deadline, lease_until, owner, origin)
                         VALUES ('x', 'claimed', 'prove', 'old', ?, 1, ?, ?)""",
                       (time.time()+60, os.getpid(), json.dumps(ident)))
            db.commit()
            cq.sweep(db)
            row = db.execute("SELECT stage, agent FROM jobs WHERE ticket='x'").fetchone()
            self.assertEqual(tuple(row), ('pending', None))

"""Offline consumer regression cases. No live inference or production state."""
from pathlib import Path
from unittest.mock import patch
import argparse
import json
import os
import subprocess
import sys
import tempfile
import time
import unittest
import uuid

from autoresearch import codex_queue as cq, session_worker as sw, review_seats as seats


class ResilienceTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory())).resolve()
        self.ar = self.root / 'autoresearch'
        self.ar.mkdir()
        self.q = self.root / 'session'
        self.db = sw.queue(self.q)
        self.addCleanup(self.db.close)
        self.enterContext(patch.dict(os.environ, AR_SESSION_QUEUE=str(self.q), AR_CLI_LIMIT='20'))
        self.enterContext(patch.object(cq, 'enabled', return_value=True))
        self.enterContext(patch.object(cq.session_cycle, 'mismatches', return_value=[]))

    def offer(self, ticket='a', role='prove', stage='pending', agent=None, delta=600):
        pid = os.getpid()
        meta = dict(prompt_file=str(self.q / 'p'),model=cq.model_policy.requested(role),
                    cwd=str(self.root), sandbox='read-only',schema='schema')
        if role in seats.MODELS:
            meta['review_run'] = uuid.uuid4().hex
        self.db.execute('INSERT INTO jobs VALUES(?,?,?,?,?,?,?,?,?,?,NULL)',
                        (ticket,ticket,role,stage,agent,time.time()+300,time.time()+delta,
                         pid,json.dumps(sw.identity(pid)),json.dumps(meta)))
        return meta

    def test_real_preflight_before_probes(self):
        self.offer(stage='claimed', agent='cli_current')
        with patch.object(cq.subprocess,'run') as login, patch.object(cq.codex_autopilot,'probe') as probe, \
                patch.object(sys, 'argv',['cq','--engine',str(self.root)]), patch.object(cq.signal, 'signal'):
            with self.assertRaisesRegex(RuntimeError, 'handoff'):
                cq.main()
            login.assert_not_called()
            probe.assert_not_called()
            self.assertFalse(cq.session_cycle.busy(self.q/'cli.lock'))

    def test_dead_offerer_reaped_before_lease(self):
        self.offer(stage='claimed',agent='cli_old')
        with subprocess.Popen([sys.executable, '-c','import time;time.sleep(.12)']) as proc:
            self.db.execute('UPDATE jobs SET owner=?,origin=?',(proc.pid,json.dumps(sw.identity(proc.pid))))
            proc.wait()
        cq.preflight(self.root)[0].close()
        self.assertEqual(self.db.execute('select stage from jobs').fetchone()[0], 'expired')

    def test_reservation_is_counted_once(self):
        name = 'cli_review_' + uuid.uuid4().hex
        meta = self.offer(role='redteam')
        self.db.execute('insert into review_seats(agent,ticket,model,run_id,reserved) values(?,?,?,?,?)',
                        (name,'a',meta['model'],meta['review_run'],time.time()))
        self.offer('b',stage='claimed',agent='other')
        self.offer('c',stage='submitted',agent='cli_other')
        self.assertEqual(cq.free_slots(self.db, ['a','c','d'],20),16)
        with patch.dict(os.environ, AR_CLI_LIMIT='3'):
            self.assertTrue(seats.cli_available(self.db, name))
            self.assertFalse(seats.cli_available(self.db, 'cli_new'))

    def test_short_offer_not_claimed(self):
        self.offer(delta=30)
        with patch.object(sw.session_publish,'attempt',return_value={}):
            self.assertIsNone(sw.claim(self.db, argparse.Namespace(agent='cli_test',wait=0), 600)['ticket'])
            self.offer('b')
            self.assertEqual(sw.claim(self.db, argparse.Namespace(agent='cli_next',wait=0), 600)['ticket'], 'b')
        self.assertEqual(self.db.execute("SELECT stage FROM jobs WHERE ticket='a'").fetchone()[0], 'pending')

    def test_incomplete_identity_never_releases(self):
        pid=os.getpid()
        self.assertFalse(cq.exited(pid,[None,None,None]))
        self.assertFalse(cq.exited(pid,sw.identity(pid)))
        old=sw.identity(pid)
        old[0]='1'
        self.assertFalse(cq.exited(pid,old))

    def test_only_dead_reserved_processes_released(self):
        name='cli_review_' + uuid.uuid4().hex
        meta=self.offer(role='redteam')
        self.db.execute('insert into review_seats(agent,ticket,model,run_id,reserved) values(?,?,?,?,?)',
                        (name,'a',meta['model'],meta['review_run'],time.time()))
        owners=self.q/'cli-owners'
        owners.mkdir()
        marker=owners/(name+'.json')
        with self.assertRaises(RuntimeError), patch.object(cq.codex_cold, 'register') as register:
            cq.recover_reservations(self.root,self.db)
        register.assert_not_called()
        with subprocess.Popen([sys.executable, '-c','import time;time.sleep(.3)']) as a, \
             subprocess.Popen([sys.executable, '-c','import time;time.sleep(.3)']) as b:
            processes=[[proc.pid,sw.identity(proc.pid)] for proc in (a,b)]
            marker.write_text(json.dumps(dict(agent=name,ticket='a',processes=processes)))
            with self.assertRaises(RuntimeError):
                cq.recover_reservations(self.root,self.db)
            a.wait()
            b.wait()
        with patch.object(cq.codex_cold, 'register') as cancel:
            cq.recover_reservations(self.root,self.db)
            cancel.assert_called_once_with(self.root,'cancel',name,'a',meta['model'])

    def test_handoff_gap_but_never_override_stop(self):
        with patch.object(cq, 'enabled', side_effect=[False,True]), \
                patch.object(cq,'transitioning', return_value=True), patch.object(cq.STOP,'wait') as wait:
            self.assertTrue(cq.wait_ready(self.root))
            wait.assert_called_once()
        with patch.object(cq,'enabled', return_value=False), patch.object(cq,'transitioning',return_value=False):
            self.assertFalse(cq.wait_ready(self.root))

    def test_hard_pause_prevents_process(self):
        (self.q/'paused').touch()
        task=self.root/'t'
        task.write_text('{}')
        item = dict(role='verify',model=cq.model_policy.FLAGSHIP, effort='high', agent='cli_x',
                    ticket='a',sandbox='read-only',lease_until=time.time()+300,deadline=time.time()+600,
                    cwd=self.root, prompt_file=task, schema=task, response_file=self.root/'result',search='0',
                    prompt_sha256=sw.digest(b'{}'),schema_sha256=sw.digest(b'{}'))
        with patch.object(cq.subprocess, 'Popen') as proc, self.assertRaisesRegex(RuntimeError,'paused'):
            cq.execute(self.root,item)
        proc.assert_not_called()

    def test_unapproved_routes_refused_before_offer(self):
        (self.q / "cli.enabled").touch()
        for model, effort in (("custom", "high"), (cq.model_policy.FLAGSHIP, "persistent")):
            args = argparse.Namespace(role="verify", model=model, effort=effort)
            with self.assertRaisesRegex(ValueError, "wrong CLI model|unsupported CLI reasoning"):
                sw.offer(self.db, self.q, args)
        self.assertEqual(self.db.execute('select count(*) from jobs').fetchone()[0], 0)

    def test_startup_waits_for_first_offer_database(self):
        import threading
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            q = root / "session"
            q.mkdir()
            thread = threading.Timer(.08, lambda: sw.queue(q).close())
            thread.start()
            try:
                cq.preflight(root)[0].close()
            finally:
                thread.join()

    def test_deadline_does_not_hide_other_failures(self):
        soon = {"deadline": time.time() + 10}
        late = RuntimeError("paused or lease ended")
        self.assertTrue(cq.at_hard_deadline(soon, late))
        self.assertFalse(cq.at_hard_deadline({"deadline": time.time() + 100}, late))
        for failure in ("submit rejected", "wrong model", "receipt mismatch"):
            self.assertFalse(cq.at_hard_deadline(soon, ValueError(failure)))

    def test_effort_by_role(self):
        from autoresearch import ar
        self.assertEqual(ar.ROLES['redteam2']['effort'], 'xhigh')
        self.assertEqual(ar.ROLES['redteam2']['timeout'],5400)
        self.assertEqual(ar.ROLES['prove']['effort'],'xhigh')
        self.assertEqual(ar.ROLES['redteam']['effort'],'high')
        self.assertEqual(seats.MODELS, {'redteam':'gpt-6.2-astra', 'redteam2':'gpt-6.3-astra'})

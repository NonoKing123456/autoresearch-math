"""Offline dual-seat integration with real queue transactions and a simulated RPC peer."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
import json
import os
from pathlib import Path
import queue
import shutil
import tempfile
import threading
import time
import unittest
from unittest.mock import Mock, patch
import uuid

from autoresearch import codex_cold as cold, codex_queue


class ColdIntegrity(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        ar = self.root / "autoresearch"
        ar.mkdir()
        for script in ("model_policy", "review_seats", "session_worker", "session_publish"):
            shutil.copy(Path(cold.__file__).with_name(script + ".py"), ar)
        (ar / "require_review_seats").touch()
        self.session = self.root / "session"
        self.db = cold.worker.queue(self.session)
        self.addCleanup(self.db.close)
        env = patch.dict(os.environ, AR_SESSION_QUEUE=str(self.session), AR_SESSION_LEASE="600")
        env.start()
        self.addCleanup(env.stop)
        self.project = ar / "runs/alpha"
        self.project.mkdir(parents=True)
        (self.project / "PROOF_NOTE.md").write_text("proof")
        self.stop = threading.Event()

    def offer(self, role="redteam"):
        ticket, run = uuid.uuid4().hex, uuid.uuid4().hex
        cwd = self.project / "cold_audit" / run
        note = cwd / (self.project.relative_to(self.root)) / "PROOF_NOTE.md"
        note.parent.mkdir(parents=True)
        note.write_text("proof")
        prompt = self.session / (ticket + ".md")
        prompt.write_text(role)
        schema = self.root / (ticket + ".json")
        schema.write_text('{}')
        meta = dict(backend="session-agent", model=cold.seats.MODELS[role], review_run=run,
                    cwd=str(cwd), sandbox="read-only", effort="high", search=str(int(role == "redteam2")),
                    prompt_file=str(prompt), prompt_sha256=cold.worker.digest(prompt.read_bytes()),
                    schema=str(schema), schema_sha256=cold.worker.digest(schema.read_bytes()))
        pid = os.getpid()
        self.db.execute("""INSERT INTO jobs(ticket,project,role,stage,deadline,owner,origin,details)
                           VALUES(?, 'alpha', ?, 'pending', ?, ?, ?, ?)""",
                        (ticket, role, time.time()+300, pid, json.dumps(cold.worker.identity(pid)),
                         json.dumps(meta)))
        return dict(self.db.execute("SELECT * FROM jobs WHERE ticket=?", (ticket,)).fetchone()), cwd

    def deliver(self, root, item, end, info):
        codex_queue.call(root, "submit", item["agent"], "--ticket", item["ticket"],
                         "--file", item["response_file"])
        with closing(cold.worker.queue(self.session)) as db:
            self.assertEqual(db.execute("UPDATE jobs SET stage='delivered' WHERE stage='submitted' "
                                        "AND ticket=?", (item["ticket"],)).rowcount, 1)

    def execute(self, job, call=codex_queue.call):
        cold.execute(self.root, job, call, self.deliver, Mock(), self.stop)

    def test_parallel_seats_and_delivery(self):
        jobs = [self.offer(role) for role in cold.seats.MODELS]
        gate = threading.Barrier(2, timeout=10)
        def peer(cwd, search):
            role = next(job["role"] for job, path in jobs if path == cwd)
            self.assertEqual(search, role == "redteam2")
            def turn(tid, text, schema, effort, tick):
                self.assertTrue(text.endswith("\n" + role))
                gate.wait()
                return uuid.uuid4().hex, uuid.uuid4().hex, b'{"project_id":"alpha"}'
            server = Mock()
            server.start.return_value = str(uuid.uuid4()), cold.seats.MODELS[role]
            server.turn.side_effect = turn
            return server
        with patch.object(cold, "Server", peer), patch.object(cold.autopilot_process, "stop_process"):
            with ThreadPoolExecutor(2) as pool:
                list(pool.map(self.execute, [job for job, _ in jobs]))
        self.assertEqual(cold.audit(self.root, self.db), 2)
        self.db.execute("UPDATE jobs SET response=? WHERE role='redteam2'", (b'{}',))
        with self.assertRaises(ValueError):
            cold.audit(self.root, self.db)

    def test_isolated_copy_and_external_source(self):
        job, cwd = self.offer()
        external = cwd / "external/source.py"
        external.parent.mkdir()
        external.write_text("example")
        cold.cold_inputs(cwd, self.root)
        next(cwd.rglob("PROOF_NOTE.md")).write_text("changed")
        with patch.object(cold, "Server") as server:
            with self.assertRaisesRegex(ValueError, "differs from original"):
                self.execute(job)
            server.assert_not_called()

    def test_mode_drift_and_changed_copy_prevent_submission(self):
        for mode in ("search", "effort", "copy"):
            job, cwd = self.offer()
            def claim(*args):
                item = codex_queue.call(*args)
                if mode != "copy":
                    item[mode] = "1" if mode == "search" else "low"
                return item
            def turn(*args):
                (cwd / "new").touch()
                return "turn", "message", b'{"project_id":"alpha"}'
            with patch.object(cold, "Server") as server, patch.object(cold.autopilot_process, "stop_process"):
                server.return_value.start.return_value = str(uuid.uuid4()), cold.seats.MODELS["redteam"]
                server.return_value.turn.side_effect = turn
                with self.assertRaisesRegex(ValueError, "input.*changed"):
                    self.execute(job, claim)
                self.assertEqual(server.return_value.turn.called, mode == "copy")
        self.assertFalse((self.session / "cli-reviews").exists())

    def test_start_failure_releases_only_its_reservation(self):
        job, _ = self.offer()
        with patch.object(cold, "Server", side_effect=OSError("startup failed")):
            with self.assertRaises(OSError):
                self.execute(job)
        self.assertEqual(list(cold.candidates(self.db)), [job])
        self.assertEqual(self.db.execute("SELECT COUNT(*) FROM assignments").fetchone()[0], 0)

    def test_failed_cleanup_still_cancels_unclaimed_seat(self):
        job, _ = self.offer()
        with patch.object(cold, "Server") as peer, patch.object(
                cold.autopilot_process, "stop_process", side_effect=TimeoutError):
            peer.return_value.start.side_effect = ValueError("wrong sandbox")
            with self.assertRaises(TimeoutError):
                self.execute(job)
        self.assertEqual(list(cold.candidates(self.db)), [job])

    def test_changed_local_receipt_does_not_log_verified(self):
        job, _ = self.offer()
        def replace(root, item, end, info):
            self.deliver(root, item, end, info)
            (self.session / "cli-reviews" / (item["agent"] + ".json")).write_text("{}")
        with patch.object(cold, "Server") as server, patch.object(cold.autopilot_process, "stop_process"):
            server.return_value.start.return_value = str(uuid.uuid4()), cold.seats.MODELS["redteam"]
            server.return_value.turn.return_value = "turn", "message", b'{"project_id":"alpha"}'
            log = Mock()
            with self.assertRaisesRegex(ValueError, "receipt mismatch"):
                cold.execute(self.root, job, codex_queue.call, replace, log, self.stop)
            self.assertEqual([event.args[0] for event in log.call_args_list], ["cold_claimed"])

    def test_reject_contradictory_completion_and_repeated_id(self):
        for error, reply in [({"message": "failed"}, "msg"), (None, "turn")]:
            peer = cold.Server.__new__(cold.Server)
            peer.send = Mock()
            peer.inbox = queue.Queue()
            peer.inbox.put(dict(id=3, result=dict(turn=dict(id="turn"))))
            item = dict(type="agentMessage", phase="final_answer", id=reply, text="{}")
            peer.inbox.put(dict(method="item/completed", params=dict(threadId="tid", turnId="turn", item=item)))
            done = dict(id="turn", status="completed", error=error)
            peer.inbox.put(dict(method="turn/completed", params=dict(threadId="tid", turn=done)))
            with self.assertRaises(ValueError):
                peer.turn("tid", "", {}, "high", lambda: None)

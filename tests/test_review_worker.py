"""End-to-end exercise of the optional local command backend on artificial documents."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import unittest

from autoresearch import review_queue, review_worker

AR = Path(__file__).resolve().parents[1] / "autoresearch"

STUB = """
import sys, json, hashlib, pathlib
t = json.load(sys.stdin)
n, role = t["round"], t["role"]
src = pathlib.Path(t["source"])
if role == "write":
    src.write_text("Artificial integration test only, revision " + str(n))
    result = "READY"
else:
    assert src.read_text().endswith(str(n))
    assert "verdicts" not in t
    result = "REVISE" if n == 1 and role == "redteam" else "PASS"
print(json.dumps(dict(sha256=hashlib.sha256(src.read_bytes()).hexdigest(),verdict=result,
                      body=f"Artificial {role} evidence in round {n} for a local review queue integration test.")))
"""


class WorkerTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name) / "review"
        self.base = self.root / "next8"
        self.base.mkdir(parents=True)
        self.paper = self.root.parent / "next8" / "changed.tex"
        self.paper.parent.mkdir()
        (self.root / "projects.json").write_text('{"next8":"changed.tex"}')
        (self.base / "roles.json").write_text('{"write":"w","verify":"v","redteam":"r"}')

    def test_local_commands_revise_then_handoff(self):
        options = ["--root", str(self.root), "--timeout", "22"]
        commands = [[sys.executable, str(AR / "autopilot.py"), "review-relay", "--watch",
                     "--interval", ".05", *options]]
        for user in ("w", "v", "r"):
            commands.append([sys.executable, str(AR / "review_worker.py"), "run", "next8",
                             user, *options, "--backend", sys.executable, "-c", STUB])
        processes = []
        try:
            for command in commands:
                processes.append(subprocess.Popen(command, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE))
            for process in processes:
                _, errors = process.communicate(timeout=25)
                self.assertEqual(process.returncode, 0, errors.decode())
            state = json.loads((self.base / "status.json").read_text())
            self.assertEqual((state["round"], state["stage"]), (2, "AUTHOR_REVIEW"))
            self.assertEqual(len(state["accepted"]), 6)
            self.assertEqual(state["sha256"], hashlib.sha256(self.paper.read_bytes()).hexdigest())
        finally:
            for process in processes:
                if process.poll() is None:
                    process.kill()
                process.communicate()

    def test_interrupted_supervisor_leaves_lock_with_running_child(self):
        review_queue.tick(self.root, {"next8": self.paper})
        signal = self.root / "worker-live"
        stub = """
import json, pathlib, sys, time
json.load(sys.stdin)
flag = pathlib.Path(sys.argv[1])
flag.touch()
deadline = time.monotonic() + 10
while flag.exists() and time.monotonic() < deadline:
    time.sleep(.02)
flag.with_suffix(".done").touch()
"""
        command = [sys.executable, str(AR / "review_worker.py"), "run", "next8", "w",
                   "--root", str(self.root), "--backend", sys.executable, "-c", stub, str(signal)]
        process = subprocess.Popen(command, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        try:
            deadline = time.monotonic() + 5
            while not signal.exists() and time.monotonic() < deadline:
                time.sleep(.02)
            self.assertTrue(signal.exists())
            process.terminate()
            process.wait(timeout=3)
            retry = subprocess.run(command, timeout=3, capture_output=True)
            self.assertEqual(retry.returncode, 1, retry.stderr)
            self.assertFalse((self.base / "inbox" / "1-write.md").exists())
        finally:
            if process.poll() is None:
                process.kill()
                process.wait()
            signal.unlink(missing_ok=True)
            deadline = time.monotonic() + 3
            while not signal.with_suffix(".done").exists() and time.monotonic() < deadline:
                time.sleep(.02)

    def test_delivery_binds_hash_and_never_replaces(self):
        review_queue.tick(self.root, {"next8": self.paper})
        ticket = review_worker.get_ticket(self.root, "next8", "w", 1)
        self.paper.write_bytes(b"example draft")
        digest = hashlib.sha256(self.paper.read_bytes()).hexdigest()
        body = "Local exercise of a staged report. Evidence remains attached to the reviewed version."
        with self.assertRaises(ValueError):
            review_worker.deliver(ticket, body, "READY", "0" * 64)
        with self.assertRaises(ValueError):
            review_worker.deliver(ticket, "   " * 99 + "x", "READY", digest)
        review_worker.deliver(ticket, body, "READY", digest)
        with self.assertRaises(FileExistsError):
            review_worker.deliver(ticket, body + "another", "READY", digest)
        with self.assertRaises(ValueError):
            review_worker.get_ticket(self.root, "next8", "stranger", 1)
        self.assertIsNone(review_worker.get_ticket(self.root, "next8", "v", 1))


if __name__ == "__main__":
    unittest.main()

"""Offline tests. No production project or report is read."""
from concurrent.futures import ProcessPoolExecutor
import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "autoresearch"))
from review_queue import inspect as inspect_queue, tick  # noqa: E402


class QueueTest(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.source = self.root / "paper.tex"
        self.source.write_text("first")
        self.projects = {"test": self.source}
        self.dir = self.root / "test"

    def step(self, limit=3):
        result = tick(self.root, self.projects, max_revisions=limit)["test"]
        self.assertEqual(result, json.loads((self.dir / "status.json").read_text()))
        return result

    def report(self, role, verdict, n=1, agent=None, body=None, sha=None):
        path = self.dir / "inbox" / f"{n}-{role}.md"
        sha = sha or hashlib.sha256(self.source.read_bytes()).hexdigest()
        body = body or f"{role} round {n}. Detailed findings and specific line references for this manuscript."
        path.write_text(f"SHA256: {sha}\nAgent: {agent or role}\nVerdict: {verdict}\n\n{body}")
        return path

    def start(self):
        self.assertEqual(self.step()["stage"], "write")
        self.report("write", "READY")
        self.assertEqual(self.step()["stage"], "verify")

    def test_concurrent_idempotence_and_recover_projection(self):
        self.start()
        self.report("verify", "PASS")
        with ProcessPoolExecutor(4) as workers:
            futures = [workers.submit(tick, self.root, self.projects) for _ in range(10)]
            self.assertTrue(all(f.result()["test"]["stage"] == "redteam" for f in futures))
        self.assertEqual(len((self.dir / "history.jsonl").read_text().splitlines()), 3)
        (self.dir / "status.json").unlink()
        self.assertEqual(self.step()["stage"], "redteam")
        self.report("redteam", "PASS")
        self.assertEqual(self.step()["stage"], "AUTHOR_REVIEW")
        self.assertEqual(self.step()["stage"], "AUTHOR_REVIEW")
        self.source.write_text("changed after review")
        self.assertEqual(self.step()["round"], 2)

    def test_revise_and_repeat(self):
        self.start()
        self.report("verify", "REVISE")
        self.assertEqual(self.step()["stage"], "redteam")
        ticket = json.loads((self.dir / "outbox/1-redteam.json").read_text())
        self.assertNotIn("feedback", ticket)
        self.assertNotIn("REVISE", json.dumps({k: v for k, v in ticket.items() if k != "verdicts"}))
        self.report("redteam", "PASS")
        self.assertEqual(self.step()["reason"], "awaiting_revision")
        self.assertTrue((self.dir / "outbox/2-write.json").exists())
        self.report("write", "READY", 2)
        self.assertEqual(self.step()["reason"], "awaiting_revision")
        self.source.write_text("revised")
        self.assertEqual(self.step()["reason"], "invalid_sha256")
        self.report("write", "READY", 2, agent="verify")
        self.assertEqual(self.step()["reason"], "invalid_agent")
        self.report("write", "READY", 2)
        self.assertEqual(self.step()["stage"], "verify")
        self.report("verify", "PASS", 2)
        self.step()
        self.report("redteam", "REVISE", 2)
        self.assertEqual(self.step(1)["reason"], "revision_limit")

    def test_block_requires_independent_redteam(self):
        self.start()
        self.report("verify", "BLOCK")
        self.assertEqual(self.step()["stage"], "redteam")
        self.report("redteam", "PASS", agent="VERIFY")
        self.assertEqual(self.step()["reason"], "invalid_agent")
        self.report("redteam", "PASS")
        self.assertEqual(self.step()["stage"], "ESCALATED")

    def test_missing_source_and_edit_during_review(self):
        self.source.unlink()
        self.assertEqual(self.step()["reason"], "awaiting_source")
        self.assertTrue((self.dir / "outbox/1-write.json").exists())
        self.source.write_text("first")
        self.start()
        self.report("verify", "PASS")
        self.source.write_text("modified")
        s = self.step()
        self.assertEqual((s["round"], s["stage"]), (2, "write"))
        self.assertEqual((self.dir / "snapshots/1.tex").read_text(), "first")
        self.assertNotIn("1-verify", s["accepted"])
        self.source.write_text("first")
        self.assertEqual(self.step()["reason"], "awaiting_revision")

    def test_preemptive_and_duplicate(self):
        self.step()
        early = self.report("verify", "PASS")
        self.report("write", "READY")
        self.step()
        self.assertEqual(self.step()["reason"], "invalid_premature")
        early.touch()
        self.assertEqual(self.step()["reason"], "invalid_premature")
        early.unlink()
        self.report("verify", "PASS", body="too short")
        self.assertEqual(self.step()["reason"], "invalid_body")
        self.report("verify", "READY")
        self.assertEqual(self.step()["reason"], "invalid_verdict")
        original = (self.dir / "inbox/1-write.md").read_text().split("\n\n")[1]
        self.report("verify", "PASS", body=original)
        self.assertEqual(self.step()["reason"], "invalid_duplicate")

    def test_roles_and_snapshot_integrity(self):
        self.dir.mkdir()
        config = self.dir / "roles.json"
        roles = dict(write="/root/first", verify="/root/other", redteam="/root/last")
        config.write_text(json.dumps(roles))
        self.step()
        config.unlink()
        self.report("write", "READY")
        self.assertEqual(self.step()["reason"], "invalid_agent")
        self.report("write", "READY", agent=roles["write"])
        self.step()
        config.write_text(json.dumps({**roles, "verify": "new"}))
        with self.assertRaises(ValueError):
            self.step()
        config.unlink()
        (self.dir / "snapshots/1.tex").write_text("modified")
        with self.assertRaisesRegex(ValueError, "Altered snapshot"):
            self.step()

    def test_edit_cannot_bypass_block(self):
        self.start()
        self.report("verify", "BLOCK")
        self.step()
        self.source.write_text("new draft")
        self.assertEqual(self.step()["reason"], "blocked")

    def test_edit_exhausts_budget(self):
        self.start()
        self.source.write_text("new draft")
        self.assertEqual(self.step(0)["stage"], "ESCALATED")

    def test_preexisting_ready_and_two_projects(self):
        (self.dir / "inbox").mkdir(parents=True)
        self.report("write", "READY")
        state = tick(self.root, {**self.projects, "other": self.root / "missing.tex"})
        self.assertEqual(state["test"]["stage"], "verify")
        self.assertEqual(state["other"]["reason"], "awaiting_source")
        self.assertTrue((self.dir / "outbox/1-write.json").exists())

    def test_inspection_rejects_stale_success(self):
        self.start()
        self.report("verify", "PASS")
        self.step()
        self.report("redteam", "PASS")
        accepted = self.step()
        self.assertEqual(inspect_queue(self.dir, "test"), accepted)
        status = self.dir / "status.json"
        status.write_text("{}")
        with self.assertRaisesRegex(ValueError, "Status does not match"):
            inspect_queue(self.dir, "test")
        self.assertEqual(status.read_text(), "{}")
        self.step()
        (self.dir / "evidence/1-verify.md").unlink()
        with self.assertRaisesRegex(ValueError, "Altered evidence"):
            inspect_queue(self.dir, "test")

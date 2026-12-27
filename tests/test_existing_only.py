import tempfile
import unittest
from pathlib import Path
import hashlib

from autoresearch import session_cycle
from scripts.audit_worker_records import verify_files


class ExistingOnly(unittest.TestCase):
    def test_finite_existing_only(self):
        args = session_cycle.scheduler_command(Path("engine"), 20, 20, ["blocked"], False, True)
        self.assertIn("--no-refill", args)
        self.assertIn("blocked", args)
        self.assertFalse({"--forever", "--max-launches"} & set(args))

    def test_conflicting_mode(self):
        with self.assertRaises(ValueError):
            session_cycle.run(Path("unused"), 20, 20, continuous=True, existing_only=True)

    def test_refuse_live_refill(self):
        with tempfile.TemporaryDirectory() as tmp:
            q = Path(tmp) / "session"
            q.mkdir()
            (q / "rolling_refill.enabled").touch()
            with self.assertRaisesRegex(RuntimeError, "refill"):
                session_cycle.run(q.parent, 20, 20, existing_only=True)

    def test_detect_extra_and_modified_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            x = root / "x"
            x.write_bytes(b"ok")
            (root / "SHA256SUMS").write_text(hashlib.sha256(b"ok").hexdigest()+"  x\n")
            self.assertEqual(verify_files(root), 1)
            (root / "extra").touch()
            with self.assertRaises(ValueError):
                verify_files(root)
            (root / "extra").unlink()
            x.write_bytes(b"no")
            with self.assertRaises(ValueError):
                verify_files(root)

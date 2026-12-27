"""G0 challenge tests use an isolated runner and a synthetic report backend."""
import json
import os
from pathlib import Path
import shlex
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from autoresearch import speed_review as sr

STUB = """
import json,sys,os,pathlib
from pathlib import Path
spec,out,role,mode=sys.argv[1:]
assert role == 'custom' and mode == 'read-only'
fields=json.loads(Path(spec).read_text())['properties']
pid=fields['project_id']['const']
digest=fields['snapshot']['const']
prompt=sys.stdin.read()
assert pid in prompt and digest in prompt
assert Path('speedtest_work/NOTE.md').is_file() and not Path('speed_review.json').exists()
answer=dict(project_id=pid, snapshot=digest, original_target='Synthetic mathematical problem with a named target.',
            attacked_lemmas=['Lemma 1 uses a strict inequality in the wrong direction.'],
            boundary_cases=['At n=0, this purported strict inequality is an equality.'],
            open_gaps=['The proof requires a treatment of the endpoint.'],
            reasoning='A synthetic regression example that cannot advance G0.',verdict='REVISE')
fault=os.environ.get('SYNTHETIC_TEST')
if fault == 'input':
    Path('../speedtest_work/NOTE.md').write_text('changed during review')
if fault == 'missing':
    del answer['boundary_cases']
if fault == 'unsupported':
    answer['verdict']='SUPPORTED'
if fault == 'exit':
    sys.exit(1)
Path(out).write_text(json.dumps(answer))
"""


class ChallengeTests(unittest.TestCase):
    def setUp(self):
        td = tempfile.TemporaryDirectory()
        self.addCleanup(td.cleanup)
        self.ar = Path(td.name)
        self.root = self.ar / "runs"
        for f in ("speed_review.py", "worker_runner.py"):
            shutil.copy(sr.AR / f, self.ar / f)
        (self.ar / "stub.py").write_text(STUB)
        self.env = dict(os.environ, AUTORESEARCH_WORKER_CMD=shlex.join(
            [sys.executable, str(self.ar / "stub.py"), "{schema}", "{out}", "{role}", "{sandbox}"]))
        projects = []
        for pid in ("a", "b", "skipped"):
            projects.append({"id": pid, "title_short": "Question", "stage": "SCOUT"})
            d = self.root / pid
            (d / "speedtest_work").mkdir(parents=True)
            (d / sr.NOTE).write_text("Preliminary proof.")
            (d / sr.REPORT).write_text(json.dumps(
                dict(project_id=pid, status="PARTIAL" if pid == "skipped" else "PROVED")))
            (d / "scout_candidate.json").write_text('{"problem":"synthetic"}')
        self.registry = self.ar / "registry.json"
        self.registry.write_text(json.dumps({"projects": projects}))

    def run_review(self, err=False, **kwargs):
        proc = subprocess.run([sys.executable, "-B", str(self.ar / "speed_review.py"), "--jobs", "2"],
                              env={**self.env, **kwargs}, capture_output=True, text=True, timeout=30)
        self.assertEqual(proc.returncode, int(err), proc.stderr + proc.stdout)
        return json.loads(proc.stdout)["projects"]

    def test_review_caching_and_invalidation(self):
        old = self.registry.read_bytes()
        data = self.run_review()
        self.assertEqual(data["skipped"]["state"], "SKIP")
        self.assertEqual(data["a"]["verdict"], "REVISE")
        self.assertEqual(data["b"]["state"], "REVIEWED")
        self.assertEqual(self.run_review()["a"]["state"], "CACHED")
        for name in ("scout_candidate.json", sr.NOTE, sr.REPORT, "precedent_report.json"):
            with (self.root / "a" / name).open("a") as f:
                f.write(" ")
            new = self.run_review()
            self.assertEqual(new["a"]["state"], "REVIEWED")
            self.assertNotEqual(new["a"]["snapshot"], data["a"]["snapshot"])
            self.assertEqual(new["b"]["state"], "CACHED")
            data = new
        self.assertEqual(self.registry.read_bytes(), old)
        self.assertFalse((self.root / "skipped/speed_review.json").exists())

    def test_invalid_result_or_midflight_edit_never_replaces_evidence(self):
        self.run_review()
        d = self.root / "a"
        old = (d / "speed_review.json").read_bytes()
        (d / sr.NOTE).write_text("Next version.")
        for case in ("missing", "unsupported", "input", "exit"):
            data = self.run_review(err=True, SYNTHETIC_TEST=case)
            self.assertEqual(data["a"]["state"], "ERROR")
            self.assertEqual(data["b"]["state"], "CACHED")
            self.assertEqual((d / "speed_review.json").read_bytes(), old)
        (d / sr.NOTE).unlink()
        self.assertIn("missing proof", self.run_review(err=True)["a"]["reason"])

    def test_lock_excludes_concurrent_review(self):
        d = self.root / "a"
        fd = os.open(d, os.O_RDONLY | os.O_DIRECTORY)
        try:
            sr.fcntl.flock(fd, sr.fcntl.LOCK_EX)
            with patch.object(sr, "AR", self.ar):
                self.assertEqual(sr.one("a", 5)["state"], "BUSY")
        finally:
            os.close(fd)
        self.assertFalse((d / "speed_review.json").exists())


if __name__ == "__main__":
    unittest.main()

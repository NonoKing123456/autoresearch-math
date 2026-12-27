"""Exercise the real priority runner against a disposable registry and offline backend."""
import copy
import fcntl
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

import jsonschema

from autoresearch import priority_review as pr

BACKEND = """
import json, os, sys
from pathlib import Path
schema, role, search, mode, pid = sys.argv[1:]
assert (role, search, mode) == ('priority', '1', 'read-only')
fields = json.loads(Path(schema).read_text())['properties']
stamp = fields['snapshot']['const']
task = sys.stdin.read()
assert stamp in task and pid == fields['project_id']['const']
assert 'DOI' in task and 'arXiv' in task and 'unpublished' in task
assert Path('speedtest_work/NOTE.md').read_text() == 'private note'
assert not Path('speed_review.json').exists()
assert not Path('priority_review.json').exists()
data = json.loads(Path(__file__).with_name('response.json').read_text())
data.update(project_id=pid, snapshot=stamp)
if os.environ.get('MUTATE'):
    Path('../priority_evidence.md').write_text('input changed mid-review')
print(json.dumps(data))
"""


def response():
    detail = "Detailed synthetic example for an offline test."
    source = dict(title="Parent theorem", authors="A. Author", location="Theorem 2", result=detail,
                  kind="ORIGINAL", locator="10.1234/first")
    related = dict(source, title="Later work", kind="CLOSEST", locator="https://example.org/second")
    claim = dict(number=1, statement=detail, original_comparison=detail, strongest_comparison=detail,
                 strongest_locator=related["locator"], equivalence_test=detail, delta=detail,
                 classification="INCREMENT")
    return dict(verdict=pr.READY, original_target=detail, difficulty=detail,
                limitations=detail, next_step=detail, sources=[source, related],
                searches=[dict(database=db, query="Published title", finding=detail)
                          for db in ("arXiv", "Crossref")],
                claims=[claim, dict(claim, number=2, classification="DIRECT_COROLLARY")])


class PriorityTests(unittest.TestCase):
    def setUp(self):
        self.ar = Path(self.enterContext(tempfile.TemporaryDirectory())) / "autoresearch"
        self.ar.mkdir()
        for file in ("worker_runner.py", "speed_review.py", "priority_review.py"):
            shutil.copy(pr.AR / file, self.ar)
        self.enterContext(patch.object(pr, "AR", self.ar))
        self.enterContext(patch.object(pr.speed, "AR", self.ar))
        (self.ar / "backend.py").write_text(BACKEND)
        self.worker = shlex.join([sys.executable, str(self.ar / "backend.py"),
                                  "{schema}", "{role}", "{search}", "{sandbox}", "{project}"])
        self.answer = self.ar / "response.json"
        self.answer.write_text(json.dumps(response()))
        self.projects = []
        for pid in ("parked", "active", "revise", "partial", "unchecked"):
            p = dict(id=pid, title="A published question", gates={"G0": "PENDING"},
                     stage="PARKED_BLOCKED" if pid == "parked" else "SCOUT")
            self.projects.append(p)
            d = self.ar / "runs" / pid
            (d / "speedtest_work").mkdir(parents=True)
            (d / pr.speed.NOTE).write_text("private note")
            (d / "G0_DIRECTOR_NOTE.md").write_text("Original public question")
            (d / "literature_review.json").write_text(json.dumps(dict(verdict="WAIT")))
            report = dict(project_id=pid, status="PARTIAL" if pid == "partial" else "PROVED",
                          main_claims=["Main result", "Consequence"], open_gaps=[])
            (d / pr.speed.REPORT).write_text(json.dumps(report))
            if pid in ("partial", "unchecked"):
                continue
            stamp, _, manifest = pr.speed.inputs(d, p)
            detail = "A synthetic independent review of the stated conjecture."
            review = dict(project_id=pid, snapshot=stamp, inputs=manifest, original_target=detail,
                          attacked_lemmas=[detail], boundary_cases=[detail], reasoning=detail,
                          open_gaps=[detail] if pid == "revise" else [],
                          verdict="REVISE" if pid == "revise" else "SUPPORTED")
            (d / pr.SPEED).write_text(json.dumps(review))
        self.registry = self.ar / "registry.json"
        self.registry.write_text(json.dumps(dict(projects=self.projects)))
        self.p = self.projects[0]
        self.d = self.ar / "runs" / "parked"

    def run_cli(self, pid=None, rc=0, **env):
        cmd = [sys.executable, "-B", str(self.ar / "priority_review.py"), "--jobs", "2"]
        if pid is not None:
            cmd.extend(["--project", pid])
        proc = subprocess.run(cmd, text=True, capture_output=True, timeout=30,
                              env=dict(os.environ, AUTORESEARCH_WORKER_CMD=self.worker, **env))
        self.assertEqual(proc.returncode, rc, proc.stdout + proc.stderr)
        return json.loads(proc.stdout)["projects"]

    def test_parked_wait_is_eligible_and_gates_are_unchanged(self):
        old = self.registry.read_bytes()
        self.assertTrue(pr.pending(self.p))
        rows = self.run_cli()
        for pid in ("parked", "active"):
            self.assertEqual(rows[pid]["state"], "REVIEWED")
            self.assertEqual(rows[pid]["verdict"], pr.READY)
        for pid in ("revise", "unchecked", "partial"):
            self.assertEqual(rows[pid]["state"], "SKIP")
        self.assertEqual(pr.state(self.p), pr.READY)
        self.assertFalse(pr.pending(self.p))
        self.assertEqual(self.run_cli()["parked"]["state"], "CACHED")
        self.assertEqual(len((self.ar / "usage_log.jsonl").read_text().splitlines()), 2)
        self.assertEqual(self.registry.read_bytes(), old)
        self.assertEqual(json.loads((self.d / "literature_review.json").read_bytes()), {"verdict": "WAIT"})

    def test_inconclusive_cached_until_extra_evidence_and_receipt_bound_to_bytes(self):
        answer = response()
        for claim in answer["claims"]:
            claim.update(classification="UNCERTAIN", strongest_locator="")
        answer.update(verdict=pr.WAIT, sources=[], searches=[])
        self.answer.write_text(json.dumps(answer))
        old = self.run_cli("parked")
        self.assertEqual(list(old), ["parked"])
        self.assertEqual(pr.state(self.p), pr.WAIT)
        self.assertFalse(pr.pending(self.p))
        evidence = self.d / pr.EVIDENCE
        evidence.write_text("Additional public references")
        self.assertTrue(pr.pending(self.p))
        answer = response()
        answer["claims"][0]["classification"] = "EQUIVALENT"
        answer["verdict"] = pr.PRIOR
        self.answer.write_text(json.dumps(answer))
        new = self.run_cli("parked")
        self.assertNotEqual(new["parked"]["snapshot"], old["parked"]["snapshot"])
        self.assertEqual(pr.state(self.p), pr.PRIOR)
        self.assertFalse(pr.pending(self.p))
        for name in (pr.NAME, pr.RECEIPT):
            path = self.d / name
            body = path.read_bytes()
            path.unlink()
            self.assertTrue(pr.pending(self.p))
            path.write_bytes(body)
            self.assertFalse(pr.pending(self.p))
        with (self.d / pr.NAME).open("a") as f:
            f.write(" ")
        self.assertTrue(pr.pending(self.p))

    def test_stale_or_invalid_proof_evidence_never_dispatches(self):
        for name in (pr.speed.NOTE, "G0_DIRECTOR_NOTE.md", "literature_review.json", pr.speed.REPORT):
            with self.subTest(name=name):
                path = self.d / name
                body = path.read_bytes()
                path.write_bytes(body + b" ")
                self.assertEqual(pr.state(self.p), "INVALID")
                self.assertFalse(pr.pending(self.p))
                path.write_bytes(body)
        path = self.d / pr.SPEED
        review = json.loads(path.read_bytes())
        for change in (dict(open_gaps=["Unresolved issue in lemma one."]), dict(project_id="active"),
                       dict(snapshot="stale"), dict(inputs={}), dict(verdict="PASS")):
            path.write_text(json.dumps(dict(review, **change)))
            self.assertEqual(pr.state(self.p), "INVALID")
        self.assertEqual(self.run_cli("parked", rc=1)["parked"]["state"], "ERROR")
        self.assertFalse((self.ar / "usage_log.jsonl").exists())

    def test_lock_and_changed_inputs_preserve_previous_pair(self):
        fd = os.open(self.d, os.O_DIRECTORY | os.O_RDONLY)
        try:
            fcntl.flock(fd, fcntl.LOCK_EX)
            self.assertEqual(pr.one("parked", 5)["state"], "BUSY")
        finally:
            os.close(fd)
        self.run_cli("parked")
        files = [self.d / name for name in (pr.NAME, pr.RECEIPT)]
        old = [path.read_bytes() for path in files]
        (self.d / pr.EVIDENCE).write_text("Fresh evidence")
        row = self.run_cli("parked", rc=1, MUTATE="1")["parked"]
        self.assertIn("inputs changed", row["reason"])
        self.assertEqual([path.read_bytes() for path in files], old)
        self.assertTrue(pr.pending(self.p))

    def test_no_unsubstantiated_or_contradictory_verdict(self):
        data = dict(response(), project_id="parked", snapshot="abc")
        self.assertEqual(pr.validate(data, "parked", "abc", 2), pr.READY)
        for change in (dict(verdict="PASS"), dict(verdict=pr.PRIOR), dict(sources=[]),
                       dict(claims=data["claims"][:1]), dict(searches=data["searches"][:1] * 2),
                       dict(snapshot="other"), dict(project_id="active")):
            with self.subTest(change=change), self.assertRaises((ValueError, jsonschema.ValidationError)):
                pr.validate(dict(data, **change), "parked", "abc", 2)
        for change in (dict(number=2), dict(classification="UNCERTAIN"),
                       dict(strongest_locator="10.0000/missing")):
            bad = copy.deepcopy(data)
            bad["claims"][0].update(change)
            with self.assertRaises(ValueError):
                pr.validate(bad, "parked", "abc", 2)


if __name__ == "__main__":
    unittest.main()

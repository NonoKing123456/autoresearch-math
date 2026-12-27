"""Isolated synthetic handoff, using the real receipt checker, runner, and ar.py."""
import contextlib
import fcntl
import io
import json
import os
from pathlib import Path
import shlex
import shutil
import subprocess
import sys
import tempfile
import unittest

from autoresearch import stress_release

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_stress_release as fixture


class ContinuationTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.engine = self.root / "engine"
        self.code = self.engine / "autoresearch"
        self.code.mkdir(parents=True)
        source = Path(__file__).resolve().parents[1] / "autoresearch"
        for module in source.glob("*.py"):
            shutil.copy2(module, self.code)
        for name in ("schemas", "prompts"):
            shutil.copytree(source / name, self.code / name)
        self.registry = self.code / "registry.json"
        self.registry.write_text('{"wip_limit": 1, "projects": []}')
        signed = fixture.ReleaseTest()
        self.addCleanup(signed.doCleanups)
        signed.setUp()
        with contextlib.redirect_stdout(io.StringIO()):
            stress_release.run(signed.root, "sign", None)
        self.review = self.engine / "research-review"
        shutil.copytree(signed.root.parent, self.review)
        self.portfolio = self.review / "correction/portfolio.json"
        self.portfolio.parent.mkdir()
        self.item = dict(audit="review", paper="study", title="A test", domain="probability",
                         notes=["draft.md"])
        (self.review / "draft.md").write_text("An unverified candidate.")
        self.portfolio.write_text(json.dumps({"new-test": self.item}))
        self.worker = self.root / "worker.py"
        self.worker.write_text("""
import json,sys,pathlib,os
path=pathlib.Path
schema=json.loads(path(sys.argv[1]).read_text())
prompt=sys.stdin.read()
assert 'unreviewed' in prompt and 'signed' in prompt
output=dict(project_id=sys.argv[2], snapshot=schema['properties']['snapshot']['const'],
            action=os.environ['ACTION'], verdict='EXTEND', projected_level_as_is='L2',
            projected_venue_as_is='Test', gaps_to_L3=['An exact bound'],
            next_target='For all t in the specified range prove the new estimate with constant one.',
            comparable_l3_papers=['Synthetic example 10.9999/fixture'], confidence='HIGH',
            justification='An isolated synthetic justification for testing the portfolio handoff, not a real finding.',
            source='https://example.org/test-case', source_location='Problem 2',
            first_kill_test='Check the exact two-level distribution.',
            precedent_query='synthetic exact sharp bounds')
if os.getenv('STALE'):
    output['snapshot']='false'
print(json.dumps(output))
""")
        self.backend = shlex.join([sys.executable, str(self.worker), "{schema}", "{project}"])
        self.runpath = self.code / "runs/new-test"

    def call(self, mode="run", code=0, action="EXTEND", **values):
        out = subprocess.run([sys.executable, "-B", str(self.code / "continuations.py"), mode,
                              "--engine", str(self.engine)],
                             env={**os.environ, "AUTORESEARCH_WORKER_CMD": self.backend,
                                  "ACTION": action, **values}, capture_output=True, text=True, timeout=10)
        self.assertEqual(out.returncode, code, out.stdout + out.stderr)
        return json.loads(out.stdout) if mode != "exclude" else out.stdout.strip()

    def test_real_runner_admits_without_passing_gates_and_reuses(self):
        self.assertEqual(self.call("plan")["exclude"], ["new-test"])
        self.assertEqual(self.call()["exclude"], [])
        self.assertEqual(self.call("exclude"), "")
        project, = json.loads(self.registry.read_text())["projects"]
        self.assertEqual((project["stage"], project["track"]), ("SCOUT", "high"))
        self.assertEqual(set(project["gates"].values()), {"PENDING"})
        self.assertFalse((self.runpath / "weight_check.json").exists())
        self.assertIn("For all t", (self.runpath / "CONTINUATION.md").read_text())
        self.call()
        self.assertEqual(len((self.code / "usage_log.jsonl").read_text().splitlines()), 1)
        (self.review / "draft.md").write_text("Changed draft.")
        self.assertEqual(self.call("exclude"), "new-test")

    def test_admitted_cache_rejects_g0_and_source_changes_without_rewriting(self):
        info = self.call()["projects"]["new-test"]
        folder = Path(info["folder"])
        originals = [self.runpath / name for name in
                     ("CONTINUATION.md", "G0_DIRECTOR_NOTE.md", "scout_candidate.json", "precedent_query.txt")]
        for path in originals:
            with self.subTest(name=path.name):
                before = path.read_bytes()
                path.write_bytes(b"changed")
                self.assertEqual(self.call("exclude"), "new-test")
                self.assertEqual(self.call("run", code=1)["exclude"], ["new-test"])
                self.assertEqual(path.read_bytes(), b"changed")
                path.write_bytes(before)
        for name in ("task.md", "manifest.json", "schema.json", "assessment.json"):
            with self.subTest(name=name):
                path = folder / name
                before = path.read_bytes()
                path.unlink()
                self.assertEqual(self.call("run", code=1)["exclude"], ["new-test"])
                self.assertFalse(path.exists())
                path.write_bytes(before)
        self.assertEqual(self.call("exclude"), "")
        self.assertEqual(len((self.code / "usage_log.jsonl").read_text().splitlines()), 1)

    def seed(self):
        project = dict(id="new-test", title_short="A test", stage="SCOUT", track="high",
                       gates={f"G{i}": "PENDING" for i in range(5)})
        self.registry.write_text(json.dumps(dict(wip_limit=1, projects=[project])))
        self.runpath.mkdir(parents=True)
        (self.runpath / "precedent_query.txt").write_text("old query")
        (self.runpath / "G0_DIRECTOR_NOTE.md").write_text("Original question")
        (self.runpath / "scout_candidate.json").write_text('{"title":"Original question"}')
        return self.call()["projects"]["new-test"]

    def test_existing_seed_retains_authoritative_target_and_separate_query(self):
        self.assertEqual(self.seed()["state"], "EXISTING")
        self.assertEqual((self.runpath / "precedent_query.txt").read_text(), "old query")
        self.assertEqual((self.runpath / "followup_query.txt").read_text().strip(), "synthetic exact sharp bounds")
        self.assertEqual((self.runpath / "G0_DIRECTOR_NOTE.md").read_text(), "Original question")
        self.assertIn("cannot justify PROVED", (self.runpath / "CONTINUATION.md").read_text())
        self.assertEqual(self.call("exclude"), "")
        (self.runpath / "scout_candidate.json").write_text('{"title":"Changed"}')
        self.assertEqual(self.call("exclude"), "new-test")
        self.assertEqual(self.call(code=1)["exclude"], ["new-test"])

    def legacy(self):
        from autoresearch import continuations
        folder = Path(self.seed()["folder"])
        result = json.loads((folder / "assessment.json").read_text())
        manifest = json.loads((folder / "manifest.json").read_text())
        (self.runpath / "CONTINUATION.md").write_bytes(continuations.brief(result, manifest))
        query = self.runpath / "precedent_query.txt"
        query.replace(self.runpath / "continuation_previous_query.txt")
        (self.runpath / "followup_query.txt").replace(query)
        return folder

    def test_migrate_legacy_seed_without_reweigh_or_changed_inputs(self):
        folder = self.legacy()
        before = {p: p.read_bytes() for p in folder.glob("*") if p.is_file()}
        self.assertEqual(self.call("exclude"), "new-test")
        self.assertEqual(self.call()["exclude"], [])
        self.assertEqual(self.call()["exclude"], [])
        self.assertEqual((self.runpath / "precedent_query.txt").read_text(), "old query")
        self.assertEqual((self.runpath / "followup_query.txt").read_text().strip(), "synthetic exact sharp bounds")
        self.assertEqual(len((self.code / "usage_log.jsonl").read_text().splitlines()), 1)
        self.assertEqual(before, {p: p.read_bytes() for p in before})

    def test_legacy_repair_requires_identical_input_and_no_g0_records(self):
        self.legacy()
        query = self.runpath / "precedent_query.txt"
        proposal = query.read_bytes()
        query.write_text("unrelated edits")
        self.assertEqual(self.call(code=1)["exclude"], ["new-test"])
        self.assertEqual(query.read_text(), "unrelated edits")
        query.write_bytes(proposal)
        old = self.runpath / "continuation_previous_query.txt"
        old.unlink()
        self.assertEqual(self.call(code=1)["exclude"], ["new-test"])
        old.write_text("old query")
        (self.runpath / "precedent_report.md").write_text("query already run")
        self.assertEqual(self.call(code=1)["exclude"], ["new-test"])
        self.assertEqual(query.read_bytes(), proposal)

    def test_injected_assessment_without_weigh_run_rejected(self):
        folder = Path(self.call("plan")["projects"]["new-test"]["folder"])
        fake = subprocess.run([sys.executable, str(self.worker), str(folder / "schema.json"), "new-test"],
                              input="signed unreviewed", text=True, capture_output=True, check=True,
                              env={**os.environ, "ACTION": "EXTEND"})
        (folder / "assessment.json").write_text(fake.stdout)
        result = self.call("run", code=1)
        self.assertIn("no matching weigh run", result["projects"]["new-test"]["reason"])
        self.assertEqual(json.loads(self.registry.read_text())["projects"], [])

    def test_stale_result_or_receipt_cannot_route(self):
        self.assertIn("new-test", self.call(code=1, STALE="1")["exclude"])
        (self.review / "review/study/stress-receipt.json").write_bytes(b"{}")
        self.assertIn("new-test", self.call(code=1)["exclude"])
        self.assertEqual(json.loads(self.registry.read_text())["projects"], [])

    def test_park_releases_wip_before_another_project(self):
        project = dict(id="new-test", title_short="A test", stage="SCOUT", track="high",
                       gates={f"G{i}": "PENDING" for i in range(5)})
        self.registry.write_text(json.dumps(dict(wip_limit=1, projects=[project])))
        self.runpath.mkdir(parents=True)
        self.assertEqual(self.call(action="WAIT")["projects"]["new-test"]["state"], "PARKED")
        self.assertEqual(self.call("exclude"), "new-test")
        self.assertEqual(json.loads(self.registry.read_text())["projects"][0]["stage"], "PARKED_CONTINUATION")
        self.portfolio.write_text(json.dumps({"other-test": dict(self.item, title="A different topic")}))
        self.assertEqual(self.call()["projects"]["other-test"]["state"], "ADMITTED")

    def test_global_lock_and_capacity_retry(self):
        with (self.code / "continuations.lock").open("w") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            self.assertEqual(self.call(code=2)["state"], "BUSY")
        self.registry.write_text('{"wip_limit": 0, "projects": []}')
        self.assertEqual(self.call()["projects"]["new-test"]["state"], "CAPACITY")
        self.registry.write_text('{"wip_limit": 1, "projects": []}')
        self.assertEqual(self.call()["projects"]["new-test"]["state"], "ADMITTED")
        self.assertEqual(len((self.code / "usage_log.jsonl").read_text().splitlines()), 1)

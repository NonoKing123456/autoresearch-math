"""Offline regression of cold material, deferrals, gate receipts and symmetric recusal."""
from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import test_review_seats
import test_session_worker
from fixture_runs import bind
from autoresearch import ar, lineage, review_seats


class ColdRepair(unittest.TestCase):
    def seats(self):
        fixture = test_review_seats.ReviewSeats()
        self.addCleanup(fixture.doCleanups)
        fixture.setUp()
        self.enterContext(patch.multiple(ar, ROOT=fixture.root, AR=fixture.ar, RUNS=fixture.ar / "runs"))
        return fixture

    def test_unavailable_after_reservation(self):
        f = self.seats()
        before = f.registry.read_bytes()
        proc, ticket = f.offer("redteam")
        model = review_seats.MODELS["redteam"]
        f.seat("reserve", ticket, "offline", model)
        (f.ar / ("unavailable-" + model)).touch()
        self.assertEqual(f.call("review_seats", "status")[0]["next_action"], "blocked")
        f.seat("confirm", ticket, "offline", model, "synthetic", ok=False)
        f.seat("cancel", ticket, "offline")
        out = proc.communicate(timeout=10)[0]
        self.assertEqual(proc.returncode, review_seats.DEFERRED, out)
        self.assertEqual(before, f.registry.read_bytes())
        self.assertEqual(f.call("session_worker", "status")["counts"], {"deferred": 1})

    def test_unclaimed_deadline_is_not_review_failure(self):
        f = self.seats()
        before = f.registry.read_bytes()
        proc = subprocess.run(f.command("ar", "run", "alpha", "redteam", "--timeout", "2", "--no-search"),
                              cwd=f.root, env=f.env, text=True, capture_output=True, timeout=15)
        self.assertEqual(proc.returncode, review_seats.DEFERRED, proc.stdout + proc.stderr)
        self.assertEqual(before, f.registry.read_bytes())

    def test_material_copied_and_versioned(self):
        f = self.seats()
        src = f.root / "examples"
        src.mkdir()
        code = src / "certificate.py"
        code.write_text("# synthetic version 1")
        (src / "redteam.json").write_text("{}")
        (src / "REVIEW.md").write_text("Other opinion")
        md = f.runs / "precedent_report.md"
        md.write_text("Synthetic bibliography A")
        reg = json.loads(f.registry.read_text())
        p = reg["projects"][0]
        p["source_path"] = "examples"
        f.registry.write_text(json.dumps(reg))
        proc, ticket = f.offer("redteam")
        model = review_seats.MODELS["redteam"]
        f.seat("reserve", ticket, "reader", model)
        f.seat("confirm", ticket, "reader", model, "synthetic-id")
        job = f.claim("reader")
        work = Path(job["cwd"])
        self.assertFalse(review_seats.deferred(f.ar,"alpha","redteam",work.name,124))
        self.assertEqual((work / "examples/certificate.py").read_bytes(),code.read_bytes())
        self.assertFalse((work / "examples/REVIEW.md").exists())
        self.assertFalse((work / "examples/redteam.json").exists())
        self.assertIn("examples/certificate.py",Path(job["prompt_file"]).read_text())
        self.assertEqual(lineage.inputs(ar,p,"redteam"),lineage.inputs(ar,p,"redteam2"))
        before = lineage.inputs(ar,p,"redteam")
        code.write_text("# synthetic version 2")
        self.assertNotEqual(before,lineage.inputs(ar,p,"redteam2"))
        code.write_text("# synthetic version 1")
        md.write_text("Synthetic bibliography B")
        self.assertNotEqual(before,lineage.inputs(ar,p,"redteam2"))
        f.submit(job)
        output = proc.communicate(timeout=10)[0]
        self.assertNotEqual(proc.returncode,0,output)
        self.assertIn("inputs changed",output)
        self.assertFalse((f.runs / "redteam.json").exists())

    def test_reverse_family_conflict(self):
        f = test_session_worker.SessionTests()
        self.addCleanup(f.doCleanups)
        f.setUp()
        child = f.root / "autoresearch/runs/child"
        child.mkdir(parents=True)
        (child / "scout_candidate.json").write_text('{"paper_parent":"alpha"}')
        old = f.start("l4_overlap", "child")
        self.assertEqual(f.get_ticket("reviewer")["project"], "child")
        f.stop(old)
        f.start("weigh", "alpha")
        f.pending()
        self.assertIsNone(f.run_cmd("claim","--agent","reviewer")["ticket"])
        self.assertEqual(f.get_ticket("independent")["project"], "alpha")

    def test_valid_historical_and_new_seals(self):
        root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.enterContext(patch.multiple(ar, ROOT=root, AR=root/"autoresearch", RUNS=root/"autoresearch/runs"))
        p = dict(id="fixture",track="high",gates=dict.fromkeys(ar.GATES[:-1],"PASS"))
        folder = ar.rundir(p["id"])
        folder.mkdir(parents=True)
        (folder / "PROOF_NOTE.md").write_text("Synthetic case")
        md = folder/"precedent_report.md"
        md.write_text("Synthetic review input")
        bind(ar,p,"G1","G2","G3")
        for legacy in (True,False):
            p["evidence_versions"] = {g:lineage.fingerprint(lineage.baseline(ar,p,g)) if legacy
                                      else lineage.seal(ar,p,g) for g in p["gates"]}
            self.assertIsNone(lineage.stale(ar,p))
            for gate in ("G1","G3"):
                for role in lineage.required_roles(ar,p,gate):
                    for bad in (None, {"failed": True}, {"inputs":"stale"}, {"report_digest":"invalid"}):
                        altered = deepcopy(p)
                        if bad is None:
                            del altered["last_runs"][role]
                        else:
                            altered["last_runs"][role].update(bad)
                        self.assertEqual(lineage.stale(ar,altered),gate)
                    if not legacy:
                        altered = deepcopy(p)
                        altered["last_runs"][role]["run_id"] = "another-run"
                        self.assertEqual(lineage.stale(ar,altered),gate)
        md.write_text("Revised bibliography")
        self.assertEqual(lineage.stale(ar,p),"G2")

    def test_legacy_cold_markdown_needs_matching_archived_copy(self):
        root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.enterContext(patch.multiple(ar, ROOT=root, AR=root/"autoresearch", RUNS=root/"autoresearch/runs"))
        p = dict(id="fixture", track="standard")
        folder = ar.rundir(p["id"])
        folder.mkdir(parents=True)
        md = folder / "precedent_report.md"
        md.write_text("Retained version")
        bind(ar, p, "G2")
        rec = p["last_runs"]["redteam"]
        rec.update(run_id="a" * 32, inputs=lineage.inputs(ar, p, "redteam", include_cold_files=False))
        archived = folder / "cold_audit" / rec["run_id"] / md.relative_to(root)
        archived.parent.mkdir(parents=True)
        self.assertFalse(dict(lineage.run_status(ar,p,"G2"))["redteam"])
        archived.write_bytes(md.read_bytes())
        self.assertTrue(dict(lineage.run_status(ar,p,"G2"))["redteam"])
        md.write_text("Later version")
        self.assertFalse(dict(lineage.run_status(ar,p,"G2"))["redteam"])
        md.unlink()
        self.assertFalse(dict(lineage.run_status(ar,p,"G2"))["redteam"])


if __name__ == "__main__":
    unittest.main()

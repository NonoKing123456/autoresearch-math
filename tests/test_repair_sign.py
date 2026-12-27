"""Synthetic signoff regressions. Every simulated review lives in a disposable fixture."""
import contextlib
import io
import json
import shutil
import unittest

import test_pipeline
import test_stress_release
import ar
import github_export
from autoresearch import stress_release


class SignoffRepair(unittest.TestCase):
    def fixture(self, cls):
        f = cls()
        self.addCleanup(f.doCleanups)
        f.setUp()
        return f

    def test_checker_revision_cannot_reuse_approval(self):
        f = self.fixture(test_stress_release.ReleaseTest)
        dispatch = lambda: stress_release.dispatch(f.root, "study", "draft.tex")
        first = dispatch()
        self.assertEqual(first["stage"], "signed")
        receipt = f.state / "stress-receipt.json"
        original = receipt.read_bytes()
        f.checker.write_text("# New synthetic checker version, never executed.")
        (f.state / "assets.json").write_text(json.dumps({"verify.py": ar.lineage.digest(f.checker)}))
        second = dispatch()
        self.assertEqual(second["stage"], "independent_review")
        self.assertNotEqual(second["manifest_sha256"], first["manifest_sha256"])
        for action in ("sign", "check", "export"):
            with self.assertRaises(ValueError):
                stress_release.run(f.root, action, f.output)
        self.assertEqual(receipt.read_bytes(), original)
        self.assertFalse(f.output.exists())
        f.signoff.write_text(f.signoff.read_text().replace(first["manifest_sha256"], second["manifest_sha256"]))
        self.assertEqual(dispatch()["stage"], "signed")
        with contextlib.redirect_stdout(io.StringIO()):
            stress_release.run(f.root, "check", None)
        (f.state / "assets.json").unlink()
        self.assertEqual(dispatch()["stage"], "independent_review")

    @unittest.skipUnless(shutil.which("pdflatex"), "needs pdflatex")
    def test_g3_item_closure_and_g4_run_required(self):
        f = self.fixture(test_pipeline.PipelineTests)
        command = f.worker

        def mandatory(role, report):
            if role == "referee":
                report = dict(report, recommendation="MAJOR_REVISION",
                              major_concerns=["Clarify integer domain"], required_changes=["State identity explicitly"])
            if role == "referee_draft":
                domain = dict(item="major_concerns[0]", file="lemma.tex", line=1, quote="For each integer",
                              explanation="The quantifier explicitly covers all integer inputs.")
                identity = dict(item="required_changes[0]", file="lemma.tex", line=1, quote="$n+0=n$",
                                explanation="The displayed sum names the additive identity explicitly.")
                for rows in ([], [domain, domain], [domain, dict(identity, line=2)],
                             [domain, dict(identity, quote="not present")], [domain, dict(identity, file="missing.tex")]):
                    with self.subTest(rows=rows):
                        command(role, dict(report, resolutions=rows), expected=1)
                        self.assertFalse((f.d / ar.bundle_evidence.REVIEW_EVIDENCE).exists())
                report = dict(report, resolutions=[identity, domain])
            command(role, report)

        f.worker = mandatory
        f.to_g4()
        p = ar.load_reg()["projects"][0]
        self.assertTrue(ar.bundle_evidence.review_current(ar, p))
        run = p["last_runs"].pop("referee_draft")
        self.assertFalse(ar.bundle_evidence.review_current(ar, p))
        for field in ("report_digest", "run_id"):
            p["last_runs"]["referee_draft"] = dict(run, **{field: "changed"})
            self.assertFalse(ar.bundle_evidence.review_current(ar, p))
        p["last_runs"].pop("referee_draft")
        ar.REG.write_text(json.dumps({"projects": [p]}))
        self.assertEqual(ar.cmd_check(f.args), 1)
        self.assertEqual(ar.cmd_advance(f.args), 1)
        self.assertEqual(ar.load_reg()["projects"][0]["stage"], "GATE4_DRAFT")

    @unittest.skipUnless(shutil.which("pdflatex"), "needs pdflatex")
    def test_new_g4_on_changed_chapter_needs_new_release_review(self):
        f = self.fixture(test_pipeline.PipelineTests)
        m = f.to_g4()
        s = self.fixture(test_stress_release.ReleaseTest)
        sha = ar.lineage.digest
        signer = ar.load_reg()["projects"][0]["last_runs"]["redteam"]["run_id"]
        manifest = f.d / ar.bundle_evidence.BUNDLE_EVIDENCE
        first = sha(manifest)
        main = sha(m / "main.tex")
        checklist = m / "STRESS_TESTS.md"
        checklist.write_text(s.checklist.read_text().replace(sha(s.source), main).replace(
            sha(s.state / "inbox/1-redteam.md"), sha(f.d / "redteam.json")))
        review = m / "stress-review.md"
        version = stress_release.dispatch(s.root, "study", "draft.tex")["manifest_sha256"]
        review.write_text(s.signoff.read_text().replace("/test/r", signer).replace(sha(s.source), main)
                          .replace(sha(s.checklist), sha(checklist)).replace(version, first))
        def collect():
            return github_export._collect(ar, ar.load_reg()["projects"][0], signer)

        old_pdf = collect()["main.pdf"]
        (m / "lemma.tex").write_text("For each integer $n$, $n+0=n$. Example: $7+0=7$.")
        self.assertEqual(ar.cmd_advance(f.args), 1)
        for role in ("draft", "referee_draft"):
            f.worker(role, ar.read_json(f.d / ar.ROLES[role]["out"]))
        self.assertEqual(ar.cmd_bundle(f.args), 0)
        f.advance("G4")
        self.assertEqual(main, sha(m / "main.tex"))
        self.assertNotEqual(first, sha(manifest))
        with self.assertRaisesRegex(ValueError, "manifest"):
            collect()
        review.write_text(review.read_text().replace(first, sha(manifest)))
        self.assertNotEqual(old_pdf, collect()["main.pdf"])

"""Gate 4 regression tests on disposable projects and actual LaTeX builds."""
import contextlib
import io
import json
import os
from pathlib import Path
import shutil
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest import mock
import zipfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "autoresearch"))
import ar
import bundle_evidence as evidence


@unittest.skipUnless(shutil.which("pdflatex"), "requires pdflatex")
class BundleEvidenceTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        base = Path(tmp.name)
        patches = mock.patch.multiple(ar, RUNS=base, REG=base / "registry.json", HIST=base / "history.jsonl")
        patches.start()
        self.addCleanup(patches.stop)
        self.p = dict(id="test", stage="GATE4_DRAFT", target_venue="Journal of Examples",
                      ai_policy="AUTHOR_MUST_WRITE: https://example.org/policy",
                      gates={"G2": "PASS", "G3": "PASS"})
        ar.REG.write_text(json.dumps({"projects": [self.p]}))
        self.d = ar.rundir(self.p["id"])
        self.m = self.d / "manuscript"
        (self.m / "supplement").mkdir(parents=True)
        (self.d / "verify").mkdir()
        (self.d / "verify/check.py").write_text("assert sum((1, 1)) == 2")
        (self.d / "PROOF_NOTE.md").write_text("Theorem. 1+1=2.")
        (self.m / "AUTHOR_REVIEW_GUIDE.md").write_text("# Audit\n\nCheck addition.\n")
        (self.m / "main.tex").write_text(r"""\documentclass{article}
\begin{document}
\begin{abstract}Addition.\end{abstract}
\input{result}
\end{document}
""")
        (self.m / "result.tex").write_text(r"Theorem. $1+1=2$.")
        (self.m / "refs.bib").write_text("@book{a, title={Addition}}")
        (self.m / "supplement/check.py").write_text("assert 1+1==2")
        (self.m / "supplement/README.md").write_text("Run check.py")
        self.report = dict(project_id="test", journal=self.p["target_venue"], recommendation="ACCEPT",
                           major_concerns=[], minor_concerns=[], required_changes=[],
                           summary="The examples illustrate the successor definition of addition.",
                           novelty_assessment="The arithmetic identity itself is elementary.",
                           significance_assessment="This illustrates the workflow on synthetic inputs.")
        self.draft = dict(project_id="test", target_journal=self.p["target_venue"], main_tex="main.tex",
                          author_guide="AUTHOR_REVIEW_GUIDE.md", build_ok=True, overfull_count=0,
                          ai_policy_source="https://example.org/policy", ai_disclosure_location="Declarations",
                          author_facts_to_confirm=[], citations_unverified=[])
        (self.d / evidence.DRAFT).write_text(json.dumps(self.draft))
        from fixture_runs import bind
        bind(ar, self.p, "G1", "G2", "G3")
        self.attest()
        self.review()
        self.bundle()

    def attest(self):
        evidence.record_draft(ar, self.p, author="Fixture author")

    def review(self):
        before = evidence.snapshot(ar, self.p)
        (self.d / evidence.REVIEW).write_text(json.dumps(self.report))
        run_id = ar.uuid.uuid4().hex
        evidence.record_review(ar, self.p, before, run_id=run_id)
        run = dict(run_id=run_id, report_digest=ar.lineage.digest(self.d / evidence.REVIEW))
        self.p.setdefault("last_runs", {})["referee_draft"] = run
        reg = ar.load_reg()
        ar.get(reg, self.p["id"]).setdefault("last_runs", {})["referee_draft"] = run
        ar.REG.write_text(json.dumps(reg))

    def bundle(self, extras=None, *, clear=False, reject=None):
        args = SimpleNamespace(id="test", force=False, tex=None, extra=extras, clear_extras=clear)
        with contextlib.redirect_stdout(io.StringIO()) as output:
            rc = ar.cmd_bundle(args)
        self.assertEqual(rc, 1 if reject else 0, output.getvalue())
        if reject:
            self.assertIn(reject, output.getvalue())

    def failures(self, build=False):
        return [msg for ok, msg in evidence.requirements(ar, self.p, build=build) if not ok]

    def active_project(self, policy):
        self.p.update(ai_policy=policy, gates=dict.fromkeys(ar.GATES[:-1], "PASS"))
        self.p["evidence_versions"] = {g: ar.lineage.fingerprint(ar.lineage.baseline(ar, self.p, g))
                                       for g in ar.GATES[:-1]}
        ar.REG.write_text(json.dumps({"projects": [self.p]}))

    def test_missing_or_unverified_draft_blocks_even_forced_advance(self):
        self.active_project(self.p["ai_policy"])
        params = SimpleNamespace(id="test", force=True, tex=None, reason="fixture")
        report = self.d / evidence.DRAFT
        for data in (dict(self.draft, citations_unverified=["pending"]), None, {}):
            with self.subTest(data=data), contextlib.redirect_stdout(io.StringIO()):
                if data is None:
                    report.unlink()
                else:
                    report.write_text(json.dumps(data))
                self.assertTrue(ar._preflight({}, self.p, "referee_draft"))
                self.assertEqual(ar.cmd_bundle(params), 1)
                self.assertEqual(ar.cmd_advance(params), 1)
                self.assertEqual(ar.get(ar.load_reg(), "test")["stage"], "GATE4_DRAFT")

    def test_draft_report_must_match_signed_inputs_and_policy(self):
        path = self.d / evidence.DRAFT
        original = path.read_bytes()
        for change in (dict(project_id="other"), dict(target_journal="Another Journal"),
                       dict(main_tex="elsewhere/main.tex"), dict(author_guide="guide.md"),
                       dict(build_ok=False), dict(overfull_count=1),
                       dict(ai_policy_source="https://example.org/other"), dict(citations_unverified=["a"])):
            with self.subTest(change=change):
                path.write_text(json.dumps(dict(self.draft, **change)))
                with self.assertRaises(ValueError):
                    self.attest()
        path.write_bytes(original)
        before = evidence.snapshot(ar, self.p)
        path.write_bytes(original + b" ")
        self.assertIn("changed since signing", " ".join(self.failures()))
        with self.assertRaisesRegex(ValueError, "changed during"):
            evidence.record_review(ar, self.p, before)
        self.attest()
        self.assertIn("referee_draft", " ".join(self.failures()))
        self.review()
        self.assertIn("ar.py bundle", " ".join(self.failures()))
        self.bundle()
        self.assertEqual(self.failures(), [])

    def test_author_only_flow_including_revisions(self):
        for policy in (self.p["ai_policy"], "", None, "PENDING: https://example.org/policy"):
            with self.subTest(policy=policy), mock.patch.object(ar.subprocess, "call") as worker:
                self.active_project(policy)
                self.assertTrue(ar._preflight({}, self.p, "draft"))
                with contextlib.redirect_stdout(io.StringIO()):
                    self.assertEqual(ar.cmd_run(SimpleNamespace(id="test", force=True, role="draft")), 1)
                worker.assert_not_called()
                self.assertNotIn("run test draft", ar.suggest(self.p))
        self.active_project("AUTHOR_MUST_WRITE: https://example.org/policy")
        self.report.update(required_changes=["Check addition"])
        self.review()
        self.assertTrue(ar.suggest(self.p).startswith("等作者"))
        (self.m / "result.tex").write_text("Addition.")
        self.assertIn("attest-draft", ar.suggest(self.p))
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(ar.cmd_attest_draft(SimpleNamespace(id="test", by="Fixture author")), 0)
        self.assertEqual(ar._preflight({}, self.p, "referee_draft"), [])
        self.assertIn("referee_draft", ar.suggest(self.p))
        self.report.update(required_changes=[])
        self.review()
        self.bundle()
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(ar.cmd_advance(SimpleNamespace(id="test", reason=None)), 0)
        self.assertEqual(ar.get(ar.load_reg(), "test")["stage"], "READY_FOR_AUTHOR")

    def test_clean_with_unchanged_bytes_and_isolated_archive_build(self):
        (self.m / "result.tex").touch()
        with mock.patch.object(ar, "build_tex", wraps=ar.build_tex) as builder:
            self.assertEqual(self.failures(build=True), [])
        self.assertEqual(builder.call_count, 2)
        extracted = builder.call_args_list[1].args[0]
        self.assertEqual(extracted.name, "main.tex")
        self.assertFalse(extracted.is_relative_to(self.d))

    def test_review_cannot_change_while_signing(self):
        build = ar.build_tex

        def revise_during_build(tex, out):
            if tex.parent != self.m:
                self.report.update(required_changes=["Check addition"])
                self.review()
            return build(tex, out)

        with mock.patch.object(ar, "build_tex", side_effect=revise_during_build):
            self.assertIn("review changed during compilation", " ".join(self.failures(build=True)))

    def test_changed_inputs_even_if_timestamp_preserved(self):
        for name in ("main.tex", "result.tex", "refs.bib", "supplement/check.py",
                     "supplement/README.md", "../PROOF_NOTE.md", "../verify/check.py", "AUTHOR_REVIEW_GUIDE.md"):
            with self.subTest(name=name):
                file = self.m / name
                original = file.read_bytes()
                stat = file.stat()
                file.write_bytes(original + b" changed")
                os.utime(file, ns=(stat.st_atime_ns, stat.st_mtime_ns))
                errors = " ".join(self.failures())
                self.assertIn("referee_draft", errors)
                self.assertIn("ar.py bundle", errors)
                file.write_bytes(original)
        self.assertEqual(self.failures(), [])

    def test_rebundling_cannot_reuse_an_old_review(self):
        (self.m / "result.tex").write_text(r"Theorem. $1+1=3$.")
        self.assertIn("changed since signing", " ".join(self.failures()))
        self.attest()
        self.bundle()
        self.assertIn("referee_draft", " ".join(self.failures()))
        self.review()
        self.assertEqual(self.failures(), [])

    def test_replaced_archive_or_upload_invalidates_only_bundle(self):
        archive = self.d / "upload.zip"
        original = archive.read_bytes()
        with zipfile.ZipFile(archive, "a") as z:
            z.writestr("unreviewed.txt", "change")
        self.assertIn("upload.zip changed", " ".join(self.failures()))
        with self.assertRaisesRegex(ValueError, "ZIP file list"):
            evidence.record_bundle(ar, self.p)
        archive.write_bytes(original)
        self.assertEqual(self.failures(), [])
        (self.d / "upload/main.pdf").write_bytes(b"other paper")
        errors = self.failures()
        self.assertEqual(len(errors), 1)
        self.assertIn("upload/ changed", errors[0])

    def test_review_report_and_input_binding(self):
        before = evidence.snapshot(ar, self.p)
        (self.m / "supplement/new.csv").write_text("1,2,3")
        with self.assertRaisesRegex(ValueError, "changed during"):
            evidence.record_review(ar, self.p, before)
        (self.m / "supplement/new.csv").unlink()
        (self.d / evidence.REVIEW).write_text(json.dumps({**self.report, "summary": "New"}))
        self.assertIn("report changed", " ".join(self.failures()))
        for change in ({"journal": "Another Journal"}, {"project_id": "other"},
                       {"major_concerns": ["unresolved"]}, {"recommendation": "REJECT"}):
            with self.subTest(change=change):
                self.report = {**self.report, **change}
                self.review()
                self.assertIn("referee_draft", " ".join(self.failures()))
                self.report.update(journal=self.p["target_venue"], project_id="test",
                                   major_concerns=[], recommendation="ACCEPT")

    def test_extra_source_is_part_of_review(self):
        extra = self.d / "data.csv"
        extra.write_text("1,1,2")
        self.bundle([str(extra)])
        self.assertIn("referee_draft", " ".join(self.failures()))
        self.review()
        self.assertEqual(self.failures(), [])
        extra.write_text("1,1,3")
        self.assertIn("referee_draft", " ".join(self.failures()))
        self.review()
        self.bundle()
        self.assertEqual(self.failures(), [])
        self.assertEqual((self.d / "upload/data.csv").read_text(), "1,1,3")
        prior = (self.d / "upload.zip").read_bytes()
        extra.unlink()
        self.bundle(reject="data.csv")
        self.assertEqual((self.d / "upload.zip").read_bytes(), prior)
        self.bundle(clear=True)
        self.assertIn("referee_draft", " ".join(self.failures()))
        self.review()
        self.assertEqual(self.failures(), [])

    def test_internal_reports_excluded_without_dropping_data(self):
        names = ["verify.json", "scope_check.json", "weight_check.json", "policy_receipt.json", "draft_report.json"]
        for name in names:
            (self.m / name).write_text("{}")
        (self.m / "supplement/observations.json").write_text("[2]")
        self.attest()
        self.review()
        self.bundle()
        with zipfile.ZipFile(self.d / "upload.zip") as archive:
            self.assertFalse(set(names) & set(archive.namelist()))
            self.assertIn("supplement/observations.json", archive.namelist())
        self.bundle([self.m / "verify.json"], reject="invalid or duplicate")
        self.assertEqual(self.failures(), [])

    def test_external_input_even_on_first_pass(self):
        external = self.d.parent / "external.tex"
        external.write_text("Unpackaged proof.")
        result = self.m / "result.tex"
        result.write_text(r"\ifdefined\seenext\else\input{" + str(external) + r"}\fi"
                          r"\makeatletter\immediate\write\@auxout{\string\gdef\string\seenext{}}\makeatother")
        self.attest()
        self.review()
        self.bundle(reject="LaTeX input outside the submission")
        external.write_text("Changed after review.")
        self.assertTrue(self.failures(build=True))

    def test_author_guide_and_disclosures(self):
        import worker_runner
        task = ar.build_task(dict(self.p, title_short="Example"), "draft")
        prompt = worker_runner.build_prompt("draft", task)
        self.assertNotIn("<AUTHOR_NAME>", prompt)
        self.assertNotIn("No funding was received", prompt)
        self.assertIn("author_facts_to_confirm", prompt)
        guide = self.m / "AUTHOR_REVIEW_GUIDE.md"
        original = guide.read_text()
        guide.write_text("# Guide\n" + ar.scope_trace(self.p))
        with self.assertRaisesRegex(ValueError, "review instructions"):
            self.attest()
        guide.write_text(original.replace(ar.TRACE_BEGIN, ar.TRACE_BEGIN + "\nIncorrect origin."))
        self.assertIn("current scope trace", " ".join(self.failures()))
        self.draft.update(author_facts_to_confirm=["Verify funding source"])
        (self.d / evidence.DRAFT).write_text(json.dumps(self.draft))
        self.attest()
        self.review()
        self.bundle()
        self.assertEqual(self.failures(), [])
        self.assertIn("Verify funding source", guide.read_text())
        self.draft.update(ai_disclosure_location="")
        (self.d / evidence.DRAFT).write_text(json.dumps(self.draft))
        with self.assertRaisesRegex(ValueError, "disclosure location"):
            self.attest()
        for token in ("<AUTHOR_NAME>", r"<AUTHOR\_NAME>", "<AFFILIATION>", r"<AUTHOR\_EMAIL>"):
            self.assertTrue(ar.prose_lint(token, front_matter_only=False), token)

    @unittest.skipUnless(shutil.which("pdftotext"), "requires PDF text extraction")
    def test_required_disclosure_in_report_source_and_public_pdf(self):
        self.enterContext(mock.patch.object(evidence.policy_review, "disclosure_required", return_value=True))
        report = self.d / evidence.DRAFT
        report.write_text(json.dumps(dict(self.draft, ai_disclosure_location="Not applicable. No disclosure required.")))
        with self.assertRaisesRegex(ValueError, "actual location"):
            self.attest()
        report.write_text(json.dumps(self.draft))
        text = r"\section{Declarations}The author used AI to edit the text."
        (self.m / "result.tex").write_text("% " + text)
        with self.assertRaisesRegex(ValueError, "manuscript source"):
            self.attest()
        (self.m / "result.tex").write_text("No AI tools were used in drafting.")
        machine = dict(self.p, ai_policy="ALLOWS_AI_DRAFT: https://example.org/policy")
        with self.assertRaisesRegex(ValueError, "manuscript source"):
            evidence.record_draft(ar, machine, run_id="ai")
        self.attest()
        (self.m / "result.tex").write_text(r"\iffalse " + text + r"\fi")
        self.attest()
        self.review()
        self.bundle(reject="rendered PDF")
        (self.m / "result.tex").write_text(text)
        self.attest()
        self.review()
        self.bundle()
        self.assertEqual(self.failures(build=True), [])

    def test_duplicate_labels_and_empty_review(self):
        self.report.update(summary="OK", novelty_assessment="OK", significance_assessment="OK")
        self.review()
        self.assertIn("referee_draft", " ".join(self.failures()))
        (self.m / "result.tex").write_text(r"\section{First}\label{a}\ref{a}.\section{Second}\label{a}")
        self.attest()
        self.bundle(reject="multiply defined")

    @unittest.skipUnless(shutil.which("bibtex"), "requires BibTeX")
    def test_bibliography_subdirectory_and_hand_supplied_bbl(self):
        (self.m / "result.tex").write_text(r"See~\cite{a}.\bibliographystyle{plain}\bibliography{bib/refs}")
        (self.m / "refs.bib").unlink()
        (self.m / "bib").mkdir()
        bibliography = self.m / "bib/refs.bib"
        bibliography.write_text("@book{a,author={A. Writer},title={Addition},publisher={Example},year={2025}}")
        self.attest()
        self.review()
        self.bundle()
        self.assertEqual(self.failures(build=True), [])
        shutil.copy(self.d / "upload/main.bbl", self.m / "main.bbl")
        bibliography.unlink()
        self.attest()
        self.review()
        self.bundle()
        self.assertEqual(self.failures(build=True), [])

    def test_unreviewed_optional_tex_input_is_detected_by_recorder(self):
        (self.m / "result.tex").write_text(r"\InputIfFileExists{local.private}{}{Missing}")
        (self.m / "local.private").write_text("A local result that would be absent in the ZIP.")
        self.attest()
        self.review()
        self.bundle()
        self.assertIn("unreviewed local LaTeX input", " ".join(self.failures(build=True)))

    @unittest.skipUnless(shutil.which("bibtex"), "requires BibTeX")
    def test_generated_bibliography_is_preserved_and_rebuilt(self):
        (self.m / "result.tex").write_text(r"""See \cite{a}.
\bibliographystyle{plain}
\bibliography{refs}
""")
        (self.m / "refs.bib").write_text(
            "@book{a, author={A. Writer}, title={Addition}, publisher={Example}, year={2025}}")
        self.attest()
        self.review()
        self.bundle()
        self.assertTrue((self.d / "upload/main.bbl").is_file())
        self.assertEqual(self.failures(build=True), [])

    def test_required_changes_block_positive_recommendation(self):
        for verdict in ("ACCEPT", "MINOR_REVISION"):
            self.report.update(recommendation=verdict, required_changes=["Repair a missing assumption"])
            self.review()
            self.assertIn("referee_draft", " ".join(self.failures()))

    def test_missing_supplement_or_changed_array(self):
        data = self.m / "supplement/sum.npy"
        data.write_bytes(b"fixture")
        self.attest()
        self.review()
        self.bundle()
        self.assertEqual((self.d / "upload/supplement/sum.npy").read_bytes(), b"fixture")
        data.write_bytes(b"different")
        self.assertIn("referee_draft", " ".join(self.failures()))
        (self.m / "supplement/unrecognized.unknown").write_text("Required data")
        self.assertIn("omitted", " ".join(self.failures()))

    def test_failed_rebuild_of_unpacked_zip_blocks_gate(self):
        build_tex = ar.build_tex

        def fail_second_build(tex, out):
            if tex.parent != self.m:
                return {"ok": False}
            return build_tex(tex, out)

        with mock.patch.object(ar, "build_tex", side_effect=fail_second_build):
            self.assertIn("unpacked LaTeX build failed", " ".join(self.failures(build=True)))


if __name__ == "__main__":
    unittest.main()

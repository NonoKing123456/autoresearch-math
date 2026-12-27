"""Run a high-track control from G0 through a real, unpacked LaTeX build."""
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
from unittest.mock import patch

import test_evidence as fixtures
import ar


class PipelineTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.enterContext(patch.object(ar, "RUNS", self.root))
        self.enterContext(patch.object(ar, "REG", self.root / "registry.json"))
        self.enterContext(patch.object(ar, "HIST", self.root / "history.jsonl"))
        self.d = self.root / "case"
        self.d.mkdir()
        self.p = dict(id="case", title_short="Integer addition", domain="arithmetic",
                      stage="SCOUT", track="high", ai_policy="ALLOWS_AI_DRAFT: https://example.org/policy",
                      gates={})
        ar.REG.write_text(json.dumps({"projects": [self.p]}))
        self.args = SimpleNamespace(id="case", force=False, reason=None, gate=None, build=True,
            tex=None, extra=None, model=None, effort=None, timeout=60, dry_run=False, no_search=True)
        self.capture = self.enterContext(contextlib.redirect_stdout(io.StringIO()))
        self.write("precedent_report.json", dict(project_id="case", query="integer addition",
                   crossref=dict(status="ok", items=[dict(title="Integer addition")]),
                   open_problems_nla=dict(status="ok")))
        self.claim = "For each integer n, n + 0 = n."
        self.prove = dict(project_id="case", status="PROVED", proof_note_path="PROOF_NOTE.md",
                          main_claims=[self.claim], genuinely_new_idea=True, open_gaps=[],
                          dependencies=[], suggested_checks=[])
        self.backend = self.root / "fixture.py"
        self.backend.write_text("from pathlib import Path\nprint(Path(__file__).with_name('answer.json').read_text())")
        self.enterContext(patch.dict(os.environ, {"AUTORESEARCH_WORKER_CMD": f'"{sys.executable}" "{self.backend}"'}))
        # Keep even the backend usage log in the temporary workspace.
        shutil.copy(ar.AR / "worker_runner.py", self.root / "worker_runner.py")

    write = fixtures.EvidenceTests.write

    def worker(self, role, report, expected=0):
        self.args.role = role
        (self.root / "answer.json").write_text(json.dumps(report))
        runner = ar.subprocess.call

        def local(argv):
            argv[1] = str(self.root / "worker_runner.py")
            return runner(argv, stdout=ar.subprocess.DEVNULL)
        with patch.object(ar.subprocess, "call", side_effect=local):
            self.assertEqual(ar.cmd_run(self.args), expected, role)

    def advance(self, gate):
        project = ar.load_reg()["projects"][0]
        self.assertEqual(ar.current_gate(project), gate)
        failed = [msg for ok, msg in ar.requirements(project, gate) if not ok]
        self.assertEqual(failed, [], gate)
        self.assertEqual(ar.cmd_advance(self.args), 0)

    def to_proof(self):
        self.worker("speedtest", dict(self.prove, status="PARTIAL", open_gaps=["base case"]))
        self.advance("G0")
        self.write_note = self.d / "PROOF_NOTE.md"
        self.write_note.write_text(self.claim + " This follows by definition.")
        self.worker("prove", self.prove)
        self.worker("weigh", dict(project_id="case", projected_level_as_is="L3",
                    projected_venue_as_is="Journal", verdict="L3_READY", gaps_to_L3=[],
                    next_target="", comparable_l3_papers=["10.0000/test"], confidence="HIGH"))
        self.advance("G1")

    def test_failed_rerun_does_not_inherit_pass(self):
        self.to_proof()
        self.worker("prove", dict(self.prove, open_gaps=["missing"]), expected=1)
        project = ar.load_reg()["projects"][0]
        self.assertEqual(ar.current_gate(project), "G1")
        self.args.force = True
        self.args.reason = "synthetic"
        self.assertEqual(ar.cmd_advance(self.args), 1)

    def to_g4(self):
        self.to_proof()
        rt, ver = fixtures.EvidenceTests.verification(self)
        self.worker("verify", ver)
        self.worker("redteam", rt)
        self.worker("redteam2", dict(rt, strongest_objection="Domain checked"))
        self.advance("G2")
        reports = fixtures.EvidenceTests.calibration(self)
        for role, value in reports.items():
            if role.endswith(".json"):
                self.write(role, value)
            else:
                self.worker(role, value)
        self.advance("G3")
        m = self.d / "manuscript"
        m.mkdir()
        (m / "AUTHOR_REVIEW_GUIDE.md").write_text("# Review\nCheck the identity.")
        (m / "main.tex").write_text(r"\documentclass{article}\begin{document}\begin{abstract}Addition.\end{abstract}\input{lemma}\end{document}")
        (m / "lemma.tex").write_text("For each integer $n$, $n+0=n$.")
        self.worker("draft", dict(project_id="case", target_journal=reports["referee"]["journal"],
                    main_tex="main.tex", author_guide="AUTHOR_REVIEW_GUIDE.md", build_ok=True,
                    overfull_count=0, ai_policy_source="https://example.org/policy",
                    ai_disclosure_location="Declarations", author_facts_to_confirm=[], citations_unverified=[]))
        self.worker("referee_draft", dict(reports["referee"],
                    summary="The draft applies the additive identity to every integer.",
                    novelty_assessment="The identity is elementary and used only as a control.",
                    significance_assessment="The example exercises the complete five-gate workflow."))
        self.assertEqual(ar.cmd_bundle(self.args), 0, self.capture.getvalue()[-1200:])
        self.advance("G4")
        return m

    @unittest.skipUnless(shutil.which("pdflatex"), "needs LaTeX")
    def test_five_gates(self):
        m = self.to_g4()
        self.assertEqual(ar.load_reg()["projects"][0]["stage"], "READY_FOR_AUTHOR")
        self.assertEqual(ar.cmd_check(self.args), 0)
        (m / "lemma.tex").write_text("$n+0=1$.")
        self.assertEqual(ar.cmd_check(self.args), 1)
        self.assertEqual(ar.cmd_advance(self.args), 1)
        self.assertEqual(ar.current_gate(ar.load_reg()["projects"][0]), "G4")
        self.write_note.write_text("Different theorem.")
        self.assertEqual(ar.cmd_advance(self.args), 1)
        self.assertEqual(ar.current_gate(ar.load_reg()["projects"][0]), "G1")

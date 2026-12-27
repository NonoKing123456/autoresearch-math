"""Isolated policy reviews. No worker backend, network, or production registry."""
import datetime as dt
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "autoresearch"))
import ar
import autopilot
import test_evidence as fixtures
import policy_review as policy


class PolicyReviewTests(unittest.TestCase):
    def setUp(self):
        root = Path(self.enterContext(tempfile.TemporaryDirectory())) / "autoresearch"
        root.mkdir()
        shutil.copy(ar.AR / "venue_tiers.json", root)
        self.enterContext(patch.multiple(ar, ROOT=root.parent, AR=root, RUNS=root / "runs", REG=root / "registry.json",
                                         HIST=root / "history.jsonl"))
        self.marker = root / "require_paper_flow"
        self.marker.touch()
        self.pid = "private-id"
        self.p = dict(id=self.pid, stage="GATE3_CALIBRATE", target_venue="TBD", title="private-title",
                      gates={g: "PASS" for g in ar.GATES[:3]})
        self.d = ar.rundir(self.pid)
        self.d.mkdir(parents=True)
        (self.d / "PROOF_NOTE.md").write_text("private-proof")
        (self.d / "redteam_b.json").write_text(json.dumps({"verdict": "PASS"}))
        self.cal = self.d / "calibration.json"
        self.journal = "Duke Mathematical Journal"
        self.cal.write_text(json.dumps(dict(project_id=self.pid, recommended_primary_venue=self.journal)))
        self.receipt = self.d / policy.RECEIPT
        from fixture_runs import bind
        bind(ar, self.p, "G1", "G2")
        self.p["evidence_versions"] = {g: ar.lineage.fingerprint(ar.lineage.baseline(ar, self.p, g))
                                       for g in ar.GATES[:3]}
        ar.REG.write_text(json.dumps({"projects": [self.p]}))
        self.real_requirements = ar.requirements
        self.missing = self.enterContext(patch.object(ar, "requirements", return_value=[(False, "AI policy")]))
        self.report = dict(journal=self.journal, decision=policy.ALLOW, scope="PUBLISHER",
                           allowed_action="DRAFT", disclosure="REQUIRED", accessed=policy.today().isoformat(),
                           journal_url="https://www.dukeupress.edu/journal/author-guidelines",
                           policy_url="https://www.dukeupress.edu/ai-policy",
                           quotation="Authors may draft the manuscript using AI with human review.",
                           applicability=f"The guidelines of {self.journal} explicitly adopt this publisher policy.",
                           conditions="Disclose the AI system used and personally check all content.")

    def live(self):
        return ar.get(ar.load_reg(), self.pid)

    def run_review(self, **overrides):
        with patch.object(policy, "_invoke", return_value=dict(self.report, **overrides)):
            return policy.review(ar, self.pid)

    def test_planning_and_isolated_worker(self):
        self.assertEqual(policy.plan(ar, self.p, preview=True),
                         ("policy-review", [[sys.executable, policy.__file__, "--project", self.pid]]))
        self.assertFalse(self.receipt.exists())
        self.missing.return_value.append((False, "scope"))
        self.assertIsNone(policy.plan(ar, self.p))
        self.missing.return_value.pop()
        self.assertIsNone(policy.plan(ar, dict(self.p, stage="GATE4_DRAFT")))

        def fake_worker(cmd, **kwargs):
            def arg(key):
                return cmd[cmd.index(key) + 1]
            self.assertTrue(kwargs["check"])
            self.assertEqual(arg("--role"), "policy_review")
            self.assertEqual(arg("--sandbox"), "read-only")
            self.assertIn("--search", cmd)
            cwd = Path(arg("--cwd"))
            self.assertEqual(set(cwd.iterdir()), {Path(arg("--prompt-file")), Path(arg("--schema"))})
            for f in cwd.iterdir():
                self.assertIn(self.journal, f.read_text())
                self.assertNotIn("private-", f.read_text())
            self.assertEqual(policy.review(ar, self.pid), "BUSY")
            Path(arg("--out")).write_text(json.dumps(self.report))

        with patch.object(subprocess, "run", side_effect=fake_worker):
            self.assertEqual(policy.review(ar, self.pid), policy.ALLOW)
        p = self.live()
        self.assertTrue(policy.current(ar, p))
        self.assertTrue(policy.draft_allowed(ar, p))
        self.assertEqual(policy.source(ar, p), self.report["policy_url"])
        self.assertIsNone(policy.plan(ar, p))
        self.assertEqual(policy.review(ar, self.pid), "SKIP")
        self.assertFalse(policy.current(ar, dict(p, ai_policy=p["ai_policy"] + " changed")))
        g4 = dict(p, stage="GATE4_DRAFT", target_venue=self.journal)
        self.assertTrue(policy.draft_allowed(ar, g4))
        self.assertFalse(policy.current(ar, dict(g4, target_venue="Other Journal")))
        self.cal.write_text(self.cal.read_text() + "\n")
        self.assertFalse(policy.current(ar, p))
        self.assertIsNotNone(policy.plan(ar, p))

    def test_expiry_tamper_and_author_only(self):
        self.assertEqual(self.run_review(decision=policy.AUTHOR, allowed_action="EDIT_ONLY",
                                        quotation="Authors may only use AI to improve language."), policy.AUTHOR)
        p = self.live()
        self.assertTrue(policy.current(ar, p))
        self.assertFalse(policy.draft_allowed(ar, p))
        self.assertIn(policy.AUTHOR, policy.blocked(ar, dict(p, stage="GATE4_DRAFT", target_venue=self.journal)))
        for offset in (-1, policy.VALID_DAYS):
            with patch.object(policy, "today", return_value=policy.today() + dt.timedelta(days=offset)):
                self.assertFalse(policy.current(ar, p))
                self.assertIsNotNone(policy.plan(ar, p))
        rec = json.loads(self.receipt.read_text())
        rec["report"] = self.report
        self.receipt.write_text(json.dumps(rec))
        self.assertFalse(policy.current(ar, p))
        self.assertFalse(policy.draft_allowed(ar, p))

    def test_inconclusive_bad_evidence_and_duplicates(self):
        for change in (dict(decision=policy.PENDING), dict(journal="Other Journal"),
                       dict(accessed="2030-02-30"), dict(accessed="2001-02-03"),
                       dict(scope="UNKNOWN"), dict(disclosure="UNKNOWN"), dict(allowed_action="EDIT_ONLY"),
                       dict(applicability="Applies to some different journal"), dict(conditions=""),
                       dict(quotation="AI may not be used to draft papers."),
                       dict(quotation="Authors may use AI to improve a draft manuscript."),
                       dict(quotation="Authors may use AI for references. Drafting must be by humans."),
                       dict(quotation="Authors may use AI for drafting a cover letter."),
                       dict(applicability=f"{self.journal} overrides this policy and prohibits AI drafting."),
                       dict(conditions="Authors may use AI solely for spell checking. Drafting is forbidden."),
                       dict(disclosure="NOT_REQUIRED", conditions="Authors must disclose use of the tool."),
                       dict(policy_url="http://www.dukeupress.edu/ai"),
                       dict(policy_url="https://www.dukeupress.edu.evil.com/ai"),
                       dict(policy_url="https://www.dukeupress.edu@other.com/ai"),
                       dict(policy_url="https://www.springer.com/policy"),
                       dict(journal_url="https://127.0.0.1/ai")):
            with self.subTest(change=change):
                self.assertEqual(self.run_review(**change), policy.PENDING)
                self.assertNotIn("ai_policy", self.live())
                self.assertIn(policy.PENDING, policy.blocked(ar, self.p))
                self.assertFalse(policy.current(ar, self.p))
                self.assertIsNone(policy.plan(ar, self.p))
                self.assertIsNotNone(policy.plan(ar, self.p, retry=True))
                self.receipt.unlink()
        with patch.object(policy, "_invoke", side_effect=subprocess.TimeoutExpired("runner", 1)):
            self.assertEqual(policy.review(ar, self.pid), policy.PENDING)
        with patch.object(policy, "_invoke", return_value=self.report):
            self.assertEqual(policy.review(ar, self.pid, retry=True), policy.ALLOW)

    def test_during_review_change_cannot_be_overwritten(self):
        def during(*args):
            ar.REG.write_text(json.dumps(dict(projects=[dict(self.p, ai_policy="manual")])))
            return self.report
        with patch.object(policy, "_invoke", side_effect=during):
            self.assertEqual(policy.review(ar, self.pid), "STALE")
        self.assertFalse(self.receipt.exists())
        self.assertEqual(self.live()["ai_policy"], "manual")

    def test_author_attestation_cannot_reclassify_ai_draft(self):
        draft = ar.bundle_evidence
        self.assertEqual(self.run_review(
            quotation="Authors may use AI to draft the manuscript, provided the author edits the result.",
            disclosure="NOT_REQUIRED", conditions="Authors must personally check all content."), policy.ALLOW)
        p = self.live()
        m = self.d / "manuscript"
        m.mkdir()
        tex = m / "main.tex"
        original = r"\begin{document}An AI drafted this result.\end{document}"
        tex.write_text(original)
        (m / "AUTHOR_REVIEW_GUIDE.md").write_text("Check the result.")
        report = dict(project_id=self.pid, target_journal=self.journal, main_tex="main.tex",
                      author_guide="AUTHOR_REVIEW_GUIDE.md", build_ok=True, overfull_count=0,
                      ai_policy_source=self.report["policy_url"], ai_disclosure_location="No disclosure required.",
                      author_facts_to_confirm=[], citations_unverified=[])
        (self.d / draft.DRAFT).write_text(json.dumps(report))
        draft.record_draft(ar, p, run_id="ai")
        p["last_runs"]["draft"] = dict(run_id="ai", report_digest=ar.lineage.digest(self.d / draft.DRAFT))
        ar.REG.write_text(json.dumps({"projects": [p]}))
        self.assertEqual(draft.draft_errors(ar, p), [])
        with patch.object(policy, "today", return_value=policy.today() + dt.timedelta(days=policy.VALID_DAYS)):
            result = self.run_review(decision=policy.AUTHOR, allowed_action="NONE", disclosure="NOT_REQUIRED",
                                     accessed=policy.today().isoformat(), conditions="Human drafting is mandatory.",
                                     quotation="Authors must not use AI to generate manuscripts.")
            self.assertEqual(result, policy.AUTHOR)
            p = self.live()
            p.update(stage="GATE4_DRAFT", target_venue=self.journal)
            p["gates"]["G3"] = "PASS"
            from fixture_runs import bind
            bind(ar, p, "G3")
            p["evidence_versions"]["G3"] = ar.lineage.fingerprint(ar.lineage.baseline(ar, p, "G3"))
            ar.REG.write_text(json.dumps({"projects": [p]}))
            args = SimpleNamespace(id=self.pid, by="Fixture author")
            with patch("builtins.print"):
                self.assertEqual(ar.cmd_attest_draft(args), 1)
                (self.d / draft.DRAFT_EVIDENCE).unlink()
                tex.write_text("% preamble\n" + original.replace("An AI", "An  AI"))
                self.assertEqual(ar.cmd_attest_draft(args), 1)
                tex.write_text(r"\begin{document}The author independently derived each step.\end{document}")
                self.assertEqual(ar.cmd_attest_draft(args), 0)
                tex.write_text(original)
                self.assertEqual(ar.cmd_attest_draft(args), 1)

    def test_dispatch_and_gate_reopen_with_real_runner(self):
        self.missing.side_effect = self.real_requirements
        self.claim = "For each integer n, n + 0 = n."
        self.p.update(title_short="Integer addition", track="high", last_runs={})
        self.p["ai_policy"] = "ALLOWS_AI_DRAFT: https://example.org/stale"
        (self.d / "prove_report.json").write_text(json.dumps(dict(
            project_id=self.pid, status="PROVED", proof_note_path="PROOF_NOTE.md", main_claims=[self.claim],
            genuinely_new_idea=True, open_gaps=[], dependencies=[], suggested_checks=[])))
        from fixture_runs import bind
        bind(ar, self.p, "G1", "G2")
        for role, data in fixtures.EvidenceTests.calibration(self).items():
            if role.endswith(".json"):
                (self.d / role).write_text(json.dumps(data))
            else:
                path = self.d / ar.ROLES[role]["out"]
                path.write_text(json.dumps(dict(data, project_id=self.pid)))
                self.p["last_runs"][role] = dict(run_id=role, report_digest=ar.lineage.digest(path),
                                                   inputs=ar.lineage.inputs(ar, self.p, role))
        for g in ar.GATES[:3]:
            self.p["evidence_versions"][g] = ar.lineage.fingerprint(ar.lineage.baseline(ar, self.p, g))
        ar.REG.write_text(json.dumps({"projects": [self.p]}))
        missing = [m for ok, m in ar.requirements(self.p, "G3") if not ok]
        self.assertEqual(len(missing), 1, missing)
        self.assertIn("AI policy", missing[0])
        self.assertEqual(autopilot.plan(self.p, {}, preview=True)[0], "policy-review")
        self.assertEqual(self.run_review(decision=policy.PENDING), policy.PENDING)
        self.assertIn("AI policy PENDING", ar.suggest(self.p))
        with patch.object(autopilot, "hold") as hold:
            self.assertIsNone(autopilot.plan(self.p, {}))
            hold.assert_not_called()
        self.receipt.unlink()

        # Run the real CLI and worker adapter against a temporary deployment.
        src = Path(policy.__file__).parent
        for filename in src.glob("*.py"):
            shutil.copy(filename, ar.AR)
        shutil.copytree(src / "schemas", ar.AR / "schemas")
        backend = ar.AR / "fixture.py"
        backend.write_text("import sys\nassert 'private-' not in sys.stdin.read()\nprint(" +
                           repr(json.dumps(self.report)) + ")")
        cmd = autopilot.plan(self.p, {})[1][0]
        cmd[1] = str(ar.AR / "policy_review.py")
        env = dict(os.environ, AUTORESEARCH_WORKER_CMD=f'"{sys.executable}" -B "{backend}"',
                   PYTHONDONTWRITEBYTECODE="1")
        proc = subprocess.run(cmd, capture_output=True, text=True, env=env, timeout=20)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(proc.stdout.strip(), policy.ALLOW)
        self.assertEqual(autopilot.plan(self.live(), {})[0], "advance")
        args = type("Args", (), {"id": self.pid, "force": False, "reason": None})()
        with patch("builtins.print"):
            self.assertEqual(ar.cmd_advance(args), 0)
        g4 = self.live()
        self.assertEqual(autopilot.plan(g4, {})[0], "draft")
        self.assertIn(self.report["policy_url"], ar.build_task(g4, "draft"))
        self.assertIn(policy.RECEIPT, ar.build_task(g4, "draft"))
        with patch.object(policy, "today", return_value=policy.today() + dt.timedelta(days=policy.VALID_DAYS)):
            self.assertEqual(ar.lineage.stale(ar, g4), "G3")
            self.assertEqual(autopilot.plan(g4, {})[0], "reopen")
            self.assertTrue(ar._preflight({}, g4, "draft"))
            with patch("builtins.print"):
                self.assertEqual(ar.cmd_advance(args), 1)
            self.assertEqual(autopilot.plan(self.live(), {})[0], "policy-review")

    def test_legacy_policies(self):
        self.marker.unlink()
        self.assertIsNone(policy.plan(ar, self.p))
        for decision in (policy.ALLOW, policy.AUTHOR):
            p = dict(self.p, ai_policy=f"{decision}: https://example.org/policy")
            self.assertTrue(policy.current(ar, p))
            self.assertEqual(policy.source(ar, p), "https://example.org/policy")
            self.assertEqual(policy.draft_allowed(ar, p), decision == policy.ALLOW)

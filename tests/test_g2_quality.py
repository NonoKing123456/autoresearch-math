"""Local controls for G2 evidence quality. All reports live under TemporaryDirectory."""
import unittest
from types import SimpleNamespace
from unittest.mock import patch

import test_evidence as fixtures
import ar
import autopilot
import evidence
import lineage


class G2QualityTests(unittest.TestCase):
    def setUp(self):
        self.case = fixtures.EvidenceTests()
        self.addCleanup(self.case.doCleanups)
        self.case.setUp()
        self.review, self.ver = self.case.verification()
        self.case.expect("G2")

    def current_project(self, roles=("verify", "redteam", "redteam2")):
        p = self.case.p
        p.update(stage=ar.GATE_STAGE["G2"], last_runs={}, gates={"G0": "PASS", "G1": "PASS"})
        from fixture_runs import bind
        bind(ar, p, "G1")
        p["evidence_versions"] = {g: lineage.fingerprint(lineage.baseline(ar, p, g)) for g in p["gates"]}
        for role in roles:
            p["last_runs"][role] = dict(
                run_id=role, model=role, inputs=lineage.inputs(ar, p, role),
                report_digest=lineage.digest(self.case.d / ar.ROLES[role]["out"]),
                verification=lineage.verification(ar, p))
        return p

    def test_standard_trigger_requires_missing_second_report_even_on_direct_advance(self):
        (self.case.d / "redteam_b.json").unlink()
        self.case.p.update(track="standard", title_short="A published conjecture")
        p = self.current_project(("verify", "redteam"))
        self.case.expect("G2", False, "redteam_b.json")
        self.assertFalse(dict(lineage.run_status(ar, p, "G2"))["redteam2"])
        self.assertEqual(ar.suggest(p), "ar.py run case redteam2")
        self.assertEqual(autopilot.plan(p, {}, preview=True)[0], "cold-audit")
        with patch.multiple(ar, REG=self.case.d / "registry.json", HIST=self.case.d / "history.jsonl"):
            self.case.write("registry.json", dict(projects=[p]))
            self.assertEqual(ar.cmd_advance(SimpleNamespace(id="case", reason=None)), 1)
            self.assertEqual(ar.load_reg()["projects"][0]["stage"], "GATE2_VERIFY")
        p["gates"]["G2"] = "PASS"
        p["evidence_versions"]["G2"] = lineage.fingerprint(lineage.baseline(ar, p, "G2"))
        self.assertEqual(lineage.stale(ar, p), "G2")

    def test_ordinary_standard_single_review_and_level_change(self):
        (self.case.d / "redteam_b.json").unlink()
        self.case.p.update(track="standard", accept_level="L1")
        p = self.current_project(("verify", "redteam"))
        self.assertEqual(ar.suggest(p), "ar.py advance case")
        p["accept_level"] = "L2"
        self.assertEqual(ar.suggest(p), "ar.py run case redteam2")

    def test_retry_budget_is_per_blocked_role_and_input(self):
        p = self.current_project()
        for role in ("redteam", "redteam2"):
            path = self.case.d / ar.ROLES[role]["out"]
            report = ar.read_json(path)
            self.case.write(role, dict(report, confidence="LOW"))
            record = p["last_runs"][role]
            record["report_digest"] = lineage.digest(path)
            self.assertEqual(ar.suggest(p), f"ar.py run case {role}")
            label, commands = autopilot.plan(p, {}, preview=True)
            self.assertEqual((label, len(commands)), (role, 1))
            budget = p.setdefault("review_attempts", {}).setdefault(role, {})
            budget[record["inputs"]] = autopilot.LOOP_REPEATS
            record["run_id"] += "-fresh"
            path.touch()
            with patch.object(autopilot, "hold") as hold:
                self.assertIsNone(autopilot.plan(p, {}))
                hold.assert_called_once()
                self.assertIn(role, hold.call_args.args[1])
            self.case.write(role, report)
            record["report_digest"] = lineage.digest(path)
        self.assertEqual(autopilot.plan(p, {}, preview=True)[0], "advance")
        (self.case.d / "verify" / "new.txt").write_text("Revised evidence")
        p["last_runs"]["verify"]["verification"] = lineage.verification(ar, p)
        self.assertEqual(autopilot.plan(p, {}, preview=True)[0], "redteam")

    def test_low_confidence_is_recorded_but_requires_re_review(self):
        p = self.current_project()
        for role in ("redteam", "redteam2"):
            report = ar.read_json(self.case.d / ar.ROLES[role]["out"])
            for confidence in ("LOW", "MEDIUM"):
                with self.subTest(role=role, confidence=confidence):
                    report["confidence"] = confidence
                    self.assertEqual(evidence.report_errors(ar, "case", role, report), [])
                    path = self.case.write(role, report)
                    p["last_runs"][role]["report_digest"] = lineage.digest(path)
                    failures = [m for ok, m in ar.requirements(p, "G2") if not ok]
                    if confidence == "LOW":
                        self.assertEqual(len(failures), 1, failures)
                        self.assertIn(f"{role}: LOW confidence", failures[0])
                        self.assertEqual(ar.suggest(p).split()[3], role)
                    else:
                        self.assertEqual(failures, [])

    def test_proof_needs_more_than_a_claim_or_padding(self):
        proof = self.ver["proof_checks"][0]
        for text in ("x", ".......", "x " * 100, "pass " * 20, self.case.claim + " PASS",
                     "The conclusion is correct by inspection."):
            with self.subTest(text=text):
                self.case.write("verify", dict(self.ver, proof_checks=[dict(proof, derivation=text)]))
                self.case.expect("G2", False, "derivation")
        self.case.write("verify", dict(self.ver, proof_checks=[proof, dict(proof, claim="Another claim")]))
        self.case.expect("G2", False, "duplicates")
        self.case.write("verify", dict(self.ver, checks=[], proof_checks=[
            dict(proof, derivation="按整数加法的递归定义，取第二个参数为零即得原数。")]))
        self.case.expect("G2")

    def test_empty_exhaustiveness_argument_cannot_replace_proof(self):
        echoed = dict(self.ver["checks"][0], coverage="EXHAUSTIVE", coverage_argument=self.case.claim)
        self.case.write("verify", dict(self.ver, proof_checks=[], checks=[echoed]))
        self.case.expect("G2", False, "coverage_argument")
        claim = "1 + 0 = 1"
        (self.case.d / "PROOF_NOTE.md").write_text(claim)
        self.case.write("prove", dict(self.case.prove, main_claims=[claim]))
        check = dict(self.ver["checks"][0], claim=claim, coverage="EXHAUSTIVE",
                     coverage_argument="The only input pair is (1, 0), computed by exact integer addition.")
        self.case.write("verify", dict(self.ver, proof_checks=[], checks=[check]))
        self.case.expect("G2")
        check["coverage_argument"] = "x"
        self.case.write("verify", dict(self.ver, proof_checks=[], checks=[check]))
        self.case.expect("G2", False, "coverage_argument")

    def test_verification_needs_method_and_independence(self):
        for field in ("method", "independence_statement"):
            self.case.write("verify", dict(self.ver, **{field: "x"}))
            self.case.expect("G2", False, "independent verification")

    def test_both_reviews_need_concrete_objections(self):
        for role in ("redteam", "redteam2"):
            path = self.case.d / ar.ROLES[role]["out"]
            original = ar.read_json(path)
            for text in ("x0", "x1", "No issues found", "ok " * 50, "No substantive issue remains?"):
                with self.subTest(role=role, text=text):
                    self.case.write(role, dict(original, strongest_objection=text))
                    self.case.expect("G2", False, "strongest_objection")
            self.case.write(role, original)
        self.case.write("redteam2", dict(self.review, strongest_objection="Checked  base case ?！",
                                         confidence="MEDIUM"))
        self.case.expect("G2", False, "duplicates")

    def test_negative_findings_are_still_recorded_and_block_promotion(self):
        for verdict in ("REVISE_PROOF", "KILL"):
            report = dict(self.review, verdict=verdict, confidence="LOW", strongest_objection="x")
            self.assertEqual(evidence.report_errors(ar, "case", "redteam", report), [])
            self.case.write("redteam", report)
            self.case.expect("G2", False, "redteam must clear")

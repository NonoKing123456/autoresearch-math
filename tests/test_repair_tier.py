"""Synthetic scope, preservation and tier tests. No actual worker runs."""
import json
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import patch

if __package__:
    from . import test_l4_flow as fixtures
else:
    import test_l4_flow as fixtures

ar, flow, autopilot = fixtures.ar, fixtures.flow, fixtures.autopilot


class TierRepair(unittest.TestCase):
    def setUp(self):
        self.fx = fixtures.Routing()
        self.fx.setUp()
        self.addCleanup(self.fx.doCleanups)
        self.p, self.d = self.fx.p, self.fx.d
        (ar.AR / "require_paper_flow").touch()
        (self.d / "scout_candidate.json").write_text(json.dumps(dict(
            expected_level="L3", problem_statement="All finite paths")))
        self.fx.bind()
        self.row = dict(obligation="All finite paths", status="COVERED",
                        evidence="Proof note, first proposition on finite paths.")
        self.enterContext(patch.object(autopilot, "AR", ar.AR))

    def lower(self, verdict="BANK_AS_LOWER"):
        self.fx.weight.update(projected_level_as_is="L2", verdict=verdict,
                              next_target="Include stars" if verdict == "EXTEND" else "")
        self.fx.bind()

    def review(self, **fields):
        fields.setdefault("scope_checks", [self.row])
        return self.fx.respond(**fields)

    def test_reweigh_and_newline_cannot_discharge_negative_scope(self):
        self.review(registered_scope="NARROWER", scope_checks=[dict(self.row, status="MISSING")])
        self.assertEqual(flow.scope_state(self.p), "NARROWER")
        receipt = flow.inputs(self.p, "upgrade")[0] / "review.json"
        old = receipt.read_bytes()
        (self.d / "PROOF_NOTE.md").write_text("Result on paths.\n")
        self.lower()
        self.assertEqual(autopilot.plan(self.p, {})[0], "l4-upgrade")
        self.assertFalse(autopilot.autodirector.bank_supported(self.p, "L2"))
        with patch.object(sys, "argv", ["ar.py", "set", "case", "--accept-level", "L2",
                                       "--reason", "test fixture"]):
            with self.assertRaises(SystemExit):
                ar.main()
        self.assertEqual(ar.cmd_advance(SimpleNamespace(id="case", reason="test")), 1)
        self.assertEqual(ar.get(ar.load_reg(), "case")["gates"]["G1"], "PENDING")
        self.review(scope_checks=[dict(self.row, status="MISSING")])
        self.assertFalse(flow.scope_ok(self.p))
        self.assertEqual(receipt.read_bytes(), old)

    def test_superseded_objection_is_not_resurrected(self):
        self.review(registered_scope="UNCLEAR")
        (self.d / "l4_evidence.md").write_text("Clarified statement")
        self.review(l4_recommended=False)
        self.assertTrue(flow.scope_ok(self.p))
        self.p.update(g1_rounds=8, max_rounds=8)
        self.lower()
        self.assertEqual(autopilot.plan(self.p, {})[0], "l4-upgrade")
        self.review(l4_recommended=False)
        self.assertIsNone(flow.previous_objection(self.p))
        self.assertEqual(autopilot.plan(self.p, {})[0], "bank")
        self.assertFalse(flow.eligible(self.p))
        with patch.object(sys, "argv", ["ar.py", "set", "case", "--accept-level", "L2",
                                       "--reason", "test fixture"]):
            self.assertEqual(ar.main(), 0)
        self.assertEqual(ar.cmd_advance(SimpleNamespace(id="case", reason="test")), 0)
        self.assertEqual(ar.get(ar.load_reg(), "case")["stage"], "GATE2_VERIFY")

    def test_extend_at_cap_preserved_and_conflict_blocks_banking(self):
        self.p.update(g1_rounds=8, max_rounds=8)
        self.fx.weight["progress"] = dict(kind="NONE", delta="", evidence="", check="No change",
            remaining_gap="The second required case is missing.", next_test="", falsifier="")
        self.lower("EXTEND")
        (self.d / "verify").mkdir()
        (self.d / "verify/check.txt").write_text("old verification")
        self.assertEqual(autopilot.plan(self.p, {})[0], "l4-upgrade")
        base = flow.inputs(self.p, "upgrade")[0]
        self.assertEqual((base / "inputs/PROOF_NOTE.md").read_text(), "Result on paths.")
        self.assertEqual((base / "inputs/prove_work/check.py").read_text(), "assert 1")
        self.review()
        self.assertEqual(flow.scope_state(self.p), "UNCLEAR")
        self.assertFalse(autopilot.autodirector.bank_supported(self.p, "L2", at_cap=True))
        self.assertEqual(autopilot.plan(self.p, {})[0], "park-l4")
        (self.d / "PROOF_NOTE.md").write_text("new attempt")
        (self.d / "prove_work/check.py").write_text("new attachment")
        (self.d / "verify/check.txt").write_text("new verification")
        self.assertEqual((base / "inputs/PROOF_NOTE.md").read_text(), "Result on paths.")
        self.assertEqual((base / "inputs/prove_work/check.py").read_text(), "assert 1")
        self.assertEqual(next(base.glob("support-*/verify/check.txt")).read_text(), "old verification")

    def test_old_card_readable_and_kept_separate_from_new_contract(self):
        marker = ar.AR / "require_paper_flow"
        marker.unlink()
        self.fx.respond()
        old = flow.inputs(self.p, "upgrade")[0] / "review.json"
        before = old.read_bytes()
        self.assertEqual(flow.cached(self.p, "upgrade")["status"], "PASS")
        marker.touch()
        self.assertEqual(flow.scope_state(self.p), "PENDING")
        self.review()
        self.assertTrue(flow.scope_ok(self.p))
        self.assertEqual(old.read_bytes(), before)

    def test_selected_claim_must_be_checked(self):
        (self.d / "scout_candidate.json").write_text(json.dumps(dict(expected_level="L3",
            problem_statement="Check both claims", paper_claims=["All finite paths", "All finite stars"])))
        self.fx.bind()
        self.review()
        self.assertEqual(flow.scope_state(self.p), "UNCLEAR")
        (self.d / "l4_evidence.md").write_text("Clarified scope")
        self.review(scope_checks=[self.row, dict(self.row, obligation="All finite stars",
                                                  evidence="Star case covered by proposition two.")])
        self.assertTrue(flow.scope_ok(self.p))

    def test_legacy_full_must_include_original_question(self):
        (self.d / "scout_candidate.json").write_text(json.dumps(dict(
            expected_level="L3", problem_statement="All finite paths and all finite stars")))
        self.lower()
        self.review()
        self.assertEqual(flow.scope_state(self.p), "UNCLEAR")
        self.assertNotEqual(autopilot.plan(self.p, {})[0], "bank")

    def test_g2_legacy_bank_requires_scope(self):
        self.lower()
        self.p.update(stage="GATE2_VERIFY", accept_level="L2",
                      accept_evidence=ar.bank_token(self.p, "L2"))
        self.p["gates"]["G1"] = "PASS"
        self.fx.bind()
        self.assertFalse(flow.scope_ok(self.p))
        self.assertEqual(autopilot.plan(self.p, {})[0], "l4-upgrade")
        self.review(l4_recommended=False)
        self.assertTrue(flow.scope_ok(self.p))

    def test_g2_scope_repair_uses_the_g2_budget(self):
        self.review(registered_scope="UNCLEAR")
        self.p["gates"]["G1"] = "PASS"
        self.p.update(stage="GATE2_VERIFY", g1_rounds=8, max_rounds=8, g2_repairs=1)
        self.fx.bind()
        self.assertEqual(autopilot.plan(self.p, {})[0], "repair-scope")
        self.p.update(g1_rounds=1, g2_repairs=2)
        self.fx.bind()
        label, (cmd,) = autopilot.plan(self.p, {})
        self.assertEqual(label, "park-l4")
        self.assertIn("G2 repair cap", cmd[-1])
        with patch.object(sys, "argv", cmd[1:]):
            self.assertEqual(ar.main(), 0)
        self.assertEqual(ar.get(ar.load_reg(), "case")["stage"], "PARKED_BLOCKED")

    def test_neither_kind_of_child_can_branch(self):
        self.p["gates"]["G1"] = "PASS"
        self.p["stage"] = "GATE2_VERIFY"
        for key in ("paper_parent", "l4_parent"):
            for registry in (True, False):
                with self.subTest(key=key, registry=registry):
                    self.p.pop("paper_parent", None)
                    self.p.pop("l4_parent", None)
                    candidate = dict(expected_level="L3", problem_statement="Paths")
                    (self.p if registry else candidate)[key] = "parent"
                    (self.d / "scout_candidate.json").write_text(json.dumps(candidate))
                    self.fx.bind()
                    if not flow.cached(self.p, "upgrade"):
                        self.review()
                    # Isolate the ancestry veto from unrelated parent-receipt checks.
                    with patch.object(flow, "eligible", return_value=True):
                        self.assertIsNone(flow.admit_extension(set()))
                    self.assertEqual(len(ar.load_reg()["projects"]), 1)

    def test_explicit_general_obligations_are_frozen_and_exhaustive(self):
        candidate = dict(expected_level="L3", problem_statement="Check both cases",
                         registered_obligations=["All finite paths", "All finite stars"])
        (self.d / "scout_candidate.json").write_text(json.dumps(candidate))
        self.fx.bind()
        self.review()
        self.assertEqual(flow.scope_state(self.p), "UNCLEAR")
        (self.d / "l4_evidence.md").write_text("Independent clarification")
        self.review(scope_checks=[self.row, dict(self.row, obligation="All finite stars",
                                                  evidence="Star case settled by proposition three.")])
        self.assertTrue(flow.scope_ok(self.p))
        self.p["registered_obligations"] = ["One additional case"]
        self.fx.bind()
        self.assertEqual(flow.scope_state(self.p), "PENDING")
        self.review(scope_checks=[self.row, dict(self.row, obligation="All finite stars")])
        self.assertFalse(flow.scope_ok(self.p))
        self.p["registered_obligations"] = "not a list"
        self.fx.bind()
        self.review()
        self.assertEqual(flow.scope_state(self.p), "UNCLEAR")

    def test_l5_requires_distinct_benchmark(self):
        self.p["stage"] = "SCOUT"
        (self.d/"scout_candidate.json").write_text(json.dumps(
            dict(expected_level="L5", problem_statement=fixtures.valid_card()["claim"])))
        self.fx.bind()
        case = dict(recommended=True, venue="Acta Mathematica", year=2025, doi="10.0000/apex",
                    location="Theorem 7, page 16", comparison="Their result needs symmetry throughout.",
                    breakthrough="Unifies several independent conjectures on arbitrary trees.")
        with patch.object(ar.literature_review, "status", return_value="RELEVANT"):
            for idx, (changes, level) in enumerate([
                ({}, "L4"), (dict(l5_case=dict(case, doi="10.0000/tree1")), "L4"),
                (dict(l5_case=case), "L5"), (dict(l4_recommended=False, l5_case=case), "L3")]):
                (self.d/"l4_evidence.md").write_text(str(idx))
                self.fx.respond("topic", **changes)
                self.assertEqual(flow.track(self.p), level)

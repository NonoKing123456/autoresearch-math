"""Regression for remaining_gap in a separately registered paper."""
import json
import unittest
from unittest.mock import patch
if __package__:
    from . import test_repair_tier as fx
else:
    import test_repair_tier as fx

flow, ar = fx.flow, fx.ar

class BranchGap(unittest.TestCase):
    def setUp(self):
        f = self.f = fx.TierRepair()
        f.setUp()
        self.addCleanup(f.doCleanups)
        f.p["paper_parent"] = "paths-and-stars"
        (f.d/"scout_candidate.json").write_text(json.dumps(dict(expected_level="L3",
            problem_statement="Cover paths", paper_parent="paths-and-stars", paper_claims=["All finite paths"])))
        gap = "The parent problem still includes all finite stars."
        f.fx.weight["progress"] = dict(kind="NONE",delta="",evidence="",check="No change",
                                        remaining_gap=gap,next_test="",falsifier="")
        f.fx.bind()
        self.ref = dict(quote=gap, applies_to="PARENT_ONLY", reason="The proposition proves paths only. Stars are outside the registered claim.",proof_quote="Result on paths.")

    def test_preserve_prior_and_repeat_review(self):
        f = self.f
        with patch.object(flow, "_branch_gap", return_value=None):
            f.review()
            self.assertFalse(flow.scope_ok(f.p))
            old = flow.inputs(f.p,"upgrade")[0]/"review.json"
            saved = old.read_bytes()
        self.assertEqual(flow.scope_state(f.p), "PENDING")
        f.review(gap_review=self.ref)
        self.assertTrue(flow.scope_ok(f.p))
        self.assertEqual(old.read_bytes(), saved)
        self.assertNotEqual(old.parent,flow.inputs(f.p,"upgrade")[0])
        self.assertEqual(f.p["gates"]["G1"],"PENDING")

    def test_unresolved_contradiction(self):
        f = self.f
        f.review(gap_review=dict(self.ref,applies_to="REGISTERED_OR_BOTH"))
        self.assertFalse(flow.scope_ok(f.p))
        base = flow.inputs(f.p, "upgrade")[0]
        card = ar.read_json(base/"review.json")["card"]
        for correction in ({'applies_to':'UNCLEAR'}, {'quote':'other gap'}, {'reason':self.ref["quote"]},
                           {'proof_quote':'All stars have been proved.'}, {'reason':'ok'}):
            self.assertEqual(flow._coverage(dict(card,gap_review=dict(self.ref,**correction)),base),"UNCLEAR")
        for status in ('MISSING','UNCLEAR'):
            self.assertNotEqual(flow._coverage(dict(card,gap_review=self.ref,scope_checks=[dict(f.row,status=status)]),base),'FULL')

    def test_mismatched_or_missing_parent(self):
        for parent in ('different',None):
            self.f.p["paper_parent"]=parent
            self.assertIsNone(flow._branch_gap(self.f.p))
            self.assertNotIn('gap_review', flow.schema(self.f.p,'x','upgrade')['properties'])

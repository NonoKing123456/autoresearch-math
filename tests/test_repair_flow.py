"""Synthetic paper routing and G1 repair controls, on disposable registries only."""
import json
import sys
from pathlib import Path
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "autoresearch"))
import ar
import autopilot
import l4_flow
import paper_flow as flow
import progress_review

if __package__:
    from . import test_l4_flow as routing
    from .test_paper_review import CLAIM, GAP, NOTE, TARGET, answer
else:
    import test_l4_flow as routing
    from test_paper_review import CLAIM, GAP, NOTE, TARGET, answer


class RepairFlow(unittest.TestCase):
    def setUp(self):
        t = self.t = routing.Routing()
        self.addCleanup(t.doCleanups)
        t.setUp()
        (ar.AR / "require_paper_flow").touch()
        self.p = t.p
        self.d = t.d
        self.p["g1_rounds"] = 1
        self.candidate = dict(expected_level="L3", problem_statement=TARGET)
        (t.d / "PROOF_NOTE.md").write_text(CLAIM + " " + NOTE)
        t.rep.update(status="PARTIAL", main_claims=[CLAIM], open_gaps=[GAP])
        self.bind()

    def bind(self, limit=3):
        (self.d / "scout_candidate.json").write_text(json.dumps(self.candidate))
        self.t.bind()
        self.p["last_runs"]["prove"].update(status=self.t.rep["status"])
        ar.save_reg(dict(wip_limit=limit, projects=[self.p]))

    def review(self, verdict="ADMIT"):
        def reply(pid, kind, key, inputs):
            data = dict(answer(kind), project_id=pid, snapshot=key)
            if verdict == "WAIT":
                return dict(verdict="WAIT", **{k: data[k] for k in
                            ("project_id", "kind", "snapshot", "reason", "next_step")})
            return data

        with patch.object(flow.paper_review, "review", side_effect=reply) as worker:
            flow.run("case")
            worker.assert_called_once()
        self.p.update(ar.get(ar.load_reg(), "case"))

    def test_last_failed_attempt_yields_capped_slot_to_frozen_result(self):
        self.bind(limit=1)
        self.review()
        self.assertIsNone(flow.admit(set()))
        self.t.rep.update(status="FAILED", main_claims=[])
        self.p["g1_rounds"] = 8
        self.bind(limit=1)
        self.assertIsNone(flow.admit({"case"}))
        child = flow.admit(set())
        self.assertIsNotNone(child)
        reg = ar.load_reg()
        self.assertEqual(ar.get(reg, "case")["stage"], "RESERVE")
        self.assertEqual(set(ar.get(reg, child)["gates"].values()), {"PENDING"})
        self.assertEqual(ar.read_json(ar.rundir(child) / "paper_source/inputs/prove_report.json")["status"],
                         "PARTIAL")

    def test_cross_route_grandchild_blocked_before_review_and_registration(self):
        self.candidate.update(l4_parent="ancestor")
        self.bind()
        self.assertFalse(flow.needs(self.p, "partial"))
        self.candidate.pop("l4_parent")
        self.bind()
        self.review()
        self.p["l4_parent"] = "ancestor"
        self.bind()
        self.assertIsNone(flow.admit(set()))

    def test_duplicate_scope_blocked_but_nonidentical_l4_child_allowed(self):
        self.review()
        reg = ar.load_reg()
        reg["projects"].append(dict(id="other", stage="SCOUT"))
        ar.save_reg(reg)
        ar.rundir("other").mkdir()
        path = ar.rundir("other") / "scout_candidate.json"
        statement = answer("partial")["statement"].replace(" ", "  ")
        path.write_text(json.dumps(dict(l4_parent="case", problem_statement=statement)))
        self.assertIsNone(flow.admit(set()))
        self.assertEqual(len(ar.load_reg()["projects"]), 2)
        path.write_text(json.dumps(dict(l4_parent="case", problem_statement="Different target.")))
        self.assertIsNotNone(flow.admit(set()))

    def test_unavailable_review_lane_does_not_fill_wip(self):
        self.review()
        reg = ar.load_reg()
        reg["wip_limit"] = 2
        role, model = next(iter(ar.review_seats.MODELS.items()))
        reg["projects"].append(dict(id="waiting", stage="GATE2_VERIFY",
                                    review_wait=dict(role=role, model=model)))
        ar.save_reg(reg)
        self.assertIsNotNone(flow.admit(set()))
        self.assertEqual(ar.get(ar.load_reg(), "case")["stage"], "GATE1_MVP")

    def test_weight_only_change_reuses_wait_without_resigning(self):
        self.review("WAIT")
        record, = self.p["paper_decisions"]
        self.t.weight.update(confidence="MEDIUM")
        self.bind()
        self.assertNotEqual(record["snapshot"], flow.snapshot(self.p, "partial")[0])
        self.assertFalse(flow.needs(self.p, "partial"))
        self.assertEqual(flow.status(self.p)["paper"], "WAIT")
        (self.d / "PROOF_NOTE.md").write_text(CLAIM + " " + NOTE + " Additional evidence.")
        self.bind()
        self.assertTrue(flow.needs(self.p, "partial"))

    def test_first_obligation_may_be_selected_but_not_a_truncated_sentence(self):
        data = dict(answer("partial"), project_id="case", statement=CLAIM)
        for extra, allowed in [(" Determine the weighted case too.", True),
                               (" for every weighted cycle too.", False)]:
            self.candidate["problem_statement"] = (CLAIM if allowed else CLAIM[:-1]) + extra
            self.bind()
            key, entries = flow.snapshot(self.p, "partial")
            folder = ar.AR / key
            flow.write_files(folder, entries)
            args = ("case", "partial", key, folder, dict(data, snapshot=key))
            if allowed:
                self.assertEqual(flow.paper_review.validate(*args), "ADMIT")
            else:
                with self.assertRaisesRegex(ValueError, "partial cannot"):
                    flow.paper_review.validate(*args)

    def test_narrower_l3_preserved_without_rewriting_proved_report(self):
        self.t.rep.update(status="PROVED", open_gaps=[])
        self.p.update(g1_rounds=8)
        self.bind(limit=1)
        self.t.respond(registered_scope="NARROWER", scope_checks=[
            dict(obligation=GAP, status="MISSING", evidence="Only the unweighted case is covered.")])
        self.assertEqual(l4_flow.scope_state(self.p), "NARROWER")
        self.assertEqual(autopilot.plan(self.p, {}, preview=True)[0], "paper-review")
        self.review()
        self.assertEqual(self.p["gates"]["G1"], "PENDING")
        child = flow.admit(set())
        self.assertIsNotNone(child)
        root = ar.rundir(child) / "paper_source/inputs"
        self.assertEqual(ar.read_json(root / "prove_report.json"), self.t.rep)
        self.assertEqual(json.loads((root / "scope_gaps.json").read_bytes()), [GAP])

    def test_scope_stops_and_repair_receipt_is_distinct(self):
        self.t.rep.update(status="PROVED", open_gaps=[])
        self.t.weight.update(progress=dict(kind="NONE", delta="", evidence="", check="No change.",
                             remaining_gap=GAP, next_test="Check a 3-cycle.", falsifier="Test fails."))
        for repair in (0, 1):
            self.p["g2_repairs"] = repair
            self.bind()
            self.p["last_runs"]["prove"]["run_id"] = f"attempt-{repair}"
            for _ in range(2):
                progress_review.on_weigh(ar, self.p, self.t.weight)
            self.assertEqual(self.p["g1_stall"], 1 + repair)
        self.assertEqual([r["round"] for r in self.p["progress_reviews"]], [1, 2])
        self.assertIn("stalls", ar.proof_stop(self.p))
        self.assertEqual(self.p["g1_rounds"], 1)
        self.t.weight["progress"].update(next_test="", falsifier="")
        self.p["g1_rounds"] = 2
        self.p["g1_stall"] = 0
        self.bind()
        progress_review.on_weigh(ar, self.p, self.t.weight)
        self.assertIn("falsifiable", ar.proof_stop(self.p))


if __name__ == "__main__":
    unittest.main()

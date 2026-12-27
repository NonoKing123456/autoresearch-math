"""Offline checks for the opt-in, independent G1 proof budget."""
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "autoresearch"))
import ar
import lineage
import progress_review as progress


class ProgressReviewTests(unittest.TestCase):
    def setUp(self):
        root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.enterContext(patch.multiple(ar, AR=root, ROOT=root.parent, RUNS=root/"runs"))
        self.enabled = root/"require_paper_flow"
        self.enabled.touch()
        self.p = dict(id="case", stage="GATE1_MVP", gates={"G0": "PASS"}, track="high",
                      last_runs={}, g1_rounds=0, g1_stall=0)
        self.d = ar.rundir("case")
        self.d.mkdir(parents=True)
        self.p["evidence_versions"] = {"G0": lineage.fingerprint(lineage.baseline(ar, self.p, "G0"))}
        self.weight = dict(project_id="case", verdict="EXTEND", projected_level_as_is="L2",
                           projected_venue_as_is="Journal", gaps_to_L3=["General n remains."],
                           next_target="Prove the result for odd n.", confidence="HIGH",
                           comparable_l3_papers=[])
        self.change = dict(kind="THEOREM", delta="The sum is even when n=2.",
                           evidence="For n=2 the sum is 2+4=6.",
                           check="Both summands are even and the sum is 6.",
                           remaining_gap="Parity when n is odd.",
                           next_test="Compute the sum for n=3.",
                           falsifier="An odd sum for n=3 refutes the conjecture.")

    def proof(self, text, status="PARTIAL"):
        self.p["g1_rounds"] += 1
        (self.d/"PROOF_NOTE.md").write_text(text)
        path = self.d/"prove_report.json"
        path.write_text(json.dumps(dict(status=status, genuinely_new_idea=True)))
        self.p["last_runs"]["prove"] = dict(
            run_id=str(self.p["g1_rounds"]), status=status, report_digest=lineage.digest(path),
            inputs=lineage.inputs(ar, self.p, "prove"), proof=lineage.proof(ar, self.p))

    def weigh(self, change=None, **fields):
        data = dict(self.weight, **fields)
        if change is not None:
            data["progress"] = change
        self.assertEqual(ar.evidence.report_errors(ar, "case", "weigh", data), [])
        progress.on_weigh(ar, self.p, data)
        self.p["last_runs"]["weigh"] = dict(verdict=data["verdict"], next_target=data["next_target"],
                                            level_as_is=data["projected_level_as_is"])

    def ingest(self, role, data):
        path = self.d/ar.ROLES[role]["out"]
        path.write_text(json.dumps(data))
        self.assertFalse(ar.evidence.report_errors(ar, "case", role, data))
        ar.ingest({}, self.p, role, data, path)
        self.p["last_runs"][role].update(
            run_id=f"{role}{self.p['g1_rounds']}", report_digest=lineage.digest(path),
            inputs=lineage.inputs(ar, self.p, role), proof=lineage.proof(ar, self.p))

    def submit_proof(self, done=False):
        claim = "2+4=6."
        (self.d/"PROOF_NOTE.md").write_text(claim + " By addition.")
        self.ingest("prove", dict(project_id="case", status="PROVED" if done else "PARTIAL",
                    proof_note_path="PROOF_NOTE.md", main_claims=[claim], genuinely_new_idea=True,
                    open_gaps=[] if done else ["Parity for odd n."], dependencies=[], suggested_checks=[]))

    def test_ingest_preserves_streak_until_independent_review(self):
        weight = dict(self.weight, progress=dict(self.change, kind="NONE", delta="", evidence=""))
        for number in (1, 2):
            self.submit_proof()
            self.assertEqual(self.p["g1_stall"], number - 1)
            self.assertTrue(ar.suggest(self.p).startswith("ar.py run case weigh"))
            self.assertTrue(ar._preflight({}, self.p, "prove"))
            self.ingest("weigh", weight)
            self.assertEqual(self.p["g1_stall"], number)
            self.assertEqual(bool(ar.proof_stop(self.p)), number == 2)
            self.assertEqual(bool(ar._preflight({}, self.p, "prove")), number == 2)
        self.assertEqual(self.p["g1_rounds"], 2)
        self.p["title_short"] = "Independent budget check"
        for role in ("prove", "weigh"):
            self.assertIn(self.change["next_test"], ar.build_task(self.p, role))
        self.assertNotIn("accept_level", self.p)

    def test_missing_weigh_or_failed_run_does_not_consume_another_round(self):
        self.submit_proof()
        self.p["last_runs"]["weigh"] = dict(failed=True, ts=ar.now())
        self.assertTrue(ar.suggest(self.p).startswith("ar.py run case weigh"))
        self.assertTrue(ar._preflight({}, self.p, "prove"))
        self.assertFalse(ar._preflight({}, self.p, "weigh"))
        self.assertEqual(self.p["g1_stall"], 0)

    def test_no_retroactive_charges_or_invalid_block_on_completed_proof(self):
        self.submit_proof()
        self.ingest("weigh", dict(self.weight, progress=dict(self.change, kind="NONE")))
        self.submit_proof(done=True)
        self.ingest("weigh", dict(self.weight, projected_level_as_is="L3", verdict="L3_READY",
                                  next_target="", comparable_l3_papers=["Paper 10.0000/sample"], gaps_to_L3=[]))
        self.assertEqual(self.p["g1_stall"], 1)
        self.assertEqual(ar.suggest(self.p), "ar.py advance case")
        self.assertTrue(all(ok for ok, _ in ar.requirements(self.p, "G1")))

    def test_current_recheck_overrides_only_that_round(self):
        self.p["g1_stall"] = 1
        self.submit_proof()
        positive = dict(self.weight, progress=dict(self.change, evidence="2+4=6."))
        self.ingest("weigh", positive)
        self.assertEqual(self.p["g1_stall"], 0)
        negative = dict(self.weight, progress=dict(self.change, kind="NONE", next_test="", falsifier=""),
                        verdict="BANK_AS_LOWER", next_target="")
        self.ingest("weigh", negative)
        self.assertEqual(len(self.p["progress_reviews"]), 1)
        self.assertEqual(self.p["progress_reviews"][0]["report"], lineage.fingerprint(negative))
        self.assertTrue(ar._preflight({}, self.p, "prove"))
        self.assertEqual(self.p["g1_stall"], 2)
        self.ingest("weigh", positive)
        self.assertFalse(ar._preflight({}, self.p, "prove"))
        self.assertEqual(self.p["g1_stall"], 0)

    def test_no_target_beats_attached_test_and_legacy_is_not_backcharged(self):
        self.submit_proof()
        self.ingest("weigh", dict(self.weight, progress=dict(self.change, kind="NONE"),
                                  projected_level_as_is="L0", verdict="BANK_AS_LOWER", next_target=""))
        self.assertIn("BANK_AS_LOWER", ar.proof_stop(self.p))
        self.assertTrue(ar._preflight({}, self.p, "prove"))
        self.ingest("weigh", self.weight)
        self.assertTrue(ar.suggest(self.p).startswith("ar.py run case weigh"))
        self.assertEqual(self.p["g1_stall"], 0)
        self.assertTrue(ar._preflight({}, self.p, "prove"))  # new weigh without any test
        self.p.pop("progress_reviews")
        self.p["last_runs"]["prove"].pop("progress_required")
        self.p["g1_stall"] = 0  # historical registry
        self.assertFalse(ar._preflight({}, self.p, "prove"))
        self.assertEqual(self.p["g1_stall"], 0)

    def test_revision_tags_and_empty_attestations_do_not_earn_credit(self):
        for n in (1, 2, 3):
            statement = f"Version {n}. 2+4=6."
            self.proof(statement)
            self.weigh(dict(self.change, delta=f"2+4=6. v{n}", evidence=statement))
            self.assertEqual(self.p["g1_stall"], n - 1)
        self.proof("A different result.")
        self.weigh(dict(self.change, evidence="A different result.", check="ok"))
        self.assertFalse(self.p["progress_reviews"][-1]["credited"])

    def test_no_self_credit_or_double_count_on_retry(self):
        self.proof("No proof yet.")
        self.weigh(dict(self.change, kind="NONE", delta="", evidence=""))
        self.weigh(dict(self.change, kind="NONE", delta="", evidence=""))
        self.assertEqual(self.p["g1_stall"], 1)
        self.assertFalse(progress.stop(self.p))
        self.proof("A new conjecture only.")
        self.weigh(self.change)  # cited evidence is absent
        self.assertEqual(self.p["g1_stall"], 2)
        self.assertIn("stalls", progress.stop(self.p))
        self.assertEqual(len(self.p["progress_reviews"]), 2)

    def test_credit_restarts_budget_then_repeats_fail(self):
        self.proof("No proof yet.")
        self.weigh()
        self.proof(self.change["evidence"])
        self.weigh(self.change)
        self.assertEqual(self.p["g1_stall"], 0)
        self.assertIn(self.change["next_test"], progress.context(self.p))
        self.proof("Added prose. " + self.change["evidence"])
        self.weigh(dict(self.change, kind="CORE_GAP", delta="Different label.",
                        evidence=self.change["evidence"].replace(" ", "  ")))
        self.assertEqual(self.p["g1_stall"], 1)
        self.proof("More prose. " + self.change["evidence"])
        self.weigh(dict(self.change, evidence="the sum is 2+4=6."))
        self.assertEqual(self.p["g1_stall"], 2)

    def test_no_credit_for_unchanged_note_or_missing_check(self):
        note = self.change["evidence"]
        self.proof(note)
        self.weigh(self.change)
        self.proof(note)
        self.weigh(dict(self.change, delta="Same mathematics.", evidence="2+4=6."))
        self.assertEqual(self.p["g1_stall"], 1)
        self.proof("For n=3 the sum is 12.")
        self.weigh(dict(self.change, evidence="For n=3 the sum is 12.", check="TBD"))
        self.assertEqual(self.p["g1_stall"], 2)

    def test_new_witness_and_closed_gap_have_independent_credit(self):
        for kind, statement, check in (
            ("COUNTEREXAMPLE", "The sum at n=1 is 3.", "3 is odd and 1 is an admissible index."),
            ("CORE_GAP", "For k even the sum is 3k.", "Pair the terms and sum k/2 pairs of weight 6."),
        ):
            self.proof(statement)
            self.weigh(dict(self.change, kind=kind, delta=statement, evidence=statement, check=check))
            self.assertTrue(self.p["progress_reviews"][-1]["credited"])
            self.assertEqual(self.p["g1_stall"], 0)

    def test_legacy_cubic_and_stale_weight(self):
        self.proof("Unproved estimate.")
        self.weigh(verdict="BANK_AS_LOWER", projected_level_as_is="L0", next_target="")
        self.p.pop("progress_reviews")  # pre-rollout registry
        self.assertIn("BANK_AS_LOWER", ar.proof_stop(self.p))
        self.enabled.unlink()
        self.assertFalse(ar.proof_stop(self.p))
        self.enabled.touch()
        self.p["last_runs"]["prove"]["ts"] = "2026-12-26T08:55:00Z"
        self.assertFalse(progress.stop(self.p))
        self.p["last_runs"]["prove"].update(status="PROVED", ts="")
        self.assertFalse(progress.stop(self.p))

    def test_no_test_or_disproof_condition_pauses_partial(self):
        self.proof(self.change["evidence"])
        self.weigh(dict(self.change, falsifier=""))
        self.assertTrue(progress.stop(self.p))
        self.assertNotIn("accept_level", self.p)
        self.assertEqual(self.p["gates"], {"G0": "PASS"})

    def test_disabled_or_stale_proof_is_ignored(self):
        self.proof(self.change["evidence"])
        self.enabled.unlink()
        self.weigh(self.change)
        self.assertNotIn("progress_reviews", self.p)
        self.enabled.touch()
        (self.d/"PROOF_NOTE.md").write_text("Unreviewed edit.")
        self.weigh(self.change)
        self.assertNotIn("progress_reviews", self.p)

    def test_new_fields_are_optional_as_a_group(self):
        self.assertEqual(ar.evidence.report_errors(ar, "case", "weigh", self.weight), [])
        incomplete = dict(self.weight, progress={"kind": "THEOREM"})
        self.assertTrue(ar.evidence.report_errors(ar, "case", "weigh", incomplete))


if __name__ == "__main__":
    unittest.main()

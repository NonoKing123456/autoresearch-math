"""Offline scheduler regressions. Synthetic records live only in temporary runs."""
import contextlib
import io
import json
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "autoresearch"))
import ar
import autodirector
import autopilot
import autoscout
import lineage


class AutoRoutingTests(unittest.TestCase):
    def setUp(self):
        base = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.enterContext(contextlib.redirect_stdout(io.StringIO()))
        self.enterContext(patch.multiple(ar, RUNS=base, REG=base/"registry.json", HIST=base/"history.jsonl"))
        self.enterContext(patch.object(autodirector, "HUMAN_TODO", base/"todo.md"))
        for key in ("STATE", "HOLD", "LOG", "LOCK", "RELOAD", "EXCL_FILE"):
            self.enterContext(patch.object(autopilot, key, base/key))
        self.d = base/"case"
        self.d.mkdir()
        self.scheduler = autopilot.Scheduler(SimpleNamespace(
            jobs=1, exclude="", max_launches=None, min_free_gb=0, forever=False, no_refill=True, poll=0.01))
        self.p = dict(id="case", stage="GATE1_MVP", gates={"G0": "PASS"}, track="high", max_rounds=2)
        self.p["evidence_versions"] = {"G0": lineage.fingerprint(lineage.baseline(ar, self.p, "G0"))}

    def fixture(self, role, data):
        path = self.d/ar.ROLES[role]["out"]
        data.update(project_id="case")
        path.write_text(json.dumps(data))
        self.assertFalse(ar.evidence.report_errors(ar, "case", role, data))
        ar.ingest({"projects": [self.p]}, self.p, role, data, path)
        self.p["last_runs"][role].update(run_id="fixture", report_digest=lineage.digest(path),
                                        inputs=lineage.inputs(ar, self.p, role), proof=lineage.proof(ar, self.p))

    def proof(self, proved=True):
        claim = "Every integer equals itself."
        (self.d/"PROOF_NOTE.md").write_text(claim + " By reflexivity of equality.")
        self.fixture("prove", dict(status="PROVED" if proved else "PARTIAL",
            proof_note_path="PROOF_NOTE.md", main_claims=[claim], genuinely_new_idea=False,
            open_gaps=[] if proved else ["Induction unresolved."], dependencies=[], suggested_checks=[]))

    def weigh(self, verdict="EXTEND", target="Prove 0+n=n for every integer n.", level="L2"):
        self.fixture("weigh", dict(verdict=verdict, projected_level_as_is=level,
            projected_venue_as_is="Journal", next_target=target, confidence="HIGH",
            gaps_to_L3=["Only a special case"], comparable_l3_papers=[]))

    def test_extend_reweigh_then_bank_without_editing_budget_or_proof(self):
        self.proof()
        self.weigh()
        label, chain = autopilot.plan(self.p, {})
        self.assertEqual((label, [cmd[4] for cmd in chain]), ("prove", ["prove", "weigh"]))
        self.proof()
        self.weigh()
        label, chain = autopilot.plan(self.p, {})
        self.assertEqual(label, "bank")
        self.assertEqual(len(chain), 1)
        self.assertEqual(chain[0][2:6], ["set", "case", "--accept-level", "L2"])
        self.assertNotIn("--max-rounds", chain[0])

    def test_empty_extension_and_inconsistent_tier_do_not_launch_proof_or_bank(self):
        self.proof()
        self.weigh()
        path = self.d/"weight_check.json"
        for fields in (dict(next_target=" "), dict(next_target="TBD"),
                       dict(verdict="BANK_AS_LOWER", projected_level_as_is="L4")):
            data = dict(json.loads(path.read_text()), **fields)
            self.assertTrue(ar.evidence.report_errors(ar, "case", "weigh", data))
            path.write_text(json.dumps(data))
            self.p["last_runs"]["weigh"]["report_digest"] = lineage.digest(path)
            self.assertEqual(autopilot.plan(self.p, {})[0], "weigh")

    def test_existing_acceptance_is_bound_to_the_actual_claim_and_target(self):
        self.proof()
        self.weigh()
        self.p["accept_level"] = "L2"  # legacy, no proof binding
        self.assertEqual(autopilot.plan(self.p, {})[0], "prove")
        self.assertFalse(all(ok for ok, _ in ar.requirements(self.p, "G1")))
        self.weigh(verdict="BANK_AS_LOWER")
        ar.REG.write_text(json.dumps({"projects": [self.p]}))
        argv = autopilot.plan(self.p, {})[1][0][1:]
        with patch.object(sys, "argv", argv):
            self.assertEqual(ar.main(), 0)
        self.p = ar.load_reg()["projects"][0]
        self.assertTrue(ar.current_bank(self.p))
        self.assertEqual(autopilot.plan(self.p, {})[0], "advance")
        self.assertFalse(ar.current_bank(dict(self.p, max_rounds=4)))
        self.weigh(target="A different problem")
        self.assertFalse(ar.current_bank(self.p))
        self.assertEqual(autopilot.plan(self.p, {})[0], "prove")
        ar.REG.write_text(json.dumps({"projects": [self.p]}))
        with patch.object(sys, "argv", argv), self.assertRaisesRegex(SystemExit, "evidence changed"):
            ar.main()

    def test_partial_and_stale_cannot_be_banked(self):
        self.p["max_rounds"] = 1
        self.proof(False)
        self.weigh()
        self.assertIsNone(autopilot.plan(self.p, {}))
        self.assertIsNone(autodirector.queued_command(self.p, ["run", "case", "prove"]))
        self.p["max_rounds"] = 2
        self.proof()
        self.weigh(verdict="BANK_AS_LOWER")
        self.assertEqual(autopilot.plan(self.p, {})[0], "bank")
        (self.d/"PROOF_NOTE.md").write_text("changed after weighing")
        self.assertIsNone(autopilot.plan(self.p, {}))
        self.assertFalse(autodirector.bank_supported(self.p, "L2"))

    def test_stall_stops_standard_and_high_with_budget_left(self):
        self.p.update(g1_stall=2, g1_failures=2, max_rounds=8)
        for track in ("standard", "high"):
            self.p.update(track=track)
            self.p["evidence_versions"]["G0"] = lineage.fingerprint(lineage.baseline(ar, self.p, "G0"))
            self.assertTrue(ar.suggest(self.p).startswith("G1 stop:"))
            self.assertIsNone(autopilot.plan(self.p, {}))
            self.assertIsNone(autodirector.queued_command(self.p, ["run", "case", "prove"]))

    def test_single_run_parks_speed_solution_and_refills_without_g0_pass(self):
        self.p.update(stage="SCOUT", gates={"G0": "PENDING"}, evidence_versions={})
        ar.REG.write_text(json.dumps({"projects": [self.p], "wip_limit": 1}))
        self.scheduler.args.no_refill = False
        with patch.object(autopilot, "external_busy", return_value=[]), \
             patch.object(ar, "suggest", side_effect=lambda p: "speed test solved" if p["stage"]=="SCOUT" else "-"), \
             patch.object(self.scheduler, "refill") as refill:
            self.assertEqual(self.scheduler.run(), 0)
        p = ar.load_reg()["projects"][0]
        self.assertEqual(p["stage"], "PARKED_BLOCKED")
        self.assertEqual(p["gates"]["G0"], "PENDING")
        self.assertEqual(autoscout.need_slots(refill.call_args.args[0]), 1)
        self.assertIn("case", autodirector.HUMAN_TODO.read_text())
        self.assertNotIn("case", json.loads(autopilot.HOLD.read_text()))

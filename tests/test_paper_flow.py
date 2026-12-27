"""Offline registry and snapshot replays for independent paper projects."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from autoresearch import ar, lineage, paper_flow as flow

if __package__:
    from .test_paper_review import CLAIM, GAP, NOTE, PID, TARGET, answer
else:
    from test_paper_review import CLAIM, GAP, NOTE, PID, TARGET, answer


class PaperFlowTests(unittest.TestCase):
    def setUp(self):
        root = Path(self.enterContext(TemporaryDirectory()))
        self.enterContext(patch.multiple(ar, ROOT=root, AR=root, RUNS=root / "runs",
                                         HIST=root / "history.jsonl", REG=root / "registry.json"))
        (root / "require_paper_flow").touch()
        self.d = ar.rundir(PID)
        self.d.mkdir(parents=True)
        self.enterContext(patch.object(flow.validation, "eligible",
                                       side_effect=lambda p: p["stage"] == "PARKED_BLOCKED"))
        self.enterContext(patch.object(flow.validation, "state", return_value="VALIDATED"))
        self.review = self.enterContext(patch.object(flow.paper_review, "review", side_effect=self.respond))

    def respond(self, pid, kind, key, inputs):
        self.assertEqual(inputs, self.d / "paper_candidates" / key / "inputs")
        return dict(answer(kind), project_id=pid, snapshot=key)

    def seed(self, kind):
        partial = kind == "partial"
        p = dict(id=PID, title_short="Cycles", domain="graphs", track="high",
                 stage="GATE1_MVP" if partial else "PARKED_BLOCKED",
                 gates=dict.fromkeys(ar.GATES, "PENDING"), last_runs={})
        (self.d / "scout_candidate.json").write_text(json.dumps(
            dict(problem_statement=TARGET if partial else CLAIM)))
        # Leave evidence for both routes on disk to catch cross-contamination.
        for route, (name, note, status, _) in flow.paper_review.ROUTES.items():
            path = self.d / note
            path.parent.mkdir(exist_ok=True)
            path.write_text(NOTE)
            report = dict(project_id=PID, status=status, proof_note_path=note, main_claims=[CLAIM],
                          open_gaps=[GAP] if route == "partial" else [], dependencies=[],
                          genuinely_new_idea=True, suggested_checks=[])
            (self.d / name).write_text(json.dumps(report))
        (self.d / "speed_validation.json").write_text('{"verdict":"VALIDATED"}')
        (self.d / "prove_work").mkdir()
        (self.d / "prove_work/check.py").write_text("assert True")
        weight = dict(project_id=PID, verdict="L3_READY", projected_level_as_is="L3",
                      projected_venue_as_is="Journal", gaps_to_L3=[], next_target="",
                      comparable_l3_papers=["10.1234/synthetic"], confidence="HIGH")
        (self.d / "weight_check.json").write_text(json.dumps(weight))
        if partial:
            p["gates"]["G0"] = "PASS"
            p["evidence_versions"] = {"G0": lineage.fingerprint(lineage.baseline(ar, p, "G0"))}
            for role in ("prove", "weigh"):
                path = self.d / ar.ROLES[role]["out"]
                p["last_runs"][role] = dict(run_id=role, inputs=lineage.inputs(ar, p, role),
                                            proof=lineage.proof(ar, p), report_digest=lineage.digest(path))
        ar.REG.write_text(json.dumps(dict(projects=[p], wip_limit=3)))
        return p

    def reviewed(self, kind):
        original = self.seed(kind)
        flow.run(PID)
        flow.run(PID)
        self.review.assert_called_once()
        parent = ar.get(ar.load_reg(), PID)
        record, = parent["paper_decisions"]
        self.assertEqual(parent, dict(original, paper_decisions=[record]))
        self.assertEqual((record["kind"], record["verdict"]), (kind, "ADMIT"))
        root = flow.frozen(parent, record["snapshot"])
        entries = flow.validation.files(root / "inputs")
        self.assertEqual(flow.fingerprint(entries), record["snapshot"])
        for name in ("prove_report.json", "PROOF_NOTE.md", "prove_work/check.py", "weight_check.json"):
            self.assertEqual(name in entries, kind == "partial", name)
        for name in ("speedtest_report.json", "speedtest_work/NOTE.md", "speed_validation.json"):
            self.assertEqual(name in entries, kind == "speed", name)
        return parent, root

    def assert_admission(self, parent, root):
        self.assertIsNone(flow.admit({PID}))
        child_id = flow.admit(set())
        self.assertIsNotNone(child_id)
        reg = ar.load_reg()
        self.assertEqual(ar.get(reg, PID), dict(parent, paper_child=child_id))
        child = ar.get(reg, child_id)
        self.assertEqual(child["paper_parent"], PID)
        self.assertEqual(child["stage"], "SCOUT")
        self.assertEqual(child["gates"], dict.fromkeys(ar.GATES, "PENDING"))
        self.assertFalse(child.get("last_runs"))
        self.assertFalse(child.get("evidence_versions"))
        d = ar.rundir(child_id)
        self.assertEqual(flow.validation.files(d / "paper_source"), flow.validation.files(root))
        self.assertFalse((d / "prove_report.json").exists())
        self.assertFalse((d / "speedtest_report.json").exists())
        self.assertTrue(flow.child_ok(child, dict(status="PROVED", main_claims=[CLAIM])))
        self.assertFalse(flow.child_ok(child, dict(status="PROVED", main_claims=["Other"])))
        flow.run(PID)
        self.review.assert_called_once()
        self.assertIsNone(flow.admit(set()))
        self.assertEqual(ar.load_reg(), reg)
        return child

    def test_partial_remains_frozen_while_parent_continues(self):
        parent, root = self.reviewed("partial")
        (self.d / "PROOF_NOTE.md").write_text("Work on weighted cycles continues.")
        child = self.assert_admission(parent, root)
        note = ar.rundir(child["id"]) / "paper_source/inputs/PROOF_NOTE.md"
        self.assertEqual(note.read_text(), NOTE)
        note.write_text("Different proof")
        self.assertFalse(flow.child_ok(child))
        self.assertEqual((root / "inputs/PROOF_NOTE.md").read_text(), NOTE)

    def test_speed_requires_current_snapshot_and_no_recursive_review(self):
        parent, root = self.reviewed("speed")
        note = self.d / "speedtest_work/NOTE.md"
        note.write_text("Changed after review.")
        self.assertIsNone(flow.admit(set()))
        self.assertEqual(ar.load_reg()["projects"], [parent])
        note.write_text(NOTE)
        child = self.assert_admission(parent, root)
        reg = ar.load_reg()
        ar.get(reg, child["id"])["stage"] = "PARKED_BLOCKED"
        ar.save_reg(reg)
        flow.run(child["id"])
        self.review.assert_called_once()
        self.assertIsNone(flow.admit(set()))

    def test_stale_delivery_discarded(self):
        parent = self.seed("speed")

        def change_during_review(*args):
            (self.d / "speedtest_work/NOTE.md").write_text("Updated in parallel.")
            return self.respond(*args)

        self.review.side_effect = change_during_review
        flow.run(PID)
        self.review.assert_called_once()
        self.assertEqual(ar.load_reg()["projects"], [parent])
        self.assertIsNone(flow.admit(set()))
        self.assertFalse(list(self.d.glob("paper_candidates/*/decision.json")))

    def test_partial_rejects_changed_parent_scope(self):
        parent, _ = self.reviewed("partial")
        (self.d / "scout_candidate.json").write_text(json.dumps(dict(problem_statement="New target")))
        self.assertEqual(lineage.stale(ar, parent), "G0")
        self.assertIsNone(flow.admit(set()))
        self.assertEqual(ar.load_reg()["projects"], [parent])

    def test_wait_is_recorded_once_without_admission(self):
        self.seed("speed")

        def wait(*args):
            data = self.respond(*args)
            return dict(verdict="WAIT", **{k: data[k] for k in
                                          ("project_id", "kind", "snapshot", "reason", "next_step")})

        self.review.side_effect = wait
        flow.run(PID)
        flow.run(PID)
        self.review.assert_called_once()
        self.assertIsNone(flow.admit(set()))
        parent, = ar.load_reg()["projects"]
        self.assertEqual(flow.status(parent)["paper"], "WAIT")
        self.assertEqual(len(parent["paper_decisions"]), 1)

    def test_invalid_frozen_review_cannot_register(self):
        parent, root = self.reviewed("partial")
        for name in ("inputs/PROOF_NOTE.md", "decision.json"):
            path = root / name
            raw = path.read_bytes()
            path.write_bytes(raw + b" ")
            self.assertEqual(flow.status(parent)["paper"], "INVALID")
            self.assertIsNone(flow.admit(set()))
            saved, = ar.load_reg()["projects"]
            self.assertTrue(saved["paper_decisions"][0].pop("admission_error"))
            self.assertEqual(saved, parent)
            path.write_bytes(raw)

    def test_full_wip_respects_busy_seats(self):
        self.reviewed("speed")
        reg = ar.load_reg()
        reg["wip_limit"] = 1
        reg["projects"].append(dict(id="busy", stage="SCOUT", gates=dict.fromkeys(ar.GATES, "PENDING")))
        ar.save_reg(reg)
        for label in ("busy", "_dir_busy", "_review_busy", "director-busy", "coldaudit-busy"):
            with self.subTest(label=label):
                self.assertIsNone(flow.admit({label}))
                self.assertEqual(ar.load_reg(), reg)
        self.assertIsNotNone(flow.admit(set()))
        self.assertNotIn(ar.get(ar.load_reg(), "busy")["stage"], ar.WIP)


    def test_resealed_parent_does_not_reuse_previous_scope(self):
        self.reviewed("partial")
        reg = ar.load_reg()
        p = ar.get(reg, PID)
        (self.d / "scout_candidate.json").write_text(json.dumps(dict(problem_statement="Changed target")))
        p["evidence_versions"]["G0"] = lineage.fingerprint(lineage.baseline(ar, p, "G0"))
        ar.save_reg(reg)
        self.assertIsNone(flow.admit(set()))
        self.assertIsNone(flow.approved(p))

    def test_capped_parent_can_yield_a_single_slot(self):
        self.reviewed("partial")
        reg = ar.load_reg()
        reg["wip_limit"] = 1
        p = ar.get(reg, PID)
        p["g1_rounds"] = 8
        p["last_runs"]["prove"]["status"] = "PARTIAL"
        ar.save_reg(reg)
        self.assertIsNotNone(flow.admit(set()))
        self.assertEqual(ar.get(ar.load_reg(), PID)["stage"], "RESERVE")


if __name__ == "__main__":
    unittest.main()

"""A finished draft can lose review validity after its slot was refilled."""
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
import lineage


class ReopenTests(unittest.TestCase):
    def setUp(self):
        tmp = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.enterContext(patch.multiple(ar, RUNS=tmp / "runs", REG=tmp / "registry.json",
                                         HIST=tmp / "history.jsonl"))
        self.enterContext(contextlib.redirect_stdout(io.StringIO()))
        ar.rundir("old").mkdir(parents=True)
        self.args = SimpleNamespace(id="old", reason=None)

    def seed(self, stage="READY_FOR_AUTHOR", *, stale=True, full=True):
        p = dict(id="old", title_short="Old draft", stage=stage, track="high",
                 gates=dict.fromkeys(ar.GATES, "PASS"))
        # The synthetic high-track draft starts with an intact second review.
        (ar.rundir("old") / "redteam_b.json").write_text(json.dumps({"verdict": "PASS"}))
        from fixture_runs import bind
        bind(ar, p, "G1", "G2", "G3")
        p["evidence_versions"] = {
            gate: lineage.fingerprint(lineage.baseline(ar, p, gate)) for gate in ar.GATES[:-1]
        }
        if stale:
            p["evidence_versions"]["G0"] = "replaced"
        other = dict(id="active", stage="SCOUT" if full else "RESERVE")
        ar.REG.write_text(json.dumps(dict(projects=[p, other], wip_limit=1)))
        return p

    def project(self):
        reg = ar.load_reg()
        self.assertLessEqual(sum(q["stage"] in ar.WIP for q in reg["projects"]), reg["wip_limit"])
        return ar.get(reg, "old")

    def test_stale_draft_yields_to_current_project_then_reenters(self):
        self.seed()
        self.assertEqual(ar.cmd_advance(self.args), 1)
        p = self.project()
        self.assertEqual(p["stage"], "RESERVE")
        self.assertIn("promote old", p["next_action"])
        self.assertEqual(set(p["gates"].values()), {"PENDING"})
        self.assertEqual(p["evidence_versions"], {})
        reg = ar.load_reg()
        ar.get(reg, "active")["stage"] = "PARKED_BLOCKED"
        ar.save_reg(reg)
        self.assertEqual(ar.cmd_promote(self.args), 0)
        self.assertEqual(self.project()["stage"], "SCOUT")

    def test_stale_promotion_checks_capacity_before_mutating_stage(self):
        for stage in ("RESERVE", "PARKED_BLOCKED"):
            for stale in (True, False):
                with self.subTest(stage=stage, stale=stale):
                    before = self.seed(stage, stale=stale)
                    self.assertEqual(ar.cmd_promote(self.args), 1)
                    self.assertEqual(self.project(), before)
                    self.seed(stage, stale=stale, full=False)
                    self.assertEqual(ar.cmd_promote(self.args), 0)
                    after = self.project()
                    self.assertEqual(after["stage"], "SCOUT" if stale else "GATE4_DRAFT")
                    self.assertEqual(after["gates"]["G4"], "PENDING")
                    last = json.loads(ar.HIST.read_text().splitlines()[-1])
                    self.assertEqual(last["frm"], stage)

    def test_failed_rebuild_retracts_author_status(self):
        self.seed(stale=False)
        with patch.object(ar, "requirements", return_value=[(False, "archive changed")]):
            self.assertEqual(ar.cmd_advance(self.args), 1)
        p = self.project()
        self.assertEqual(p["stage"], "RESERVE")
        self.assertEqual(ar.current_gate(p), "G4")

    def test_negative_recheck_while_full(self):
        self.seed(stale=False)
        args = SimpleNamespace(id="old", check="G2A", result="FAIL", by="reviewer",
                               cmd=[], note="Changed evidence")
        self.assertEqual(ar.cmd_attest(args), 0)
        p = self.project()
        self.assertEqual(p["stage"], "RESERVE")
        self.assertEqual(ar.current_gate(p), "G2")
        self.assertTrue(p["verification_disputed"])

    def test_in_place_reopen_consumes_no_extra_slot(self):
        for stage in ("READY_FOR_AUTHOR", "GATE4_DRAFT"):
            with self.subTest(stage=stage):
                self.seed(stage, full=False)
                self.assertEqual(ar.cmd_advance(self.args), 1)
                self.assertEqual(self.project()["stage"], "SCOUT")

    def test_branch_search_cannot_clear_parents_gate(self):
        p = self.seed("SCOUT", full=False)
        p["gates"] = dict.fromkeys(ar.GATES, "PENDING")
        d = ar.rundir("old")
        (d / "CONTINUATION.md").write_text("Try a strict special case.")
        (d / "precedent_query.txt").write_text("original problem")
        (d / "followup_query.txt").write_text("special case")
        report = dict(project_id="old", query="special case",
                      crossref=dict(status="ok", items=[dict(title="Related article")]),
                      open_problems_nla=dict(status="ok"))
        (d / "precedent_report.json").write_text(json.dumps(report))
        self.assertFalse(ar.requirements(p, "G0")[0][0])
        self.assertIn("precedent", ar.suggest(p))
        for role in ("prove", "speedtest", "weigh", "scope"):
            self.assertIn("controls the scope", ar.build_task(p, role))
        report["query"] = "original problem"
        (d / "precedent_report.json").write_text(json.dumps(report))
        self.assertTrue(ar.requirements(p, "G0")[0][0])
        old = lineage.inputs(ar, p, "speedtest")
        (d / "followup_query.txt").write_text("different case")
        self.assertNotEqual(old, lineage.inputs(ar, p, "speedtest"))

    def test_continuation_is_optional_unreviewed_input(self):
        p = self.seed("SCOUT")
        for role in ("speedtest", "prove", "weigh"):
            self.assertNotIn("CONTINUATION.md", ar.build_task(p, role))
        (ar.rundir("old") / "CONTINUATION.md").write_text("Proposed next theorem.")
        for role in ("speedtest", "prove", "weigh"):
            prompt = ar.build_task(p, role)
            self.assertIn("CONTINUATION.md", prompt)
            self.assertIn("unreviewed", prompt)
        self.assertNotIn("CONTINUATION.md", ar.build_task(p, "redteam"))

    def test_continuation_binds_g0_and_worker_inputs_without_changing_legacy_seals(self):
        p = self.seed(stale=False)
        d = ar.rundir("old")
        old = ["high", "Old draft", None, None, [], None, None, None, None]
        self.assertEqual(lineage.baseline(ar, p, "G0"), old)
        original = {role: lineage.inputs(ar, p, role) for role in ("speedtest", "prove", "weigh")}
        note = d / "CONTINUATION.md"
        note.write_text("Candidate theorem")
        self.assertEqual(lineage.stale(ar, p), "G0")
        for role, before in original.items():
            self.assertNotEqual(lineage.inputs(ar, p, role), before)
        p["evidence_versions"]["G0"] = lineage.fingerprint(lineage.baseline(ar, p, "G0"))
        self.assertEqual(lineage.stale(ar, p), "G1")  # continuation also invalidates the proof run
        note.write_text("Changed candidate")
        self.assertEqual(lineage.stale(ar, p), "G0")
        note.unlink()
        self.assertEqual(lineage.stale(ar, p), "G0")
        self.assertEqual(lineage.baseline(ar, p, "G0"), old)

    def test_standard_failures_count_only_consecutive_unproductive_rounds(self):
        p = self.seed(stage="GATE1_MVP", full=False)
        p.update(track="standard", gates={"G0": "PASS"})
        out = ar.rundir("old") / "prove_report.json"
        for status, new_idea, failures in [
            ("FAILED", False, 1), ("PARTIAL", True, 0),
            ("PARTIAL", False, 1), ("PROVED", False, 0),
            ("PARTIAL", False, 1), ("FAILED", False, 2),
        ]:
            ar.ingest({}, p, "prove", dict(status=status, genuinely_new_idea=new_idea), out)
            self.assertEqual(p["g1_failures"], failures)


if __name__ == "__main__":
    unittest.main()

"""Offline scheduler and real G1 evidence fixtures for automatic L4 routing."""

from collections import Counter
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "autoresearch"))
import ar
import autopilot
import l4_flow as flow
import lineage

if __package__:
    from .test_l4_card import valid_card
else:
    from test_l4_card import valid_card


class Routing(unittest.TestCase):
    def setUp(self):
        tmp = Path(self.enterContext(TemporaryDirectory()))
        for name, where in dict(
            RUNS=tmp / "runs", ROOT=tmp, AR=tmp, REG=tmp / "registry.json", HIST=tmp / "log"
        ).items():
            self.enterContext(patch.object(ar, name, where))
        (tmp / "require_l4_review").touch()
        self.p = p = dict(
            id="case",
            title_short="Paths",
            domain="graphs",
            track="high",
            stage="GATE1_MVP",
            gates=dict.fromkeys(ar.GATES, "PENDING"),
            last_runs={},
        )
        self.d = d = ar.rundir("case")
        d.mkdir(parents=True)
        (d / "scout_candidate.json").write_text(
            json.dumps(dict(expected_level="L3", problem_statement="Paths"))
        )
        (d / "precedent_query.txt").write_text("public graph theory")
        (d / "PROOF_NOTE.md").write_text("Result on paths.")
        (d / "prove_work").mkdir()
        (d / "prove_work/check.py").write_text("assert 1")
        self.rep = dict(
            project_id="case",
            status="PROVED",
            proof_note_path="PROOF_NOTE.md",
            main_claims=["Result on paths."],
            genuinely_new_idea=True,
            open_gaps=[],
            dependencies=[],
            suggested_checks=[],
        )
        self.weight = dict(
            project_id="case",
            projected_level_as_is="L3",
            projected_venue_as_is="Journal",
            verdict="L3_READY",
            gaps_to_L3=[],
            next_target="",
            comparable_l3_papers=["10.0000/test"],
            confidence="HIGH",
        )
        p["gates"]["G0"] = "PASS"
        self.bind()

    def bind(self):
        p = self.p
        for role, data in (("prove", self.rep), ("weigh", self.weight)):
            path = self.d / ar.ROLES[role]["out"]
            path.write_text(json.dumps(data))
            p["last_runs"][role] = dict(
                run_id=role,
                model=role,
                inputs=lineage.inputs(ar, p, role),
                report_digest=lineage.digest(path),
                proof=lineage.proof(ar, p),
            )
        p["evidence_versions"] = {
            g: lineage.fingerprint(lineage.baseline(ar, p, g))
            for g in ("G0", "G1")
            if p["gates"][g] == "PASS"
        }
        ar.REG.write_text(json.dumps(dict(projects=[p], wip_limit=3)))

    def respond(self, mode="upgrade", **fields):
        def answer(cmd, check):
            self.assertIn("l4_" + mode, cmd)
            spec = json.loads(Path(cmd[cmd.index("--schema") + 1]).read_text())
            key = spec["properties"]["input_sha256"]["const"]
            card = valid_card("case", key)
            if mode == "upgrade":
                card.update(registered_scope="FULL", strict_implication="Restrict to paths", new_case="Stars")
            card.update(fields)
            Path(cmd[cmd.index("--out") + 1]).write_text(json.dumps(card))

        with patch.object(flow.subprocess, "run", side_effect=answer) as run:
            flow.review("case", mode)
            flow.review("case", mode)
            self.assertEqual(run.call_count, 1)
        return flow.cached(self.p, mode)

    def test_l3_partial_preserved_no_extension(self):
        self.rep.update(status="PARTIAL", open_gaps=["more cases"])
        self.bind()
        self.assertFalse(flow.eligible(self.p))
        self.assertIsNone(flow.plan(self.p, "prove"))
        base = flow.inputs(self.p, "upgrade")[0]
        (self.d / "prove_work/check.py").write_text("new")
        self.assertEqual((base / "inputs/prove_work/check.py").read_text(), "assert 1")
        self.assertFalse(flow.checkpointable(self.p))
        self.assertIsNone(flow.admit_extension(set()))

    def test_full_branch_reenters_g0_once_and_without_gate_credit(self):
        self.assertEqual(autopilot.plan(self.p, {})[0], "l4-upgrade")
        self.assertEqual(self.respond()["status"], "PASS")
        self.assertEqual(autopilot.plan(self.p, {})[0], "advance")
        self.assertIsNone(flow.admit_extension(set()))
        self.p["gates"]["G1"] = "PASS"
        self.p["stage"] = "GATE2_VERIFY"
        self.bind()
        self.assertIsNone(flow.admit_extension({"case"}))
        ar.REG.write_text(json.dumps(dict(projects=[self.p], wip_limit=1)))
        self.assertIsNone(flow.admit_extension(set()))
        self.bind()
        child = flow.admit_extension(set())
        self.assertIsNotNone(child)
        self.assertIsNone(flow.admit_extension(set()))
        p = ar.get(ar.load_reg(), child)
        self.assertEqual(p["stage"], "SCOUT")
        self.assertEqual(set(p["gates"].values()), {"PENDING"})
        self.assertEqual(flow.scout(p)["l4_parent"], "case")
        self.assertEqual(ar.get(ar.load_reg(), "case"), self.p)
        self.assertEqual((ar.rundir(child) / "precedent_query.txt").read_text(), "public graph theory")

    def test_changed_or_damaged_input_is_not_reusable(self):
        self.respond()
        base = flow.inputs(self.p, "upgrade")[0]
        (base / "inputs/PROOF_NOTE.md").write_text("edited")
        with self.assertRaises(ValueError):
            flow.cached(self.p, "upgrade")
        (self.d / "PROOF_NOTE.md").write_text("edited result")
        self.assertFalse(flow.eligible(self.p))
        self.assertIsNone(flow.cached(self.p, "upgrade"))

    def test_scope_mismatch_and_hold(self):
        self.assertEqual(self.respond(registered_scope="NARROWER")["status"], "HOLD")
        self.assertEqual(autopilot.plan(self.p, {})[0], "repair-scope")
        (self.d / "l4_evidence.md").write_text("new public lead")
        self.assertEqual(self.respond(l4_recommended=False)["status"], "HOLD")
        self.assertEqual(autopilot.plan(self.p, {})[0], "advance")

    def test_identical_claim_is_not_an_upgrade(self):
        self.assertEqual(self.respond(claim="Result on paths.")["status"], "HOLD")

    def test_topic_routing(self):
        (self.d / "scout_candidate.json").write_text(
            json.dumps(dict(expected_level="L4", problem_statement=valid_card()["claim"]))
        )
        self.p["stage"] = "SCOUT"
        self.bind()
        with patch.object(ar.literature_review, "status", return_value="RELEVANT"):
            self.assertEqual(flow.plan(self.p, "speedtest")[0], "l4-topic")
            self.assertEqual(self.respond("topic", downstream=[])["status"], "HOLD")
            self.assertIsNone(flow.plan(self.p, "speedtest"))
            self.assertEqual(flow.track(self.p), "L3")
            (self.d / "l4_evidence.md").write_text("new")
            self.assertEqual(self.respond("topic", overlap_scope="FULL")["status"], "STOP")
            self.assertEqual(flow.plan(self.p, "speedtest")[0], "park-l4")

    def test_scheduler_allocation(self):
        s = autopilot.Scheduler(SimpleNamespace(jobs=20, exclude="", max_launches=None))
        s.state = {}
        tracks = {f"p{i}": f"L{i % 3 + 3}" for i in range(60)}
        reg = dict(projects=[dict(id=k) for k in tracks])
        with patch.object(s, "tracks", return_value=tracks):
            for p in s.ordered(reg, set(), {}):
                s.running[p["id"]] = SimpleNamespace(label="prove")
        self.assertEqual(s.occupied(tracks), Counter(L3=8, L4=9, L5=3))

    def test_red_team_scope_objection_survives_reweigh(self):
        self.respond(registered_scope="UNCLEAR", independent_review="Case 2 missing")
        self.assertEqual(autopilot.plan(self.p, {})[0], "repair-scope")
        self.assertIn("Case 2 missing", flow.brief(self.p))
        self.assertFalse(all(ok for ok, _ in ar.requirements(self.p, "G1")))
        self.weight.update(projected_level_as_is="L2", verdict="BANK_AS_LOWER")
        self.bind()
        self.assertFalse(flow.scope_ok(self.p))
        self.assertEqual(autopilot.plan(self.p, {})[0], "l4-upgrade")
        self.respond(registered_scope="UNCLEAR", scope_checks=[
            dict(obligation="Case 2", status="UNCLEAR", evidence="The second case is still unresolved.")])
        self.assertEqual(autopilot.plan(self.p, {})[0], "repair-scope")

    def test_red_team_post_gate_disputes(self):
        self.respond()
        self.p["gates"]["G1"] = "PASS"
        self.p["stage"] = "GATE2_VERIFY"
        for name, event in [
            ("verify.json", {"verdict": "FAIL"}),
            ("scope_check.json", {"known_result": "FULL"}),
            ("attest_G2A.json", {"result": "FAIL"}),
        ]:
            self.bind()
            (self.d / name).write_text(json.dumps(event))
            self.assertIsNone(flow.admit_extension(set()))
            (self.d / name).unlink()
        self.p["last_runs"]["verify"] = {"failed": True}
        self.bind()
        self.assertIsNone(flow.admit_extension(set()))

    def test_red_team_supplemental_capacity(self):
        s = autopilot.Scheduler(SimpleNamespace(jobs=20, exclude="", max_launches=None))
        s.state = {}
        tracks = {f"p{i}": f"L{i % 3 + 3}" for i in range(60)}
        reg = dict(projects=[dict(id=k) for k in tracks])
        s.running.update({f"_review_{i}": SimpleNamespace(label="priority") for i in range(8)})
        with patch.object(s, "tracks", return_value=tracks):
            for p in s.ordered(reg, set(), {}):
                s.running[p["id"]] = SimpleNamespace(label="prove")
        self.assertEqual(s.occupied(tracks), Counter(L3=5, L4=5, L5=2, support=8))

    def test_single_slot_after_prolonged_borrowing(self):
        s = autopilot.Scheduler(SimpleNamespace(jobs=1, exclude="", max_launches=None))
        s.state = {}
        counts = Counter()
        for i in range(190):
            tracks = {k: k for k in (["L4"] if i < 90 else ["L3", "L4", "L5"])}
            reg = dict(projects=[dict(id=k) for k in tracks])
            with patch.object(s, "tracks", return_value=tracks):
                for p in s.ordered(reg, set(), {}):
                    if i >= 90:
                        counts[p["id"]] += 1
                    s.running[p["id"]] = SimpleNamespace(label="prove")
            s.running.clear()
        self.assertGreaterEqual(min(counts[k] for k in tracks), 12)

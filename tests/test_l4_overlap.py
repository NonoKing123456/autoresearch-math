"""Offline second-opinion routing. Only synthetic data in disposable registries."""

import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

if __package__:
    from . import test_l4_flow as routing, test_l4_relay as relay
else:
    import test_l4_flow as routing, test_l4_relay as relay

import ar
import l4_flow as flow
import l4_overlap as overlap
import lineage


def opinion(original, **fields):
    ids = {k: original[k] for k in ("project_id", "mode", "input_sha256", "card_sha256")}
    data = dict(
        **ids,
        verdict="SUBSTANTIVE_GAP", independent=True, originals_read=True,
        sources=[dict(locator="10.0000/paths", location="Theorem 1, p. 4",
                      theorem="For finite paths P, F(P) <= 2.")],
        covered_scope="Connected acyclic graphs of maximum degree at most two.",
        full_implication="",
        direct_corollary_excluded=True, direct_test="A star with three leaves violates the degree bound.",
        equivalence_excluded=True, equivalence_test="Subdivision preserves the branching vertex.",
        unresolved_increment="A uniform bound for all degrees needs a new branching argument.",
        expected_gain="A failed inequality rules out the leaf recurrence on all stars.",
        feasibility="Enumerate four stars and evaluate both inequalities in five minutes per graph.",
        test_minutes=20, trial_recommended=True, limitations="Synthetic sources only.",
    )
    data.update(fields)
    return data


class Overlap(unittest.TestCase):
    def setUp(self):
        self.fx = routing.Routing()
        self.addCleanup(self.fx.doCleanups)
        self.fx.setUp()
        self.p, self.d = self.fx.p, self.fx.d
        self.enterContext(patch.object(ar.literature_review, "status", return_value="RELEVANT"))

    def topic(self, **fields):
        self.p["stage"] = "SCOUT"
        candidate = dict(expected_level="L5", problem_statement=routing.valid_card()["claim"], **fields)
        (self.d / "scout_candidate.json").write_text(json.dumps(candidate))
        self.fx.bind()

    def partial(self, mode="topic", **fields):
        self.fx.respond(mode, overlap_scope="PARTIAL", **fields)
        self.base, self.card, self.original = flow._original(self.p, mode)
        self.path = overlap.path(self.base, self.original)
        self.assertEqual(self.original["status"], "HOLD")

    def respond(self, mutate=None, **fields):
        mode = self.original["mode"]
        label, (cmd,) = flow.plan(self.p, "speedtest", preview=True)
        self.assertEqual(label, "l4-overlap")
        self.assertEqual(cmd[2:], ["case", mode, "--overlap", self.base.name, self.original["card_sha256"]])
        self.assertFalse(self.path.exists())

        def answer(cmd, check):
            self.assertEqual(cmd[cmd.index("--role") + 1], "l4_overlap")
            self.assertEqual(cmd[cmd.index("--project") + 1], "case")
            self.assertEqual(Path(cmd[cmd.index("--cwd") + 1]), self.base / "inputs")
            self.assertIn("read-only", cmd)
            self.assertIn("--search", cmd)
            prompt = Path(cmd[cmd.index("--prompt-file") + 1]).read_text()
            self.assertIn(self.original["card_sha256"], prompt)
            self.assertNotIn(self.card["independent_review"], prompt)
            Path(cmd[cmd.index("--out") + 1]).write_text(json.dumps(opinion(self.original, **fields)))
            if mutate:
                mutate()

        with patch.object(flow.subprocess, "run", side_effect=answer) as worker:
            for _ in range(2):
                flow.review_overlap("case", mode, *cmd[-2:])
            worker.assert_called_once()
        self.assertTrue(self.path.is_file())
        return flow.cached(self.p, mode)

    def followup(self, kind, mutate=None, **fields):
        label, (cmd,) = flow.plan(self.p, "prove", preview=True)
        self.assertEqual(label, "l4-" + kind)
        self.assertEqual(cmd[2:-1], ["case", "topic", "--hold", kind])
        self.assertFalse(flow.topic_ok(self.p))
        key = cmd[-1]
        report = dict(project_id="case", binding=key, kind=kind, independent=True,
                      reason="Inspected the tree reduction and branching obstruction.")
        if kind == "literature":
            source, = opinion(self.original)["sources"]
            report.update(verdict="DISTINCT", sources=[dict(source, version="v1")], originals_read=True,
                          comparison="The path estimate does not apply at a fork.",
                          direct_test="The hypothesis excluding three neighbors is violated.",
                          equivalence_test="Subdividing an edge cannot remove a branching vertex.",
                          uncovered_case="A tree with one vertex of degree four remains unresolved.")
        else:
            report.update(verdict="SWITCH", test_minutes=20, obstacle="Forks invalidate the leaf estimate.",
                          new_method="Separate the central vertex using a weighted decomposition.",
                          new_basis="Removing the center leaves independent components for the bound.",
                          failure_test="Compute the sum over all components of a five-leaf star.",
                          stop_rule="Stop when the sum exceeds two or after twenty minutes.")
        report.update(fields)

        def answer(cmd, check):
            self.assertEqual(cmd[cmd.index("--role") + 1], "l4_overlap")
            self.assertEqual(Path(cmd[cmd.index("--cwd") + 1]), self.base / "inputs")
            self.assertIn(key, Path(cmd[cmd.index("--prompt-file") + 1]).read_text())
            Path(cmd[cmd.index("--out") + 1]).write_text(json.dumps(report))
            if mutate:
                mutate()

        with patch.object(flow.subprocess, "run", side_effect=answer) as worker:
            flow.review_hold("case", kind, key)
            with self.assertRaisesRegex(ValueError, "obsolete"):
                flow.review_hold("case", kind, key)
            worker.assert_called_once()
        return self.base / kind / (key + ".json")

    def test_numbered_body_requires_new_reader_and_preserves_receipt(self):
        self.topic()
        self.partial(novelty_reviewed=False)
        src = dict(opinion(self.original)["sources"][0], version="v2", location="Equation (3.1), p. 3")
        first = self.followup("literature", sources=[src])
        raw = first.read_bytes()
        self.assertEqual(json.loads(raw)["verdict"], "WAIT")
        self.assertFalse(flow.topic_ok(self.p))
        second = self.followup("literature", sources=[src])
        self.assertNotEqual(first, second)
        self.assertEqual(raw, first.read_bytes())
        self.assertTrue(flow.topic_ok(self.p))
        self.assertEqual(flow.track(self.p), "L3")
        self.assertEqual(flow.cached(self.p, "topic")["status"], "HOLD")
        recorded = ar.read_json(second)
        recorded["report"]["sources"][0]["version"] = "v9"
        second.write_text(json.dumps(recorded))
        with self.assertRaisesRegex(ValueError, "receipt"):
            flow.topic_ok(self.p)

    def test_correction_cannot_drop_extra_lead_or_loop(self):
        self.topic()
        self.partial(novelty_reviewed=False)
        src = dict(opinion(self.original)["sources"][0], version="v2")
        other = dict(src, locator="10.0000/more", location="p. 1 abstract")
        self.followup("literature", sources=[src, other])
        self.followup("literature", sources=[src])
        self.assertFalse(flow.topic_ok(self.p))
        self.assertEqual(flow.plan(self.p, "prove")[0], "park-l4")

    def test_body_cannot_be_abstract(self):
        self.topic()
        self.partial(novelty_reviewed=False)
        src = dict(opinion(self.original)["sources"][0], version="v2", location="p. 1 abstract")
        self.followup("literature", sources=[src])
        self.followup("literature", sources=[dict(src, location="abstract Equation (1), p. 1")])
        self.assertEqual(flow.plan(self.p, "prove")[0], "park-l4")

    def test_structured_journal_only(self):
        doi = "10.1002/rsa.21057"
        card = dict(l3_doi=doi, l3_comparison="Random Structures & Algorithms 61",
                    downstream=[dict(doi=doi, location="Theorem 2")])
        self.assertFalse(overlap.scope_flag(card))
        self.assertTrue(overlap.scope_flag(dict(card, claim="RSA")))
        self.assertTrue(overlap.scope_flag(dict(card, l3_doi=doi+" extra")))
        self.assertTrue(overlap.scope_flag(dict(card, downstream=[dict(doi=doi, location="RSA")])))
        self.assertEqual(card["downstream"][0]["doi"], doi)

    def test_auto_recovery_respects_exclusions_and_wip(self):
        self.topic()
        self.partial(novelty_reviewed=False)
        src = dict(opinion(self.original)["sources"][0], version="v1", location="p. 2 Eq. (1)")
        self.followup("literature", sources=[src])
        self.p["stage"] = "PARKED_BLOCKED"
        self.fx.bind()
        ar.log("set", "case", changes={"stage": {"old": "SCOUT", "new": "PARKED_BLOCKED"}},
               reason="L4 topic review HOLD - literature WAIT")
        self.assertIsNone(flow.resume_screening({"_review_case"}))
        with patch.object(flow.autoscout, "need_slots", return_value=0):
            self.assertIsNone(flow.resume_screening(set()))
        self.assertEqual(flow.resume_screening(set()), "case")
        self.assertEqual(ar.get(ar.load_reg(),"case"),dict(self.p,stage="SCOUT"))
        self.assertIsNone(flow.resume_screening(set()))

    def test_distinct_allows_l3_only(self):
        self.topic(paper_parent="another-project")
        self.partial(novelty_reviewed=False, downstream=[])
        self.followup("literature")
        self.assertTrue(flow.topic_ok(self.p))
        self.assertIsNone(flow.plan(self.p, "speedtest"))
        self.assertEqual(flow.track(self.p), "L3")
        self.assertEqual(flow.cached(self.p, "topic")["status"], "HOLD")
        self.assertNotIn(self.card["decisive_test"], flow.brief(self.p))

    def test_declined_trial_needs_independent_route(self):
        self.topic()
        self.partial()
        self.respond(trial_recommended=False)
        self.p.update(stage="GATE1_MVP", g1_rounds=3, g1_stall=1)
        self.fx.rep.update(status="PARTIAL", open_gaps=["Fork case"])
        self.fx.bind()
        reg = ar.REG.read_bytes()
        self.assertIn("L4 topic review pending or stopped", ar._preflight(ar.load_reg(), self.p, "prove"))
        path = self.followup("reroute")
        self.assertTrue(flow.topic_ok(self.p))
        self.assertIsNone(flow.plan(self.p, "prove"))
        self.assertEqual(ar.REG.read_bytes(), reg)
        self.assertEqual(flow.track(self.p), "L3")
        self.assertIn("independent components", flow.brief(self.p))
        self.assertNotIn(self.card["decisive_test"], flow.brief(self.p))
        receipt = ar.read_json(path)
        receipt["report"]["new_basis"] = "Altered basis for the decomposition."
        path.write_text(json.dumps(receipt))
        with self.assertRaisesRegex(ValueError, "receipt"):
            flow.topic_ok(self.p)

    def test_uncertain_coverage_precedes_route_rejection(self):
        self.topic()
        self.partial()
        self.respond(trial_recommended=False, sources=[])
        self.followup("literature")
        self.followup("reroute", new_method="  LEAF  induction  ")
        self.assertFalse(flow.topic_ok(self.p))
        label, (cmd,) = flow.plan(self.p, "speedtest")
        self.assertEqual(label, "park-l4")
        self.assertIn("PARKED_BLOCKED", cmd)
        self.assertIn("reroute WAIT", cmd[-1])

    def test_known_result_and_counterexample_block_original_target(self):
        self.topic()
        for lead, why in [("10.0000/degree-cases", "Both registered degree cases are already covered."),
                          ("10.0000/counterexample", "Theorem A refutes the universal question.")]:
            with self.subTest(lead=lead):
                (self.d / "l4_evidence.md").write_text(lead)
                self.partial(novelty_reviewed=False)
                source = dict(locator=lead, version="v1", location="Theorem A, p. 4", theorem=why)
                self.followup("literature", verdict="PRIOR_FOUND", sources=[source], comparison=why,
                              uncovered_case="", direct_test="", equivalence_test="")
                self.assertFalse(flow.topic_ok(self.p))
                label, (cmd,) = flow.plan(self.p, "speedtest")
                self.assertEqual(label, "park-l4")
                self.assertIn("PARKED_BLOCKED", cmd)
                self.assertIn("PRIOR_FOUND", cmd[-1])

    def test_incomplete_literature_cannot_release(self):
        self.topic()
        self.partial(novelty_reviewed=False)
        self.followup("literature", originals_read=False)
        self.assertFalse(flow.topic_ok(self.p))
        self.assertEqual(flow.plan(self.p, "speedtest")[0], "park-l4")

    def test_missing_prior_lead_cannot_release(self):
        self.topic()
        self.partial()
        self.respond(verdict="UNKNOWN")
        self.followup("literature", sources=[dict(locator="10.0000/different", version="v1",
                                                  location="Theorem A, p. 5",
                                                  theorem="All linear paths have bounded degree.")])
        self.assertFalse(flow.topic_ok(self.p))
        self.assertEqual(flow.plan(self.p, "speedtest")[0], "park-l4")

    def test_literature_supersedes_earlier_clearance_in_g1(self):
        self.topic()
        self.fx.respond("topic")
        self.p["stage"] = "GATE1_MVP"
        for status, label in [("WAIT", "park-literature"), ("PRIOR_FOUND", "park-literature"),
                              ("PENDING", "literature-review")]:
            with patch.object(ar.literature_review, "status", return_value=status):
                self.assertFalse(flow.topic_ok(self.p))
                self.assertEqual(flow.plan(self.p, "prove")[0], label)

    def test_distinct_requires_named_card_and_file_leads(self):
        self.topic()
        for i, locators in enumerate([["10.0000/file"], ["10.0000/card"], ["10.0000/card", "10.0000/file"]]):
            with self.subTest(locators=locators):
                (self.d / "l4_evidence.md").write_text(f"{i} [lead](https://doi.org/10.0000/File).")
                self.partial(overlap="See DOI:10.0000/Card.", novelty_reviewed=False)
                sources = [dict(locator=ref, version="v1", location="Theorem 2, p. 4",
                                theorem="A tree with no forks is a path.") for ref in locators]
                self.followup("literature", sources=sources)
                self.assertEqual(flow.topic_ok(self.p), len(locators) == 2)

    def test_positive_overlap_still_requires_named_leads(self):
        self.topic()
        (self.d / "l4_evidence.md").write_text("New unresolved source 10.0000/all-trees")
        self.partial(overlap="Theorem 2 of 10.0000/all-trees may cover branching vertices.")
        self.assertEqual(self.respond()["status"], "HOLD")
        self.assertFalse(flow.topic_ok(self.p))
        self.assertEqual(flow.plan(self.p, "speedtest")[0], "l4-literature")
        self.followup("literature")
        self.assertFalse(flow.topic_ok(self.p))

    def test_identical_exclusions_require_literature_before_switch(self):
        self.topic()
        self.partial()
        text = "The hypothesis excludes the star bound."
        self.respond(trial_recommended=False, direct_test=text, equivalence_test=text, unresolved_increment=text)
        self.assertEqual(flow.plan(self.p, "speedtest")[0], "l4-literature")

    def test_repunctuated_route_or_recycled_test_cannot_switch(self):
        self.topic()
        for i, change in enumerate([dict(new_method="Leaf   induction."),
                                    dict(failure_test="TEST the recurrence on a fork!"),
                                    dict(failure_test=routing.valid_card()["decisive_test"])]):
            with self.subTest(change=change):
                (self.d / "l4_evidence.md").write_text(str(i))
                self.partial()
                self.respond(trial_recommended=False)
                self.followup("reroute", **change)
                self.assertFalse(flow.topic_ok(self.p))
                self.assertEqual(flow.plan(self.p, "speedtest")[0], "park-l4")

    def test_completed_extension_at_cap_gets_screen_then_bank(self):
        self.topic()
        self.p.update(stage="GATE1_MVP", g1_rounds=8, max_rounds=8)
        self.fx.weight.update(projected_level_as_is="L2", verdict="EXTEND",
                              gaps_to_L3=["Need the forest case"], next_target="Extend the result to forests.")
        self.fx.bind()
        self.assertTrue(ar.suggest(self.p).startswith("G1 stop:"))
        plan = routing.autopilot.plan
        self.assertEqual(plan(self.p, {}, preview=True)[0], "l4-topic")
        self.partial(novelty_reviewed=False)
        self.assertEqual(plan(self.p, {}, preview=True)[0], "l4-literature")
        self.followup("literature")
        self.assertEqual(plan(self.p, {}, preview=True)[0], "l4-upgrade")
        self.fx.respond(scope_checks=[dict(obligation="All original cases", status="COVERED",
                                          evidence="Every original case appears in the proof note.")])
        label, (cmd,) = plan(self.p, {}, preview=True)
        self.assertEqual(label, "bank")
        self.assertEqual(cmd[2:6], ["set", "case", "--accept-level", "L2"])
        self.assertEqual(self.p["g1_rounds"], 8)
        self.fx.rep.update(status="PARTIAL", open_gaps=["Forks"])
        self.fx.bind()
        (self.d / "l4_evidence.md").write_text("changed")
        self.assertIsNone(plan(self.p, {}, preview=True))

    def test_stale_followup_rejected(self):
        self.topic()
        self.partial(novelty_reviewed=False)
        with self.assertRaisesRegex(ValueError, "stale"):
            self.followup("literature", mutate=lambda: (self.d / "l4_evidence.md").write_text("new"))
        self.assertFalse(flow.topic_ok(self.p))
        self.assertEqual(flow.plan(self.p, "speedtest")[0], "l4-topic")

    def test_scope_flag_goes_to_manual_review(self):
        self.topic()
        self.partial(l3_doi="10.1002/rsa.21057")
        self.assertFalse(flow.topic_ok(self.p))
        label, (cmd,) = flow.plan(self.p, "speedtest")
        self.assertEqual(label, "park-l4")
        self.assertIn("manual review", cmd[-1])

    def test_topic_restores_original_trial_only(self):
        self.topic()
        self.partial()
        original = (self.base / "review.json").read_bytes()
        reg = ar.REG.read_bytes()
        self.assertFalse(flow.topic_ok(self.p))
        self.assertEqual(flow.track(self.p), "L4")
        self.assertNotIn(self.card["decisive_test"], flow.brief(self.p))
        result = self.respond()
        self.assertEqual(result["status"], "PASS")
        self.assertTrue(flow.topic_ok(self.p))
        self.assertEqual(flow.track(self.p), "L4")
        self.assertIn(self.card["decisive_test"], flow.brief(self.p))
        self.assertIsNone(flow.plan(self.p, "speedtest"))
        self.assertEqual(ar.REG.read_bytes(), reg)
        self.assertEqual((self.base / "review.json").read_bytes(), original)
        self.assertEqual(ar.read_json(self.path)["decision"], result)

    def test_upgrade_preserves_parent_and_starts_at_g0(self):
        self.partial("upgrade")
        self.assertFalse(flow.scope_ok(self.p))
        self.assertEqual(flow.track(self.p), "L4")
        self.assertEqual(routing.autopilot.plan(self.p, {})[0], "l4-overlap")
        result = self.respond()
        self.assertTrue(flow.scope_ok(self.p))
        self.assertEqual(routing.autopilot.plan(self.p, {})[0], "advance")
        self.assertIsNone(flow.admit_extension(set()))
        self.p["gates"]["G1"] = "PASS"
        self.p["stage"] = "GATE2_VERIFY"
        self.fx.bind()
        child = flow.admit_extension(set())
        self.assertTrue(child)
        self.assertIsNone(flow.admit_extension(set()))
        self.assertEqual(ar.get(ar.load_reg(), "case"), self.p)
        new = ar.get(ar.load_reg(), child)
        self.assertEqual(new["stage"], "SCOUT")
        self.assertEqual(set(new["gates"].values()), {"PENDING"})
        self.assertEqual(flow.scout(new)["l4_overlap_sha256"], result["overlap_sha256"])

    def test_only_sole_supported_partial_is_scheduled(self):
        self.topic()
        for i, fields in enumerate([
            dict(overlap_scope="UNKNOWN"), dict(overlap="pending"), dict(l4_recommended=False),
            dict(novelty_reviewed=False), dict(downstream=[]), dict(decisive_test_minutes=61),
            dict(routes=[]), dict(l4_comparables=[]),
        ]):
            with self.subTest(fields=fields):
                (self.d / "l4_evidence.md").write_text(str(i))
                card = dict({"overlap_scope": "PARTIAL"}, **fields)
                self.assertEqual(self.fx.respond("topic", **card)["status"], "HOLD")
                self.assertEqual(flow.plan(self.p, "speedtest")[0], "l4-literature")
                self.assertFalse(flow.topic_ok(self.p))
        self.topic(l4_parent="case-original")
        self.partial(strict_extension_confirmed=False)
        self.assertEqual(flow.plan(self.p, "speedtest")[0], "park-l4")

    def test_upgrade_bound_to_registration(self):
        self.partial("upgrade")
        for field in ("title", "source_path"):
            self.assertIsNone(flow.cached({**self.p,field:"changed"}, "upgrade"))

    def test_upgrade_guards_still_apply(self):
        for i, fields in enumerate([
            dict(registered_scope="NARROWER"), dict(new_case=""), dict(strict_implication=""),
            dict(claim="Result on paths."), dict(claim="Paths"),
            dict(strict_implication="unverified"), dict(new_case="pending"),
            dict(strict_implication="unverified", new_case="pending"),
            dict(strict_implication="Unverified.", new_case="Pending."),
        ]):
            with self.subTest(fields=fields):
                (self.d / "l4_evidence.md").write_text(str(i))
                self.partial("upgrade", **fields)
                self.assertFalse(flow.cached(self.p, "upgrade").get("overlap_pending"))
                with self.assertRaisesRegex(ValueError, "ineligible"):
                    flow.review_overlap("case", "upgrade", self.base.name, self.original["card_sha256"])

    def test_unsupported_upgrade_cannot_admit_child(self):
        self.p["gates"]["G1"] = "PASS"
        self.p["stage"] = "GATE2_VERIFY"
        self.fx.bind()
        self.partial("upgrade", strict_implication="unverified", new_case="pending")
        self.assertIsNone(flow.admit_extension(set()))
        self.assertFalse(flow.cached(self.p, "upgrade").get("overlap_pending"))
        self.assertEqual(len(ar.load_reg()["projects"]), 1)

    def test_topic_pending_cannot_be_bypassed_by_upgrade(self):
        self.topic()
        self.partial()
        self.p["gates"]["G1"] = "PASS"
        self.p["stage"] = "GATE2_VERIFY"
        self.fx.bind()
        self.assertEqual(self.fx.respond("upgrade", claim="All finite forests satisfy the bound.")["status"],
                         "PASS")
        self.assertIsNone(flow.admit_extension(set()))

    def test_upgrade_pending_cannot_admit_child(self):
        self.p["gates"]["G1"] = "PASS"
        self.p["stage"] = "GATE2_VERIFY"
        self.fx.bind()
        self.partial("upgrade")
        self.assertTrue(flow.cached(self.p, "upgrade")["overlap_pending"])
        self.assertIsNone(flow.admit_extension(set()))

    def test_unbound_topic_does_not_enter_overlap_review(self):
        self.topic()
        (self.d / "scout_candidate.json").write_text(json.dumps(dict(expected_level="L5")))
        self.partial()
        self.assertFalse(flow.cached(self.p, "topic").get("overlap_pending"))
        self.assertEqual(flow.track(self.p), "L3")
        self.assertEqual(flow.plan(self.p, "speedtest")[0], "park-l4")
        self.assertFalse(flow.topic_ok(self.p))
        with self.assertRaisesRegex(ValueError, "ineligible"):
            flow.review_overlap("case", "topic", self.base.name, self.original["card_sha256"])

    def test_late_exclusion_or_hold_rejects_delivery(self):
        self.topic()
        self.partial()
        for name, data in [("autopilot_exclude.txt", "case\n"), ("autopilot_hold.json", '{"case": {}}')]:
            path = ar.AR / name
            with self.subTest(name=name), self.assertRaisesRegex(ValueError, "stale"):
                self.respond(mutate=lambda: path.write_text(data))
            self.assertFalse(self.path.exists())
            path.unlink()

    def test_uncertainty_needs_literature_reread(self):
        self.topic()
        self.partial()
        self.assertEqual(self.respond(verdict="UNKNOWN")["status"], "HOLD")
        self.assertEqual(flow.track(self.p), "L3")
        self.assertFalse(flow.topic_ok(self.p))
        self.assertNotIn(self.card["decisive_test"], flow.brief(self.p))
        self.assertEqual(flow.plan(self.p, "speedtest")[0], "l4-literature")

    def test_full_requires_evidence_and_stops_topic(self):
        self.topic()
        self.partial()
        full = dict(verdict="FULL", trial_recommended=False, unresolved_increment="",
                    direct_corollary_excluded=False, equivalence_excluded=False)
        for fields in (full, dict(full, sources=[], full_implication="All cases")):
            answer = overlap.assess(self.original, self.card, opinion(self.original, **fields))
            self.assertEqual(answer["status"], "HOLD")
        result = self.respond(**full, full_implication="Theorem 2 applies with bound 2 to every finite tree.",
                              covered_scope="Every finite tree, including stars.",
                              sources=[dict(locator="10.0000/tree", location="Theorem 2, p. 5",
                                            theorem="For every finite tree T, F(T) <= 2.")])
        self.assertEqual(result["status"], "STOP")
        self.assertFalse(flow.topic_ok(self.p))
        self.assertEqual(flow.plan(self.p, "speedtest")[0], "park-l4")

    def test_weak_or_conflicting_full_does_not_park(self):
        self.topic()
        for i, (implication, excluded) in enumerate([
            ("?1", True), ("?1", False), ("All finite trees satisfy the theorem by substitution.", True),
        ]):
            (self.d / "l4_evidence.md").write_text(str(i))
            self.partial()
            result = self.respond(verdict="FULL", full_implication=implication, trial_recommended=False,
                                  direct_corollary_excluded=excluded, equivalence_excluded=excluded,
                                  unresolved_increment="")
            self.assertEqual(result["status"], "HOLD")
            self.assertEqual(flow.plan(self.p, "speedtest")[0], "l4-literature")

    def test_weak_gap_evidence_does_not_restore_l5(self):
        self.topic()
        self.partial()
        result = self.respond(sources=[dict(locator="10.0000/paths", location="1", theorem="?1")],
                              covered_scope="a", direct_test="b", equivalence_test="c",
                              unresolved_increment="d", expected_gain="e", feasibility="f")
        self.assertEqual(result["status"], "HOLD")
        self.assertEqual(flow.track(self.p), "L3")
        self.assertNotIn(self.card["decisive_test"], flow.brief(self.p))

    def test_all_required_noncoverage_checks_fail_closed(self):
        self.topic()
        self.partial()
        source, = opinion(self.original)["sources"]
        for change in [
            dict(independent=False), dict(originals_read=False), dict(sources=[]),
            dict(sources=[dict(source, locator="invalid")]), dict(sources=[dict(source, location="TBD")]),
            dict(sources=[dict(source, location="somewhere")]),
            dict(sources=[dict(source, location="1")]), dict(sources=[dict(source, theorem="?1")]),
            dict(covered_scope="a"), dict(direct_test="b"), dict(equivalence_test="c"),
            dict(unresolved_increment="d"), dict(expected_gain="e"), dict(feasibility="f"),
            dict(sources=[dict(source, theorem="")]), dict(covered_scope=""), dict(equivalence_test=""),
            dict(direct_corollary_excluded=False), dict(equivalence_excluded=False), dict(direct_test=""),
            dict(unresolved_increment="待查"), dict(expected_gain=""), dict(feasibility="pending"),
            dict(test_minutes=0), dict(test_minutes=61), dict(trial_recommended=False),
            dict(full_implication="Contradictory full coverage"),
        ]:
            with self.subTest(change=change):
                answer = overlap.assess(self.original, self.card, opinion(self.original, **change))
                self.assertEqual(answer["status"], "HOLD")

    def test_stale_and_corrupt_reviews_cannot_release(self):
        self.topic()
        self.partial()
        with self.assertRaisesRegex(ValueError, "stale"):
            self.respond(mutate=lambda: (self.d / "literature_evidence.md").write_text("new"))
        self.assertFalse(self.path.exists())
        self.assertIsNone(flow.cached(self.p, "topic"))
        self.assertEqual(flow.plan(self.p, "speedtest")[0], "l4-topic")
        self.partial()
        self.respond()
        receipt = ar.read_json(self.path)
        for field in ("card_sha256", "input_sha256", "mode", "project_id", "expected_gain"):
            with self.subTest(field=field):
                self.path.write_text(json.dumps(dict(receipt, report=dict(receipt["report"], **{field: "x"}))))
                with self.assertRaises(ValueError):
                    flow.cached(self.p, "topic")

    def test_replaced_original_revokes_old_review(self):
        self.topic()
        self.partial()
        self.respond()
        next_card = dict(self.card, impact="An additional example was found.")
        decision = flow.decision(self.p, "topic", self.base, next_card)
        (self.base / "review.json").write_text(json.dumps(dict(card=next_card, decision=decision)))
        result = flow.cached(self.p, "topic")
        self.assertTrue(result["overlap_pending"])
        self.assertEqual(result["card_sha256"], lineage.fingerprint(next_card))
        self.assertEqual(flow.track(self.p), "L4")
        with self.assertRaisesRegex(ValueError, "stale"):
            flow.review_overlap("case", "topic", self.base.name, self.original["card_sha256"])


@unittest.skipUnless(sys.platform.startswith("linux") and __debug__, "Linux session transport")
class OfflineRelay(unittest.TestCase):
    def test_restart_and_distinct_reviewer(self):
        fx = relay.L4Relay()
        self.addCleanup(fx.doCleanups)
        fx.setUp()
        with fx.schedule(2) as proc:
            fx.literature()
            first, card, path = fx.review("topic")
            card.update(overlap_scope="PARTIAL")
            fx.fx.submit(first["agent"], first["ticket"], card)
            self.assertEqual(proc.wait(timeout=12), 0)
        original = relay.read(path)["decision"]
        self.assertEqual(original["status"], "HOLD")
        with fx.schedule(1) as proc:
            conflict = fx.fx.worker("claim", "--agent", first["agent"], "--wait", "1")
            self.assertIsNone(conflict["ticket"])
            second = fx.claim("l4_overlap")
            self.assertEqual(second["cwd"], first["cwd"])
            fx.fx.submit(second["agent"], second["ticket"], opinion(original, card_sha256="0" * 64), rc=1)
            fx.fx.submit(second["agent"], second["ticket"], opinion(original))
            self.assertEqual(proc.wait(timeout=12), 0)
        self.assertEqual(relay.read(path)["decision"], original)
        self.assertEqual(relay.read(overlap.path(path.parent, original))["decision"]["status"], "PASS")
        self.assertEqual(set(relay.read(fx.reg)["projects"][0]["gates"].values()), {"PENDING"})
        self.assertIn("speedtest", fx.fx.call("autopilot.py", "--dry-run"))

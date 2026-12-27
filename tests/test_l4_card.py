"""Synthetic evidence only. No production registry, projects or literature requests."""

import copy
import json
import unittest
from pathlib import Path

from jsonschema import Draft7Validator

from autoresearch.l4_screen import assess

AR = Path(__file__).resolve().parents[1] / "autoresearch"
SCHEMA = json.loads((AR / "schemas/l4_card.schema.json").read_text())


def valid_card(project_id="example", input_sha256="a" * 64):
    """Structurally eligible fixture with fictitious identifiers."""
    return {
        "project_id": project_id,
        "input_sha256": input_sha256,
        "problem": "Conjecture 2 asks for a uniform bound on all trees.",
        "baseline": "Theorem 1 establishes the bound on paths.",
        "claim": "Every finite tree T satisfies F(T) <= 2, including stars.",
        "impact": "Removes the degree constraint in the downstream packing bound.",
        "downstream": [
            {"doi": f"10.0000/work{i}", "location": f"Section {i} uses paths"}
            for i in range(1, 4)
        ],
        "prior_method_exclusion": "Lemma 3 uses a unique successor, absent at a fork.",
        "l3_doi": "10.0000/paths",
        "l3_comparison": "JCTA theorem 1 covers paths and cannot handle branching.",
        "l4_comparables": [
            {
                "venue": "Journal of Combinatorial Theory, Series B",
                "year": 2024,
                "doi": "10.0000/tree1",
                "location": "Theorem 4, proof p. 9",
                "comparison": "Our decomposition would avoid their bounded degree assumption.",
            },
            {
                "venue": "Duke Mathematical Journal",
                "year": 2026,
                "doi": "10.0000/tree2",
                "location": "Lemma 6, proof p. 12",
                "comparison": "Their gluing argument charges extra for each leaf.",
            },
        ],
        "routes": [
            {
                "method": "Leaf induction",
                "failure_test": "Test the recurrence on a fork.",
            },
            {"method": "Flow duality", "failure_test": "Check star cut constraints."},
        ],
        "independent_routes_confirmed": True,
        "decisive_test": "Tabulate the two candidate inequalities on stars with 2–5 leaves.",
        "decisive_test_minutes": 60,
        "expected_gain": "Reject a nonuniform recurrence before investing in an induction.",
        "stop_rule": "Stop if both inequalities fail or no certificate appears in 60 minutes.",
        "overlap_scope": "NONE",
        "overlap": "Checked the related path and bounded degree results.",
        "novelty_reviewed": True,
        "independent_review": "Checked the path proof and the obstruction to subdivision.",
        "l4_recommended": True,
    }


class SingleCard(unittest.TestCase):
    def assert_hold(self, card, reason=None):
        result = assess(card)
        self.assertEqual(result["status"], "HOLD", result)
        self.assertTrue(result["reasons"])
        if reason:
            self.assertIn(reason, result["reasons"])

    def test_schema_and_frozen_venues(self):
        Draft7Validator.check_schema(SCHEMA)
        venues = SCHEMA["properties"]["l4_comparables"]["items"]["properties"]["venue"]
        ladder = json.loads((AR / "venue_tiers.json").read_text())
        self.assertEqual(
            set(venues["enum"]), {v["name"] for v in ladder if v["level"] == "L4"}
        )

    def test_pass_is_pure(self):
        card = valid_card()
        original = copy.deepcopy(card)
        self.assertEqual(assess(card), {"status": "PASS", "reasons": []})
        self.assertEqual(card, original)

    def test_honest_uncertainty_is_schema_valid(self):
        card = valid_card()
        card.update(
            overlap_scope="UNKNOWN",
            novelty_reviewed=False,
            l4_recommended=False,
            downstream=[],
            routes=[],
            l4_comparables=[],
            claim="",
            l3_doi="",
            independent_routes_confirmed=False,
            decisive_test_minutes=0,
        )
        Draft7Validator(SCHEMA).validate(card)
        self.assert_hold(card, "novelty_unconfirmed")

    def test_only_supported_full_overlap_stops(self):
        card = valid_card()
        card.update(
            overlap_scope="FULL",
            overlap="Theorem 7 covers every tree, p. 4",
            routes=[],
            downstream=[],
            l4_comparables=[],
            l4_recommended=False,
        )
        self.assertEqual(assess(card), {"status": "STOP", "reasons": [card["overlap"]]})
        for change in (
            {"overlap_scope": "PARTIAL"},
            {"overlap_scope": "UNKNOWN"},
            {"overlap": "待查"},
            {"novelty_reviewed": False},
            {"independent_review": ""},
            {"claim": ""},
        ):
            with self.subTest(change=change):
                self.assert_hold({**card, **change})

    def test_malformed_or_unbound(self):
        for card in (
            None,
            {},
            [],
            dict(valid_card(), project_id=" "),
            dict(valid_card(), input_sha256="x" * 64),
            dict(valid_card(), downstream=[None]),
            dict(valid_card(), status="PASS"),
        ):
            self.assert_hold(card)
        for field in SCHEMA["required"]:
            card = valid_card()
            del card[field]
            with self.subTest(missing=field):
                self.assert_hold(card)

    def test_increment_review_and_cost(self):
        for key in (
            "problem",
            "claim",
            "impact",
            "prior_method_exclusion",
            "l3_comparison",
            "independent_review",
            "baseline",
            "decisive_test",
            "expected_gain",
            "stop_rule",
        ):
            with self.subTest(key=key):
                self.assert_hold(dict(valid_card(), **{key: " 待查 "}), key)
        card = valid_card()
        self.assert_hold(
            dict(card, claim="  " + card["baseline"]), "claim_repeats_baseline"
        )
        for flag in (
            "novelty_reviewed",
            "independent_routes_confirmed",
            "l4_recommended",
        ):
            self.assert_hold(dict(card, **{flag: False}))
        for value in (None, 0, -1, 61, 1.2, True, "5"):
            self.assert_hold(dict(card, decisive_test_minutes=value))

    def test_distinct_downstream_and_routes(self):
        for change in (
            {"doi": "https://doi.org/10.0000/WORK2"},
            {"doi": "10.0000/work2#section"},
            {"location": "n/a"},
        ):
            card = valid_card()
            card["downstream"][0].update(change)
            self.assert_hold(card, "downstream<3")
        card = valid_card()
        card["routes"][1]["method"] = " LEAF  induction "
        self.assert_hold(card, "routes<2")
        card = valid_card()
        card["routes"][1]["failure_test"] = card["routes"][0]["failure_test"]
        self.assert_hold(card, "distinct_failure_tests<2")

    def test_benchmarks(self):
        for change in (
            {"doi": "doi: 10.0000/TREE2"},
            {"doi": "10.48550/arXiv.9912.12345"},
            {"doi": "10.0000/paths"},
            {"venue": "Combinatorica"},
            {"year": 2023},
            {"location": ""},
            {"comparison": "TODO"},
        ):
            card = valid_card()
            card["l4_comparables"][0].update(change)
            with self.subTest(change=change):
                self.assert_hold(card)
        self.assert_hold(dict(valid_card(), l3_doi="unknown"), "l3_doi")

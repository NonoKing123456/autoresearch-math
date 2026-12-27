import copy
import json
from pathlib import Path
import tempfile
import unittest

from autoresearch.l4_screen import screen

ROUND = Path(__file__).resolve().parents[1] / "research-review" / "l4-round1"


@unittest.skipUnless(ROUND.exists(), "private frozen rounds are not distributed")
class Screening(unittest.TestCase):
    def test_frozen_batch(self):
        result = screen(ROUND / "round.json")
        self.assertEqual(result, json.loads((ROUND / "decision.json").read_text()))
        self.assertEqual([c["status"] for c in result["cards"]], ["STOP", "HOLD"])
        self.assertIsNone(result["nomination"])
        self.assertFalse(result["metered"])
        self.assertEqual(result["planning_minutes"], 120)

    def test_second_round_is_separate_from_auxiliary_result(self):
        folder = ROUND.with_name("l4-round2")
        result = screen(folder / "round.json")
        self.assertEqual(result, json.loads((folder / "decision.json").read_text()))
        self.assertIsNone(result["nomination"])
        self.assertEqual([x["status"] for x in result["cards"]], ["HOLD", "HOLD"])
        self.assertTrue(result["cards"][0]["evidence_sha256"])
        for card in result["cards"]:
            self.assertIn("independent_routes_unconfirmed", card["reasons"])

    def test_third_round_does_not_promote_partial_results(self):
        folder = ROUND.with_name("l4-round3")
        result = screen(folder / "round.json")
        self.assertEqual(result, json.loads((folder / "decision.json").read_text()))
        self.assertIsNone(result["nomination"])
        self.assertFalse(result["metered"])
        a, b = result["cards"]
        for card in (a, b):
            self.assertEqual(card["status"], "HOLD")
            self.assertIn("concurrency_unconfirmed", card["reasons"])
            self.assertIn("novelty_unconfirmed", card["reasons"])
        self.assertGreaterEqual(len(a["evidence_sha256"]), 5)
        self.assertTrue(b["evidence_sha256"])

    def test_at_most_one_and_budget(self):
        data = json.loads((ROUND / "round.json").read_text())
        data.update(
            queue_capacity_verified=True,
            concurrency_confirmed_within_two=True,
            worker_minutes=dict(A=20, B=25, literature=40, review=20),
        )
        b = data["cards"][1]
        b.update(
            files=["record.md"],
            novelty_reviewed=True,
            overlap_scope="NONE",
            independent_routes_confirmed=True,
            impact="theorem",
            prior_method_exclusion="lemma",
            l3_comparison="report",
            downstream=[dict(doi="10.0000/" + str(i), location="§1") for i in range(3)],
            decisive_test_minutes=10,
        )
        a = data["cards"][0] = copy.deepcopy(b)
        a.update(id="A", decisive_test_minutes=15)
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "batch" / "round.json"
            path.parent.mkdir()
            (Path(folder) / "red-math.md").write_text("independent review")
            path.with_name("record.md").write_text("test")

            def check():
                path.write_text(json.dumps(data))
                return screen(path)["nomination"]

            self.assertEqual(check(), "B")
            b.update(overlap_scope="PARTIAL", overlap="仅部分重叠")
            self.assertEqual(check(), "A")
            self.assertEqual(screen(path)["cards"][1]["status"], "HOLD")
            b.update(overlap_scope="NONE", overlap="", impact="待查")
            self.assertEqual(check(), "A")
            b.update(impact="theorem", decisive_test_minutes=61)
            self.assertEqual(check(), "A")
            b.update(decisive_test_minutes=10)
            b["downstream"][1]["doi"] = "https://doi.org/10.0000/0"
            self.assertEqual(check(), "A")
            data["worker_minutes"]["review"] = 21
            self.assertIsNone(check())
            path.with_name("record.md").unlink()
            with self.assertRaises(ValueError):
                check()

"""Offline tests of three-track concurrency and classification."""

import unittest
from collections import Counter

from autoresearch.track_budget import choose, classify, quotas


class TrackBudgetTests(unittest.TestCase):
    def test_rounding(self):
        self.assertEqual(quotas(20), {"L3": 8, "L4": 9, "L5": 3})
        self.assertEqual(quotas(1), {"L3": 0, "L4": 1, "L5": 0})
        self.assertEqual(quotas(2), {"L3": 1, "L4": 1, "L5": 0})
        self.assertEqual(quotas(3), {"L3": 1, "L4": 1, "L5": 1})
        self.assertEqual(quotas(4), {"L3": 1, "L4": 2, "L5": 1})
        with self.assertRaises(ValueError):
            quotas(-1)

    def test_fill_to_capacity(self):
        for n in range(81):
            with self.subTest(n=n):
                target = quotas(n)
                self.assertEqual(sum(target.values()), n)
                for level, weight in quotas(20).items():
                    self.assertLess(abs(target[level] * 20 - n * weight), 20)
                active = Counter()
                for _ in range(n):
                    active[choose(n, active, reversed(target))] += 1
                self.assertEqual(active, Counter(target))
                self.assertIsNone(choose(n, active, target))

    def test_borrow_and_return_slots_as_jobs_finish(self):
        active = Counter()
        for _ in range(20):
            active[choose(20, active, ["L3", "L4"])] += 1
        self.assertEqual(active, {"L3": 9, "L4": 11})
        for finished in ["L4", "L3", "L4"]:
            active[finished] -= 1
            level = choose(20, active, quotas(20))
            self.assertEqual(level, "L5")
            active[level] += 1
        self.assertEqual(active, quotas(20))

    def test_skew_and_unavailable_tracks(self):
        self.assertEqual(choose(20, {"L3": 12, "L4": 6}, ["L4", "L5"]), "L5")
        self.assertEqual(choose(20, {"L3": 8, "L4": 10}, ["L3", "L4"]), "L3")
        self.assertEqual(choose(1, {}, ["L5"]), "L5")
        self.assertIsNone(choose(20, {}, ["unknown"]))
        self.assertIsNone(choose(20, {}, []))
        self.assertIsNone(choose(3, {"L5": 6}, ["L3"]))

    def test_classification(self):
        for level in ("L3", "L4", "L5"):
            scout = {"expected_level": level}
            self.assertEqual(classify(scout), level)
            for status in ("HOLD", "STOP"):
                self.assertEqual(classify(scout, {"status": status}), "L3")
            self.assertEqual(classify(scout, {"status": "PASS"}), "L4")
            expected = "L5" if level == "L5" else "L4"
            self.assertEqual(classify(scout, {"status": "PASS", "l5_confirmed": True}), expected)
        self.assertEqual(classify({}), "L3")
        self.assertEqual(classify({"expected_level": "L2"}, {"status": "PASS"}), "L3")


if __name__ == "__main__":
    unittest.main()

"""High-track admission and topic restrictions in an isolated registry."""
from __future__ import annotations

from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_refill import SOURCE, ar, autoscout, candidate, output, selection


class RefillPolicyTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        base = root / "autoresearch"
        (base / "runs").mkdir(parents=True)
        paths = patch.multiple(ar, ROOT=root, AR=base, RUNS=base / "runs", REG=base / "registry.json",
                               HIST=base / "history.jsonl", SCHEMAS=SOURCE / "schemas")
        paths.start()
        self.addCleanup(paths.stop)
        output(ar.REG, {"wip_limit": 4, "projects": []})
        self.round = autoscout.new_round_dir()
        self.item = candidate()
        self.pick = selection()

    def write(self):
        output(self.round / "scout_prob.json", {
            "domain": "probability", "searches_performed": ["fixture"],
            "candidates": [self.item], "rejected": [],
        })
        output(self.round / "triage.json", {"selected": [self.pick], "rejected": [], "notes": "fixture"})

    def admit(self):
        self.write()
        return autoscout.create_projects(self.round, 4, lambda msg: None)

    def test_selection_respects_bucket_policy_and_default(self):
        reg = ar.load_reg()
        self.assertEqual([k for k, _ in autoscout.pick_buckets(reg, [])], ["prob", "optim", "game"])
        allowed = ["prob", "linear", "comb"]
        reg["scout_buckets"] = allowed
        self.assertEqual([k for k, _ in autoscout.pick_buckets(reg, ["prob"])], ["linear", "comb", "prob"])
        self.assertCountEqual([k for k, _ in autoscout.pick_buckets(reg, allowed * 5)], allowed)
        for invalid in (None, [], "linear", ["prob", "prob"], ["unknown"]):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                autoscout.pick_buckets({**reg, "scout_buckets": invalid}, [])

    def test_recheck_whitelist_after_scouting(self):
        self.write()
        reg = ar.load_reg()
        reg["scout_buckets"] = ["linear"]
        ar.save_reg(reg)
        self.assertNotIn(self.item["working_id"], autoscout.triage_task(reg, self.round, 2))
        self.assertEqual(self.admit(), [])
        self.assertEqual(ar.load_reg()["projects"], [])

    def test_matrix_analysis_restores_the_missing_pick_only_on_replay(self):
        self.assertEqual(ar.domain_bucket("Matrix-analysis"), "矩阵/线代")
        self.assertEqual(ar.domain_bucket("functional analysis"), "分析/特殊函数")
        self.assertEqual(ar.domain_bucket("spectral graph theory"), "组合/图论")
        self.assertEqual(ar.domain_bucket("probability and matrix analysis"), "概率/统计")
        self.assertEqual(ar.domain_bucket(None), "其他")
        reg = ar.load_reg()
        reg.update(wip_limit=3, scout_buckets=["prob", "linear", "comb"])
        ar.save_reg(reg)
        self.assertEqual(self.admit(), ["moment-problem"])
        matrix = candidate("sector")
        matrix.update(title="Sharp sector constants", domain_bucket="矩阵/线代")
        matrix["source"]["location_in_source"] = "Question 7"
        pick = {**selection("sector-constant"), "working_id": "sector",
                "title": matrix["title"], "domain": "matrix analysis and operator theory"}
        output(self.round / "scout_linear.json", {"domain": pick["domain"], "searches_performed": ["fixture"],
                                                  "candidates": [matrix], "rejected": []})
        output(self.round / "triage.json", {"selected": [pick, self.pick], "rejected": [], "notes": "fixture"})
        self.assertEqual(autoscout.create_projects(self.round, 2, lambda msg: None), ["sector-constant"])
        self.assertEqual(autoscout.create_projects(self.round, 1, lambda msg: None), [])
        restored = ar.load_reg()["projects"]
        self.assertEqual([p["id"] for p in restored], ["moment-problem", "sector-constant"])
        self.assertEqual(restored[1]["stage"], "SCOUT")
        self.assertEqual(restored[1]["gates"], dict.fromkeys(ar.GATES, "PENDING"))

    def test_floor_is_not_a_full_result(self):
        for level in ("L0", "L1", "L2", "L6", "unknown"):
            with self.subTest(level=level):
                self.pick["expected_level"] = level
                self.assertEqual(self.admit(), [])
        self.pick["expected_level"] = "L3"
        self.assertEqual(self.admit(), [self.pick["project_id"]])
        self.assertEqual(ar.load_reg()["projects"][0]["gates"], dict.fromkeys(ar.GATES, "PENDING"))

    def test_empty_comparison_and_no_fallback(self):
        for field, key, value in (("l3_case", "argument", "  "), ("l3_case", "comparable_l3_papers", [" "]),
                                  ("slide_floor", "partial_result", "")):
            with self.subTest(key=key):
                self.item = candidate()
                self.item[field][key] = value
                self.assertEqual(self.admit(), [])

    def test_arxiv_aliases_and_distinct_numbered_problems(self):
        self.item["source"].update(doi_or_url="https://doi.org/10.1234/article",
                                   location_in_source="Conjecture 1.14, https://arxiv.org/pdf/2106.08674v2#page=6")
        self.assertEqual(self.admit(), ["moment-problem"])
        self.pick.update(project_id="renamed-paper", title="A new name")
        for alias in ("http://dx.doi.org/10.1234/ARTICLE?source=ref", "https://arxiv.org/abs/2106.08674v3",
                      "https://arxiv.org/pdf/2106.08674.pdf", "10.48550/arXiv.2106.08674"):
            with self.subTest(source=alias):
                self.item["source"].update(doi_or_url=alias, location_in_source="p. 6, Conj. 1.14")
                self.assertEqual(self.admit(), [])
        self.item["source"]["location_in_source"] = "Conjecture 1.1"
        self.assertEqual(self.admit(), ["renamed-paper"])

    def test_legacy_arxiv_and_distinct_subproblems(self):
        self.item["source"].update(doi_or_url="https://arxiv.org/abs/math/0701784v6",
                                   location_in_source="Conjecture 2.1 (a), p. 5")
        self.assertEqual(self.admit(), ["moment-problem"])
        self.pick.update(project_id="another-test", title="Alternate result")
        self.item["source"].update(doi_or_url="https://arxiv.org/pdf/math/0701784v4.pdf#page=3",
                                   location_in_source="Conjecture 2.1(a)")
        self.assertEqual(self.admit(), [])
        self.item["source"]["location_in_source"] = "Conjecture 2.1(b)"
        self.assertEqual(self.admit(), ["another-test"])


if __name__ == "__main__":
    unittest.main()

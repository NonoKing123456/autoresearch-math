"""Synthetic local reports. Change one requirement at a time from a passing control."""
from copy import deepcopy
import json
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "autoresearch"))
import ar
import evidence
import lineage


class EvidenceTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        self.enterContext(patch.object(ar, "RUNS", root))
        self.p = dict(id="case", track="high", stage="GATE3_CALIBRATE", ai_policy="synthetic")
        self.d = ar.rundir("case")
        self.d.mkdir()
        self.claim = "For each integer n, n + 0 = n."
        (self.d / "PROOF_NOTE.md").write_text(self.claim + " This follows by definition.")
        self.prove = dict(project_id="case", status="PROVED", proof_note_path="PROOF_NOTE.md",
                          main_claims=[self.claim], genuinely_new_idea=True, open_gaps=[],
                          dependencies=[], suggested_checks=[])
        self.write("prove", self.prove)

    def write(self, role, data):
        path = self.d / (ar.ROLES[role]["out"] if role in ar.ROLES else role)
        path.write_text(json.dumps(data), encoding="utf-8")
        return path

    def expect(self, gate, ok=True, match=None):
        errors = [msg for good, msg in evidence.requirements(ar, self.p, gate) if not good]
        self.assertEqual(ok, not errors, errors)
        if match:
            self.assertIn(match, "\n".join(errors))

    def test_g0_valid_and_malformed(self):
        pre = dict(project_id="case", query="integer addition", crossref=dict(
            status="ok", count=1, items=[dict(title="Integer addition")]),
            open_problems_nla=dict(status="ok", hits=[]))
        speed = dict(self.prove, status="PARTIAL", open_gaps=["unresolved step"])
        self.write("precedent_report.json", pre)
        self.write("speedtest", speed)
        self.expect("G0")
        for bad in ({}, dict(pre, project_id="wrong"), dict(pre, query=" "), dict(pre, crossref=[])):
            self.write("precedent_report.json", bad)
            self.expect("G0", False)
        self.write("precedent_report.json", pre)
        for bad in ([], {}, dict(speed, open_gaps=[]), dict(speed, project_id="other"), self.prove):
            self.write("speedtest", bad)
            self.expect("G0", False)
        (self.d / "speedtest_report.json").write_text("{")
        self.expect("G0", False)

    def test_g1_proof_and_weight(self):
        wc = dict(project_id="case", projected_level_as_is="L3", projected_venue_as_is="Journal",
                  verdict="L3_READY", gaps_to_L3=[], next_target="", comparable_l3_papers=["10.0000/test"],
                  confidence="HIGH")
        self.write("weigh", wc)
        self.expect("G1")
        self.write("weigh", dict(wc, comparable_l3_papers=[]))
        self.expect("G1", False)
        self.p["track"] = "standard"
        for bad in (dict(open_gaps=["gap"]), dict(main_claims=[" "]), dict(main_claims=["different"]),
                    dict(proof_note_path="other.md"), dict(project_id="other"), dict(extra_field="value")):
            self.write("prove", dict(self.prove, **bad))
            self.expect("G1", False)
        (self.d / "prove_report.json").unlink()
        self.expect("G1", False)
        self.write("prove", self.prove)
        self.expect("G1")
        os.utime(self.d / "prove_report.json", (1, 1))
        self.expect("G1", False, "older")

    def verification(self):
        rt = dict(project_id="case", verdict="PASS", correctness_issues=[], classical_reduction_risks=[],
                  novelty_and_collision_risks=[], scope_or_quantifier_gaps=[],
                  strongest_objection="Checked base case", required_fixes=[], confidence="HIGH")
        self.write("redteam", rt)
        self.write("redteam2", dict(rt, strongest_objection="Checked domain"))
        (self.d / "verify").mkdir()
        (self.d / "verify" / "check.py").write_text("print(1+0)")
        check = dict(claim=self.claim, script="verify/check.py", command="python verify/check.py",
                     exit_code=0, result="PASS", decisive_output="1")
        ver = dict(project_id="case", verdict="PASS", method="exact addition", checks=[check],
                   proof_checks=[dict(claim=self.claim, result="PASS",
                                     derivation="Addition is defined recursively by n+0=n and n+S(m)=S(n+m).")],
                  coverage_gaps=[], independence_statement="Derived from definitions")
        self.write("verify", ver)
        return rt, ver

    def test_g2_detail_veto_and_rerun(self):
        rt, ver = self.verification()
        self.expect("G2")
        for bad in (dict(result="FAIL"), dict(result="NOT_RUN"), dict(exit_code=1), dict(command="  "),
                    dict(command="python verify/other/check.py"),
                    dict(script="absent.py"), dict(decisive_output=""), dict(command="python other.py")):
            with self.subTest(bad=bad):
                self.write("verify", dict(ver, checks=[dict(ver["checks"][0], **bad)]))
                self.expect("G2", False)
        self.write("attest_G2A.json", dict(project_id="case", check="G2A", result="PASS", commands=[]))
        for bad in (dict(coverage_gaps=["main theorem"]), dict(verdict="FAIL"),
                    dict(proof_checks=[]), dict(independence_statement="")):
            self.write("verify", dict(ver, **bad))
            self.expect("G2", False)
        (self.d / "verify.json").unlink()
        self.expect("G2", False)
        self.write("verify", ver)
        self.expect("G2")
        self.write("redteam2", rt)
        self.expect("G2", False, "duplicates")
        self.write("redteam2", dict(rt, required_fixes=["check proof"]))
        self.expect("G2", False, "required fixes")

    def test_individual_negative_reports_are_ingestible_but_block_promotion(self):
        rt, ver = self.verification()
        for role, report in [
            ("verify", dict(ver, verdict="FAIL", checks=[dict(ver["checks"][0], result="FAIL", exit_code=1)])),
            ("redteam2", dict(rt, verdict="REVISE_PROOF", required_fixes=["Restore the missing case"])),
        ]:
            with self.subTest(role=role):
                self.assertEqual(evidence.report_errors(ar, "case", role, report), [])
                self.write(role, report)
                self.expect("G2", False)
                self.write("verify", ver)

    def test_g2_independent_theoretical_record(self):
        _, ver = self.verification()
        proof = dict(claim=self.claim, derivation="Use the defining identity for addition.", result="PASS")
        for item, ok in ((proof, True), (dict(proof, derivation=" "), False), (dict(proof, result="FAIL"), False)):
            self.write("verify", dict(ver, checks=[], proof_checks=[item]))
            self.expect("G2", ok)

    def calibration(self):
        venues = ["Duke Mathematical Journal", "Communications on Pure and Applied Mathematics"]
        scope = dict(project_id="case", original_target=self.claim, final_theorems=[self.claim], scope_changes=[],
                     scope_changed=False, search_queries=["addition identity"], closest_prior=[], known_result="NONE",
                     significance_after_scope="general case", projected_level="L4", verdict="PASS",
                     trace_summary_zh="测试", confidence="HIGH")
        cal = dict(project_id="case", overall_publishability="STRONG_JOURNAL_PAPER", paper_archetype="research",
                   venue_evaluations=[], recommended_primary_venue=venues[0], recommended_fallback_venue=venues[1],
                   desk_reject_triggers_to_fix=[], must_strengthen_before_submission=[])
        ref = dict(project_id="case", journal=venues[0], recommendation="ACCEPT", summary="test",
                   major_concerns=[], minor_concerns=[], novelty_assessment="novel",
                   significance_assessment="significant", required_changes=[])
        data = {"scope": scope}
        for i, title in enumerate(venues):
            row = ar.venue_row(title)
            journal = dict(title=title, publisher=row["openalex"]["publisher"], issn=row["issn"])
            works = [dict(title=f"Integer addition {i}-{j}", doi=f"10.0000/p{i}-{j}", source="query", published="2025-01")
                     for j in range(5)]
            data[f"bench_{i}.json"] = dict(journal=journal, query="integer addition", works=works)
            cal["venue_evaluations"].append(dict(journal_name=title, issn=row["issn"],
                benchmark_comparison=f"Compare {works[0]['doi']}", desk_reject_risk="LOW",
                fit_verdict="RECOMMENDED", top_editor_objection="length"))
        data.update(calibrate=cal, referee=ref)
        return data

    def test_benchmark_filler_tagged(self):
        with patch.dict(sys.modules, {"requests": Mock()}):
            sys.modules.pop("venue_benchmark", None)
            import venue_benchmark
            get = venue_benchmark.requests.get
            get.return_value.json.side_effect = [
                {"message": {"items": [{"title": ["Integer addition"], "DOI": f"10.0000/{number}"}]}}
                for number in range(2)
            ]
            works = venue_benchmark.fetch_benchmark_works("0012-7094", "integer addition", 2024, 2)
        self.assertEqual(["query", "latest"], [w["source"] for w in works])

    def test_high_track_through_orchestrator(self):
        self.enterContext(patch.object(ar, "REG", self.d / "registry.json"))
        self.write("registry.json", dict(projects=[self.p]))
        self.write("precedent_report.json", dict(project_id="case", query="integer addition",
                   crossref=dict(status="ok", items=[dict(title="Integer addition")]),
                   open_problems_nla=dict(status="ok", hits=[])))
        self.write("speedtest", dict(self.prove, status="PARTIAL", open_gaps=["unresolved step"]))
        self.write("weigh", dict(project_id="case", projected_level_as_is="L4", projected_venue_as_is="Journal",
                   verdict="L3_READY", gaps_to_L3=[], next_target="", comparable_l3_papers=["10.0000/test"],
                   confidence="HIGH"))
        self.verification()
        for role, value in self.calibration().items():
            self.write(role, value)
        for role in ("speedtest", "prove", "weigh", "verify", "redteam", "redteam2", "scope", "calibrate", "referee"):
            self.p.setdefault("last_runs", {})[role] = dict(
                run_id=role, model=role, inputs=lineage.inputs(ar, self.p, role),
                report_digest=lineage.digest(self.d / ar.ROLES[role]["out"]),
                proof=lineage.proof(ar, self.p), verification=lineage.verification(ar, self.p))
        for gate in ("G0", "G1", "G2", "G3"):
            self.p["stage"] = ar.GATE_STAGE[gate]
            self.assertEqual([msg for ok, msg in ar.requirements(self.p, gate) if not ok], [])
        self.p["last_runs"]["redteam2"]["model"] = "redteam"
        self.assertFalse(all(ok for ok, msg in ar.requirements(self.p, "G2")))

    def test_g3_individual_defects(self):
        valid = self.calibration()

        def run(data, expected, msg=None):
            for role, value in data.items():
                self.write(role, value)
            self.expect("G3", expected, msg)

        run(valid, True)
        url = deepcopy(valid)
        url["calibrate"]["venue_evaluations"][0]["benchmark_comparison"] = "See https://doi.org/10.0000/P0-0."
        run(url, True)
        for path, value, why in [
            (("calibrate", "venue_evaluations", 0, "benchmark_comparison"), "10.0000/p0-00001", "comparison"),
            (("calibrate", "venue_evaluations", 0, "benchmark_comparison"), "10.0000/p0-0.1", "comparison"),
            (("calibrate", "venue_evaluations", 1, "fit_verdict"), "MISMATCH", "fallback"),
            (("scope", "known_result"), "FULL", "FULL"),
            (("scope", "search_queries"), [], "search_queries"),
            (("scope", "final_theorems"), ["n + 0 = N"], "main claims"),
            (("scope", "projected_level"), "L3", "scope cap"),
            (("referee", "journal"), valid["calibrate"]["recommended_fallback_venue"], "primary"),
            (("calibrate", "venue_evaluations", 0, "fit_verdict"), "MISMATCH", "MISMATCH"),
            (("calibrate", "venue_evaluations", 0, "issn"), "0000-0000", "ISSN"),
            (("bench_1.json", "journal", "publisher"), "Duke University Press", "publishers"),
            (("bench_0.json", "works", 1, "doi"), "https://doi.org/10.0000/P0-0", "distinct relevant"),
            (("bench_0.json", "works", 1, "doi"), "10.0000/p1-0", "across journals"),
            (("bench_0.json", "works", 1, "published"), "2023", "distinct relevant"),
            (("bench_0.json", "works", 1, "published"), "3000", "distinct relevant"),
            (("bench_0.json", "works", 1, "title"), "Unrelated", "distinct relevant"),
            (("bench_0.json", "works", 1, "source"), "latest", "distinct relevant"),
        ]:
            with self.subTest(path=path, value=value):
                broken = deepcopy(valid)
                obj = broken
                for key in path[:-1]:
                    obj = obj[key]
                obj[path[-1]] = value
                run(broken, False, why)

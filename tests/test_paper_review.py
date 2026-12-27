"""Offline paper selection replays. Only the disposable runner can write a usage log."""
import copy
import json
import os
from pathlib import Path
import shlex
import shutil
import sys
import tempfile
import unittest
from unittest.mock import patch

from autoresearch import paper_review as review

PID = "private-example"
KEY = "a" * 64
TARGET = "Determine the matching number for every cycle and every weighted cycle."
CLAIM = "Every cycle with n vertices has matching number floor(n/2)."
NOTE = "Take consecutive disjoint pairs along the path left after cutting one edge."
GAP = "The argument does not cover nonconstant weights."


def answer(kind):
    """Format fixture only. Cycle matching is elementary and no novelty is asserted."""
    original = dict(kind="ORIGINAL", title="Matching in finite graphs", authors="Example",
                    locator="10.1234/synthetic", location="Question 6",
                    version="2020", result_type="QUESTION", passage="Determine the matching number",
                    theorem="The question asks for both weighted and unweighted cases.")
    closest = dict(kind="CLOSEST", title="Matching on paths", authors="Another",
                   locator="https://example.org/paths", location="Theorem 1",
                   version="2022", result_type="THEOREM", passage="a matching of half the order",
                   theorem="For a path, a matching of half the order rounded down exists.")
    check = dict(claim=CLAIM, proof_file=review.ROUTES[kind][1], excerpt=NOTE, proof="COMPLETE",
                 derivation="A matching uses two distinct vertices per edge, so has size at most "
                            "floor(n/2). The pairs (1,2), (3,4), ... attain that bound.",
                 strongest_locator=closest["locator"], comparison="The original question includes weighted cycles.",
                 equivalence_test="Cutting an edge of a cycle changes its set of possible matchings.",
                 direct_test="The path result alone does not state the upper bound on the cycle.",
                 attribution="The elementary vertex count supplies the missing upper bound.",
                 novelty="INCREMENT")
    searches = [dict(database=db, query="Matching in graphs", finding="Located a synthetic matching problem.")
                for db in ("Index A", "Index B")]
    partial = kind == "partial"
    result = dict(project_id=PID, kind=kind, snapshot=KEY, title="Matching number of cycles",
                statement=("Assume n is at least three. " if partial else "") + CLAIM,
                query="Matching in graphs", verdict="ADMIT", independent=True, high_confidence=True,
                originals_read=True, standalone=True, scope=review.ROUTES[kind][3],
                scope_check="The stated maximum disjoint edge count is precisely the matching number.",
                remainder=GAP if partial else "", claims=[CLAIM], checks=[check], open_issues=[],
                sources=[original, closest], searches=searches,
                reason="A complete synthetic example for exercising the admission interface.",
                next_step="Recheck the sharp bound and the odd cycle construction independently.",
                gaps=[dict(gap=GAP, independent_of_gap=True,
                           explanation="No edge weights occur in the selected counting result.")] if partial else [])
    result["contribution"] = dict(claim=CLAIM,
        obstacle="A subgraph construction alone cannot exclude larger matchings.",
        advance="An upper bound follows from assigning two distinct vertices to each edge.",
        impact="The upper bound shows that the subgraph construction attains the optimum.",
        exclusions=[dict(locator=original["locator"], difference="The question gives no matching size."),
                    dict(locator=closest["locator"], difference="The earlier theorem concerns paths alone.")])
    if not partial:
        result["coverage"] = [dict(obligation=CLAIM, claims=[CLAIM],
                                  derivation="Upper and lower bounds agree for odd and even cycles.")]
    return result


BACKEND = """
import json, os, sys
from pathlib import Path
role, search, sandbox, schema = sys.argv[1:]
assert (role, search, sandbox) == ('paper_review', '1', 'read-only')
prompt = sys.stdin.read()
assert 'unpublished' in prompt and 'equivalence' in prompt and 'Never disclose' in prompt
response = json.loads(Path(__file__).with_name('response.json').read_bytes())
spec = json.loads(Path(schema).read_bytes())['properties']
for name in ('project_id', 'snapshot', 'kind'):
    assert spec[name]['const'] == response[name] and response[name] in prompt
for hidden in ('speed_validation.json', 'priority_review.json', 'manifest.json', 'weight_check.json'):
    assert not Path(hidden).exists()
assert 'SECRET' not in prompt and 'SECRET' not in Path('references.json').read_text()
assert 'Matching on paths' in Path('references.json').read_text()
note = Path(response['checks'][0]['proof_file'])
assert note.is_file() and not note.stat().st_mode & 0o222
assert not note.with_name('run.py').exists()
if os.getenv('ALTER_COPY'):
    note.unlink()
print(json.dumps(response))
"""


class PaperTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        for kind, (report, note, status, _) in review.ROUTES.items():
            path = self.root / kind
            (path / note).parent.mkdir(parents=True)
            (path / note).write_text(NOTE)
            (path / note).with_name("run.py").write_text("raise RuntimeError")
            partial = kind == "partial"
            (path / report).write_text(json.dumps(dict(project_id=PID, status=status,
                open_gaps=[GAP] if partial else [], main_claims=[CLAIM, "Other claim"] if partial else [CLAIM])))
            (path / "scout_candidate.json").write_text(json.dumps(dict(problem_statement=TARGET if partial else CLAIM)))
            for hidden in ("manifest.json", "speed_validation.json", "weight_check.json"):
                (path / hidden).write_text("SECRET")
            (path / "priority_review.json").write_text(json.dumps(dict(verdict="SECRET",
                sources=[dict(answer(kind)["sources"][1], result="SECRET")])))

    def validate(self, data, kind="partial"):
        return review.validate(PID, kind, KEY, self.root / kind, data)

    def test_public_title_error_is_narrow(self):
        data = answer("partial")
        with self.assertRaises(review.QueryFormatError):
            self.validate(dict(data, query="matching absentkeyword"))
        for change in (dict(query=PID), dict(query="/workspace/private"), dict(standalone=False),
                       dict(snapshot="b" * 64)):
            with self.assertRaises(ValueError) as caught:
                self.validate(dict(data, **change))
            self.assertNotIsInstance(caught.exception, review.QueryFormatError)

    def test_isolated_real_runner(self):
        runner = self.root / "autoresearch"
        runner.mkdir()
        shutil.copy(review.AR / "worker_runner.py", runner)
        (self.root / "worker.py").write_text(BACKEND)
        command = shlex.join([sys.executable, "-B", str(self.root / "worker.py"),
                               "{role}", "{search}", "{sandbox}", "{schema}"])
        self.enterContext(patch.object(review, "AR", runner))
        self.enterContext(patch.dict(os.environ, AUTORESEARCH_WORKER_CMD=command, ALTER_COPY=""))
        for kind in review.ROUTES:
            expected = answer(kind)
            (self.root / "response.json").write_text(json.dumps(expected))
            self.assertEqual(review.review(PID, kind, KEY, self.root / kind), expected)
        os.environ["ALTER_COPY"] = "1"
        with self.assertRaisesRegex(ValueError, "modified"):
            review.review(PID, kind, KEY, self.root / kind)
        self.assertEqual((self.root / kind / review.ROUTES[kind][1]).read_text(), NOTE)
        for line in (runner / "usage_log.jsonl").read_text().splitlines():
            self.assertFalse(Path(json.loads(line)["out_file"]).parent.exists())

    def test_replay_and_nonadmission(self):
        for kind in review.ROUTES:
            data = answer(kind)
            self.assertEqual(self.validate(data, kind), "ADMIT")
            minimal = {k: data[k] for k in ("project_id", "kind", "snapshot", "reason", "next_step")}
            self.assertEqual(self.validate(dict(minimal, verdict="WAIT"), kind), "WAIT")
            for verdict in ("ADMIT", "DECLINE", "REVISE"):
                with self.assertRaises(ValueError):
                    self.validate(dict(minimal, verdict=verdict), kind)
            repair = dict(claim=CLAIM, proof_file=review.ROUTES[kind][1], excerpt=NOTE,
                          defect="The proof omits the possibility of a single unmatched vertex.")
            revised = dict(minimal, verdict="REVISE", independent=True, high_confidence=True, revision=repair)
            self.assertEqual(self.validate(revised, kind), "REVISE")
            with self.assertRaises(ValueError):
                self.validate(dict(revised, revision=dict(repair, excerpt="fabricated proof excerpt")), kind)
        with self.assertRaises(ValueError):
            self.validate(dict(answer("speed"), remainder=GAP), "speed")

    def test_decline_requires_substantiated_coverage(self):
        data = answer("speed")
        data.pop("contribution")
        data.update(verdict="DECLINE", standalone=False, searches=[], query="", sources=data["sources"][1:],
                    reason="Deleting a cycle edge and counting matched vertices gives the result immediately.")
        with self.assertRaises(ValueError):
            self.validate(data, "speed")
        data["checks"][0]["novelty"] = "ROUTINE"
        self.assertEqual(self.validate(data, "speed"), "DECLINE")
        for change in (dict(high_confidence=False), dict(sources=[]), dict(checks=[]), dict(originals_read=False)):
            with self.assertRaises(ValueError):
                self.validate(dict(data, **change), "speed")

    def test_contradictions_in_scope_and_proof(self):
        data = answer("partial")
        for statement in ("We solve the following problem. " + TARGET, TARGET + " For all weights.",
                          "For every n, the cycle of order n has n pairwise disjoint edges."):
            with self.assertRaises(ValueError):
                self.validate(dict(data, statement=statement))
        path = self.root / "partial/prove_report.json"
        path.write_text(json.dumps(dict(json.loads(path.read_bytes()), open_gaps=[CLAIM])))
        data["gaps"][0]["gap"] = CLAIM
        with self.assertRaises(ValueError):
            self.validate(data)
        path = self.root / "speed/speedtest_report.json"
        path.with_name("scout_candidate.json").write_text(json.dumps(dict(problem_statement=TARGET)))
        path.write_text(json.dumps(dict(json.loads(path.read_bytes()), main_claims=[CLAIM, "Weighted claim"],
                                        suggested_checks=["Check the weighted case separately."])))
        data = answer("speed")
        with self.assertRaises(ValueError):
            self.validate(data, "speed")
        data["statement"] = TARGET
        with self.assertRaises(ValueError):
            self.validate(data, "speed")

    def test_publication_conflicts_and_duplicate_searches(self):
        data = answer("partial")
        original, closest = data["sources"]
        followup = dict(closest, kind="FOLLOWUP", theorem=data["statement"], locator="10.1234/later")
        data["contribution"]["exclusions"].append(dict(locator=followup["locator"],
            difference="The later result allegedly excludes the proposed setting."))
        with self.assertRaises(ValueError):
            self.validate(dict(data, sources=[original, closest, followup]))
        data["contribution"]["exclusions"].pop()
        for change in (dict(theorem=data["statement"]), dict(theorem=CLAIM), dict(passage=""),
                       dict(result_type="CONJECTURE")):
            with self.assertRaises(ValueError):
                self.validate(dict(data, sources=[original, dict(closest, **change)]))
        with self.assertRaises(ValueError):
            self.validate(dict(data, searches=[dict(data["searches"][0], database=db)
                                              for db in ("arXiv", "arxiv.org")]))
        sources = [dict(original, locator="https://arxiv.org/abs/2301.00001"),
                   dict(closest, locator="https://arxiv.org/pdf/2301.00001v2.pdf")]
        with self.assertRaises(ValueError):
            review._literature(dict(data, sources=sources))

    def test_new_auxiliary_does_not_rescue_known_core(self):
        data = answer("partial")
        core = data["checks"][0]
        core["novelty"] = "KNOWN"
        data["claims"].append("Other claim")
        data["checks"].append(dict(core, claim="Other claim", novelty="INCREMENT",
            derivation="Deleting a single edge leaves two vertices of degree one and gives a spanning path."))
        with self.assertRaisesRegex(ValueError, "core increment"):
            self.validate(data)
        data["contribution"]["claim"] = "Other claim"
        with self.assertRaisesRegex(ValueError, "core partial claim"):
            self.validate(data)

    def test_legacy_continuation_and_exact_speed_coverage(self):
        path = self.root / "speed"
        (path / "scout_candidate.json").unlink()
        (path / "CONTINUATION.md").write_text(CLAIM)
        data = answer("speed")
        self.assertEqual(self.validate(data, "speed"), "ADMIT")
        obligation = data["coverage"][0]
        for coverage in ([], [obligation] * 2, [dict(obligation, obligation="Other question")]):
            with self.assertRaises(ValueError):
                self.validate(dict(data, coverage=coverage), "speed")

    def test_no_unsupported_admission(self):
        valid = answer("partial")
        for change in [dict(snapshot="b"*64), dict(kind="speed"), dict(project_id="another"), dict(extra=True),
                       dict(independent=False), dict(high_confidence=False), dict(standalone=False),
                       dict(originals_read=False), dict(open_issues=[GAP]), dict(claims=[]), dict(checks=[]),
                       dict(statement="1=2"), dict(statement=TARGET), dict(remainder=""), dict(scope="FULL"),
                       dict(claims=[CLAIM + " "]), dict(gaps=[]), dict(gaps=valid["gaps"]*2),
                       dict(gaps=[dict(valid["gaps"][0], independent_of_gap=False)]),
                       dict(sources=valid["sources"][:1]), dict(searches=valid["searches"][:1]*2),
                       dict(query="secret theorem"), dict(query=PID), dict(query="Matching in graphs\n"),
                       dict(searches=[dict(valid["searches"][0], query=CLAIM), valid["searches"][1]])]:
            with self.subTest(change=change), self.assertRaises(ValueError):
                self.validate(dict(valid, **change))
        for change in [dict(novelty="KNOWN"), dict(novelty="UNCERTAIN"), dict(proof="GAP"),
                       dict(strongest_locator="10.1234/other"), dict(derivation=NOTE),
                       dict(proof_file="scout_candidate.json"), dict(excerpt=NOTE + "!"),
                       dict(derivation="x" * 100), dict(claim="Other claim")]:
            data = copy.deepcopy(valid)
            data["checks"][0].update(change)
            with self.subTest(change=change), self.assertRaises(ValueError):
                self.validate(data)

    def test_recheck_frozen_inputs(self):
        data = answer("partial")
        note = self.root / "partial/PROOF_NOTE.md"
        note.write_text("An unrelated note.")
        with self.assertRaises(ValueError):
            self.validate(data)
        note.unlink()
        note.symlink_to(self.root / "speed/speedtest_work/NOTE.md")
        with self.assertRaises(ValueError):
            self.validate(data)
        note.unlink()
        with self.assertRaises(ValueError):
            self.validate(data)


if __name__ == "__main__":
    unittest.main()

"""Offline end-to-end validation using disposable parked projects."""
import fcntl
import json
import os
from pathlib import Path
import shlex
import shutil
import subprocess
import sys
import unittest

import jsonschema

from autoresearch import priority_review as pr, review_routes, speed_validation as sv

if __package__:
    from . import test_priority_review as fixture
    from . import test_rolling_relay as relay
else:
    import test_priority_review as fixture
    import test_rolling_relay as relay


DETAIL = "Independent reconstruction of the finite domain and all cases."
SCRIPT = "verify/cases.py"
TARGET = "Original public question"
SOURCE = """terms = [n*n for n in range(3)]
if sum(terms) != 5:
    print('FAIL', terms)
    raise SystemExit(1)
print(f'PASS checked={len(terms)} total={sum(terms)}')
"""
OUTPUT = "PASS checked=3 total=5"
BACKEND = r"""
import json, os, subprocess, sys
from pathlib import Path
schema, role, search, sandbox, pid = sys.argv[1:]
assert (role, search, sandbox) == ('speed_validation', '0', 'workspace-write')
stamp = json.loads(Path(schema).read_text())['properties']['snapshot']['const']
task = sys.stdin.read()
assert stamp in task and 'EXHAUSTIVE' in task and 'SAMPLE' in task
root = Path(__file__).parent
assert not Path.cwd().is_relative_to(root)
assert Path('speedtest_work/NOTE.md').read_text() == 'private note'
assert Path('speedtest_work/details/table.md').is_file()
assert Path('G0_DIRECTOR_NOTE.md').is_file()
for name in ('speedtest_work/author.py', 'speed_review.json', 'priority_review.json',
             'priority_receipt.json', 'literature_review.json', 'speed_validation.json'):
    assert not Path(name).exists()
answer = json.loads((root / 'response.json').read_bytes())
answer.update(project_id=pid, snapshot=stamp)
mode = os.getenv('SIMULATE')
if mode == 'change':
    (root / 'runs' / pid / 'speedtest_work/details/table.md').write_text('updated input')
if mode == 'stop':
    (root / 'autopilot_exclude.txt').write_text(pid)
if mode == 'edit':
    Path('speedtest_work/NOTE.md').write_text('mutated local copy')
if answer['checks'] and mode != 'missing':
    code = Path('verify/cases.py')
    code.write_bytes((root / 'fixture.py').read_bytes())
    transcript = subprocess.check_output([sys.executable, code], text=True)
    if mode in ('empty', 'forged'):
        code.write_text('# no computation')
    if mode in ('echo', 'forged'):
        answer['checks'][0]['command'] = 'echo verify/cases.py'
    if mode in ('failure', 'forged'):
        transcript = 'FAILED no computation'
    answer['checks'][0]['decisive_output'] = transcript.strip()
    if mode != 'no_output':
        Path('verify/cases.py.stdout').write_text(transcript)
print(json.dumps(answer))
"""


def response():
    proof = dict(claim="Main result", derivation=DETAIL, result="PASS")
    check = dict(claim="Consequence", result="PASS", script=SCRIPT,
                 command="python " + SCRIPT, exit_code=0, decisive_output=OUTPUT,
                 coverage="EXHAUSTIVE", coverage_argument=DETAIL)
    obligation = dict(obligation=TARGET, claims=["Main result"], result="PASS",
                      derivation="The main result covers every case in the registered original question.")
    return dict(verdict="VALIDATED", method=DETAIL, original_target=TARGET, obligation_checks=[obligation],
                independence_statement=DETAIL, next_step=DETAIL, coverage_gaps=[],
                counterexample="", proof_checks=[proof], checks=[check])


class ValidationTests(unittest.TestCase):
    def setUp(self):
        upstream = fixture.PriorityTests()
        self.addCleanup(upstream.doCleanups)
        upstream.setUp()
        self.ar, self.p, self.d = upstream.ar, upstream.p, upstream.d
        for module in ("speed_validation.py", "review_routes.py", "literature_review.py", "literature_recall.py"):
            shutil.copy(Path(sv.__file__).with_name(module), self.ar)
        self.history = self.ar / "history.jsonl"
        self.history.write_text(json.dumps(dict(event="director_disposition", project="parked",
                                                stage="PARKED_BLOCKED", reason=review_routes.PROOF_PARK)))
        self.registry = upstream.registry
        self.before = self.registry.read_bytes()
        self.appendix = self.d / "speedtest_work/details/table.md"
        self.appendix.parent.mkdir()
        self.appendix.write_text("proof tables")
        (self.d / "speedtest_work/author.py").write_text("author code")
        stamp, _, manifest, _ = pr.inputs(self.d, self.p)
        prior = dict(fixture.response(), project_id="parked", snapshot=stamp, inputs=manifest)
        body = json.dumps(prior).encode()
        (self.d / pr.NAME).write_bytes(body)
        (self.d / pr.RECEIPT).write_text(json.dumps(pr.receipt(prior, body)))
        (self.ar / "backend.py").write_text(BACKEND)
        (self.ar / "fixture.py").write_text(SOURCE)
        self.answer = upstream.answer
        self.answer.write_text(json.dumps(response()))
        self.worker = shlex.join([sys.executable, str(self.ar / "backend.py"),
                                  "{schema}", "{role}", "{search}", "{sandbox}", "{project}"])

    def run_cli(self, mode="", rc=0):
        proc = subprocess.run([sys.executable, "-B", self.ar / "speed_validation.py", "--project", "parked"],
                              env=dict(os.environ, AUTORESEARCH_WORKER_CMD=self.worker, SIMULATE=mode),
                              text=True, capture_output=True, timeout=20)
        self.assertEqual(proc.returncode, rc, proc.stdout + proc.stderr)
        self.assertEqual(self.registry.read_bytes(), self.before)
        return json.loads(proc.stdout)["projects"]["parked"]

    def test_review_route_archive_and_replay(self):
        self.assertEqual(review_routes.route(self.p, self.history), "speed_validation")
        self.assertEqual(review_routes.status()["parked"]["validation"], "PENDING")
        row = self.run_cli()
        self.assertEqual((row["state"], row["verdict"]), ("REVIEWED", "VALIDATED"))
        self.assertIsNone(review_routes.route(self.p, self.history))
        status = review_routes.status()["parked"]
        self.assertEqual(status["validation"], "VALIDATED")
        self.assertEqual(status["validation_snapshot"], row["snapshot"])
        self.assertEqual(status["validation_next_step"], DETAIL)
        self.assertEqual(self.run_cli()["state"], "CACHED")
        self.assertEqual(len((self.ar / "usage_log.jsonl").read_text().splitlines()), 1)
        receipt = json.loads((self.d / sv.RECEIPT).read_bytes())
        archive = self.d / sv.ARCHIVE / receipt["archive"]
        for path in (self.d / sv.RECEIPT, self.d / sv.NAME, archive / SCRIPT, archive / (SCRIPT + ".stdout"),
                     archive / sv.NAME,
                     archive / "speedtest_work/details/table.md"):
            with self.subTest(path=path):
                body = path.read_bytes()
                path.write_bytes(body + b" ")
                self.assertEqual(sv.status(self.p), {"validation": "PENDING"})
                path.unlink()
                self.assertEqual(sv.state(self.p), "PENDING")
                path.write_bytes(body)
                self.assertEqual(sv.state(self.p), "VALIDATED")
        self.appendix.write_text("Updated prose proof")
        self.assertEqual(review_routes.route(self.p, self.history), "speed_validation")
        self.assertNotEqual(row["snapshot"], self.run_cli()["snapshot"])
        self.assertEqual((archive / "speedtest_work/details/table.md").read_text(), "proof tables")

    def test_corrupt_upstream_or_manual_hold_does_not_dispatch(self):
        for name, role in ((pr.NAME, "priority_review"), (pr.RECEIPT, "priority_review"),
                           (pr.SPEED, "priority_review"), (pr.speed.NOTE, "speed_review")):
            path = self.d / name
            raw = path.read_bytes()
            path.write_bytes(raw + b" " if name != pr.RECEIPT else b"{}")
            self.assertEqual(review_routes.route(self.p, self.history), role)
            self.assertNotEqual(sv.state(self.p), "PENDING")
            path.write_bytes(raw)
        for name, body in (("autopilot_hold.json", '{"_review_parked":{}}'),
                           ("autopilot_exclude.txt", "parked\n")):
            path = self.ar / name
            path.write_text(body)
            self.assertIsNone(review_routes.route(self.p, self.history))
            self.assertEqual(sv.one("parked", 3)["state"], "SKIP")
            path.unlink()
        recall = self.d / "literature_recall.json"
        recall.write_text("{}")
        self.assertEqual(review_routes.route(self.p, self.history), "literature_review")
        self.assertEqual(sv.one("parked", 3)["state"], "SKIP")
        recall.unlink()
        fd = os.open(self.d, os.O_RDONLY | os.O_DIRECTORY)
        try:
            fcntl.flock(fd, fcntl.LOCK_EX)
            self.assertEqual(sv.one("parked", 3)["state"], "BUSY")
            self.assertIsNone(review_routes.route(self.p, self.history))
        finally:
            os.close(fd)
        self.registry.write_text(json.dumps(dict(projects=[dict(self.p, parked_by_user=True)])))
        self.assertEqual(sv.one("parked", 3)["state"], "SKIP")
        self.assertFalse((self.ar / "usage_log.jsonl").exists())

    def test_fail_closed_mid_flight_and_keep_previous_report(self):
        self.run_cli()
        old = [(self.d / name).read_bytes() for name in (sv.NAME, sv.RECEIPT)]
        self.appendix.write_text("Additional detail")
        for mode in ("missing", "edit", "change", "stop"):
            with self.subTest(mode=mode):
                self.assertEqual(self.run_cli(mode, rc=1)["state"], "ERROR")
                self.assertEqual([(self.d / name).read_bytes() for name in (sv.NAME, sv.RECEIPT)], old)
                self.assertNotEqual(sv.state(self.p), "VALIDATED")

    def test_theoretical_proof_and_negative_outcomes(self):
        answer = response()
        answer["proof_checks"].append(dict(answer["proof_checks"][0], claim="Consequence",
            derivation="Substituting zero into the first claim eliminates all the remaining terms."))
        answer["checks"] = []
        self.answer.write_text(json.dumps(answer))
        self.assertEqual(self.run_cli()["verdict"], "VALIDATED")
        self.appendix.write_text("Added appendix")
        answer.update(verdict="INCONCLUSIVE", coverage_gaps=[DETAIL])
        answer["proof_checks"][0]["result"] = "INCONCLUSIVE"
        self.answer.write_text(json.dumps(answer))
        self.assertEqual(self.run_cli()["verdict"], "INCONCLUSIVE")
        self.assertIsNone(review_routes.route(self.p, self.history))
        self.assertEqual(sv.state(self.p), "INCONCLUSIVE")

    def test_cli_rejects_fake_computations_with_no_receipt(self):
        for mode in ("forged", "empty", "echo", "failure", "no_output"):
            with self.subTest(mode=mode):
                self.assertEqual(self.run_cli(mode, rc=1)["state"], "ERROR")
                self.assertFalse((self.d / sv.RECEIPT).exists())
                self.assertFalse((self.d / sv.NAME).exists())

    def test_static_checks_reject_no_op_scripts_and_false_outputs(self):
        check = response()["checks"][0]
        scripts = {SCRIPT: SOURCE.encode(), SCRIPT + ".stdout": OUTPUT.encode()}
        for body in (b"pass", b"print('PASS checked=3')", b"wat !!!", b"if False: print(3)"):
            with self.subTest(body=body), self.assertRaises(ValueError):
                sv.computation(check, {**scripts, SCRIPT: body})
        for command in ("python -c pass " + SCRIPT, "cat " + SCRIPT, "python " + SCRIPT + " || true"):
            with self.subTest(command=command), self.assertRaises(ValueError):
                sv.computation(dict(check, command=command), scripts)
        for output in ("PASS checked=0", "PASS checked=3\nFAILED", "PASS checked=3 failures=2", "FAIL", "never ran"):
            with self.subTest(output=output), self.assertRaises(ValueError):
                sv.computation(dict(check, decisive_output=output), {**scripts, SCRIPT + ".stdout": output.encode()})

    def test_bind_original_branches_suggestions_and_distinct_derivations(self):
        target = "(i) Prove the result for paths. (ii) Prove it for cycles."
        suggestion = "Check the smallest cycle."
        scope = sv.scope({"scout_candidate.json": json.dumps(dict(problem_statement=target)).encode(),
                          pr.speed.REPORT: json.dumps(dict(suggested_checks=[suggestion])).encode()})
        self.assertEqual(scope["obligations"], ["(i) Prove the result for paths.", "(ii) Prove it for cycles.",
                                               suggestion])
        both = sv.scope({"scout_candidate.json": b'{"problem_statement": "Prove it for paths."}',
                         "G0_DIRECTOR_NOTE.md": b"Prove it for paths. Prove it for cycles.",
                         pr.speed.REPORT: b"{}"})
        self.assertIn("Prove it for cycles.", both["obligations"])
        data = dict(response(), project_id="parked", snapshot="abc", original_target=target)
        scripts = {SCRIPT: SOURCE.encode(), SCRIPT + ".stdout": OUTPUT.encode()}
        rows = [dict(data["obligation_checks"][0], obligation=term,
                     derivation="The exact reduction of this case follows by expanding its definition. " + term)
                for term in scope["obligations"]]

        def validate(answer):
            return sv.validate(answer, "parked", "abc", ["Main result", "Consequence"], scripts, scope)

        data.update(obligation_checks=rows)
        self.assertEqual(validate(data), "VALIDATED")
        for change in (dict(original_target="Prove the result only for paths."),
                       dict(obligation_checks=rows[:2]), dict(obligation_checks=rows[:1] + rows[2:]),
                       dict(obligation_checks=rows[:2] + rows[:1]),
                       dict(obligation_checks=rows[:2] + [dict(rows[2], claims=[])]),
                       dict(obligation_checks=rows[:2] + [dict(rows[2], derivation=DETAIL)]),
                       dict(proof_checks=[data["proof_checks"][0], dict(data["proof_checks"][0], claim="Consequence")])):
            with self.subTest(change=change), self.assertRaises((ValueError, jsonschema.ValidationError)):
                validate(dict(data, **change))

    def test_reject_missing_checks_uncovered_claims_and_conflicting_verdicts(self):
        data = dict(response(), project_id="parked", snapshot="abc")
        scripts = {SCRIPT: SOURCE.encode(), SCRIPT + ".stdout": OUTPUT.encode()}

        def validate(answer):
            return sv.validate(answer, "parked", "abc", ["Main result", "Consequence"], scripts,
                               dict(target=TARGET, obligations=[TARGET]))

        self.assertEqual(validate(data), "VALIDATED")
        proof, check = data["proof_checks"][0], data["checks"][0]
        for change in (dict(checks=[], proof_checks=[]), dict(checks=[]), dict(proof_checks=[]),
                       dict(checks=[dict(check, coverage="SAMPLE")]), dict(checks=[dict(check, exit_code=2)]),
                       dict(checks=[dict(check, command="python other.py")]),
                       dict(proof_checks=[dict(proof, result="INCONCLUSIVE")]),
                       dict(proof_checks=[dict(proof, derivation="")]),
                       dict(checks=[dict(check, claim="other")]), dict(snapshot="stale"),
                       dict(coverage_gaps=[DETAIL]), dict(counterexample=DETAIL)):
            with self.subTest(change=change), self.assertRaises((ValueError, jsonschema.ValidationError)):
                validate(dict(data, **change))
        data.update(verdict="REVISE", proof_checks=[dict(proof, result="FAIL")], coverage_gaps=[DETAIL])
        self.assertEqual(validate(data), "REVISE")
        data.update(verdict="COUNTEREXAMPLE")
        with self.assertRaises(ValueError):
            validate(data)
        self.assertEqual(validate(dict(data, counterexample=DETAIL)), "COUNTEREXAMPLE")


class ValidationRelay(unittest.TestCase):
    def test_ready_automatically_launches_an_independent_validation(self):
        queue = relay.RollingRelay()
        self.addCleanup(queue.doCleanups)
        queue.setUp()
        (queue.ar / "require_priority_review").touch()
        d = queue.parked("parked")
        before = queue.registry.read_bytes()

        def submit(job, answer):
            stamp = relay.read(Path(job["schema"]))["properties"]["snapshot"]["const"]
            path = Path(job["response_file"])
            path.write_text(json.dumps(dict(answer, project_id="parked", snapshot=stamp)))
            receipt = queue.worker("submit", "--agent", job["agent"], "--ticket", job["ticket"],
                                   "--file", path)
            self.assertEqual(receipt["stage"], "submitted")

        with queue.running("autopilot.py", "--jobs", "1", "--no-refill", "--poll", ".05",
                           "--min-free-gb", "0", "--max-launches", "3"):
            queue.submit(queue.claim("proof", "custom"), "SUPPORTED")
            prior = fixture.response()
            prior["claims"] = prior["claims"][:1]
            submit(queue.claim("priority", "priority"), prior)
            for agent in ("proof", "priority"):
                self.assertEqual(queue.worker("claim", "--agent", agent, "--wait", "1"), {"ticket": None})
            job = queue.claim("independent", "speed_validation")
            answer = response()
            answer["original_target"] = (d / "G0_DIRECTOR_NOTE.md").read_text()
            answer["obligation_checks"][0].update(obligation=answer["original_target"], claims=["Synthetic claim"])
            answer["proof_checks"][0]["claim"] = "Synthetic claim"
            answer["checks"] = []
            submit(job, answer)
        self.assertEqual(queue.registry.read_bytes(), before)
        self.assertEqual(queue.worker("status")["counts"], {"delivered": 3})
        self.assertEqual(json.loads(queue.call("review_routes.py"))["parked"]["validation"], "VALIDATED")
        self.assertFalse((d / "verify.json").exists())


if __name__ == "__main__":
    unittest.main()

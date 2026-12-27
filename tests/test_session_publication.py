"""Linux offline relay tests. All offers and simulated projects are temporary."""
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
import time
import unittest
from unittest.mock import patch

from autoresearch import session_publish as publish

if __package__:
    from .smoke_session_relay import Fixture, PROJECT, PYTHON, FAILED, read
else:
    from smoke_session_relay import Fixture, PROJECT, PYTHON, FAILED, read


@unittest.skipUnless(sys.platform.startswith("linux"), "session workers use Linux procfs")
class PublishTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory(prefix="publish session "))).resolve()
        self.fx = Fixture(self.root, time.monotonic() + 60)
        self.queue = self.root / "session"
        self.run = self.fx.ar / "runs" / PROJECT
        self.enterContext(patch.dict(os.environ, AR_SESSION_QUEUE=str(self.queue)))

    def claim(self, name):
        job = self.fx.worker("claim", "--agent", name, "--wait", "4")
        self.assertIsNotNone(job["ticket"])
        return job

    def launch(self, role="prove", route=None):
        self.role, self.route = role, route
        self.folder = self.run / "routes" / route if route else self.run
        self.folder.mkdir(parents=True, exist_ok=True)
        self.stage = self.folder / f".{role}_stage.json"
        self.report = self.folder / publish.REPORTS[role]
        self.report.write_text('{"old": true}')
        schema = self.root / "schema.json"
        schema.write_text('{"type":"object"}')
        cmd = [*PYTHON, self.fx.ar / "session_worker.py", "offer", "--role", role,
               "--sandbox", "workspace-write", "--project", PROJECT, "--model", "session",
               "--cwd", self.root, "--out", self.stage, "--schema", schema, "--timeout", "35"]
        self.proc = subprocess.Popen(cmd, env=self.fx.env, stdin=subprocess.PIPE)
        self.addCleanup(self.stop)
        self.proc.stdin.write(f"Workspace root: {self.root}".encode())
        self.proc.stdin.close()
        return self.claim(role)

    def stop(self):
        if self.proc.poll() is None:
            self.proc.kill()
        self.proc.wait(timeout=5)

    def directory(self, job):
        return Path(job["cwd"]) / self.folder.relative_to(self.root)

    def publication(self):
        return publish.Publication(self.stage, self.report, self.role, PROJECT, self.route)

    def submit(self, job, answer):
        self.fx.submit(job["agent"], job["ticket"], answer)
        self.assertEqual(self.proc.wait(timeout=6), 0)
        self.assertEqual(read(self.stage), answer)

    def test_reassigned_claim_late_saves_and_post_submit_edits_are_inert(self):
        (self.run / "PROOF_NOTE.md").write_text("initial")
        (self.run / "paper_source").mkdir()
        (self.run / "paper_source/parent.md").write_text("source")
        first = self.launch()
        a = self.directory(first)
        self.assertEqual((a / "paper_source/parent.md").read_text(), "source")
        self.assertFalse((Path(first["cwd"]) / "session").exists())
        self.assertIn(f'Workspace root: {first["cwd"]}', Path(first["prompt_file"]).read_text())
        with sqlite3.connect(self.queue / "jobs.sqlite") as db:
            db.execute("UPDATE jobs SET lease_until=0")
        second = self.claim("second")
        b = self.directory(second)
        self.assertEqual((first["ticket"], second["attempt"]), (second["ticket"], 2))
        self.assertNotEqual(a, b)
        self.assertNotEqual(first["response_file"], second["response_file"])
        for d in (a, b):
            (d / "prove_work").mkdir()
        (b / "PROOF_NOTE.md").write_text("claimed theorem with proof")
        (b / "prove_work/lemma.md").write_text("B attachment")
        answer = dict(FAILED, status="PROVED", proof_note_path="PROOF_NOTE.md",
                      main_claims=["claimed theorem"], open_gaps=[])

        def save_late(d, job):
            (d / "PROOF_NOTE.md").write_text("claimed theorem without proof")
            (d / "prove_work/lemma.md").write_text("late attachment")
            Path(job["response_file"]).write_text(json.dumps(FAILED))

        save_late(a, first)
        for agent in (first["agent"], second["agent"]):
            self.fx.call("session_worker.py", "submit", "--agent", agent, "--ticket", first["ticket"],
                         "--file", first["response_file"], rc=1)
        self.submit(second, answer)
        save_late(a, first)
        save_late(b, second)
        self.assertEqual((self.run / "PROOF_NOTE.md").read_text(), "initial")
        with self.publication() as pub:
            pub.apply(answer)
            self.assertEqual(pub.receipt["agent"], "second")
            self.stage.replace(self.report)
            pub.commit()
        save_late(a, first)
        self.assertEqual((self.run / "PROOF_NOTE.md").read_text(), "claimed theorem with proof")
        self.assertEqual((self.run / "prove_work/lemma.md").read_text(), "B attachment")
        self.assertEqual(read(self.report), answer)

    def test_ar_rejects_semantic_failure_then_records_only_a_consistent_delivery(self):
        self.fx.call("ar.py", "advance", PROJECT)
        note = self.run / "PROOF_NOTE.md"
        report = self.run / "prove_report.json"
        note.write_text("previous")
        report.write_text(json.dumps(FAILED))
        for valid in (False, True):
            cmd = [*PYTHON, self.fx.ar / "ar.py", "run", PROJECT, "prove"]
            proc = subprocess.Popen(cmd, cwd=self.root, env=self.fx.env, stdout=subprocess.PIPE,
                                    stderr=subprocess.STDOUT, text=True)
            try:
                job = self.claim("author")
                run = Path(job["cwd"]) / self.run.relative_to(self.root)
                (run / "PROOF_NOTE.md").write_text("claimed theorem with proof")
                (run / "prove_work").mkdir()
                (run / "prove_work/exact.txt").write_text("verified")
                data = dict(FAILED, status="PROVED", proof_note_path="PROOF_NOTE.md",
                            main_claims=["claimed theorem"] if valid else [], open_gaps=[])
                self.fx.submit("author", job["ticket"], data)
                output = proc.communicate(timeout=10)[0]
                self.assertEqual(proc.returncode, 0 if valid else 1, output)
            finally:
                if proc.poll() is None:
                    proc.kill()
                    proc.communicate()
            if not valid:
                self.assertEqual(note.read_text(), "previous")
                self.assertFalse((self.run / "prove_work").exists())
                self.assertEqual(read(report), FAILED)
        record = read(self.fx.ar / "registry.json")["projects"][0]["last_runs"]["prove"]
        self.assertEqual(record["session"]["ticket"], job["ticket"])
        self.assertEqual(record["report_digest"], record["session"]["response_sha256"])
        self.assertEqual(note.read_text(), "claimed theorem with proof")
        self.assertEqual((self.run / "prove_work/exact.txt").read_text(), "verified")

    def start_run(self, author="writer", role="prove"):
        cmd = [*PYTHON, self.fx.ar / "ar.py", "run", PROJECT, role, "--timeout", "35"]
        process = subprocess.Popen(cmd, cwd=self.root, env=self.fx.env, stdout=subprocess.PIPE,
                                   stderr=subprocess.STDOUT, text=True)

        def cleanup():
            if process.poll() is None:
                process.kill()
                process.communicate()

        self.addCleanup(cleanup)
        job = self.claim(author)
        folder = Path(job["cwd"]) / self.run.relative_to(self.root)
        if role == "prove":
            (folder / "PROOF_NOTE.md").write_text("A equals A by identity. " + author)
        return process, job, folder

    def finish_run(self, task, answer=None, rc=0):
        proc, job, _ = task
        data = answer or dict(FAILED, status="PROVED", proof_note_path="PROOF_NOTE.md",
                              main_claims=["A equals A"], open_gaps=[])
        self.fx.submit(job["agent"], job["ticket"], data)
        output = proc.communicate(timeout=10)[0]
        self.assertEqual(proc.returncode, rc, output)
        return output

    def test_older_ticket_and_parked_rerun_cannot_invalidate_successful_gate(self):
        self.fx.call("ar.py", "advance", PROJECT)
        old = self.start_run("old")
        self.finish_run(self.start_run("new"))
        self.fx.call("ar.py", "advance", PROJECT)
        registry = self.fx.ar / "registry.json"
        active = registry.read_bytes()
        self.assertIn("superseded", self.finish_run(old, rc=1))
        self.assertEqual(registry.read_bytes(), active)
        retry = self.start_run("retry")
        self.fx.call("ar.py", "set", PROJECT, "--stage", "PARKED_BLOCKED", "--reason", "test halt")
        parked = registry.read_bytes()
        self.assertIn("superseded", self.finish_run(retry, rc=1))
        self.assertEqual(registry.read_bytes(), parked)
        self.assertEqual((self.run / "PROOF_NOTE.md").read_text(), "A equals A by identity. new")

    def test_proved_missing_claim_retains_previous_proof_attachment_and_log(self):
        self.fx.call("ar.py", "advance", PROJECT)
        writer = self.start_run()
        (writer[2] / "prove_work").mkdir()
        (writer[2] / "prove_work/details.txt").write_text("initial")
        (writer[2] / "RESEARCH_LOG.md").write_text("prior")
        self.finish_run(writer)
        retry = self.start_run()
        (retry[2] / "PROOF_NOTE.md").write_text("unrelated")
        (retry[2] / "prove_work/details.txt").unlink()
        (retry[2] / "RESEARCH_LOG.md").write_text("prior plus revision")
        self.assertIn("claims do not match", self.finish_run(retry, rc=1))
        self.assertEqual((self.run / "prove_work/details.txt").read_text(), "initial")
        self.assertEqual((self.run / "RESEARCH_LOG.md").read_text(), "prior")
        self.assertEqual((self.run / "PROOF_NOTE.md").read_text(), "A equals A by identity. writer")
        failed = self.start_run("another")
        log = failed[2] / "RESEARCH_LOG.md"
        log.write_text("overwrite")
        self.fx.submit("another", failed[1]["ticket"], FAILED, rc=1)
        log.write_text("prior and failures")
        self.finish_run(failed, FAILED)
        self.assertEqual((self.run / "RESEARCH_LOG.md").read_text(), "prior and failures")
        self.assertEqual((self.run / "PROOF_NOTE.md").read_text(), "A equals A by identity. writer")

    def test_pass_with_missing_script_is_rejected_before_registration(self):
        self.fx.call("ar.py", "advance", PROJECT)
        self.finish_run(self.start_run())
        self.fx.call("ar.py", "advance", PROJECT)
        task = self.start_run("checker", "verify")
        data = dict(project_id=PROJECT, verdict="PASS", method="synthetic enumeration",
                    checks=[dict(claim="A equals A", script="verify/missing.py", result="PASS",
                                 command="python verify/missing.py", exit_code=0, decisive_output="all equal",
                                 coverage="EXHAUSTIVE", coverage_argument="One input covers this finite domain.")],
                    coverage_gaps=[], independence_statement="Derived independently of author scripts.")
        self.assertIn("missing.py", self.finish_run(task, data, rc=1))
        self.assertFalse((self.run / "verify.json").exists())
        self.assertTrue(read(self.fx.ar / "registry.json")["projects"][0]["last_runs"]["verify"]["failed"])

    def test_attachment_change_blocks_publishing_and_rollback_restores_report(self):
        (self.run / "prove_work").mkdir()
        attachment = self.run / "prove_work/tool.py"
        attachment.write_text("old")
        job = self.launch()
        d = self.directory(job)
        (d / "PROOF_NOTE.md").write_text("new")
        (d / "prove_work/tool.py").write_text("new")
        data = dict(FAILED, status="PARTIAL", proof_note_path="PROOF_NOTE.md")
        self.submit(job, data)
        attachment.write_text("concurrent")
        with self.assertRaisesRegex(ValueError, "baseline"), self.publication() as pub:
            pub.apply(data)
        self.assertEqual(attachment.read_text(), "concurrent")
        attachment.write_text("old")
        with self.assertRaisesRegex(RuntimeError, "ingest"), self.publication() as pub:
            pub.apply(data)
            self.stage.replace(self.report)
            self.assertEqual(attachment.read_text(), "new")
            raise RuntimeError("ingest")
        self.assertEqual(attachment.read_text(), "old")
        self.assertFalse((self.run / "PROOF_NOTE.md").exists())
        self.assertEqual(read(self.report), {"old": True})

    def test_route_rejects_links_wrong_paths_and_changed_sealed_bytes(self):
        job = self.launch(route="parallel")
        d = self.directory(job)
        note = d / "PROOF_NOTE.md"
        note.symlink_to(self.run / "precedent_report.json")
        data = dict(FAILED, status="PROVED", proof_note_path="PROOF_NOTE.md")
        self.fx.submit(job["agent"], job["ticket"], data, rc=1)
        note.unlink()
        note.write_text("proof")
        self.fx.submit(job["agent"], job["ticket"], dict(data, proof_note_path="../../PROOF_NOTE.md"), rc=1)
        self.submit(job, data)
        with self.assertRaisesRegex(ValueError, "response"), self.publication() as pub:
            pub.apply(FAILED)
        sealed, = (self.queue / "sealed").glob("*/*/PROOF_NOTE.md")
        sealed.write_text("changed")
        with self.assertRaisesRegex(ValueError, "artifacts"), self.publication() as pub:
            pub.apply(data)
        self.assertFalse((self.folder / "PROOF_NOTE.md").exists())
        self.assertEqual(read(self.report), {"old": True})

    def test_confines_destinations_and_stops_recursive_copies(self):
        stage = self.run / ".new.json"
        with self.assertRaises(ValueError):
            publish.layout("prove", "other", self.root, stage)
        for queue in (self.run / "prove_work/queue", self.fx.ar / "templates/queue"):
            with self.assertRaises(ValueError):
                publish.prepare(queue, "abcd", dict(cwd=str(self.root)), PROJECT, "prove", stage)

    def test_speedtest_verify_and_draft_outputs_are_role_scoped(self):
        (self.run / "paper_source").mkdir()
        (self.run / "paper_source/parent.md").write_text("withheld")
        (self.run / "scout_candidate.json").write_text('{"paper_parent":"parent"}')
        for role, paths, answer in (
            ("speedtest", ("speedtest_work/NOTE.md", "speedtest_work/test.py"),
             dict(FAILED, status="PARTIAL", proof_note_path="speedtest_work/NOTE.md")),
            ("verify", ("verify/independent.py",), dict(project_id=PROJECT)),
            ("draft", ("manuscript/main.tex", "manuscript/refs.bib", "manuscript/AUTHOR_REVIEW_GUIDE.md",
                       "build/main.pdf"), dict(project_id=PROJECT, main_tex="manuscript/main.tex",
                                               author_guide="manuscript/AUTHOR_REVIEW_GUIDE.md"))):
            with self.subTest(role=role):
                job = self.launch(role)
                d = self.directory(job)
                self.assertFalse((d / "paper_source").exists())
                if role == "speedtest":
                    self.assertIn("parent", job["related"])
                for path in paths:
                    (d / path).parent.mkdir(parents=True, exist_ok=True)
                    (d / path).write_text("new")
                (d / "PROOF_NOTE.md").write_text("must not publish")
                self.submit(job, answer)
                with self.publication() as pub:
                    pub.apply(answer)
                    self.stage.replace(self.report)
                    pub.commit()
                for path in paths:
                    self.assertEqual((self.run / path).read_text(), "new")
                self.assertFalse((self.run / "PROOF_NOTE.md").exists())
                self.assertEqual(read(self.report), answer)

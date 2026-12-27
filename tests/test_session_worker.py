"""Offline contract tests for the session bridge, isolated from production."""
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import shlex
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import time
import unittest


AR = Path(__file__).resolve().parents[1] / "autoresearch"
BRIDGE = [sys.executable, "-B", str(AR / "session_worker.py")]
TEMPLATE = shlex.join(BRIDGE + ["offer"]) + (
    " --project {project} --role {role} --model {model} --cwd {cwd} --timeout {timeout}"
    " --out {out} --schema {schema} --effort {effort} --search {search} --sandbox {sandbox}"
)


@unittest.skipUnless(sys.platform.startswith("linux"), "session bridge checks Linux procfs")
class SessionTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory(prefix="session tests ")
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.env = dict(os.environ, AR_SESSION_QUEUE=str(self.root / "queue"),
                        AUTORESEARCH_WORKER_CMD=TEMPLATE, AR_SESSION_LEASE="60")
        self.schema = self.root / "answer.json"
        self.schema.write_text(json.dumps({
            "type": "object", "required": ["project_id", "proof"],
            "properties": {"project_id": {"type": "string"}, "proof": {"type": "string"}}
        }))
        self.answer = self.root / "report.json"
        self.answer.write_text('{"project_id":"alpha","proof":"artificial example"}')
        self.out = self.root / "stage.json"

    def run_cmd(self, *args, ok=True):
        p = subprocess.run([*BRIDGE, *args], capture_output=True, text=True, env=self.env, timeout=20)
        if ok:
            self.assertEqual(p.returncode, 0, p.stderr)
            return json.loads(p.stdout)
        self.assertNotEqual(p.returncode, 0)
        return p.stderr

    def start(self, role="prove", project="alpha", runner=False, timeout=24, cwd=None):
        argv = ["--role", role, "--project", project, "--model", "abstract-slot", "--out", str(self.out),
                "--schema", str(self.schema), "--timeout", str(timeout), "--cwd", str(cwd or self.root)]
        msg = "Synthetic task."
        if runner:
            run = self.root / "autoresearch/runs" / project
            run.mkdir(parents=True, exist_ok=True)
            self.out = run / ".stage.json"
            argv[argv.index("--out") + 1] = str(self.out)
            # Copy the runner to keep its usage log outside the live queue.
            runner = self.root / "worker_runner.py"
            shutil.copyfile(AR / runner.name, runner)
            cmd = [sys.executable, "-B", str(runner), *argv, "--prompt", msg, "--sandbox", "workspace-write"]
        else:
            cmd = [*BRIDGE, "offer", *argv]
        p = subprocess.Popen(cmd, env=self.env, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                             stderr=subprocess.PIPE, text=True)
        self.addCleanup(self.stop, p)
        p.stdin.write(msg)
        p.stdin.close()
        p.stdin = None
        return p

    @staticmethod
    def stop(p):
        if p.poll() is None:
            p.kill()
        p.communicate()

    def get_ticket(self, who="alice"):
        job = self.run_cmd("claim", "--agent", who, "--wait", "4")
        if job["ticket"]:
            text = self.answer.read_bytes()
            self.answer = Path(job["response_file"])
            self.answer.write_bytes(text)
        return job

    def submit(self, ticket, who="alice", ok=True):
        return self.run_cmd("submit", "--agent", who, "--ticket", ticket, "--file", str(self.answer), ok=ok)

    def pending(self):
        deadline = time.monotonic() + 4
        while time.monotonic() < deadline:
            if self.run_cmd("status")["counts"].get("pending"):
                return
            time.sleep(.05)
        self.fail("offer did not become pending")

    def test_review_excludes_original_scout_triage_and_parent_from_scratch_cwd(self):
        runs = self.root / "autoresearch" / "runs"
        for pid, card in (("alpha", {"l4_parent": "original"}), ("original", {"round": "Round-One"})):
            folder = runs / pid
            folder.mkdir(parents=True)
            (folder / "scout_candidate.json").write_text(json.dumps(card))
        scratch = self.root / "inputs"
        scratch.mkdir()
        for role, project, agent in (("scout_high", "scout-comb-round-one", "scout"),
                                     ("triage", "triage-round-one", "selector"),
                                     ("prove", "original", "author"),
                                     ("triage", "triage-unrelated", "other")):
            p = self.start(role, project)
            self.assertEqual(self.get_ticket(agent)["role"], role)
            self.stop(p)
        self.start("literature", cwd=scratch)
        self.pending()
        for agent in ("scout", "selector", "author"):
            self.assertIsNone(self.run_cmd("claim", "--agent", agent)["ticket"])
        job = self.get_ticket("other")
        self.assertEqual(job["role"], "literature")
        self.assertCountEqual(job["related"], ["original", "refill/round-one"])

    def test_review_roles_use_registered_round_and_preserve_local_fallback(self):
        folder = self.root / "autoresearch" / "runs" / "alpha"
        folder.mkdir(parents=True)
        (folder / "scout_candidate.json").write_text('{"round":"Round-A"}')
        (self.root / "scout_candidate.json").write_text('{"round":"Local"}')
        for role in ("literature", "l4_topic", "l4_upgrade", "l4_overlap", "speed_validation",
                     "priority", "custom", "verify", "redteam", "scope", "calibrate", "weigh",
                     "referee", "referee_draft", "director"):
            with self.subTest(role=role):
                p = self.start(role, "director-alpha" if role == "director" else "alpha")
                job = self.get_ticket(role)
                self.assertEqual(job["related"], ["refill/round-a"])
                self.stop(p)
        self.start("l4_topic", "beta")
        self.assertEqual(self.get_ticket("local")["related"], ["refill/local"])

    def test_reissued_literature_requires_new_reader_only_for_same_project(self):
        p = self.start("literature")
        self.submit(self.get_ticket()["ticket"])
        _, errors = p.communicate(timeout=8)
        self.assertEqual(p.returncode, 0, errors)
        self.out.unlink()
        self.start("literature")
        self.pending()
        self.assertIsNone(self.run_cmd("claim", "--agent", "/root/Alice")["ticket"])
        self.start("literature", "beta")
        self.assertEqual(self.get_ticket()["project"], "beta")
        self.assertEqual(self.get_ticket("bob")["project"], "alpha")

    def test_paper_descendant_rejects_parent_author_votes_and_repeated_reviews(self):
        folder = self.root / "autoresearch/runs/child"
        folder.mkdir(parents=True)
        (folder / "scout_candidate.json").write_text('{"paper_parent":"alpha"}')
        for role, who in (("prove", "author"), ("paper_review", "voter"), ("policy_review", "policy")):
            proc = self.start(role)
            self.assertEqual(self.get_ticket(who)["role"], role)
            self.stop(proc)
            if role.endswith("_review"):
                proc = self.start(role)
                self.pending()
                self.assertIsNone(self.run_cmd("claim", "--agent", who)["ticket"])
                self.stop(proc)
        for role in ("prove", "speedtest", "paper_review", "policy_review"):
            proc = self.start(role, "child")
            self.pending()
            for who in ("author", "voter", "policy"):
                self.assertIsNone(self.run_cmd("claim", "--agent", who)["ticket"])
            self.assertEqual(self.get_ticket("fresh-" + role)["related"], ["alpha"])
            self.stop(proc)

    def test_real_worker_runner_and_independent_roles(self):
        p = self.start(runner=True)
        job = self.get_ticket("/root/Alice")
        key = job["ticket"]
        self.assertEqual(job["sandbox"], "workspace-write")
        self.assertEqual(job["model"], "abstract-slot")
        self.assertEqual(job["input_root"], str(self.root))
        self.assertNotEqual(job["cwd"], str(self.root))
        self.assertTrue((Path(job["cwd"]) / "autoresearch/runs/alpha").is_dir())
        self.assertIn("Synthetic task.", Path(job["prompt_file"]).read_text())
        self.run_cmd("renew", "--agent", "alice", "--ticket", key)
        self.submit(key)
        record, errors = p.communicate(timeout=8)
        self.assertEqual(p.returncode, 0, errors)
        self.assertTrue(json.loads(record)["ok"])
        self.assertEqual(self.answer.read_bytes(), self.out.read_bytes())
        self.assertEqual(self.run_cmd("status")["counts"], {"delivered": 1})
        self.submit(key, ok=False)
        self.out.unlink()
        self.start("director", "director-alpha")
        self.assertIsNone(self.run_cmd("claim", "--agent", "Alice", "--wait", ".5")["ticket"])
        self.assertEqual(self.get_ticket("bob")["role"], "director")

    def test_race_and_lease_reassignment(self):
        self.start()
        with ThreadPoolExecutor(max_workers=4) as pool:
            jobs = list(pool.map(lambda x: self.run_cmd("claim", "--agent", x, "--wait", "1"),
                                 ["one", "two", "three", "four"]))
        won = [j for j in jobs if j["ticket"]]
        self.assertEqual(len(won), 1)
        ticket, owner = won[0]["ticket"], won[0]["agent"]
        self.submit(ticket, "stranger", ok=False)
        self.run_cmd("claim", "--agent", owner, ok=False)
        # Advance only this fixture's lease clock.
        with sqlite3.connect(self.root / "queue/jobs.sqlite") as db:
            db.execute("UPDATE jobs SET lease_until=?", (time.time()-1,))
        self.assertIsNone(self.run_cmd("claim", "--agent", owner)["ticket"])
        self.assertEqual(self.get_ticket("new")["ticket"], ticket)
        self.submit(ticket, owner, ok=False)
        self.submit(ticket, "new")

    def test_incorrect_schema_project_or_changed_prompt_never_delivered(self):
        self.start()
        job = self.get_ticket()
        for answer in ('{"project_id":"alpha"}', '{"project_id":"beta","proof":"x"}',
                       '{"project_id":"alpha","proof":"","proof":"x"}'):
            self.answer.write_text(answer)
            self.submit(job["ticket"], ok=False)
        self.answer.write_text('{"project_id":"alpha","proof":"x"}')
        Path(job["prompt_file"]).write_text("Changed task.")
        self.submit(job["ticket"], ok=False)
        self.assertFalse(self.out.exists())
        self.assertEqual(self.run_cmd("status")["counts"], {"claimed": 1})

    def test_terminated_owner_and_timeout(self):
        p = self.start()
        ticket = self.get_ticket()["ticket"]
        self.stop(p)
        self.submit(ticket, ok=False)
        self.assertEqual(self.run_cmd("status")["counts"], {"expired": 1})
        p = self.start(timeout=".3")
        p.communicate(timeout=4)
        self.assertNotEqual(p.returncode, 0)
        self.assertEqual(self.run_cmd("status")["counts"], {"expired": 2})
        self.assertFalse(self.out.exists())

    def test_session_cannot_claim_heterogeneous_review(self):
        p = self.start("redteam2")
        _, stderr = p.communicate(timeout=4)
        self.assertNotEqual(p.returncode, 0)
        self.assertIn("different model", stderr)
        self.assertEqual(self.run_cmd("status")["tickets"], [])


if __name__ == "__main__":
    unittest.main()

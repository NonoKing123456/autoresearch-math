"""Offline cooperative-seat tests. All offers, spawn IDs and answers are synthetic."""
import json
import os
from pathlib import Path
import shutil
import signal
import sqlite3
import subprocess
import sys
import tempfile
import time
import unittest
from unittest.mock import patch

from autoresearch import ar, lineage, review_seats, session_cycle


@unittest.skipUnless(sys.platform.startswith("linux"), "session queue requires Linux procfs")
class ReviewSeats(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory(prefix="cold reviews "))).resolve()
        self.ar = self.root / "autoresearch"
        self.runs = self.ar / "runs/alpha"
        self.runs.mkdir(parents=True)
        source = Path(__file__).resolve().parents[1] / "autoresearch"
        for file in source.glob("*.py"):
            shutil.copyfile(file, self.ar / file.name)
        for folder in ("prompts", "schemas"):
            shutil.copytree(source / folder, self.ar / folder)
        self.flag = self.ar / "require_review_seats"
        self.flag.touch()
        self.env = session_cycle.backend(self.root)
        self.db = self.root / "session/jobs.sqlite"
        self.registry = self.ar / "registry.json"
        self.registry.write_text(json.dumps(dict(wip_limit=2, projects=[dict(
            id="alpha", stage="GATE2_VERIFY", title_short="Synthetic", track="high", gates={})])))
        (self.runs / "PROOF_NOTE.md").write_text("Synthetic note.")

    def command(self, module, *args):
        return [sys.executable, "-B", str(self.ar / f"{module}.py"), *args]

    def call(self, module, *args, ok=True):
        result = subprocess.run(self.command(module, *args), cwd=self.root, env=self.env,
                                text=True, capture_output=True, timeout=12)
        if not ok:
            self.assertNotEqual(result.returncode, 0, result.stdout)
            return result.stderr
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        return json.loads(result.stdout)

    def offer(self, role):
        if role in review_seats.MODELS:
            cmd = self.command("ar", "run", "alpha", role, "--timeout", "30", "--no-search")
        else:
            cmd = self.command("session_worker", "offer", "--role", role, "--project", "beta",
                               "--model", "unused", "--cwd", self.root, "--timeout", "30",
                               "--out", self.root / "other.json", "--schema", self.registry)
        proc = subprocess.Popen(cmd, cwd=self.root, env=self.env, text=True, stdin=subprocess.PIPE,
                                stdout=subprocess.PIPE, stderr=subprocess.STDOUT, start_new_session=True)
        self.addCleanup(self.stop, proc)
        proc.stdin.write("Synthetic work.")
        proc.stdin.close()
        proc.stdin = None
        deadline = time.monotonic() + 7
        while time.monotonic() < deadline and proc.poll() is None:
            rows = self.call("session_worker", "status")["tickets"]
            for row in rows:
                if row["role"] == role and row["stage"] == "pending":
                    return proc, row["ticket"]
            time.sleep(.05)
        self.stop(proc)
        self.fail(proc.communicate()[0])

    @staticmethod
    def stop(proc):
        if proc.poll() is None:
            os.killpg(proc.pid, signal.SIGKILL)
        proc.communicate()

    def claim(self, name):
        return self.call("session_worker", "claim", "--agent", name)

    def seat(self, action, ticket, agent, model=None, identifier=None, ok=True):
        args = [action, "--ticket", ticket, "--agent", agent]
        if model:
            args.extend(["--model", model])
        if identifier:
            args.extend(["--agent-id", identifier])
        return self.call("review_seats", *args, ok=ok)

    def submit(self, job, ok=True):
        path = Path(job["response_file"])
        path.write_text(json.dumps(dict(project_id="alpha", verdict="PASS", confidence="LOW",
                                        correctness_issues=[], classical_reduction_risks=[],
                                        novelty_and_collision_risks=[], scope_or_quantifier_gaps=[],
                                        strongest_objection="Synthetic " + job["role"], required_fixes=[])))
        self.call("session_worker", "submit", "--ticket", job["ticket"], "--agent", job["agent"],
                  "--file", path, ok=ok)

    def test_two_queue_deliveries_and_gate_revalidation(self):
        self.assertEqual(review_seats.MODELS, {"redteam": "gpt-6.2-astra", "redteam2": "gpt-6.3-astra"})
        (self.runs / "prove_report.json").write_text("{}")
        for role, model in review_seats.MODELS.items():
            proc, ticket = self.offer(role)
            self.assertIsNone(self.claim("pool01")["ticket"])
            name = f"fresh_{role}"
            self.seat("reserve", ticket, name, "abstract-slot", ok=False)
            self.seat("reserve", ticket, name, model)
            self.seat("reserve", ticket, "duplicate", model, ok=False)
            self.assertIsNone(self.claim(name)["ticket"])
            self.seat("confirm", ticket, name, "abstract-slot", "synthetic-id", ok=False)
            if role == "redteam2":
                self.seat("confirm", ticket, name, model, "synthetic-id-redteam", ok=False)
                self.assertIsNone(self.claim("fresh_redteam")["ticket"])
            self.seat("confirm", ticket, name, model, "synthetic-id-" + role)
            job = self.claim("/root/" + name.upper())
            self.assertEqual(job["ticket"], ticket)
            self.assertEqual(job["model"], model)
            self.assertFalse(list(Path(job["cwd"]).rglob("redteam*.json")))
            self.seat("cancel", ticket, name, ok=False)
            self.submit(job)
            output = proc.communicate(timeout=10)[0]
            self.assertEqual(proc.returncode, 0, output)
        project = json.loads(self.registry.read_text())["projects"][0]
        records = project["last_runs"]
        a, b = records["redteam"], records["redteam2"]
        for role, record in records.items():
            self.assertEqual(project["review_attempts"][role], {record["inputs"]: 1})
        self.assertTrue(review_seats.independent(a, b))
        self.assertFalse(review_seats.independent(a, a))
        for role in review_seats.MODELS:
            self.assertTrue(review_seats.valid(self.ar, "alpha", role, records[role]))
        for field in ("model", "run_id", "report_digest", "review_seat"):
            self.assertFalse(review_seats.valid(self.ar, "alpha", "redteam", dict(a, **{field: None})))
        self.assertFalse(review_seats.valid(self.ar, "alpha", "redteam", dict(a, review_seat=b["review_seat"])))
        self.enterContext(patch.multiple(ar, ROOT=self.root, AR=self.ar, RUNS=self.ar / "runs"))
        project["gates"] = {g: "PASS" for g in ("G0", "G1", "G2")}
        from fixture_runs import bind
        bind(ar, project, "G1")
        project["evidence_versions"] = {
            g: lineage.fingerprint(lineage.baseline(ar, project, g)) for g in project["gates"]}
        self.assertIsNone(lineage.stale(ar, project))
        with sqlite3.connect(self.db) as db:
            db.execute("UPDATE jobs SET response=? WHERE role='redteam'", (b"changed",))
        self.assertEqual(lineage.stale(ar, project), "G2")
        state = dict(lineage.run_status(ar, project, "G2"))
        self.assertFalse(state["redteam"])
        self.assertTrue(state["redteam2"])
        self.assertFalse(review_seats.valid(self.ar, "alpha", "redteam", a))
        self.assertTrue(review_seats.valid(self.ar, "alpha", "redteam2", b))
        self.db.unlink()
        self.assertFalse(review_seats.valid(self.ar, "alpha", "redteam2", b))

    def test_expiry_cancel_and_fresh_name_required(self):
        _, other = self.offer("verify")
        _, ticket = self.offer("redteam2")
        model = review_seats.MODELS["redteam2"]
        state = session_cycle.inspect(self.root)
        self.assertEqual(state["occupancy"]["ordinary_pending"], 1)
        self.assertEqual([item["review_seat"]["next_action"] for item in state["active"]
                          if item["ticket"] == ticket], ["reserve"])
        self.assertEqual(self.claim("ordinary")["ticket"], other)
        self.seat("reserve", ticket, "ordinary", model, ok=False)
        self.seat("reserve", ticket, "failed_spawn", model)
        self.seat("cancel", ticket, "failed_spawn")
        self.seat("reserve", ticket, "failed_spawn", model, ok=False)
        self.seat("reserve", ticket, "first", model)
        self.assertEqual(self.call("review_seats", "status")[0]["next_action"], "confirm_spawn_or_cancel")
        self.seat("confirm", ticket, "first", model, "synthetic-a")
        self.assertEqual(self.call("review_seats", "status")[0]["next_action"], "await_claim")
        old = self.claim("first")
        with sqlite3.connect(self.db) as db:
            db.execute("UPDATE jobs SET lease_until=0")
        state = self.call("review_seats", "status")[0]
        self.assertTrue(state["previously_claimed"])
        self.assertEqual(state["next_action"], "check_exit_then_cancel_and_replace")
        self.assertIsNone(self.claim("first")["ticket"])
        self.seat("cancel", ticket, "first")
        self.assertIsNone(self.claim("failed_spawn")["ticket"])
        self.seat("reserve", ticket, "second", model)
        self.seat("confirm", ticket, "second", model, "synthetic-b")
        self.assertEqual(self.claim("second")["ticket"], ticket)
        self.submit(old, ok=False)

    def test_unavailable_model_only_defers_affected_review(self):
        marker = self.ar / ("unavailable-" + review_seats.MODELS["redteam"])
        marker.write_text("platform declined a synthetic launch")
        before = self.registry.read_bytes()
        self.assertTrue(review_seats.unavailable(self.ar, "redteam"))
        self.assertFalse(review_seats.unavailable(self.ar, "redteam2"))
        self.assertFalse(review_seats.unavailable(self.ar, "weigh"))
        self.assertEqual(session_cycle.inspect(self.root)["occupancy"]["unavailable_reviews"],
                         {"redteam": review_seats.MODELS["redteam"]})
        marker.unlink()
        self.assertFalse(review_seats.unavailable(self.ar, "redteam"))
        self.assertEqual(before, self.registry.read_bytes())

    def test_wrong_override_and_disabled_mode(self):
        self.call("ar", "run", "alpha", "redteam", "--model", "abstract", "--timeout", "2", ok=False)
        self.assertFalse(self.call("session_worker", "status")["tickets"])
        self.flag.unlink()
        self.call("review_seats", "status", ok=False)
        self.call("ar", "run", "alpha", "redteam2", "--timeout", "2", ok=False)
        self.assertFalse(self.call("session_worker", "status")["tickets"])
        self.offer("redteam")
        self.flag.touch()
        self.assertEqual(self.call("review_seats", "status")[0]["blocked"], "unbound review")
        self.assertIsNone(self.claim("ordinary")["ticket"])

    def test_retired_model_not_an_offer_or_a_receipt(self):
        (self.ar / "unavailable-gpt-5.5").touch()
        data = json.loads(self.registry.read_text())
        data["projects"][0]["review_wait"] = dict(role="redteam", model="gpt-5.5", since="2026")
        self.registry.write_text(json.dumps(data))
        occ = session_cycle.inspect(self.root)["occupancy"]
        self.assertEqual(occ["ordinary_model"], "gpt-6.3-astra")
        self.assertFalse(occ["unavailable_reviews"])
        self.assertEqual(occ["wip"], 0)
        self.assertEqual(occ["review_wait"]["alpha"]["model"], "gpt-6.2-astra")
        self.assertEqual(json.loads(self.registry.read_text()), data)
        for role in ("redteam", "redteam2", "prove"):
            with self.assertRaises(ValueError):
                review_seats.model_policy.check_model(role, "gpt-5.5")
        with self.assertRaises(ValueError):
            review_seats.model_policy.check_model("prove", "gpt-6.2-astra")
        self.call("ar", "run", "alpha", "redteam", "--no-search", ok=False)
        self.assertFalse(self.call("session_worker", "status")["tickets"])
        # Emulate the scheduler releasing the fixture's queue position.
        del data["projects"][0]["review_wait"]
        self.registry.write_text(json.dumps(data))
        _, ticket = self.offer("redteam")
        self.seat("reserve", ticket, "old", "gpt-5.5", ok=False)
        self.seat("reserve", ticket, "wrongrole", "gpt-6.3-astra", ok=False)

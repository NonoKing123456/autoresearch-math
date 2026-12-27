"""Refill and Director tests with an isolated registry and a local worker backend."""
from __future__ import annotations

import json
import os
import shlex
import shutil
import subprocess
import sys
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from unittest.mock import patch

SOURCE = Path(__file__).resolve().parents[1] / "autoresearch"
sys.path.insert(0, str(SOURCE))

import ar
import autodirector
import autoscout


def candidate(working_id="olympic-moment"):
    return {
        "working_id": working_id,
        "title": "A question about the third moment",
        "problem_statement": "Determine the third moment under the stated symmetry.",
        "registered_obligations": ["Determine the third moment under the stated symmetry."],
        "source": {
            "citation": "Fictional Math Example",
            "doi_or_url": "https://example.org/moments",
            "venue": "Example Journal",
            "year": 2023,
            "location_in_source": "Question 4",
            "provenance": "PUBLISHED",
        },
        "open_status": "Open in the fixture.",
        "l3_case": {"argument": "A fixture", "comparable_l3_papers": ["A fictional comparison"]},
        "slide_floor": {"partial_result": "The symmetric special case", "expected_level": "L2"},
        "attack_plan": "Compare marginal moments.",
        "first_kill_test": "Check the two-point case.",
        "verification_route": "Exact symbolic expansion.",
        "p_full_solution": 0.1,
        "p_reach_floor": 0.4,
        "collision_risks": "None in the fixture.",
        "red_flags": [],
        "domain_bucket": "概率/统计",
        "target_journals": ["Bernoulli", "Annals of Applied Probability"],
    }


def selection(project_id="moment-problem"):
    return {
        "working_id": "olympic-moment",
        "project_id": project_id,
        "title": "A question about the third moment",
        "domain": "probability",
        "precedent_query": "third moment symmetry",
        "why_selected": "A specific scope and a meaningful fallback.",
        "collision_check": "No collision in the fixture.",
        "expected_level": "L3",
    }


def decision(action="WAIT_HUMAN", **fields):
    return {
        "project_id": "moment-problem", "diagnosis": "A project-specific issue",
        "decision": action, "reason": "The project needs a decision", "brief": "",
        "command": [], "accept_level": "", "human_note": "", **fields,
    }


def output(path: Path, value: dict) -> None:
    path.write_text(json.dumps(value, ensure_ascii=False), encoding="utf-8")


class RefillTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.ar = self.root / "autoresearch"
        self.ar.mkdir()
        self.runs = self.ar / "runs"
        self.runs.mkdir()
        self.reg = self.ar / "registry.json"
        output(self.reg, {"wip_limit": 1, "projects": []})
        paths = patch.multiple(ar, ROOT=self.root, AR=self.ar, RUNS=self.runs, REG=self.reg,
                               HIST=self.ar / "history.jsonl", SCHEMAS=SOURCE / "schemas")
        paths.start()
        self.addCleanup(paths.stop)
        self.human = self.runs / "HUMAN_TODO.md"
        human = patch.object(autodirector, "HUMAN_TODO", self.human)
        human.start()
        self.addCleanup(human.stop)
        self.messages = []
        self.round = autoscout.new_round_dir()
        self.bucket = ("prob", "概率/统计")
        self.scout = {
            "domain": "probability", "searches_performed": ["fixture"], "candidates": [candidate()], "rejected": [],
        }
        self.triage = {"selected": [selection()], "rejected": [], "notes": "fixture"}

    def write_refill(self):
        output(self.round / "scout_prob.json", self.scout)
        output(self.round / "triage.json", self.triage)

    def register(self):
        self.write_refill()
        self.assertEqual(autoscout.create_projects(self.round, 1, self.messages.append), ["moment-problem"])
        return ar.load_reg()["projects"][0]

    def test_new_scout_requires_nonblank_distinct_obligations(self):
        item = self.scout["candidates"][0]
        for invalid in (None, [], [" "], ["\n\t"], ["A", ""], ["A", "A"], ["A B", " A  B "], [1], "single"):
            with self.subTest(invalid=invalid):
                item["registered_obligations"] = invalid
                self.assertFalse(autoscout._schema_matches(self.scout, "scout_report.schema.json"))
        del item["registered_obligations"]
        self.assertFalse(autoscout._schema_matches(self.scout, "scout_report.schema.json"))
        self.scout["candidates"] = []
        self.assertTrue(autoscout._schema_matches(self.scout, "scout_report.schema.json"))

    def test_legacy_scout_read_only_and_no_fabricated_obligations(self):
        del self.scout["candidates"][0]["registered_obligations"]
        self.write_refill()
        path = self.round / "scout_prob.json"
        before = path.read_bytes()
        self.assertEqual(autoscout.valid_scout_reports(self.round, archived=True), {"prob": self.scout})
        self.assertEqual(autoscout.valid_scout_reports(self.round), {})
        self.assertNotIn("olympic-moment", autoscout.triage_task(ar.load_reg(), self.round, 1))
        self.assertEqual(autoscout.create_projects(self.round, 1, self.messages.append), [])
        self.assertEqual(path.read_bytes(), before)
        self.scout["candidates"][0]["registered_obligations"] = [""]
        self.write_refill()
        self.assertEqual(autoscout.valid_scout_reports(self.round, archived=True), {})

    def test_new_scout_registration_preserves_every_obligation(self):
        import l4_flow
        expected = ["Determine the third moment.", "Characterize equality under symmetry."]
        self.scout["candidates"][0].update(problem_statement=" ".join(expected),
                                           registered_obligations=expected)
        p = self.register()
        self.assertEqual(l4_flow.scout(p)["registered_obligations"], expected)
        self.assertEqual(l4_flow._registered_obligations(p), expected)

    def test_refill_charges_scout_slots_and_starts_at_g0(self):
        project = self.register()
        self.assertEqual(project["stage"], "SCOUT")
        self.assertEqual(project["track"], "high")
        self.assertEqual(project["gates"], dict.fromkeys(ar.GATES, "PENDING"))
        self.assertEqual(autoscout.need_slots(ar.load_reg()), 0)
        d = ar.rundir(project["id"])
        self.assertIn("Question 4", (d / "G0_DIRECTOR_NOTE.md").read_text(encoding="utf-8"))
        self.assertEqual((d / "precedent_query.txt").read_text(encoding="utf-8").strip(), "third moment symmetry")
        self.assertEqual(autoscout.create_projects(self.round, 5, self.messages.append), [])
        self.assertTrue(any(not ok for ok, _ in ar.requirements(project, "G0")))
        self.assertEqual(ar.load_reg()["projects"], [project])

    def test_refill_rejects_malformed_or_unmatched_reports(self):
        self.write_refill()
        (self.round / "scout_prob.json").write_text("{broken", encoding="utf-8")
        self.assertEqual(autoscout.valid_scout_reports(self.round), {})
        self.assertEqual(autoscout.create_projects(self.round, 1, self.messages.append), [])
        self.scout["candidates"][0]["domain_bucket"] = "数论"
        self.write_refill()
        self.assertEqual(autoscout.create_projects(self.round, 1, self.messages.append), [])
        self.scout["candidates"][0] = candidate()
        self.triage["selected"][0] = selection("../escape")
        self.write_refill()
        self.assertEqual(autoscout.create_projects(self.round, 1, self.messages.append), [])
        self.assertFalse((self.ar / "escape").exists())

    def test_refill_deduplicates_the_source_problem_after_restart(self):
        self.register()
        reg = ar.load_reg()
        reg["wip_limit"] = 2
        ar.save_reg(reg)
        self.triage["selected"][0].update(project_id="moment-renamed", title="Third moment under symmetry")
        self.write_refill()
        self.assertEqual(autoscout.create_projects(self.round, 1, self.messages.append), [])
        self.assertEqual([p["id"] for p in ar.load_reg()["projects"]], ["moment-problem"])

    def test_refill_rechecks_wip_under_concurrent_admission(self):
        self.write_refill()
        other = autoscout.new_round_dir()
        self.scout["candidates"][0]["source"]["location_in_source"] = "Question 5"
        self.triage["selected"][0].update(project_id="other-moment", title="Fifth moment question")
        output(other / "scout_prob.json", self.scout)
        output(other / "triage.json", self.triage)
        with ThreadPoolExecutor(2) as pool:
            requests = [pool.submit(autoscout.create_projects, rd, 1, self.messages.append)
                        for rd in (self.round, other)]
            self.assertEqual(sum(len(job.result()) for job in requests), 1)
        self.assertEqual(len(ar.load_reg()["projects"]), 1)

    def test_director_rejects_force_other_projects_and_external_actions(self):
        project = self.register()
        for command in (
            ["advance", "moment-problem"],
            ["advance", "moment-problem", "--force"],
            ["precedent", "different-project", "--query", "moment"],
            ["run", "moment-problem", "draft"],
            ["run", "moment-problem", "speedtest", "--force"],
            ["set", "moment-problem", "--stage", "SUBMITTED"],
            ["upload_zenodo.py", "moment-problem"],
        ):
            with self.subTest(command=command):
                self.assertIsNone(autodirector.queued_command(project, command))
        state = {}
        self.assertTrue(autodirector.apply(
            project["id"], decision("COMMAND", command=["advance", project["id"], "--force"]),
            state, self.messages.append,
        ))
        updated = ar.load_reg()["projects"][0]
        self.assertEqual(updated["gates"], project["gates"])
        self.assertEqual(updated["stage"], "PARKED_BLOCKED")
        self.assertNotIn("director_next", state)

    def test_local_worker_scout_triage_and_director(self):
        shutil.copy2(SOURCE / "worker_runner.py", self.ar)
        shutil.copytree(SOURCE / "prompts", self.ar / "prompts")
        backend = self.root / "fake_backend.py"
        backend.write_text(
            "import json, sys\n"
            "from pathlib import Path\n"
            "role, schema, destination, fixtures = sys.argv[1:]\n"
            "assert Path(schema).is_file()\n"
            "content = sys.stdin.read()\n"
            "assert '# Task' in content\n"
            "assert {'scout_high': 'High-Track Problem Scout', 'triage': 'Scout triage', "
            "'director': 'Project Director'}[role] in content\n"
            "Path(destination).write_text(json.dumps(json.loads(Path(fixtures).read_text())[role]))\n",
            encoding="utf-8",
        )
        fixtures = self.root / "fixture.json"
        output(fixtures, {
            "scout_high": self.scout, "triage": self.triage,
            "director": decision("COMMAND", command=["precedent", "moment-problem", "--query", "symmetry moment"]),
        })
        template = shlex.join([sys.executable, str(backend), "{role}", "{schema}", "{out}", str(fixtures)])
        env = {**os.environ, "AUTORESEARCH_WORKER_CMD": template}
        (self.round / "task_prob.md").write_text(
            autoscout.scout_task(ar.load_reg(), self.bucket), encoding="utf-8",
        )

        def run_worker(argv):
            proc = subprocess.run(argv, env=env, capture_output=True, text=True, timeout=15)
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            self.assertEqual(json.loads(proc.stdout)["sandbox"], "read-only")

        run_worker(autoscout.scout_cmd(self.round, self.bucket))
        self.assertIn("prob", autoscout.valid_scout_reports(self.round))
        (self.round / "triage_task.md").write_text(
            autoscout.triage_task(ar.load_reg(), self.round, 1), encoding="utf-8",
        )
        run_worker(autoscout.triage_cmd(self.round))
        self.assertEqual(autoscout.create_projects(self.round, 1, self.messages.append), ["moment-problem"])
        project = ar.load_reg()["projects"][0]
        tf = autodirector.task(project, "needs precedent query", [], 0)
        run_worker(autodirector.cmd(project["id"], tf))
        dec = autodirector.read_decision(project["id"], 1)
        self.assertIsNotNone(dec)
        state = {}
        self.assertTrue(autodirector.apply(project["id"], dec, state, self.messages.append))
        self.assertEqual(state["director_next"], ["precedent", project["id"], "--query", "symmetry moment"])
        self.assertEqual(ar.load_reg()["projects"][0]["gates"]["G0"], "PENDING")


if __name__ == "__main__":
    unittest.main()

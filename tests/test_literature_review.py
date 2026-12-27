"""Offline G0 checks. All reports, registries and workers are disposable fixtures."""
from contextlib import redirect_stdout
import io
import json
import os
from pathlib import Path
import shlex
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import jsonschema

SOURCE = Path(__file__).resolve().parents[1] / "autoresearch"
sys.path.insert(0, str(SOURCE))
import ar
import autopilot
import autoscout
import lineage
import literature_review as review


class LiteratureTests(unittest.TestCase):
    def setUp(self):
        base = Path(self.enterContext(TemporaryDirectory()))
        self.enterContext(redirect_stdout(io.StringIO()))
        self.enterContext(patch.multiple(ar, ROOT=base, AR=base / "autoresearch",
            RUNS=base / "autoresearch/runs", REG=base / "autoresearch/registry.json",
            HIST=base / "autoresearch/history.jsonl"))
        self.enterContext(patch.object(autopilot, "AR", ar.AR))
        self.p = dict(id="fixture", title_short="A question about spanning cycles", track="high",
                      stage="SCOUT", gates=dict.fromkeys(ar.GATES, "PENDING"))
        self.d = ar.rundir(self.p["id"])
        self.d.mkdir(parents=True)
        self.flag = ar.AR / "require_literature_review"
        self.flag.touch()
        self.output = self.d / review.NAME
        self.receipt = self.d / "literature_receipt.json"
        self.args = SimpleNamespace(id=self.p["id"], force=False, reason=None)
        self.write_registry()
        self.query = "multipartite pentagon matching graph density"
        self.items = [dict(doi=f"10.0000/physics-{n}", title=f"Material density experiment {n}")
                      for n in range(10)]
        self.report = dict(project_id=self.p["id"], query=self.query,
            crossref=dict(status="ok", count=10, items=self.items),
            arxiv=dict(status="ok", items=[]), open_problems_nla=dict(status="ok", hits=[]))
        self.write_report()
        (self.d / "precedent_query.txt").write_text(self.query)
        (self.d / "CONTINUATION.md").write_text("The original question takes precedence.")
        (self.d / "G0_DIRECTOR_NOTE.md").write_text("Spanning cycles in a multipartite graph")
        (self.d / "scout_candidate.json").write_text('{"title":"Spanning cycles"}')
        (self.d / "followup_query.txt").write_text("A special case")

    def write_registry(self):
        ar.REG.write_text(json.dumps(dict(projects=[self.p], wip_limit=1)))

    def write_report(self):
        (self.d / "precedent_report.json").write_text(json.dumps(self.report))

    def relevant(self, *, arxiv=False):
        title = "Spanning cycles in multipartite graphs"
        if arxiv:
            ref = "http://arxiv.org/abs/0000.00000v1"
            self.report["arxiv"]["items"] = [dict(id=ref, title=title)]
        else:
            ref = "10.0000/spanning"
            self.items[-1] = dict(doi=ref, title=title)
        self.write_report()
        return dict(project_id=self.p["id"], snapshot=review.snapshot(self.d, self.p),
            verdict="RELEVANT", search_id=ref, search_title=title,
            target="Find a cycle through every vertex in a multipartite graph.",
            primary_source=title + " " + (ref if arxiv else "https://doi.org/" + ref),
            location="Question 4 on page 12",
            comparison="The cited example treats only parts of equal size.",
            limitations="Synthetic evidence for exercising the gate only.")

    def invoke(self, data, during=None):
        """Exercise the actual review command and its receipt writer, replacing worker I/O."""
        def respond(cmd, **kwargs):
            self.assertEqual(cmd[cmd.index("--role") + 1], "literature")
            self.assertIn("--search", cmd)
            self.assertEqual(cmd[cmd.index("--sandbox") + 1], "read-only")
            Path(cmd[cmd.index("--out") + 1]).write_text(json.dumps(data))
            if during:
                during()
        with patch.object(sys, "argv", ["literature_review.py", "--project", self.p["id"]]), \
                patch.object(review.subprocess, "run", side_effect=respond) as worker:
            self.assertEqual(review.main(), 0)
        return worker.call_count

    def test_ten_unrelated_hits_do_not_unlock_speedtest(self):
        self.assertEqual(len(review.references(self.d)), 10)
        self.assertEqual(autopilot.plan(self.p, {}, preview=True)[0], "literature-review")
        self.assertTrue(ar._preflight(ar.load_reg(), self.p, "speedtest"))
        self.assertTrue(ar._preflight(ar.load_reg(), dict(self.p, stage="GATE1_MVP"), "prove"))
        self.assertEqual(ar.cmd_advance(self.args), 1)
        self.assertEqual(ar.load_reg()["projects"][0]["stage"], "SCOUT")

    def test_normal_cli_legacy_speedtest_and_changed_evidence(self):
        # Run an actual worker_runner with a deterministic local backend before enabling review.
        for src in SOURCE.glob("*.py"):
            shutil.copyfile(src, ar.AR / src.name)
        backend = ar.ROOT / "local.py"
        backend.write_text("from pathlib import Path\nimport sys\n"
                           "assert '# Task' in sys.stdin.read()\n"
                           "print(Path(__file__).with_name('answer.json').read_text())\n")
        data = self.relevant(arxiv=True)
        self.flag.unlink()
        self.assertEqual(review.status(self.d, self.p), "DISABLED")
        env = shlex.join([sys.executable, str(backend)])
        self.enterContext(patch.dict(os.environ, AUTORESEARCH_WORKER_CMD=env))
        (ar.ROOT / "answer.json").write_text(json.dumps(dict(project_id=self.p["id"],
            status="PARTIAL", proof_note_path="speedtest_work/NOTE.md", main_claims=[],
            open_gaps=["Unequal sizes not covered"], genuinely_new_idea=False, dependencies=[],
            suggested_checks=[])))
        args = SimpleNamespace(id=self.p["id"], role="speedtest", model=None, force=False,
            extra=None, dry_run=False, no_search=True, timeout=10, effort=None)
        run_worker = subprocess.call
        with patch.object(ar.subprocess, "call", side_effect=lambda cmd: run_worker(
                cmd, stdout=subprocess.DEVNULL, timeout=15)):
            self.assertEqual(ar.cmd_run(args), 0)
        p = ar.load_reg()["projects"][0]
        self.flag.touch()
        self.assertEqual(review.status(self.d, p), "PENDING")
        self.assertEqual(ar.cmd_advance(self.args), 1)
        self.assertEqual(autopilot.plan(p, {}, preview=True)[0], "literature-review")
        (ar.ROOT / "answer.json").write_text(json.dumps(data))
        process = subprocess.run([sys.executable, "-B", str(ar.AR / "literature_review.py"),
                                  "--project", p["id"]], capture_output=True, text=True, timeout=15)
        self.assertEqual(process.returncode, 0, process.stdout + process.stderr)
        self.assertEqual(review.status(self.d, p), "RELEVANT")
        self.assertEqual(autopilot.plan(p, {}, preview=True)[0], "advance")
        self.assertEqual(ar.cmd_advance(self.args), 0)
        p = ar.load_reg()["projects"][0]
        self.assertEqual(p["stage"], "GATE1_MVP")
        self.assertIsNone(lineage.stale(ar, p))
        for name in (*review.FILES, review.NAME, "literature_receipt.json"):
            with self.subTest(name=name):
                path = self.d / name
                original = path.read_bytes()
                try:
                    path.unlink()
                    self.assertEqual(review.status(self.d, p), "PENDING")
                    self.assertEqual(lineage.stale(ar, p), "G0")
                finally:
                    path.write_bytes(original)
        self.output.unlink()
        self.assertEqual(ar.cmd_advance(self.args), 1)
        self.assertEqual(ar.load_reg()["projects"][0]["stage"], "SCOUT")

    def test_exact_id_title_and_primary_source_required(self):
        data = self.relevant()
        self.assertEqual(review.validate(self.d, self.p, data), "RELEVANT")
        bad = [dict(project_id="other"), dict(snapshot="old"), dict(search_id="10.0000/missing"),
               dict(search_title="An unrelated paper"), dict(search_id="", search_title=""),
               dict(primary_source="Relevant paper, page 10."), dict(primary_source="Website https://"),
               dict(location="    "), dict(comparison="missing"), dict(target=" " * 30)]
        for change in bad:
            with self.subTest(change=change), self.assertRaises((ValueError, jsonschema.ValidationError)):
                review.validate(self.d, self.p, dict(data, **change))

    def test_wait_or_prior_found_releases_slot(self):
        data = self.relevant()
        for verdict in ("WAIT", "PRIOR_FOUND"):
            with self.subTest(verdict=verdict):
                self.write_registry()
                self.output.unlink(missing_ok=True)
                self.receipt.unlink(missing_ok=True)
                self.assertEqual(self.invoke(dict(data, verdict=verdict, search_id="", search_title="")), 1)
                self.assertEqual(review.status(self.d, self.p), verdict)
                self.assertTrue(ar._preflight(ar.load_reg(), self.p, "speedtest"))
                self.assertEqual(ar.cmd_advance(self.args), 1)
                label, commands = autopilot.plan(self.p, {}, preview=True)
                self.assertEqual(label, "park-literature")
                for src in SOURCE.glob("*.py"):
                    shutil.copyfile(src, ar.AR / src.name)
                proc = subprocess.run(commands[0], capture_output=True, text=True, timeout=10)
                self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
                reg = ar.load_reg()
                self.assertEqual(reg["projects"][0]["stage"], "PARKED_BLOCKED")
                self.assertEqual(reg["projects"][0]["gates"]["G0"], "PENDING")
                self.assertEqual(autoscout.need_slots(reg), 1)

    def test_replay_and_replacement(self):
        data = self.relevant()
        self.output.write_text(json.dumps(data))
        self.assertEqual(review.status(self.d, self.p), "PENDING")
        self.assertEqual(self.invoke(data), 1)
        self.assertTrue(self.receipt.is_file())
        self.assertEqual(review.status(self.d, self.p), "RELEVANT")
        self.assertEqual(self.invoke(data), 0)
        self.assertEqual(review.status(self.d, dict(self.p, title_short="Different theorem")), "PENDING")
        self.assertEqual(review.status(self.d, dict(self.p, id="other")), "PENDING")
        old = self.output.read_bytes()
        self.output.write_text(json.dumps(dict(data, verdict="WAIT")))
        self.assertEqual(review.status(self.d, self.p), "PENDING")
        self.output.write_bytes(old)
        self.assertEqual(review.status(self.d, self.p), "RELEVANT")
        self.items[0]["title"] = "A changed search result"
        self.write_report()
        self.assertEqual(review.status(self.d, self.p), "PENDING")
        self.assertEqual(autopilot.plan(self.p, {}, preview=True)[0], "literature-review")

    def test_stale_positive_cannot_replace_a_negative_decision(self):
        data = self.relevant()
        self.invoke(data)
        previous = self.output.read_bytes()
        self.output.unlink()
        self.invoke(dict(data, verdict="WAIT", search_id="", search_title=""))
        self.assertEqual(review.status(self.d, self.p), "WAIT")
        self.output.write_bytes(previous)
        self.assertEqual(review.status(self.d, self.p), "PENDING")
        self.assertTrue(ar._preflight(ar.load_reg(), self.p, "speedtest"))

    def test_standard_track_does_not_skip_review_or_query_check(self):
        self.p["track"] = "standard"
        self.write_registry()
        data = self.relevant()
        self.assertEqual(ar.cmd_advance(self.args), 1)
        self.invoke(data)
        self.assertEqual(autopilot.plan(self.p, {}, preview=True)[0], "advance")
        (self.d / "precedent_query.txt").write_text("An unrelated research problem")
        self.assertEqual(review.status(self.d, self.p), "PENDING")
        self.assertEqual(autopilot.plan(self.p, {}, preview=True)[0], "precedent")
        self.assertEqual(ar.cmd_advance(self.args), 1)

    def test_changed_search_during_review_is_rejected(self):
        data = self.relevant()
        def change():
            self.items[2]["title"] = "A changed search result"
            self.write_report()
        with self.assertRaises((ValueError, jsonschema.ValidationError)):
            self.invoke(data, change)
        self.assertEqual(review.status(self.d, self.p), "PENDING")
        self.assertFalse(self.output.exists())


    def test_parent_recall_archives_and_rechecks_prior(self):
        import session_worker, literature_recall
        (self.d / "scout_candidate.json").write_text('{"l4_parent":"parent"}')
        parent = self.d.parent / "parent"
        parent.mkdir()
        (parent / "scout_candidate.json").write_text('{"round":"Aa"}')
        prior = dict(self.relevant(), verdict="PRIOR_FOUND")
        self.invoke(prior)
        old = self.output.read_bytes()
        db = session_worker.queue(ar.ROOT / "session")
        self.addCleanup(db.close)
        db.execute("INSERT INTO jobs(ticket,project,role,stage,agent,response) VALUES('A','fixture','literature','delivered','p1',?)", (old,))
        db.execute("INSERT INTO assignments VALUES('B','p1','refill/aa','triage',1)")
        self.assertEqual(literature_recall.audit(ar.ROOT)[0]["related_project"],"refill/aa")
        self.assertEqual(review.status(self.d,self.p),"PRIOR_FOUND")
        literature_recall.audit(ar.ROOT,apply=True)
        self.assertEqual(review.status(self.d,self.p),"PENDING")
        self.assertEqual(next(self.d.glob("history/literature/*/literature_review.json")).read_bytes(),old)
        new = self.relevant()
        with self.assertRaises(jsonschema.ValidationError):
            self.invoke(new)
        self.assertIn(prior["primary_source"],review.leads(self.d)[0])
        new["lead_checks"] = [dict(locator=review.leads(self.d)[0],primary_text_read=True,
            location=new["location"], comparison=new["comparison"], relation="DISTINCT")]
        self.invoke(new)
        self.assertEqual(review.status(self.d,self.p),"RELEVANT")
        self.assertEqual(literature_recall.audit(ar.ROOT),[])

    def test_lead_checks_bind_urls_and_doi(self):
        import review_routes
        lead = self.d / review.LEADS
        lead.write_text("https://example.org/a https://doi.org/10.0000/abc 10.0000/xyz")
        self.assertEqual(len(review.leads(self.d)),3)
        new = self.relevant()
        rows = [dict(locator=r,primary_text_read=True,location=new["location"],
                     comparison=new["comparison"],relation="DISTINCT") for r in review.leads(self.d)]
        for invalid in [rows[:2], rows + [rows[0]], [dict(rows[0],locator="dummy"), *rows[1:]],
                        [dict(rows[0],primary_text_read=False), *rows[1:]],
                        [dict(rows[0],relation="COVERS"), *rows[1:]]]:
            with self.assertRaises(ValueError):
                self.invoke(dict(new, lead_checks=invalid))
        self.invoke(dict(new,lead_checks=rows))
        self.assertEqual(review.status(self.d,self.p),"RELEVANT")
        lead.unlink()
        self.assertTrue(review_routes.recalled(self.d))
        self.assertEqual(review.status(self.d,self.p),"PENDING")
        with patch.object(review_routes.speed_review,"AR",ar.AR):
            self.assertEqual(review_routes._next_check(self.p),"literature_review")


if __name__ == "__main__":
    unittest.main()

"""Linux offline integration. Run python -B -m unittest discover -s tests -p test_l4_relay.py."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import unittest

if __package__:
    from .smoke_session_relay import Fixture, PROJECT, PYTHON, read, running
    from .test_l4_card import valid_card
else:
    from smoke_session_relay import Fixture, PROJECT, PYTHON, read, running
    from test_l4_card import valid_card

TITLE = "Synthetic tree packing"
DOI = "10.0000/synthetic"
CLAIM = valid_card()["claim"]


def fingerprint(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True).encode()).hexdigest()


@unittest.skipUnless(sys.platform.startswith("linux") and __debug__, "Linux procfs and assertions required")
class L4Relay(unittest.TestCase):
    def setUp(self):
        root = Path(self.enterContext(tempfile.TemporaryDirectory(prefix="l4 relay "))).resolve()
        self.fx = Fixture(root, time.monotonic() + 90)
        self.ar = self.fx.ar
        self.run_dir = self.ar / "runs" / PROJECT
        self.reg = self.ar / "registry.json"
        reg = read(self.reg)
        reg["projects"][0].update(track="high", title_short=TITLE)
        self.reg.write_text(json.dumps(reg))
        for name in ("require_literature_review", "require_l4_review"):
            (self.ar / name).touch()
        (self.run_dir / "scout_candidate.json").write_text(json.dumps(dict(
            expected_level="L4", problem_statement=CLAIM, title=TITLE)))
        (self.run_dir / "precedent_query.txt").write_text(TITLE)
        report = read(self.run_dir / "precedent_report.json")
        report.update(query=TITLE, crossref=dict(status="ok", items=[dict(doi=DOI, title=TITLE)]))
        (self.run_dir / "precedent_report.json").write_text(json.dumps(report))
        # The live command forwards --search. Fail closed on Python networking in this fixture.
        (root / "sitecustomize.py").write_text(
            "import sys\n"
            "def offline(event, args):\n"
            "    if event in ('socket.connect', 'socket.getaddrinfo', 'socket.sendto'):\n"
            "        raise RuntimeError('offline L4 relay test')\n"
            "sys.addaudithook(offline)\n")
        self.fx.env.update(PYTHONPATH=str(root), HOME=str(root))

    def schedule(self, launches):
        cmd = [*PYTHON, self.ar / "autopilot.py", "--jobs", "1", "--poll", ".05",
               "--min-free-gb", "0", "--no-refill", "--max-launches", str(launches)]
        return running(cmd, self.fx.root, self.fx.env)

    def claim(self, role):
        job = self.fx.worker("claim", "--agent", role, "--wait", "10")
        self.assertEqual(job.get("role"), role, job)
        self.assertEqual(job["project"], PROJECT)
        self.assertEqual(job["stage"], "claimed")
        for key in ("cwd", "prompt_file", "schema"):
            self.assertTrue(Path(job[key]).resolve().is_relative_to(self.fx.root))
        return job

    def literature(self):
        job = self.claim("literature")
        snapshot = read(Path(job["schema"]))["properties"]["snapshot"]["const"]
        self.fx.submit("literature", job["ticket"], dict(
            project_id=PROJECT, snapshot=snapshot, verdict="RELEVANT", search_id=DOI,
            search_title=TITLE, target=CLAIM, primary_source=TITLE + " " + DOI,
            location="Synthetic question 2, p. 4", comparison="Only the path case was covered.",
            limitations="Synthetic test data only."))

    def review(self, mode):
        role = "l4_" + mode
        job = self.claim(role)
        self.assertEqual((job["sandbox"], job["search"]), ("read-only", "1"))
        inputs = Path(job["cwd"])
        manifest = read(inputs / "manifest.json")
        key = fingerprint(manifest)
        self.assertEqual(inputs, self.run_dir / "l4" / mode / key / "inputs")
        self.assertEqual(manifest["mode"], mode)
        self.assertIn("literature_receipt.json", manifest["files"])
        for name, digest in manifest["files"].items():
            self.assertEqual(hashlib.sha256((inputs / name).read_bytes()).hexdigest(), digest)
        prompt = Path(job["prompt_file"]).read_text()
        self.assertIn((self.ar / "prompts/l4_card.md").read_text().strip(), prompt)
        self.assertIn(f"Mode {mode}.", prompt)
        self.assertIn(key, prompt)
        spec = read(Path(job["schema"]))
        self.assertEqual(spec["properties"]["input_sha256"]["const"], key)
        self.assertEqual(spec["properties"]["project_id"]["const"], PROJECT)
        upgrade_fields = ("registered_scope", "strict_implication", "new_case")
        for field in upgrade_fields:
            self.assertEqual(field in spec["required"], mode == "upgrade")
        card = valid_card(PROJECT, key)
        if mode == "upgrade":
            self.assertIn(CLAIM, (inputs / "PROOF_NOTE.md").read_text())
            card.update(registered_scope="FULL", baseline=CLAIM,
                        strict_implication="A finite tree is a connected finite forest.",
                        new_case="The disjoint union of two stars is a forest but is not a tree.",
                        claim="Every finite forest T satisfies F(T) <= 2.")
            for field in upgrade_fields:
                incomplete = card.copy()
                del incomplete[field]
                self.fx.submit(role, job["ticket"], incomplete, rc=1)
        return job, card, inputs.parent / "review.json"

    def reviews(self):
        events = map(json.loads, (self.ar / "history.jsonl").read_bytes().splitlines())
        return [(e["mode"], e["status"], e["input_sha256"], e["card_sha256"])
                for e in events if e["event"] == "l4_review" and e["project"] == PROJECT]

    def test_topic_to_upgrade(self):
        # Literature, topic, speedtest, advance G0, prove + weigh, upgrade, advance G1.
        with self.schedule(7) as proc:
            self.literature()
            job, topic, topic_path = self.review("topic")
            for bad in (dict(topic, project_id="wrong"), dict(topic, input_sha256="0" * 64),
                        dict(topic, claim="Only stars with four leaves satisfy the bound.")):
                self.fx.submit(job["agent"], job["ticket"], bad, rc=1)
            self.assertFalse(topic_path.exists())
            self.fx.submit(job["agent"], job["ticket"], topic)
            proof = dict(project_id=PROJECT, status="PROVED", proof_note_path="PROOF_NOTE.md",
                         main_claims=[CLAIM], genuinely_new_idea=True, open_gaps=[],
                         dependencies=[], suggested_checks=[])
            for role in ("speedtest", "prove"):
                job = self.claim(role)
                prompt = Path(job["prompt_file"]).read_text()
                self.assertIn(topic["decisive_test"], prompt)
                self.assertIn(topic["stop_rule"], prompt)
                if role == "speedtest":
                    self.fx.submit(role, job["ticket"], dict(proof, status="PARTIAL",
                                   main_claims=[], proof_note_path="", open_gaps=["Fork case"]))
                else:
                    (Path(job["cwd"]) / "autoresearch/runs" / PROJECT / "PROOF_NOTE.md").write_text(
                        CLAIM + " Synthetic fixture.")
                    self.fx.submit(role, job["ticket"], proof)
            job = self.claim("weigh")
            self.fx.submit("weigh", job["ticket"], dict(
                project_id=PROJECT, projected_level_as_is="L3", projected_venue_as_is="Journal",
                verdict="L3_READY", gaps_to_L3=[], next_target="", comparable_l3_papers=[DOI],
                confidence="HIGH"))
            job, upgrade, upgrade_path = self.review("upgrade")
            self.assertEqual(read(self.reg)["projects"][0]["gates"]["G1"], "PENDING")
            self.fx.submit(job["agent"], job["ticket"], upgrade)
            self.assertEqual(proc.wait(timeout=12), 0)
        self.assertEqual(self.fx.worker("status")["counts"], {"delivered": 6})
        usage = [json.loads(row) for row in (self.ar / "usage_log.jsonl").read_bytes().splitlines()]
        self.assertEqual([row["role"] for row in usage if row["ok"]],
                         ["literature", "l4_topic", "speedtest", "prove", "weigh", "l4_upgrade"])
        self.assertEqual(self.reviews(), [
            ("topic", "PASS", topic["input_sha256"], fingerprint(topic)),
            ("upgrade", "PASS", upgrade["input_sha256"], fingerprint(upgrade)),
        ])
        for path, card in ((topic_path, topic), (upgrade_path, upgrade)):
            receipt = read(path)
            self.assertEqual(receipt["card"], card)
            self.assertEqual(receipt["decision"]["status"], "PASS")
            self.assertEqual(receipt["decision"]["card_sha256"], fingerprint(card))
        reg = read(self.reg)
        parent, = reg["projects"]
        self.assertEqual(parent["stage"], "GATE2_VERIFY")
        self.assertEqual(parent["gates"]["G2"], "PENDING")
        # Exercise the real refill consumer without launching new scouts or literature searches.
        reg["wip_limit"] = 2
        self.reg.write_text(json.dumps(reg))
        subprocess.run([*PYTHON, "-c", "import l4_flow; l4_flow.admit_extension(set())"],
                       cwd=self.ar, env=self.fx.env, check=True, capture_output=True, timeout=10)
        original, child = read(self.reg)["projects"]
        self.assertEqual(original, parent)
        self.assertEqual(child["stage"], "SCOUT")
        self.assertEqual(set(child["gates"].values()), {"PENDING"})
        candidate = read(self.ar / "runs" / child["id"] / "scout_candidate.json")
        self.assertEqual(candidate["l4_parent"], PROJECT)
        self.assertEqual(candidate["l4_snapshot"], upgrade["input_sha256"])
        self.assertEqual(candidate["l4_review_sha256"], fingerprint(upgrade))
        self.assertEqual(candidate["problem_statement"], upgrade["claim"])

    def test_delivered_stale_topic_is_not_consumed(self):
        with self.schedule(2) as proc:
            self.literature()
            job, card, path = self.review("topic")
            (self.run_dir / "l4_evidence.md").write_text("Evidence changed after claim.")
            self.fx.submit(job["agent"], job["ticket"], card)
            self.assertEqual(proc.wait(timeout=12), 0)
        self.assertEqual(self.fx.worker("status")["counts"], {"delivered": 2})
        self.assertFalse(path.exists())
        self.assertEqual(self.reviews(), [])
        self.assertEqual(read(self.reg)["projects"][0]["stage"], "SCOUT")
        self.assertIn("l4-topic", self.fx.call("autopilot.py", "--dry-run"))
        log, = (self.run_dir / "autopilot").glob("*_l4-topic_*.log")
        self.assertIn("stale L4 review", log.read_text())
        with self.schedule(2) as proc:
            retry, fresh, fresh_path = self.review("topic")
            self.assertNotEqual(retry["ticket"], job["ticket"])
            self.assertNotEqual(fresh["input_sha256"], card["input_sha256"])
            self.fx.submit(retry["agent"], retry["ticket"], card, rc=1)
            fresh.update(overlap_scope="FULL", overlap="Synthetic theorem 3 covers all trees, p. 5.",
                         l4_recommended=False)
            self.fx.submit(retry["agent"], retry["ticket"], fresh)
            self.assertEqual(proc.wait(timeout=12), 0)
        self.assertEqual(self.fx.worker("status")["counts"], {"delivered": 3})
        self.assertEqual(read(fresh_path)["decision"]["status"], "STOP")
        self.assertEqual(self.reviews(), [("topic", "STOP", fresh["input_sha256"], fingerprint(fresh))])
        self.assertEqual(read(self.reg)["projects"][0]["stage"], "PARKED_BLOCKED")
        self.assertFalse((self.run_dir / "speedtest_report.json").exists())

"""Release checks against a synthetic queue in a temporary directory."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import zipfile

from autoresearch import review_queue, stress_release as release


class ReleaseTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name) / "review"
        self.state = self.root / "study"
        self.state.mkdir(parents=True)
        self.public = self.root.parent / "study"
        self.public.mkdir()
        self.source = self.public / "draft.tex"
        self.source.write_text("Synthetic document for local release tests.")
        self.checklist = self.public / "STRESS_TESTS.md"
        self.signoff = self.state / "stress-review.md"
        self.output = self.root.parent / "candidate.zip"
        (self.root / "projects.json").write_text('{"study":"draft.tex"}')
        assignments = {"write": "/test/w", "verify": "/test/v", "redteam": "/test/r"}
        (self.state / "roles.json").write_text(json.dumps(assignments))
        sha = release.digest(self.source.read_bytes())
        project = {"study": self.source}
        review_queue.tick(self.root, project)
        for role, person in assignments.items():
            verdict = "READY" if role == "write" else "PASS"
            answer = f"SHA256: {sha}\nAgent: {person}\nVerdict: {verdict}\n\n"
            report = self.state / "inbox" / f"1-{role}.md"
            report.write_text(answer + f"Reviewed {role} evidence for temporary isolated test project.")
            review_queue.tick(self.root, project)
        red = release.digest(report.read_bytes())
        text = f"# Stress tests for synthetic example\nSource SHA256: {sha}\nRed-team SHA256: {red}\n"
        for title in release.HEADINGS:
            text += f"## {title}\nThe {title} section in this artificial fixture is never part of a real report. "
            text += "All simulated evidence will disappear with the temporary test directory.\n"
        self.checklist.write_text(text)
        self.checker = self.public / "verify.py"
        self.checker.write_text("# Artificial test data, never executed.\n")
        (self.state / "assets.json").write_text(json.dumps({"verify.py": release.digest(self.checker.read_bytes())}))
        version = release.dispatch(self.root, "study", "draft.tex")["manifest_sha256"]
        self.signoff.write_text(
            f"Agent: /test/r\nChecklist SHA256: {release.digest(self.checklist.read_bytes())}\n"
            f"Source SHA256: {sha}\nManifest SHA256: {version}\nVerdict: PASS\n\n"
            "Checks: The artificial file fixture covers section parsing.\n"
            "Boundaries: This exercise uses no actual manuscripts or external files.\n"
            "Risks: A local identity is not a digital signature for these materials.\n")

    def test_dispatch_and_reopen(self):
        original = self.checklist.read_bytes()
        note = self.signoff.read_bytes()
        self.checklist.unlink()
        self.signoff.unlink()

        def task():
            return release.dispatch(self.root, "study", "draft.tex")

        self.assertEqual(task()["agent"], "/test/w")
        self.checklist.write_bytes(original)
        self.assertEqual(task()["agent"], "/test/r")
        self.signoff.write_bytes(note)
        self.assertEqual(task()["stage"], "signed")
        release.run(self.root, "check", None)
        self.checklist.write_bytes(original + b"Additional caveat.")
        self.assertEqual(task()["stage"], "independent_review")
        with self.assertRaises(ValueError):
            release.run(self.root, "check", None)

    def test_unsigned_edit_waits_for_real_reapproval(self):
        old = self.source.read_bytes()
        self.source.write_bytes(old + b" A second version.")
        self.signoff.unlink()
        receipt = self.state / "stress-receipt.json"
        ticket = self.state / "release-task.json"
        args = ["dispatch", "--root", str(self.root)]
        self.assertEqual(release.main(args), 1)  # single dispatch remains strict
        for action in ("sign", "check", "export"):
            with self.assertRaises(ValueError):
                release.run(self.root, action, self.output)

        def reapprove(_):
            self.assertEqual(json.loads(ticket.read_bytes())["stage"], "awaiting_manuscript")
            self.assertFalse(receipt.exists())
            project = {"study": self.source}
            state = review_queue.tick(self.root, project)["study"]
            self.assertEqual((state["round"], state["stage"]), (2, "write"))
            # Only the regular queue can advance the new version.
            for role in review_queue.ROLES:
                first = self.state / "inbox" / f"1-{role}.md"
                answer = first.read_text().replace(release.digest(old), state["sha256"])
                report = self.state / "inbox" / f"2-{role}.md"
                report.write_text(answer + " Checked the second version.")
                state = review_queue.tick(self.root, project)["study"]
            self.assertEqual(state["stage"], "AUTHOR_REVIEW")
            self.assertFalse(receipt.exists())
            self.checklist.write_text(self.checklist.read_text().replace(
                release.digest(old), state["sha256"]).replace(
                state["accepted"]["1-redteam"]["digest"], state["accepted"]["2-redteam"]["digest"]))
            version = release.dispatch(self.root, "study", "draft.tex")["manifest_sha256"]
            self.signoff.write_text(
                f"Agent: /test/r\nChecklist SHA256: {release.digest(self.checklist.read_bytes())}\n"
                f"Source SHA256: {state['sha256']}\nManifest SHA256: {version}\nVerdict: PASS\n\n"
                "Checks: Independently checked the new release manuscript and report.\n"
                "Boundaries: Confirmed the revised example is within scope.\n"
                "Risks: No external identity verification is claimed here.\n")

        with patch.object(release.time, "sleep", side_effect=reapprove) as sleep:
            self.assertEqual(release.main(args + ["--watch"]), 0)
            sleep.assert_called_once()
        self.assertEqual(json.loads(receipt.read_bytes())["round"], 2)
        release.run(self.root, "check", None)

    def test_unsigned_edit_times_out_but_other_errors_fail(self):
        self.source.write_text("New source.")
        self.signoff.unlink()
        args = ["dispatch", "--root", str(self.root), "--watch", "--timeout", "2"]
        with patch.object(release.time, "monotonic", side_effect=[0, 1, 2]), \
                patch.object(release.time, "sleep") as sleep:
            self.assertEqual(release.main(args), 124)
            sleep.assert_called_once_with(1)
        receipt = self.state / "stress-receipt.json"
        self.assertFalse(receipt.exists())
        for path in (self.signoff, receipt, self.state / "snapshots/1.tex",
                     self.state / "inbox/1-verify.md", self.state / "evidence/1-redteam.md"):
            with self.subTest(path=path), patch.object(release.time, "sleep") as sleep:
                old = path.read_bytes() if path.exists() else None
                path.write_bytes(b"changed")
                self.assertEqual(release.main(args), 1)
                sleep.assert_not_called()
                if old is None:
                    path.unlink()
                else:
                    path.write_bytes(old)

    def test_no_implicit_signing_or_overwrite(self):
        with self.assertRaises(ValueError):
            release.run(self.root, "export", self.output)
        self.assertFalse(self.output.exists())
        release.run(self.root, "sign", None)
        release.run(self.root, "check", None)
        (self.public / "private-notes.md").write_text("Not for release.")
        release.run(self.root, "export", self.output)
        with zipfile.ZipFile(self.output) as candidate:
            self.assertEqual(sorted(candidate.namelist()), ["study/STRESS_TESTS.md", "study/draft.tex", "study/verify.py"])
        with self.assertRaises(FileExistsError):
            release.run(self.root, "export", self.output)

    def test_stale_materials_block_all_files(self):
        release.run(self.root, "sign", None)
        for path in [self.source, self.checker, self.checklist, self.signoff,
                     self.state / "inbox/1-redteam.md", self.state / "evidence/1-redteam.md"]:
            old = path.read_bytes()
            with self.subTest(path=path.name):
                path.write_bytes(old + b"\nNew revisions must never inherit prior verification.\n")
                with self.assertRaises(ValueError):
                    release.run(self.root, "export", self.output)
                self.assertFalse(self.output.exists())
                path.write_bytes(old)

    def test_unsigned_or_incomplete_opinions_rejected(self):
        original = self.signoff.read_text()
        for old, new in [("/test/r", "/test/w"), ("Risks:", "Unknown:"), ("PASS", "BLOCK")]:
            self.signoff.write_text(original.replace(old, new))
            with self.assertRaises(ValueError):
                release.run(self.root, "sign", None)
        self.signoff.write_text(original)
        text = self.checklist.read_text()
        for bad in [text.replace("## Adversarial checks", "## omitted"), text + "\nReviewer: /test/r"]:
            self.checklist.write_text(bad)
            with self.assertRaises(ValueError):
                release.run(self.root, "sign", None)


if __name__ == "__main__":
    unittest.main()

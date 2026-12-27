"""Public checklist links, using only disposable catalogs and paper directories."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import build_discovery_assets as discovery


CHECKLIST = (
    "# Stress tests for a synthetic preprint\n\n"
    f"Source SHA256: {'a' * 64}\n"
    f"Red-team SHA256: {'b' * 64}\n\n"
    "## Claims and scope\n\n" + "A statement about finite sums. " * 4
    + "\n\n## Adversarial checks\n\n" + "Checked empty and singleton inputs. " * 3
    + "\n\n## Limitations and open questions\n\n" + "No claim about infinite sums. " * 4
).encode()
RELEASE = {
    "published": True,
    "commit": "abc12345" * 5,
    "sha256": hashlib.sha256(CHECKLIST).hexdigest(),
}


def catalog_row(pid="synthetic-paper"):
    return {
        "id": pid, "title": "Synthetic preprint", "abstract": "A test paper.",
        "doi": "10.5281/zenodo.123", "zenodo_url": "https://zenodo.org/record/123",
        "published_date": "2022-01-01", "status": "Preprint", "tier": "L3",
        "bucket": "Numerics", "domain": "Numerics", "venue": "Example journal",
        "track": "high", "runs": 1, "worker_minutes": 2, "bib_count": 0,
    }


class DiscoveryStressTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.repo = Path(tmp.name) / "public"
        self.docs = self.repo / "docs"
        self.docs.mkdir(parents=True)
        self.paper = dict(catalog_row(), stress_tests=RELEASE)
        self.checklist = self.repo / "papers" / self.paper["id"] / "STRESS_TESTS.md"
        self.checklist.parent.mkdir(parents=True)
        self.checklist.write_bytes(CHECKLIST)
        self.url = f"{discovery.REPO_URL}/blob/{RELEASE['commit']}/papers/synthetic-paper/STRESS_TESTS.md"

    def build(self, papers, *args):
        data = {"author": "Test", "papers": papers}
        (self.docs / "data.json").write_text(json.dumps(data), encoding="utf-8")
        subprocess.run(
            [sys.executable, discovery.__file__, "--repo", self.repo, *args],
            cwd=self.repo, capture_output=True, check=True,
        )

    def test_release_links_only_on_published_page_and_never_copies_checklist(self):
        legacy = [catalog_row(f"legacy-{i}") for i in range(49)]
        self.build([self.paper, *legacy])
        pages = self.docs / "papers"
        self.assertEqual(len(list(pages.iterdir())), 50)
        page = pages / "synthetic-paper.html"
        self.assertEqual(page.read_text().count(f'href="{self.url}"'), 1)
        for file in self.docs.rglob("*"):
            if file.is_file():
                text = file.read_text(encoding="utf-8")
                if file != page:
                    self.assertNotIn("STRESS_TESTS.md", text)
                self.assertNotIn("Red-team SHA256", text)
                self.assertNotIn("Checked empty and singleton inputs", text)
                self.assertNotIn(str(self.repo), text)
        self.checklist.unlink()
        self.build([self.paper, *legacy])
        self.assertNotIn("Stress-test checklist", page.read_text())
        self.assertNotIn("STRESS_TESTS.md", page.read_text())

    def test_private_export_and_registry_never_enable_links(self):
        workspace = self.repo.parent / "private-workspace"
        other = workspace / "papers" / self.paper["id"] / self.checklist.name
        other.parent.mkdir(parents=True)
        self.checklist.replace(other)
        registry = workspace / "registry.json"
        registry.write_text(json.dumps({"projects": [self.paper]}), encoding="utf-8")
        self.build([self.paper], "--workspace", workspace, "--registry", registry)
        page = self.docs / "papers" / "synthetic-paper.html"
        self.assertNotIn("STRESS_TESTS.md", page.read_text())
        self.checklist.write_bytes(CHECKLIST)
        self.build([catalog_row()], "--workspace", workspace, "--registry", registry)
        self.assertNotIn("STRESS_TESTS.md", page.read_text())

    def test_approval_is_explicit_and_version_bound(self):
        for release in (
            None, True, {}, dict(RELEASE, published=1), dict(RELEASE, published=False),
            dict(RELEASE, commit="0" * 40), dict(RELEASE, commit="main"),
            dict(RELEASE, commit="../draft"), dict(RELEASE, sha256="d" * 64),
            {"published": True, "url": "https://example.org/private"},
        ):
            with self.subTest(release=release):
                paper = dict(self.paper, stress_tests=release)
                self.assertIsNone(discovery.public_stress_url(self.repo, paper))
        self.checklist.write_bytes(CHECKLIST + b"\nUnreleased revision")
        self.assertIsNone(discovery.public_stress_url(self.repo, self.paper))
        for content in (b"", b"# Internal cold review\n"):
            self.checklist.write_bytes(content)
            release = dict(RELEASE, sha256=hashlib.sha256(content).hexdigest())
            self.assertIsNone(discovery.public_stress_url(self.repo, dict(self.paper, stress_tests=release)))

    def test_only_cataloged_public_zenodo_papers(self):
        for status in ("Preprint", "Submitted", "Published"):
            paper = dict(self.paper, status=status, zenodo_url="https://zenodo.org/records/123")
            self.assertEqual(discovery.public_stress_url(self.repo, paper), self.url)
        for invalid in (
            {"status": "Draft"}, {"published_date": ""}, {"published_date": "9999-12-31"},
            {"doi": ""}, {"zenodo_url": "https://zenodo.org/record/456"},
            {"zenodo_url": "https://example.org/private"}, {"id": "../papers/synthetic-paper"},
        ):
            with self.subTest(invalid=invalid):
                self.assertIsNone(discovery.public_stress_url(self.repo, {**self.paper, **invalid}))

    def test_symlinks_are_never_public_checklists(self):
        for item in (self.checklist, self.checklist.parent, self.checklist.parent.parent):
            with self.subTest(item=item.name):
                hidden = item.rename(self.repo.parent / item.name)
                try:
                    item.symlink_to(hidden, target_is_directory=hidden.is_dir())
                    self.assertIsNone(discovery.public_stress_url(self.repo, self.paper))
                finally:
                    item.unlink(missing_ok=True)
                    hidden.rename(item)


if __name__ == "__main__":
    unittest.main()

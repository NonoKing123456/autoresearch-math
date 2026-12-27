"""Exercise the manual export against a disposable, genuinely built G4 bundle."""
import contextlib
import hashlib
import io
from pathlib import Path
import shutil
import sys
import unittest
from unittest.mock import patch

import test_pipeline
import ar


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


class ExportTests(unittest.TestCase):
    def test_links_and_cli(self):
        import github_export
        allowed = {"main.pdf", "STRESS_TESTS.md"}
        github_export._links(b"[paper](./main.pdf#page=4)", allowed)
        for wrong in (b"[bad](private.md)", b"[x]: ../verify.txt", b'<a href="redteam.json">report</a>',
                      b"![img](%2e%2e/a)", b"[guide](file:///guide.md)"):
            with self.assertRaises(ValueError):
                github_export._links(wrong, allowed)
        with patch.object(github_export, "export", return_value={}) as call, \
                contextlib.redirect_stdout(io.StringIO()), \
                patch.object(sys, "argv", ["ar.py", "github-export", "case", "--out", "new", "--reviewer", "someone"]):
            self.assertEqual(ar.main(), 0)
            call.assert_called_once_with(ar, "case", Path("new"), "someone")

    @unittest.skipUnless(shutil.which("pdflatex"), "needs LaTeX")
    def test_export_and_rejections(self):
        fixture = test_pipeline.PipelineTests()
        fixture.setUp()
        self.addCleanup(fixture.doCleanups)
        m = fixture.to_g4()
        import github_export
        target = fixture.root / "new-release"
        runs = ar.get(ar.load_reg(), "case")["last_runs"]
        signer = runs["redteam"]["run_id"]
        tex_hash = digest(m / "main.tex")
        red = fixture.d / "redteam.json"
        checklist, review = m / "STRESS_TESTS.md", m / "stress-review.md"
        upload = fixture.d / "upload.zip"
        before = digest(upload), digest(ar.REG)
        with self.assertRaisesRegex(ValueError, "STRESS_TESTS"):
            github_export.export(ar, "case", target, signer)

        def sign(link):
            checklist.write_text(f"""# Stress tests for integer addition
Source SHA256: {tex_hash}
Red-team SHA256: {digest(red)}

## Claims and scope
The paper proves the identity for every integer, including zero. The argument in [the paper]({link}) uses the additive identity.

## Adversarial checks
Check a negative input, a positive input and zero separately. The proof also checks the identity axiom for an arbitrary integer.

## Limitations and open questions
The verification assumes ordinary integer arithmetic. It makes no assertion about machine representations or overflow.
""")
            review.write_text(f"""Agent: {signer}
Checklist SHA256: {digest(checklist)}
Source SHA256: {tex_hash}
Manifest SHA256: {digest(fixture.d / ar.bundle_evidence.BUNDLE_EVIDENCE)}
Verdict: PASS

Checks: I verified the identity directly from the definition of integer addition.
Boundaries: I checked both signs and the zero input against the stated theorem.
Risks: Machine overflow and representation questions are explicitly excluded.
""")
        sign("missing.pdf")
        with self.assertRaises(ValueError):
            github_export.export(ar, "case", target, signer)
        signer = runs["prove"]["run_id"]
        sign("main.pdf")
        with self.assertRaisesRegex(ValueError, "independent"):
            github_export.export(ar, "case", target, signer)
        signer = runs["redteam"]["run_id"]
        sign("main.pdf")
        with self.assertRaises(ValueError):
            github_export.export(ar, "case", target, "wrong-person")
        old = checklist.read_bytes()
        checklist.write_bytes(old + b"\nChanged after signing.\n")
        with self.assertRaises(ValueError):
            github_export.export(ar, "case", target, signer)
        checklist.write_bytes(old)
        self.assertFalse(target.exists())
        result = github_export.export(ar, "case", target, signer)
        self.assertEqual(set(result["files"]), {"README.md", "main.pdf", "STRESS_TESTS.md"})
        self.assertEqual(set(result["files"]), {f.name for f in target.iterdir()})
        self.assertEqual(before, (digest(upload), digest(ar.REG)))
        with self.assertRaisesRegex(ValueError, "unused"):
            github_export.export(ar, "case", target, signer)
        red.write_bytes(red.read_bytes()+b" ")
        with self.assertRaisesRegex(ValueError, "Stale G2"):
            github_export.export(ar, "case", fixture.root / "other", signer)

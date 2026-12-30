# Verification & Adversarial Audit Dossier
## `planar-norm-exponential-sharp-variance`

> **Verification Status**: Automated Dual-Model Cold Audit (`gpt-6.2-astra` + `gpt-6.3-astra`) + Host LaTeX Build + Cold Referee (`MINOR_REVISION`) — **Pending Final Human Mathematician Sign-Off**.
> **Target Calibration**: **L2 (Proceedings of the American Mathematical Society)** · Backup: **L2 (Electronic Communications in Probability)** · Desk-Reject Risk: `MEDIUM`

---

## 1. Main Theorem & Scope Integrity
- **Scope Narrowed from Motivating Problem**: `NO`
- **Proved Theorem**: For every origin-symmetric planar convex body K whose norm-exponential law X has covariance I₂, Var(XᵀMX) ≤ 5 tr(M²) for every real symmetric 2×2 matrix M. The constant 5 is sharp. Equality for some nonzero M holds exactly when K is a parallelogram, in which case the equality matrices form a two-dimensional space.
- **Scope Audit Note**: The final theorem resolves the entire original problem with identical hypotheses, quantifiers and sharp constant. It strengthens the requested equality implication to an equivalence and determines the dimension of the equality space. The restriction to planar norm-exponential laws is explicit and faithful to the original question.

## 2. Adversarial Stress-Test Record (What Tried to Break This Proof)
### Caught & Resolved During Pipeline Review
- `2026-12-29T13:49:51Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T13:52:26Z` — `audit_a_done` flagged **`REVISE`** (next stage: `AUDIT`)
- `2026-12-29T13:56:45Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`

### Independent Cold-Review Clearances
- **[Cold Audit A (gpt-6.2-astra, Adversarial + Code)] Verdict: PASS**: The sharp bound and equality classification hold. I recompiled and ran the exhaustive verifier. It found 207,784 positive coefficients, 228 zero coefficients, and zero residual on every binary word. The three-group lower bound is uniform along polygonal approximations to each fixed non-parallelogram, so strict positivity survives the limit. The path to the disk then proves positive definiteness. For parallelograms the deficit has rank one, giving exactly two independent equality directions. The new independent script in verify/audit_a_check.py passed exact cone-integration tests, including nearly collinear generators, and recovered the coefficient 580666408304640 by finite differences.
- **[Cold Audit B (gpt-6.3-astra, Independent Math + Novelty)] Verdict: PASS**: The proof is rigorous and establishes the sharp constant and complete equality characterization. I independently verified the determinant expansion, all 372 binary moment cases, and the exhaustive finite lemma using a separate implementation. It reproduced 207784 positive coefficients, 228 zero coefficients, the stated maximum and distinguished coefficient, the checksum, and zero residuals across all 2704156 balanced words. The quantitative separation argument preserves strict positivity under polygon approximation, and the continuity argument correctly establishes positive definiteness. Direct access to the supplied C++ file was blocked, but the independent computation verifies the mathematical certificate. Live literature searches found no prior proof or routine corollary establishing the claimed result.

## 3. Novelty Boundary & Prior-Work Comparison
Fresh literature searches found no prior proof of the complete theorem. [Letwin (2026)](https://arxiv.org/abs/2607.24164) obtains constant 8 in arbitrary dimension. [Goel (December 2026)](https://hexagonmath.org/2612.10076v1) reports 5.49 for even log-concave laws. Classical [one-dimensional moment comparison](https://arxiv.org/pdf/2211.05210#page=2) already gives 5 for rank-one matrices, leaving the mixed fourth moments and equality classification as substantive contributions. Six independently retrieved journal benchmarks support L2 calibration. In Proceedings AMS, [Haddad (2026)](https://doi.org/10.1090/proc/17444) resolves a planar convexity problem of comparable scope, [Artstein-Avidan and Putterman (2025)](https://doi.org/10.1090/proc/17428) establish broader mixed-volume inequalities with extremizer classification, [Wang and Wang (2024)](https://doi.org/10.1090/proc/16555) resolve two restricted planar isoperimetric cases, and [van Hintum, Keevash and Tiba (2025)](https://doi.org/10.1090/proc/17015) settle a substantially broader discrete Brunn–Minkowski conjecture. In ECP, [de la Peña et al. (2026)](https://doi.org/10.1214/26-ECP798) prove sharp variance inequalities for dependent sums, and [Brigati and Pedrotti (2025)](https://doi.org/10.1214/25-ECP717) derive quantitative log-concavity and transport estimates. The present result is competitive through its sharpness, rigidity and original finite positivity certificate. Its fixed dimension, specialized density class and computational verification burden limit its case for L3. Proceedings AMS is the stronger fit, with ECP viable if the exposition meets its short-paper requirements. Automatic execution policy blocked local file reads, and the supplied proof excerpt ends during Section 4. I independently recovered the distinguished coefficient by exact finite differences, but did not reproduce the exhaustive certificate or inspect the remaining proof. PASS is an editorial assessment, subject to those mathematical checks.

### Specific Prior Results Checked Against This Theorem
- Brayden Letwin, Theorem 1.2, gives constant 8 for isotropic log-concave laws. https://arxiv.org/pdf/2607.24164#page=3
- Dave Goel, Theorem 1.1, reports constant 5.49 for even isotropic log-concave laws and identifies the Laplace lower bound of 5. https://hexagonmath.org/pdf/2612.10076v1#page=2
- [Brayden Letwin, The KLS constant is O(log^(1/4) n), Theorem 1.2 (2026)](https://arxiv.org/pdf/2607.24164#page=3) establishes the general constant 8.
- [Dave Goel, The Sharp Slicing Conjecture for Symmetric Convex Bodies and Its Entropy Form Stand or Fall Together, Equality Cases Included, Theorem 1.1 (2026)](https://hexagonmath.org/pdf/2612.10076v1#page=2) establishes 5.49 for even log-concave laws and identifies the lower bound 5.

## 4. Reproducible Computational Verification
All verification scripts are bundled in `./verify/` and were executed by the host in isolation:

| Script | Command | Exit | Key Output |
|---|---|---:|---|
| `audit_a_check.py` | `python3 verify/audit_a_check.py` | `0` | `Exact Laplace kernel, polygon inertia, affine scaling and thin-body tests passed. / Separated three-group bound passed with six retained and` |
| `check_main.py` | `python3 verify/check_main.py` | `0` | `determinant identity verified / parallelogram determinant vanishes / hexagon has 28 positive terms and triple coefficient 580666408304640 / ` |

## 5. Manuscript Build & Cold Referee Summary
- **LaTeX Build**: `pdflatex + bibtex` passed (`main.pdf`: `310,286` bytes, `0` undefined citations, `0` undefined references, `1` severe overfull boxes).
- **Cold Referee (`gpt-6.2-astra`)**: **`MINOR_REVISION`** — The proof supports Theorem 1 as stated, including sharpness and the two-dimensional equality space. I independently checked the polynomial identity for det N/200 and recovered the coefficient 580666408304640 by exact finite differences on the three-generator hexagon. I reviewed the full certificate algorithm in Lemma 5 but could not access the local verifier to rerun its exhaustive calculation. The abstract and introduction describe the result and method accurately. The computational methods paragraph explicitly discloses Codex’s role in writing and running the programs.
- **Minor Items Flagged Before Journal Submission**:
  - State the standing restriction r+s ∈ {0,2,4} in Lemma 4 itself. Its proof uses that k=r+s+2 is even.
  - Before sign-off, check Letwin’s Theorem 1.2 and Goel’s Theorem 1.1 against the cited preprint versions, especially the hypotheses and the constants 8 and 5.49. I could not independently verify those sources. Neither attribution enters the proof of Theorem 1.
  - Inspect the single severe overfull box reported by the host build and confirm that the three named verification files accompany the submission. The supplied excerpt ends during the acknowledgments, so I could verify the AI disclosure in the methods paragraph only.

## 6. 20-Minute Human Expert Reading Map
1. Lemmas 3 and 4. Track the multiplicity factorials when a generator is subdivided, then check the alternating sign on the two-letter word 01. These fix the normalization and orientation used throughout the certificate.
2. Lemma 5. Confirm that elimination subtracts each matching on every word obtained by flipping its pairs, including the original word, and that the final residual test covers non-Dyck words too. The reported targets are 207784 positive coefficients, 228 zero coefficients, and zero residuals.
3. Lemma 6 and Proposition 2. Follow the distinguished matching across the three blocks of eight. Every bracket joins distinct groups, and weak convergence gives positive limiting mass in each of the three separated direction neighborhoods. This is the step that preserves strictness under polygonal approximation.
4. Theorem 1. Check that the path to the disk stays nonsingular by Proposition 2, so the disk calculation fixes the inertia. For the square, the deficit is 3(p−q)²/5, leaving p=q and the off-diagonal entry free in side coordinates.

---
_AI Assistance Transparency: This manuscript and verification dossier were developed with OpenAI Codex (`gpt-6.3-astra` / `gpt-6.2-astra`) under an isolated dual-model cold-audit pipeline. All artifacts are published openly for independent community inspection._

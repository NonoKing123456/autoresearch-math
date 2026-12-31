# Verification & Adversarial Audit Dossier
## `q-permanent-order-five-threshold`

> **Verification Status**: Automated Dual-Model Cold Audit (`gpt-6.2-astra` + `gpt-6.3-astra`) + Host LaTeX Build + Cold Referee (`ACCEPT`) — **Pending Final Human Mathematician Sign-Off**.
> **Target Calibration**: **L1 (Numerical Algorithms)** · Backup: **L2 (Numerical Linear Algebra with Applications)** · Desk-Reject Risk: `HIGH`

---

## 1. Main Theorem & Scope Integrity
- **Scope Narrowed from Motivating Problem**: `NO`
- **Proved Theorem**: The exact threshold is r₅ = ρ ≈ 1.700445059668498, where ρ is the unique positive root of 6ρ³ − 2√21ρ² − 3 = 0. For every real symmetric positive semidefinite 5×5 matrix A and 1 ≤ q ≤ ρ, P′_q(A) ≥ 0, with strict inequality for nondiagonal positive definite matrices. Every q > ρ admits a positive definite counterexample.
- **Scope Audit Note**: The theorem resolves the original problem completely. It strengthens the lower bound to all real positive semidefinite matrices, proves strictness for nondiagonal positive definite matrices, and classifies endpoint equality among correlation matrices. The manuscript correctly attributes the previously known sharpness construction. I independently regenerated all ten certificates from the proof note and verified the exact polynomial identities, positive definiteness and reported correction bounds. Local file access was blocked, so the supplied Python scripts and seed files were not directly audited.

## 2. Adversarial Stress-Test Record (What Tried to Break This Proof)
### Caught & Resolved During Pipeline Review
- `2026-12-29T13:51:09Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T13:54:24Z` — `audit_b_done` flagged **`REVISE`** (next stage: `AUDIT`)
- `2026-12-29T13:54:57Z` — `audit_a_done` flagged **`REVISE`** (next stage: `PROVE`)
- `2026-12-29T13:58:39Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T14:01:46Z` — `audit_a_done` flagged **`REVISE`** (next stage: `AUDIT`)
- `2026-12-31T06:11:35Z` — `prove` R2 returned **`PROVED`** -> `AUDIT`

### Independent Cold-Review Clearances
- **[Cold Audit A (gpt-6.2-astra, Adversarial + Code)] Verdict: PASS**: The proof establishes r₅ = ρ, including strict positivity for nondiagonal positive definite matrices and the stated endpoint equality classification. The independent audit in verify/audit_a_check.py recovered all ten Bernstein targets by exact interpolation, checked all 202 coefficient identities at each level, and confirmed every certificate margin exceeds 49/1000. It also verified opposite derivative signs on dense rational positive definite matrices within 2 × 10⁻⁷² of ρ on either side. The main verifier, example checker, and seed generator all passed.
- **[Cold Audit B (gpt-6.3-astra, Independent Math + Novelty)] Verdict: PASS**: The proof is rigorous and establishes the claimed threshold, strictness, and endpoint equality classification. I independently regenerated all ten certificates from Section 6 and verified their polynomial identities using exact quotient-ring arithmetic, all 3,361 positive-definiteness pivots, and every reported correction bound. The maximum bound was 73×10⁻⁹, matching the table. Workspace restrictions prevented direct inspection of the supplied seed files, but independent regeneration establishes the finite calculation without relying on them. The literature search confirms that the sharp upper bound was known, while the unrestricted order-five lower bound and equality classification appear genuinely new.

## 3. Novelty Boundary & Prior-Work Comparison
Fresh literature searches found no prior proof of the unrestricted order-five threshold. [Da Fonseca and Goyal (2026)](https://arxiv.org/pdf/2611.14694) establish the upper bound 1.71. [Schubr (2026), Theorem 1.2 and Corollary 1.3](https://research.luminaryoddities.org/LO-2026-0654/v/2/read) establish the exact three-coordinate threshold and the resulting order-five upper bound. The unrestricted lower bound and endpoint classification appear genuinely new. Five published benchmarks inform calibration. In Numerical Algorithms, [Melman (2024)](https://link.springer.com/article/10.1007/s11075-023-01636-4) develops polynomial-root bounds, [Khiar et al. (2025)](https://link.springer.com/article/10.1007/s11075-024-01843-7) develop accurate interpolation algorithms, and [Khiar et al. (2026)](https://link.springer.com/article/10.1007/s11075-025-02188-5) derive structured determinant algorithms. In Numerical Linear Algebra with Applications, [Ballarín et al. (2026)](https://onlinelibrary.wiley.com/doi/10.1002/nla.70060) and [Mainar et al. (2026)](https://onlinelibrary.wiley.com/doi/10.1002/nla.70105) develop accurate bidiagonal factorizations for structured matrix families. The present paper offers a substantial exact extremal result and independently reproducible certification, but its computational method has less demonstrated generality than these benchmarks. L1 is defensible. Both unsaturated choices have significant scope risk, and the L2 backup is more ambitious. The strongest natural specialist outlets are excluded by the saturation constraint.

### Specific Prior Results Checked Against This Theorem
- Da Fonseca and Goyal, §6, Lemma 6.1 and Table 3, give the gapped-matrix formula and r₅ ≤ 1.71. https://arxiv.org/pdf/2611.14694
- Schubr, edition 2, Theorems 1.1–1.2 and Corollary 1.3, establishes the unrestricted order-four threshold and the sharp threshold ρ on support {1,3,5}. The unrestricted order-five lower bound goes beyond those results. https://research.luminaryoddities.org/LO-2026-0654/v/2/files/exact_order_four_threshold_q_permanent_monotonicity_ed2.pdf
- [da Fonseca and Goyal, Real positive definite counterexamples to a monotonicity conjecture for the q-permanent (2026), Section 6](https://arxiv.org/pdf/2611.14694) introduces the thresholds and gives the order-five upper bound 1.71.
- [Schubr, The exact order-four threshold for monotonicity of the q-permanent, edition 2 (2026), Theorems 1.1–1.2 and Corollary 1.3](https://research.luminaryoddities.org/LO-2026-0654/v/2/files/exact_order_four_threshold_q_permanent_monotonicity_ed2.pdf) establishes the exact unrestricted order-four threshold and the three-coordinate threshold in every order. Its specialization to gaps (3,3) gives the claimed order-five upper bound, leaving the unrestricted lower bound unresolved.

## 4. Reproducible Computational Verification
All verification scripts are bundled in `./verify/` and were executed by the host in isolation:

| Script | Command | Exit | Key Output |
|---|---|---:|---|
| `audit_a_check.py` | `python3 verify/audit_a_check.py` | `0` | `level 0: 202 coefficients exact, certified margin > 49/1000 / level 1: 202 coefficients exact, certified margin > 49/1000 / level 2: 202 coe` |
| `check_examples.py` | `python3 verify/check_examples.py` | `0` | `q=1   SPD verified   derivative approximately 1.44230769231 / q=1.70044505966   SPD verified   derivative approximately 7.72214503124e-11 / ` |
| `check_main.py` | `python3 verify/check_main.py` | `0` | `l=0   blocks=29   entries=3598   corrected slots=202   max \|delta\| <= 50/10^9 / l=0 exact maximum correction: 1/20000000 / l=1   blocks=29  ` |
| `generate.py` | `python3 verify/generate.py` | `0` | `l=0   blocks=29   entries=3598   corrected slots=202   max \|delta\| <= 50/10^9 / l=1   blocks=29   entries=3598   corrected slots=202   max \|` |

## 5. Manuscript Build & Cold Referee Summary
- **LaTeX Build**: `pdflatex + bibtex` passed (`main.pdf`: `336,383` bytes, `0` undefined citations, `0` undefined references, `0` severe overfull boxes).
- **Cold Referee (`gpt-6.2-astra`)**: **`ACCEPT`** — The manuscript proves the stated threshold, strictness, and endpoint equality classification. I independently regenerated certificate candidates from the published algorithm and checked all ten polynomial identities in exact arithmetic. Every shifted seed block had positive pivots, all 202 coefficient residuals vanished at each level, and all ten correction bounds matched Table 1. The largest correction bound was 73 × 10⁻⁹, well within the margin required by Lemma 5.1. The abstract and introduction accurately describe the result and use appropriate scholarly language.
- **Minor Items Flagged Before Journal Submission**:
  - Workspace access prevented a direct run of the bundled Python scripts. The independent computation verified the certificate construction from the manuscript. At sign-off, confirm that the submission archive includes all ten seed files and the three named programs.
  - The attributions are internally consistent, and Proposition 2.1 independently proves the sharp upper bound. The two 2026 preprints were unavailable for direct inspection. Confirm their identifiers and cited theorem, equation, and table numbers against the linked versions.

## 6. 20-Minute Human Expert Reading Map
1. Proposition 2.1. Check the full order-five inversion counts 3, 3, 7, 6, 6. These give the quadratic whose minimum is negative for every q > ρ and attained at s = z when q = ρ.
2. Lemma 3.1. Check that conditioning on exactly ℓ copies of ρ gives β_{ℓk}/k. This connects the ten certified polynomials to the derivative throughout the closed interval.
3. Lemma 5.1. Run the exact checker on the archived seeds. At the endpoint, confirm ten pivots in the thirteen coupled equations, three zero augmented rows, and a zero residual after the single-row corrections.
4. Corollary 5.2 and Theorem 1.1. Trace the three terms of Ψ to the retained vectors in direction v₂. At q = ρ, their vanishing forces either the identity or x² = y² = h, w² = z², and xyw < 0, which identifies the singular sign orbit.

---
_AI Assistance Transparency: This manuscript and verification dossier were developed with OpenAI Codex (`gpt-6.3-astra` / `gpt-6.2-astra`) under an isolated dual-model cold-audit pipeline. All artifacts are published openly for independent community inspection._

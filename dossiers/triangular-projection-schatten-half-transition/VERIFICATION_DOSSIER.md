# Verification & Adversarial Audit Dossier
## `triangular-projection-schatten-half-transition`

> **Verification Status**: Automated Dual-Model Cold Audit (`gpt-6.2-astra` + `gpt-6.3-astra`) + Host LaTeX Build + Cold Referee (`MINOR_REVISION`) — **Pending Final Human Mathematician Sign-Off**.
> **Target Calibration**: **L2 (Proceedings of the American Mathematical Society)** · Backup: **L2 (Linear Algebra and its Applications)** · Desk-Reject Risk: `MEDIUM`

---

## 1. Main Theorem & Scope Integrity
- **Scope Narrowed from Motivating Problem**: `NO`
- **Proved Theorem**: For p_n = 1/2 + λ/log n, the conjectured limit is (e^{2λ}−1)/(16πAλ), with value 1/(8πA) at λ = 0, locally uniformly in real λ. The proof establishes the stronger expansion G_n(p_n) = (log n)/(8πA) ∫₀¹ e^{2λv} dv + O_L(1), uniformly for |λ| ≤ L.
- **Scope Audit Note**: The proof establishes the entire conjecture, including negative and positive λ, the removable singularity at zero, and locally uniform convergence. Formula (1) strengthens the original claim by establishing a bounded additive remainder uniformly on a fixed neighborhood of p=1/2. No substantive proof gap was identified in the supplied note.

## 2. Adversarial Stress-Test Record (What Tried to Break This Proof)
### Caught & Resolved During Pipeline Review
- `2026-12-29T16:28:21Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T16:32:10Z` — `audit_a_done` flagged **`REVISE`** (next stage: `PROVE`)
- `2026-12-29T16:37:12Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T16:42:25Z` — `audit_a_done` flagged **`REVISE`** (next stage: `PARKED`)
- `2026-12-31T07:30:43Z` — `prove` R2 returned **`PROVED`** -> `AUDIT`

### Independent Cold-Review Clearances
- **[Cold Audit A (gpt-6.2-astra, Adversarial + Code)] Verdict: PASS**: The proof establishes the claimed expansion with an O_L(1) remainder uniformly for |λ| ≤ L. The kernel estimate controls the integrated trial error, and the strict margin in (11) makes the global comparison valid even when target weights vanish or concentrate at one coordinate. The exact variance identity (8) and the spectral sum in Section 6 give the coefficient 1/(8πA) at λ = 0 and the stated profile on both sides. The new independent script verify/audit_a_check.py passed 200 Hermitian penalty comparisons, 486 path remainder checks, 1,743 global comparisons, and 482,403 two-by-two grid evaluations. The existing check_main.py also passed.
- **[Cold Audit B (gpt-6.3-astra, Independent Math + Novelty)] Verdict: PASS**: The proof is rigorous and establishes the stronger uniform bounded-error expansion. I independently checked the rank-one reduction, global concavity penalty, exact variance identity, resolvent kernel estimates, clipping argument, global optimality bound, and transition asymptotics. The constants and uniformity in λ are correct. Live literature searches identified no previous proof or routine corollary yielding this logarithmic improvement. The quantitative control of the optimization error is a substantial new contribution.

## 3. Novelty Boundary & Prior-Work Comparison
Fresh literature searches found no prior theorem establishing this transition. Five relevant published benchmarks support L2 calibration. (1) [Aleksandrov–Peller, Proc. AMS (2023)](https://arxiv.org/pdf/2207.02975) establishes the fixed-p growth order. The present paper resolves a substantially finer additive term. (2) [Christensen, LAA (2024)](https://doi.org/10.1016/j.laa.2024.02.019) establishes uniqueness results for optimal matrix factorizations. Its structural scope is broader, while the present optimization has sharper asymptotic precision. (3) [Skripka, LAA (2024)](https://doi.org/10.1016/j.laa.2024.07.019) obtains improved two-sided multilinear Schur multiplier bounds using polynomial chaos. The present proof exhibits comparable technical depth for a narrower operator family. (4) [Concave functions and positive block matrices, LAA (2025)](https://doi.org/10.1016/j.laa.2025.02.014) develops general matrix inequalities including Schatten quasi-norms. The present quantitative concavity argument has comparable specialist interest. (5) [Christensen, LAA (2026)](https://doi.org/10.1016/j.laa.2026.04.022) characterizes Schur multiplier and dual norms through matrix order, addressing a broader structural question. Additionally, [Aleksandrov–Peller (2024)](https://arxiv.org/pdf/2402.08045) leaves the additive correction unresolved, and [Upadhyay (December 2026)](https://arxiv.org/abs/2612.46509) improves the uniform witness at p=1 only. The new global optimality estimate and critical coefficient constitute a genuine advance. The single-mask specialization limits the case for L3. Both recommended journals are saturated exceptions because the supplied ladder is truncated, workspace retrieval was blocked, and every visible unsaturated L1–L4 option lacks appropriate disciplinary scope. The recommendations retain the frozen levels and use different publishers.

### Specific Prior Results Checked Against This Theorem
- Aleksandrov and Peller, Theorem 6.1 and Sections 7–8, confirm the fixed-p norm estimate, the all-ones test, and the rank-one reduction. https://arxiv.org/pdf/2207.02975#page=8
- Aleksandrov and Peller, Theorem 7.1, gives uniform multiplicative bounds for 1/2 ≤ p < 1. Those bounds leave the additive logarithmic gain undetermined. https://arxiv.org/pdf/2402.08045#page=10
- [Aleksandrov and Peller, Triangular projection on S_p, 0<p<1, and related inequalities (2023), Theorem 6.1](https://arxiv.org/pdf/2207.02975#page=8) establishes fixed-p growth up to multiplicative constants.
- [Aleksandrov and Peller, Triangular projection on S_p, 0<p<1, as p approaches 1 (2024), Theorem 7.1](https://arxiv.org/pdf/2402.08045#page=10) establishes uniform two-sided estimates up to multiplicative constants. These estimates do not determine the critical logarithmic correction.

## 4. Reproducible Computational Verification
All verification scripts are bundled in `./verify/` and were executed by the host in isolation:

| Script | Command | Exit | Key Output |
|---|---|---:|---|
| `audit_a_check.py` | `python3 verify/audit_a_check.py` | `0` | `Hermitian penalty comparisons: 200 / Path remainder comparisons: 486 / Global comparisons: 1743 / Two-by-two grid evaluations: 482403 / Larg` |
| `check_main.py` | `python3 verify/check_main.py` | `0` | `Penalty, kernel, derivative and variance checks passed. /    n     p       trial   quadratic       upper /    8 0.450   0.0164287   0.019424` |

## 5. Manuscript Build & Cold Referee Summary
- **LaTeX Build**: `pdflatex + bibtex` passed (`main.pdf`: `292,563` bytes, `0` undefined citations, `0` undefined references, `1` severe overfull boxes).
- **Cold Referee (`gpt-6.2-astra`)**: **`MINOR_REVISION`** — Theorem 1 and Corollary 2 are sound. The proof controls both the value of the proposed rank-one test and the improvement available over it by any feasible pair of weights. The transition calculation gives the claimed coefficient, the value at λ = 0, and a bounded additive error uniform on each compact λ-interval. The abstract and introduction accurately describe the result, use scholarly language, and attribute the earlier norm estimates to appropriate references. The only requested revision concerns typesetting.
- **Minor Items Flagged Before Journal Submission**:
  - The host build reports one severe overfull box. Locate it in the TeX log and reflow the affected line before submission.

## 6. 20-Minute Human Expert Reading Map
1. Lemma 3 and Proposition 4. Check the min–max comparison separately for the positive and negative eigenvalues of Z − I. The resulting scalar penalty controls arbitrarily concentrated weights because the residuals satisfy e_i, e′_i ≤ σ^p − η.
2. Lemma 5. Check the centering term −μ/(2n+1) in the cosine formula. The centered Gram matrix gives exactly ‖h‖₂² = (S_{2p} − S_p²/n)/(2n+1), fixing the normalization of the final coefficient.
3. Lemma 6. Check that the resolvent identity gives row sums g_i and that the bounds for both R and √t DR give K_ij ≤ C(1+|i−j|)^{p−2} after splitting the integral at t = (1+|i−j|)².
4. Lemma 7 and Theorem 1. Track the two error estimates separately. The bound on ∑ᵢ|u_i ξ_i(s)| gives an O(1) error in the integrated trial value, while the Euclidean bound controls the residual in Proposition 4. The supremum bound preserves its strict margin after clipping.
5. Corollary 2. Check that the moment quotient contributes (log n)/(2π) times the crossover integral and that p/(2μ) = 1/(4A) + O_L(1/log n). Their product gives the stated bounded remainder uniformly through λ = 0.

---
_AI Assistance Transparency: This manuscript and verification dossier were developed with OpenAI Codex (`gpt-6.3-astra` / `gpt-6.2-astra`) under an isolated dual-model cold-audit pipeline. All artifacts are published openly for independent community inspection._

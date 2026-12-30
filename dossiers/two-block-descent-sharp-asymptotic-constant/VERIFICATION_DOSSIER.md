# Verification & Adversarial Audit Dossier
## `two-block-descent-sharp-asymptotic-constant`

> **Verification Status**: Automated Dual-Model Cold Audit (`gpt-6.2-astra` + `gpt-6.3-astra`) + Host LaTeX Build + Cold Referee (`ACCEPT`) — **Pending Final Human Mathematician Sign-Off**.
> **Target Calibration**: **L3 (Mathematical Programming)** · Backup: **L1 (Journal of Computational and Applied Mathematics)** · Desk-Reject Risk: `HIGH`

---

## 1. Main Theorem & Scope Integrity
- **Scope Narrowed from Motivating Problem**: `YES`
- **Proved Theorem**: The conjecture is refuted. For every integer K ≥ 2^50, floor(log₂ K)/(2.5 × 10^12 K) ≤ W_K ≤ 5e K^(-2√2/3). Consequently, lim K W_K = +∞. The exact quadratic supremum is (1−1/(2K))^(2K−1)/(4K).
- **Explicitly Remaining Open**: The precise asymptotic order of W_K remains open because the upper and lower bounds do not match.
- **Scope Audit Note**: The conjecture is decisively refuted under the original assumptions, with the stronger conclusion that K W_K tends to infinity. The broader request for sharp asymptotic behavior remains unresolved because Ω(log K/K) and O(K^(-2√2/3)) do not match. The manuscript explicitly acknowledges this gap, correctly permits horizon-dependent dimensions and objectives, and confines its exact formula to quadratics. No substantive overclaim was identified.

## 2. Adversarial Stress-Test Record (What Tried to Break This Proof)
### Caught & Resolved During Pipeline Review
- `2026-12-29T16:34:50Z` — `prove` R1 returned **`NARROWED_PROVED`** -> `AUDIT`
- `2026-12-29T16:38:02Z` — `audit_a_done` flagged **`REVISE`** (next stage: `AUDIT`)
- `2026-12-29T16:43:14Z` — `prove` R1 returned **`NARROWED_PROVED`** -> `AUDIT`

### Independent Cold-Review Clearances
- **[Cold Audit A (gpt-6.2-astra, Adversarial + Code)] Verdict: PASS**: The proof establishes that K W_K tends to +∞. The construction gives the stated lower bound for every integer K ≥ 2^50, including horizons between powers of two. Its error budget follows from descent alone, so it requires no bound on subsequent iterates. The universal upper estimate and the exact quadratic supremum also hold, including at K = 1. The conjecture is refuted, while the sharp order of W_K remains open. I wrote a new independent verify/audit_a_check.py covering box optimality, dyadic endpoints, perturbation accumulation, the energy inequality, and quadratic attainment. Both verification scripts passed.
- **[Cold Audit B (gpt-6.3-astra, Independent Math + Novelty)] Verdict: PASS**: The claimed theorem is mathematically sound. I independently checked the convex construction, projection dynamics, accumulated perturbation bounds, dyadic window argument, normalization, universal upper estimate, and exact quadratic extremizer. The numerical constants hold at the stated threshold. The lower bound establishes divergence of K W_K along the full sequence of horizons without assuming bounded subsequent iterates. The construction appears genuinely novel and refutes the conjecture. The precise asymptotic order of W_K remains unresolved, as the proof explicitly acknowledges.

## 3. Novelty Boundary & Prior-Work Comparison
Fresh searches found no prior proof of the central divergence theorem. [Kamri et al., revised August 2026](https://arxiv.org/html/2507.16675v2#S4) explicitly suggest O(1/K) from numerical fits under precisely Setting INIT. Refuting that extrapolation is a substantial contribution. The quadratic result requires qualification because [Evron et al., Lemma 9 and Theorem 10](https://arxiv.org/pdf/2205.09588) already obtain the same extremal scalar expression for two alternating orthogonal projections. The extension to general positive semidefinite contractions supplies additional content. Five journal benchmarks support the calibration. (1) [Rotaru, Glineur and Patrinos, Mathematical Programming, 2026](https://doi.org/10.1007/s10107-025-02313-1) achieve exact worst-case gradient bounds across all constant stepsizes, exceeding this manuscript in completeness. (2) [Exact worst-case convergence of ADMM, Mathematical Programming](https://doi.org/10.1007/s10107-023-02037-0) supplies matching examples for several performance measures, again stronger in sharpness. (3) [Altschuler and Parrilo, Silver Stepsize Schedule](https://doi.org/10.1007/s10107-024-02164-2) establish an unexpected improvement over classical gradient descent, comparable in conceptual surprise but broader in algorithmic impact. (4) [Bok and Altschuler, Mathematical Programming, 2026](https://doi.org/10.1007/s10107-026-02377-7) develop a reusable reduction framework with several applications, exceeding this paper in generality. (5) [Predicted and corrected proximal-gradient stepsizes, JCAM, 2026](https://doi.org/10.1016/j.cam.2026.117536) combines convergence analysis with computational experiments. The present construction is more distinctive theoretically, although the backup journal would benefit from stronger numerical illustrations. Mathematical Programming is an ambitious but defensible primary target. The unresolved exponent and narrow two-block setting materially increase editorial risk. This assessment is based on the supplied proof and targeted literature searches, without independent execution of the verification scripts.

### Specific Prior Results Checked Against This Theorem
- Kamri, Hendrickx and Glineur distinguish Setting INIT from Setting ALL in Section V, equations (14) and (18). ECC 2023, https://doi.org/10.23919/ECC57647.2023.10178198
- Kamri, Glineur, Hendrickx and Necoara, Theorem 3.2, gives the comparison implying W_K ≥ 1/(4K+1). Section 4.2, Figure 2, presents the finite-horizon numerical fit suggesting O(1/K). The paper identifies the analytical rate under Setting INIT as unresolved. https://arxiv.org/html/2507.16675v2
- [Beck and Tetruashvili (2013), Corollary 3.7](https://www.tau.ac.il/~becka/38.pdf) establishes an O(1/K) estimate involving a compact-level-set radius, which is not uniformly controlled here.
- [Kamri, Hendrickx and Glineur (2022)](https://arxiv.org/abs/2211.17018) distinguishes initial-distance and all-iterate assumptions and provides numerical performance estimates.
- [Kamri, Glineur, Hendrickx and Necoara (2025, revised 2026), Theorem 3.2 and Section 4.2](https://arxiv.org/html/2507.16675v2) provides the weaker analytical lower bound and numerical evidence suggesting O(1/K) under Setting INIT. The present construction overturns that extrapolation. Live searches found no prior proof of the claimed divergence.

## 4. Reproducible Computational Verification
All verification scripts are bundled in `./verify/` and were executed by the host in isolation:

| Script | Command | Exit | Key Output |
|---|---|---:|---|
| `audit_a_check.py` | `python3 verify/audit_a_check.py` | `0` | `Independent box, dyadic threshold, perturbed dynamics, energy and quadratic checks passed.` |
| `check_main.py` | `python3 verify/check_main.py` | `0` | `Rational constants, dyadic windows and scalar comparison passed. / Quadratic norm bounds and attainment passed. / K=    2 n= 1 M*Lx/n=0.0000` |

## 5. Manuscript Build & Cold Referee Summary
- **LaTeX Build**: `pdflatex + bibtex` passed (`main.pdf`: `278,550` bytes, `0` undefined citations, `0` undefined references, `0` severe overfull boxes).
- **Cold Referee (`gpt-6.2-astra`)**: **`ACCEPT`** — Theorem 1 refutes the conjecture. The construction gives a logarithmic lower bound on K W_K for every sufficiently large integer K, and the upper bound uses only the initial distance assumption. Theorem 2 gives the exact quadratic supremum, including scalar attainment. The manuscript clearly states that the general asymptotic order remains open and that the lower-bound instance depends on K. The abstract and introduction use an appropriate scholarly tone.
- **Minor Items Flagged Before Journal Submission**:
  - The four references appear bibliographically credible, and the introduction distinguishes the published numerical rate fit from the conjectured constant 1/2. I did not independently verify the version-specific theorem and figure locators.

## 6. 20-Minute Human Expert Reading Map
1. Theorem 2. Check the two operator inequalities leading to S^(2K−1)(I−S). In the scalar example, the first projection contributes the squared-norm factor 1−s, and the remaining 2K−1 projections each contribute s.
2. Lemmas 5 and 6. Check that projecting each error onto the active plane supplies a factor u_i. This cancels the geometric sum 1/u_i and keeps both cumulative deviations bounded by 2L+H.
3. Lemmas 4 and 7. Check the use of disjoint time intervals in the lower bound for L_x. Each interval contributes at least 1/20 before errors, and disjointness ensures each common error norm is charged at most once.
4. Proposition 8 and Theorem 1. Check the positive endpoint term in the sum for s_K and the normalization by √n. The objective error is divided by n, leaving n/(25000 M²K) for every eligible K.
5. Lemmas 9 and 10 and Theorem 1. Check the sign of the cross term in the bound on ‖a_j‖² and the product-space estimate for two consecutive steps. The identity c²/4 = 3−2√2 then gives the stated exponent through the recurrence for J_k.

---
_AI Assistance Transparency: This manuscript and verification dossier were developed with OpenAI Codex (`gpt-6.3-astra` / `gpt-6.2-astra`) under an isolated dual-model cold-audit pipeline. All artifacts are published openly for independent community inspection._

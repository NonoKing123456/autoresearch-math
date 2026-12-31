# Verification & Adversarial Audit Dossier
## `finite-hardy-endpoint-crossover`

> **Verification Status**: Automated Dual-Model Cold Audit (`gpt-6.2-astra` + `gpt-6.3-astra`) + Host LaTeX Build + Cold Referee (`ACCEPT`) — **Pending Final Human Mathematician Sign-Off**.
> **Target Calibration**: **L2 (Numerical Linear Algebra with Applications)** · Backup: **L3 (SIAM Journal on Numerical Analysis)** · Desk-Reject Risk: `HIGH`

---

## 1. Main Theorem & Scope Integrity
- **Scope Narrowed from Motivating Problem**: `NO`
- **Proved Theorem**: The full conjecture holds uniformly for τ in compact subsets of ℝ. As Q→∞, τ=Φ(D)+(D−1+J(D)−B)/Q+o(Q⁻¹), and Q^p−d_N(p)=Φ⁻¹(τ)+o(1). The defining limits exist, and Φ is a continuous strictly decreasing bijection from (0,∞) onto ℝ.
- **Explicitly Remaining Open**: None.
- **Scope Audit Note**: The proof establishes the complete conjecture, including the explicit Q⁻¹ correction, uniformity on arbitrary compact τ-sets, and convergence of the unscaled deficit. It additionally proves existence of the defining constants, bijectivity of Φ, and both inverse-profile asymptotics. No substantive proof gap or scope overclaim was identified.

## 2. Adversarial Stress-Test Record (What Tried to Break This Proof)
### Caught & Resolved During Pipeline Review
- `2026-12-29T14:38:38Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T14:41:14Z` — `audit_a_done` flagged **`REVISE`** (next stage: `AUDIT`)
- `2026-12-29T14:41:52Z` — `audit_b_done` flagged **`REVISE`** (next stage: `PROVE`)
- `2026-12-29T14:45:33Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T14:49:53Z` — `audit_a_done` flagged **`REVISE`** (next stage: `PARKED`)
- `2026-12-31T06:42:23Z` — `prove` R2 returned **`PROVED`** -> `AUDIT`

### Independent Cold-Review Clearances
- **[Cold Audit A (gpt-6.2-astra, Adversarial + Code)] Verdict: PASS**: The proof establishes the two-term law uniformly on every compact τ-set. The summable bound (5) justifies passing to the limit over the growing number of steps and gives the discrete correction 1−B. The lower integral cutoff contributes D−1, the upper cutoff contributes −1, and the integrand contributes J(D). Together these give the claimed coefficient D−1+J(D)−B. Monotonicity brackets D in a fixed positive compact interval before the proof substitutes s=D, so the uniform inversion is justified. The new verify/audit_a_check.py passed 28 independent variational brackets, 12 checks of (17) including r=n, both profile endpoint checks, and six scaled stopping-phase checks. The analytic error radii in those numerical checks cover truncation only. The existing check_main.py also passed.
- **[Cold Audit B (gpt-6.3-astra, Independent Math + Novelty)] Verdict: PASS**: The proof is rigorous, including the uniform stopping-index estimates, discrete correction, integral expansion, compactness argument, and appendix. The summable uniform step estimate justifies the limiting discrete defect B−1. The integral contributes s−2+J(s), yielding the claimed coefficient after inversion. The literature search confirms substantial methodological overlap with Huang, which the manuscript accurately acknowledges. The endpoint regime and explicit two-term crossover constitute a genuinely nontrivial contribution. No matching prior theorem or routine deduction was identified.

## 3. Novelty Boundary & Prior-Work Comparison
Fresh searches found no prior theorem establishing this crossover. [Huang (2026), §8](https://arxiv.org/pdf/2609.10598v2) explicitly leaves endpoint double scaling unresolved. [Gadjev (2026)](https://arxiv.org/abs/2612.13332v3) establishes p-dependent two-sided bounds. [Dimitrov, Gadjev and Ismail (2024)](https://ems.press/content/serial-article-files/48332) establish sharp Hilbert-space asymptotics. The new contribution is the uniform endpoint analysis and explicit discrete correction. Shooting and phase defects are established techniques. Five independently retrieved journal benchmarks support a specialist-level assessment. In NLAA, [Bogoya et al. (2024)](https://doi.org/10.1002/nla.2545) combine structured-matrix asymptotics with spectral algorithms, [Bogoya et al. (2026)](https://doi.org/10.1002/nla.70074) derive computable Toeplitz eigenvector approximations, and [Mainar, Peña and Rubio (2024)](https://doi.org/10.1002/nla.2550) obtain accurate Hankel-matrix computations through explicit factorizations. This manuscript has comparable asymptotic specificity but substantially less computational development. In SINUM, [Feng et al. (2024)](https://doi.org/10.1137/24M1631614) develop discrete comparison inequalities applicable to broad discretization classes, while [Bruni Bruno and Erb (2024)](https://doi.org/10.1137/23M1598271) connect explicit operator bounds to interpolation conditioning. Both offer clearer numerical-analysis applications. The mathematical contribution merits L2. The supplied ladder is truncated and its natural analysis venues are saturated. Wiley's NLAA is the closest remaining structured-matrix option. SIAM's SINUM is a conditional, more ambitious alternative requiring substantial numerical development. Neither is a comfortable scope fit in the current form.

### Specific Prior Results Checked Against This Theorem
- Huang, Theorems 1.1–1.2, equations (51)–(54), and §8. The shooting recurrence and phase-defect method are correctly attributed. Theorem 1.2 gives uniformity on compact q-sets, and §8 explicitly identifies endpoint double scaling as a separate problem. https://arxiv.org/pdf/2609.10598v2
- Ackermans (1964), §§2–7. The thesis derives fixed-power finite Hardy asymptotics by a breakdown-index argument. https://pure.tue.nl/ws/portalfiles/portal/2454007/9599.pdf
- Gao (2007), Theorem 1.1 and §3. The weighted finite-section theorem fixes p≥2. https://arxiv.org/pdf/0712.1777
- Dimitrov, Gadjev and Ismail (2024). The cited result concerns the Hilbert-space case p=2. https://ems.press/content/serial-article-files/48332
- Gadjev (2026), Theorem 1.2. The two-sided bounds hold for N≥2 with constants depending on p. https://arxiv.org/pdf/2612.13332v3
- [Huang (2026), Finite Hardy Phase Theory for Power Means](https://arxiv.org/pdf/2609.10598v2), Theorems 1.1–1.2, equations (51)–(54), and §8. Establishes the shooting recurrence and phase method, explicitly excluding endpoint uniformity and identifying double scaling as a separate problem.
- [Ackermans (1964), An asymptotic method in the theory of series](https://pure.tue.nl/ws/portalfiles/portal/2454007/9599.pdf), §§2–7. Classical fixed-power asymptotics.
- [Gao (2007), Finite Sections of Weighted Hardy’s Inequality](https://arxiv.org/pdf/0712.1777), Theorem 1.1. Fixed p≥2 weighted finite-section asymptotics.
- [Dimitrov, Gadjev and Ismail (2024), Sharp Hardy’s inequalities in Hilbert spaces](https://ems.press/content/serial-article-files/48332). The Hilbert-space case p=2.
- [Gadjev (2026), Two-Sided Estimates for the Best Constant in the Finite Hardy Inequality in ℓp](https://arxiv.org/pdf/2612.13332v3), Theorem 1.2. Bounds with p-dependent constants for every p>1.
- [Gadjev (2026), Hardy’s inequality on finite intervals](https://arxiv.org/pdf/2612.10593v3), Corollary 1.3. Related continuous fixed-power estimates.

## 4. Reproducible Computational Verification
All verification scripts are bundled in `./verify/` and were executed by the host in isolation:

| Script | Command | Exit | Key Output |
|---|---|---:|---|
| `audit_a_check.py` | `python3 verify/audit_a_check.py` | `0` | `28 independent variational brackets passed / 12 direct checks of (17), including r=n, passed / Both endpoint normalizations and profile orde` |
| `check_main.py` | `python3 verify/check_main.py` | `0` | `16 finite shooting and quotient checks passed / b_(k+1) - log(k+1) at k=50000 and 500000: 1.728189321, 1.728299948 / Q= 4.00 s=2 stop=  388 ` |

## 5. Manuscript Build & Cold Referee Summary
- **LaTeX Build**: `pdflatex + bibtex` passed (`main.pdf`: `290,733` bytes, `0` undefined citations, `0` undefined references, `0` severe overfull boxes).
- **Cold Referee (`gpt-6.2-astra`)**: **`ACCEPT`** — Theorem 1.1 proves the stated two-term law and the convergence of the unscaled deficit uniformly on compact sets of τ. The proof localizes D before applying the uniform expansion at s = D. The discrete correction and both endpoint contributions have the stated signs. The abstract and introduction describe the scope accurately. I independently reproduced all six rows of Table 1 and both stopping-index comparisons for N = 10^1345 to the displayed precision.
- **Minor Items Flagged Before Journal Submission**:
  - The archived abstracts for Huang v2 and Gadjev v3 support the introduction’s descriptions of their parameter ranges. The version number matters for Gadjev because v2 stated a narrower range. Exact equation and section references in the preprints were not independently verified.

## 6. 20-Minute Human Expert Reading Map
1. Lemma 4.1. For k ≤ Q³, trace how z_k^(−m) ≤ C(1 + log k) gives a lower bound for mf on the entire step segment. For k > Q³, the global minimum of f suffices. Together these bounds give the summable error Ck^(−4/3).
2. Lemma 4.2. The limiting errors through step j sum to b_(j+1) − 1 − log(j+1). This fixes the sign in the passage integral, which equals log n + B − 1 + o(1).
3. Lemma 5.1. Track the three contributions to the coefficient of 1/Q. The negative cutoff gives s − 1, the positive cutoff gives −1, and the change of denominator gives +J(s).
4. Lemma 3.1 and Theorem 1.1. The strict comparison n(λ_Q(a)) > N > n(λ_Q(b)) places D in (a,b) using only monotonicity of the integer stopping index. This justifies substituting D into the uniform expansion.
5. Proposition 7.1. In the final telescoping sum, the terminal contribution is P_n, including when r = n. Its bound 2/n completes the stated truncation radius. The manuscript correctly limits that radius to discrete truncation.

---
_AI Assistance Transparency: This manuscript and verification dossier were developed with OpenAI Codex (`gpt-6.3-astra` / `gpt-6.2-astra`) under an isolated dual-model cold-audit pipeline. All artifacts are published openly for independent community inspection._

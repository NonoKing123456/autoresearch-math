# Verification & Adversarial Audit Dossier
## `balan-jiang-fixed-rank-sharp-stability`

> **Verification Status**: Automated Dual-Model Cold Audit (`gpt-6.2-astra` + `gpt-6.3-astra`) + Host LaTeX Build + Cold Referee (`ACCEPT`) — **Pending Final Human Mathematician Sign-Off**.
> **Target Calibration**: **L3 (IEEE Transactions on Information Theory)** · Backup: **L1 (Journal of Computational and Applied Mathematics)** · Desk-Reject Risk: `HIGH`

---

## 1. Main Theorem & Scope Integrity
- **Scope Narrowed from Motivating Problem**: `NO`
- **Proved Theorem**: For every integer 3 ≤ r ≤ 11, the supremum of γ₊(A)/D(A) over finite real positive semidefinite matrices of rank r equals b_r. Moreover, for sufficiently small ε > 0, a_r ε^(1/r)/(log(1/ε))² ≤ Ω_r(ε) ≤ C_r ε^(1/r). Consequently, lim_{ε↓0} log Ω_r(ε)/log ε = 1/r.
- **Explicitly Remaining Open**: None for the original problem. The logarithmic factor in the lower bound remains, but does not affect the requested limit.
- **Scope Audit Note**: The theorem answers both original questions for every prescribed rank 3–11, with arbitrary finite matrix order and the specified geodesic Wasserstein metric. The logarithmic loss leaves the exact two-sided modulus unresolved but establishes the requested exponent. The rank cutoff is genuine for the proposed argument. The final spectral gap exceeds 0.034 at rank 11 and becomes negative at rank 12.

## 2. Adversarial Stress-Test Record (What Tried to Break This Proof)
### Caught & Resolved During Pipeline Review
- `2026-12-29T16:45:06Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T16:51:35Z` — `audit_a_done` flagged **`REVISE`** (next stage: `AUDIT`)
- `2026-12-29T16:56:36Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`

### Independent Cold-Review Clearances
- **[Cold Audit A (gpt-6.2-astra, Adversarial + Code)] Verdict: PASS**: The proof establishes both claims for every rank from 3 through 11. The strict rank gap forces every sufficiently near-optimal dual optimizer to be positive definite. The cosine-transform inversion estimate then gives the upper stability bound. For the lower bound, the random-axis construction retains positive energy after the exceptional event is discarded, and the finite approximation preserves full rank and the transport lower bound for every sufficiently small ε. Both verification scripts passed. The new verify/audit_a_check.py checked 36 exact primal–dual certificates, 27 exact matrix contractions, 100 spherical harmonic identities, and three direct signed-kernel transforms.
- **[Cold Audit B (gpt-6.3-astra, Independent Math + Novelty)] Verdict: PASS**: The proof establishes both claimed conclusions rigorously. I independently verified the duality argument, all ten rank gaps by exact rational arithmetic, the near-equality estimates, the Gaussian kernel identities and endpoint bounds, the inverse-transform estimate, the probabilistic lower construction, and the finite-matrix approximation. The smallest certified rank gap exceeds 0.034016. The constants are uniform in matrix order. Live literature searches found related factorization and cosine-transform results but no prior proof or routine derivation of the claimed theorem. The rank-sensitive dual estimate and matching stability construction constitute substantial contributions.

## 3. Novelty Boundary & Prior-Work Comparison
Fresh searches found no prior theorem establishing either the stated sharp fixed-rank constant or its Wasserstein stability exponent. [Balan–Jiang](https://arxiv.org/abs/2409.20372) retain dependence on matrix order, while [Bandeira–Mixon–Steinerberger](https://doi.org/10.1016/j.acha.2024.101696) establish a growing-rank lower bound. [Kiderlen (2026)](https://arxiv.org/abs/2605.13449) proves related orientation-measure stability under different geometric hypotheses with a weaker exponent. The manuscript should discuss this recent result. Five published venue benchmarks were independently located. In IEEE Transactions on Information Theory, [Xia–Zhou (2026)](https://doi.org/10.1109/TIT.2025.3633042) establish an optimal ReLU condition number and asymptotic sharpness, closely matching the extremal structure here. [Dym et al. (2026)](https://doi.org/10.1109/TIT.2026.3679460) establish quantitative embedding bounds with more explicit signal-processing relevance. [New Solutions to Delsarte’s Dual Linear Programs (2025)](https://ieeexplore.ieee.org/document/10713918) develops dual bounds across association schemes with broader coding applications. In Journal of Computational and Applied Mathematics, [Construction of Mercedes-Benz frames via QR factorization (2024)](https://doi.org/10.1016/j.cam.2023.115429) provides a constructive frame result, and [New upper bounds for the q-numerical radii of 2×2 operator matrices (2025)](https://doi.org/10.1016/j.cam.2025.116618) develops operator inequalities. The submitted theorem has greater analytical depth than these latter benchmarks. L3 is defensible on mathematical substance, although the primary venue requires a persuasive information-theoretic motivation. Both recommendations respect the saturation exclusions and use different publishers. This assessment is based on the supplied proof and independent literature searches, without executing the local verification scripts.

### Specific Prior Results Checked Against This Theorem
- Balan and Jiang, Corollary 2.5 and Section 3, give an order-dependent bound and measure-program duality. https://arxiv.org/abs/2409.20372
- Bandeira, Mixon and Steinerberger, Theorem 1, gives a lower bound of order √n with rank allowed to vary. https://arxiv.org/abs/2405.06154
- Defant et al., equation (5), record Rutovitz’s formula for the same numerical constant in the Euclidean projection problem. https://arxiv.org/abs/2405.12123
- Rubin gives inversion formulas for spherical cosine transforms. https://arxiv.org/abs/2005.03607
- Gardner, Kiderlen and Milanfar, Proposition 9.2, gives a bounded-Lipschitz stability estimate with exponent strictly below 2/(r(r+4)) from spherical L² data. https://faculty.gardner.wwu.edu/GKMExtendedversion.pdf#page=36
- [Balan and Jiang, Corollary 2.5 and Section 3](https://arxiv.org/pdf/2409.20372) establish an order-dependent upper bound and measure duality.
- [Bandeira, Mixon and Steinerberger, Theorem 1](https://arxiv.org/pdf/2405.06154) establish a square-root lower bound with varying rank.
- [Defant et al., equation (5)](https://arxiv.org/pdf/2405.12123#page=3) record the identical numerical constant for Euclidean projection constants.
- [Gardner, Kiderlen and Milanfar, Proposition 9.2](https://faculty.gardner.wwu.edu/GKMExtendedversion.pdf#page=36) establish a related stability estimate using spherical L² data.
- [Intersection and proximity of processes of flats, proof of Theorem 3.3](https://arxiv.org/pdf/1406.3999#page=10) derives bounded-Lipschitz control from uniform cosine-transform data, with different hypotheses and exponents.
- [Recent Balan–Jiang growth bounds](https://itsdavis.com/solved-conjectures/results/balan-jiang-factorization/) concern dependence on matrix order and do not establish the fixed-rank theorem.

## 4. Reproducible Computational Verification
All verification scripts are bundled in `./verify/` and were executed by the host in isolation:

| Script | Command | Exit | Key Output |
|---|---|---:|---|
| `audit_a_check.py` | `python3 verify/audit_a_check.py` | `0` | `36 exact primal/dual certificates, largest factorization ratio 108/83 / 27 exact semidefinite contraction checks including equality and ill-` |
| `check_main.py` | `python3 verify/check_main.py` | `0` | `Certified gap lower bounds in thousandths [273, 226, 197, 177, 162, 149, 131, 105, 72, 34] / r= 3   max absolute residual=5.25e-16   L Var(g` |

## 5. Manuscript Build & Cold Referee Summary
- **LaTeX Build**: `pdflatex + bibtex` passed (`main.pdf`: `313,826` bytes, `0` undefined citations, `0` undefined references, `0` severe overfull boxes).
- **Cold Referee (`gpt-6.2-astra`)**: **`ACCEPT`** — The manuscript proves the sharp supremum and the logarithmic stability exponent for every stated rank. The lower construction gives a finite matrix of rank exactly r for every sufficiently small deficit, which establishes the required quantifier in Theorem 1. The separate inverse estimate in Theorem 2 holds for all r ≥ 3. The abstract and introduction accurately describe these results and use an appropriate scholarly tone. The supplied citations appear consistent with their uses, though I did not independently verify the version-specific citation details.
- **Minor Items Flagged Before Journal Submission**:
  - The lower construction contains a modest sharpening. Retaining τ in the minimum and L¹ estimates gives an error of order L^(−r)/log L. Discretizing at that same scale improves the logarithmic power in the lower bound from 2 to 2−1/r. The stated bound is valid as written.

## 6. 20-Minute Human Expert Reading Map
1. Lemma 3 and Proposition 4. Check why the supporting functional has a positive coefficient on the cost coordinate, then follow the row-sum contraction through the weighted Cauchy–Schwarz bound. The tightest numerical comparison is b₁₁−F(b₁₀)>0.034.
2. Proposition 5. Track the two nonnegative gaps separately. The anisotropy gap controls the eigenvalue spread at order √ε. The change of variables u=Bx/|Bx| preserves the order-ε integral bound for the support-function residual.
3. Lemma 6. In the t-coordinate, check the cancellation of all powers of 1+t² and the slope jump 2|s| at the zero of the absolute affine function. These fix the sign and normalization in Tg=L⁻²H.
4. Lemma 7 and Theorem 2. Subtracting the equatorial average F_u(0) gains a factor of |z| and gives the required bound of order L^(r−1) on the inverse test. Balancing the two resulting errors gives the exponent 1/r.
5. Lemma 8 and Theorem 1. Check that the exceptional event contributes only O(L⁻⁴) to the expected squared L² norm, so one choice of axes satisfies all three bounds. After discretization, the positive transform minimum ensures exact rank, and the ceiling choice of L covers every sufficiently small ε.

---
_AI Assistance Transparency: This manuscript and verification dossier were developed with OpenAI Codex (`gpt-6.3-astra` / `gpt-6.2-astra`) under an isolated dual-model cold-audit pipeline. All artifacts are published openly for independent community inspection._

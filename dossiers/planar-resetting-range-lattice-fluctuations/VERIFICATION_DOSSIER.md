# Verification & Adversarial Audit Dossier
## `planar-resetting-range-lattice-fluctuations`

> **Verification Status**: Automated Dual-Model Cold Audit (`gpt-6.2-astra` + `gpt-6.3-astra`) + Host LaTeX Build + Cold Referee (`MINOR_REVISION`) — **Pending Final Human Mathematician Sign-Off**.
> **Target Calibration**: **L2 (Electronic Journal of Probability)** · Backup: **L2 (Journal of Theoretical Probability)** · Desk-Reject Risk: `MEDIUM`

---

## 1. Main Theorem & Scope Integrity
- **Scope Narrowed from Motivating Problem**: `NO`
- **Proved Theorem**: For every fixed p in (0,1), Var(V_n) ∼ σ_p²R_n and (V_n−E V_n)/√R_n converges in distribution to N(0,σ_p²), where σ_p² = 2|K_p|Σ_z log(1+h_p(z)). Moreover, E V_n = |K_p|R_n² + B_pR_n + √R_n F_p(R_n) + o(√R_n), with explicit B_p and nonconstant, mean-zero, uniformly almost periodic F_p given in equation (1) of PROOF_NOTE.md.
- **Scope Audit Note**: The proved theorem matches every original requirement for all fixed p in (0,1), including the exact variance constant, Gaussian limit, explicit linear correction, and nonconstant mean-zero uniformly almost periodic oscillation. No substantive proof gap emerged from the supplied note. Workspace access was blocked, so the separate supplement was not independently inspected.

## 2. Adversarial Stress-Test Record (What Tried to Break This Proof)
### Caught & Resolved During Pipeline Review
- `2026-12-29T16:14:41Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T16:18:04Z` — `audit_b_done` flagged **`REVISE`** (next stage: `AUDIT`)
- `2026-12-29T16:19:01Z` — `audit_a_done` flagged **`REVISE`** (next stage: `PROVE`)
- `2026-12-29T16:23:22Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T16:27:19Z` — `audit_b_done` flagged **`REVISE`** (next stage: `AUDIT`)
- `2026-12-31T07:32:42Z` — `prove` R2 returned **`PROVED`** -> `AUDIT`

### Independent Cold-Review Clearances
- **[Cold Audit A (gpt-6.2-astra, Adversarial + Code)] Verdict: PASS**: The proof establishes all three asymptotics for every fixed p in (0,1). The bound CRh(z) justifies summing the fixed-displacement covariance limits, including z=0. Excursion truncation gives the independence needed for the cumulant argument, and the deterministic-time coupling has squared L² error o(1). For the mean, the summable Fourier bound justifies passing from individual modes to the full expansion. The four axial modes have the same nonzero coefficient at the lowest frequency, so the oscillation survives. All supplied checks reproduced. The new verify/audit_a_check.py passed 135 exact vacancy-exponent comparisons and checked the Green-function prefactor at three reset probabilities, including directions approaching the axes and diagonals.
- **[Cold Audit B (gpt-6.3-astra, Independent Math + Novelty)] Verdict: PASS**: The proof is rigorous and establishes all claimed conclusions. The uniform Green-function asymptotic, stationary-phase expansion, summable Fourier bounds, noncancellation of the lowest frequency, covariance calculation, dependency-graph CLT and deterministic-time coupling all withstand independent checking. The closest prior work explicitly leaves the asymptotic variance open. The exact fixed-p anisotropic mean, Gaussian fluctuations and explicit almost-periodic correction constitute a substantial contribution. No equivalent theorem or routine derivation from existing results was found.

## 3. Novelty Boundary & Prior-Work Comparison
Fresh searches found no prior proof of the complete theorem. [Biroli, Mori and Majumdar (2022)](https://arxiv.org/pdf/2202.04906) explicitly leave variance asymptotics open. Their equation (5) predicts the planar leading coefficient π(1−p)/(4p), which is strictly smaller than |K_p| by the strict quadratic lower bound on cosh. This discrepancy deserves prominent explanation. [Godrèche and Luck (2022)](https://arxiv.org/pdf/2203.01102) already obtain periodic corrections for one-dimensional resetting extremes, and [Michta and Slade (2022)](https://arxiv.org/abs/2101.04717) establish anisotropic massive Green-function asymptotics. The original contribution is the planar fluctuation theorem and its explicit oscillatory centering. Five independently verified journal benchmarks support L2. [Gilch, EJP 2024](https://doi.org/10.1214/24-EJP1086) proves a range-capacity CLT and analyticity on free products, with broader structural scope. [Chiclana and Peres, EJP 2024](https://doi.org/10.1214/24-EJP1149) obtain a quantitative local CLT on expanders, stronger in convergence precision. [Athreya, Mukherjee and Mukherjee, JTP 2025](https://doi.org/10.1007/s10959-025-01417-w) derive dependent coupon-collection asymptotics and a Gumbel limit, comparable in probabilistic substance. [Vilkas, JTP 2025](https://doi.org/10.1007/s10959-025-01440-x) studies hitting-time parity with narrower analytical scope. [Leppänen, JTP 2026](https://doi.org/10.1007/s10959-025-01478-x) establishes central and local limit theorems in intermittent environments, comparable in technical depth. The explicit lattice correction makes this a strong specialist paper, while the fixed model and established component techniques limit the L3 case. Both recommended journals are saturated, an unavoidable exception because the supplied ladder contains no suitable unsaturated probability journal. They have different publishers, IMS and Springer.

### Specific Prior Results Checked Against This Theorem
- Biroli, Mori and Majumdar, “Number of distinct sites visited by a resetting random walker” (2022). Section 4 leaves the variance asymptotics and higher-dimensional distribution open. Equation (81) uses the quadratic approximation in Appendix D, which gives a different leading area at fixed p. https://arxiv.org/abs/2202.04906
- Michta and Slade, “Asymptotic behaviour of the lattice Green function,” Theorem 1.3(i). This establishes the anisotropic leading Green-function decay. Lemma 1 independently derives the uniform relative error needed for the mean expansion. https://arxiv.org/abs/2101.04717
- Smith, “Full distribution of the number of distinct sites visited by a random walker in dimension d ≥ 2” (2025). The paper studies range deviations for ordinary walks without resetting. https://arxiv.org/abs/2506.11235
- [Biroli, Mori and Majumdar (2022), Number of distinct sites visited by a resetting random walker](https://arxiv.org/pdf/2202.04906). Equation (81) gives a continuum-based leading mean approximation. The conclusion on page 34 explicitly leaves the long-time variance asymptotics open.
- [Michta and Slade (2022), Asymptotic behaviour of the lattice Green function](https://arxiv.org/pdf/2101.04717). Definition 1.1 and Theorem 1.3 establish the relevant anisotropic Green-function framework. The submitted proof independently derives the quantitative estimate needed here.
- [Godrèche and Luck (2022), Maximum and records of random walks with stochastic resetting](https://arxiv.org/pdf/2203.01102). Section 5 and Appendix D establish periodic lattice corrections for one-dimensional maxima. The planar range oscillations and their Gaussian-scale amplitude remain distinct contributions.

## 4. Reproducible Computational Verification
All verification scripts are bundled in `./verify/` and were executed by the host in isolation:

| Script | Command | Exit | Key Output |
|---|---|---:|---|
| `audit_a_check.py` | `python3 verify/audit_a_check.py` | `0` | `p=0.015625, max absolute log-prefactor errors at m=(64, 256, 1024, 4096): 0.0071995, 0.00184404, 0.000463923, 0.000116165 / p=0.5, max absol` |
| `check_joint_hits.py` | `python3 verify/check_joint_hits.py` | `0` | `Exact agreement through degree 14 for 169 ordered pairs, including 13 diagonal and 25 touching zero.` |
| `check_main.py` | `python3 verify/check_main.py` | `0` | `p=0.9  area=0.19924396  B=0.45421398 / m= 60  max sampled r \|log(h/h_approx)\|=10.62748 / m=120  max sampled r \|log(h/h_approx)\|=9.06742 / m=` |

## 5. Manuscript Build & Cold Referee Summary
- **LaTeX Build**: `pdflatex + bibtex` passed (`main.pdf`: `343,270` bytes, `0` undefined citations, `0` undefined references, `1` severe overfull boxes).
- **Cold Referee (`gpt-6.2-astra`)**: **`MINOR_REVISION`** — The manuscript proves the stated variance asymptotic, central limit theorem, and mean expansion for every fixed p in (0,1). The Fourier estimates isolate the lattice oscillation at the Gaussian scale, and the coupling to deterministic time preserves that precision. The abstract and introduction accurately describe the results in scholarly terms. The four references are consistent with their uses. The paper is ready for human author review with one typesetting correction.
- **Minor Items Flagged Before Journal Submission**:
  - The host build reports one severe overfull box. Locate it in the LaTeX log and reflow the affected passage before sign-off.

## 6. 20-Minute Human Expert Reading Map
1. Lemma 4. Check the uniform saddle-point estimate through the axial and diagonal directions. The identity s₁²mD₂ = rW/d fixes the prefactor A(u), which enters both terms of the mean correction.
2. Proposition 5 and Lemma 6. Check the phase 3π/4 and the factor of two from the two stationary points. The summable bound O(√R |k|⁻⁵ᐟ²) justifies summation of the fixed-frequency asymptotics. The four unit lattice vectors have identical coefficients at the lowest frequency, proving noncancellation.
3. Lemmas 3 and 7. Check that the two covariance profiles differ by the constant shift log(1+h(z)), including z=0. After summation over the base point and division by R, the bound C h(z) justifies summing the limits over displacements.
4. Lemma 9. Check that truncation after first annulus entry gives an o(1) squared L² error. Each retained segment has diameter at most l_R, so Poisson splitting gives the independence used in the connected-cumulant count.
5. Theorem 1 and Corollary 2. Check that the deterministic excursion-count sandwich covers the unfinished excursion and gives E[(V_n−U_np)²]=o(1). For the corollary, the vanishing gaps between successive R_n and uniform continuity of F_p transfer both signs of the oscillation to subsequences.

---
_AI Assistance Transparency: This manuscript and verification dossier were developed with OpenAI Codex (`gpt-6.3-astra` / `gpt-6.2-astra`) under an isolated dual-model cold-audit pipeline. All artifacts are published openly for independent community inspection._

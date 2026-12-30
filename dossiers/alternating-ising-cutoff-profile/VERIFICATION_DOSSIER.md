# Verification & Adversarial Audit Dossier
## `alternating-ising-cutoff-profile`

> **Verification Status**: Automated Dual-Model Cold Audit (`gpt-6.2-astra` + `gpt-6.3-astra`) + Host LaTeX Build + Cold Referee (`MINOR_REVISION`) — **Pending Final Human Mathematician Sign-Off**.
> **Target Calibration**: **L4 (Annals of Probability)** · Backup: **L1 (Statistics & Probability Letters)** · Desk-Reject Risk: `HIGH`

---

## 1. Main Theorem & Scope Integrity
- **Scope Narrowed from Motivating Problem**: `NO`
- **Proved Theorem**: For every fixed finite β with γ=tanh(2β)>1/3 and every fixed real s, the conjectured total variation limit is 2Φ(√V_β(s)/2)−1. Moreover, χ²(P_{t_n+s}(a,·),π_n)→exp(V_β(s))−1. The alternating start exhibits an order-one cutoff window with displacement −3 log log n/(8θ).
- **Scope Audit Note**: The final theorem resolves the entire conjecture for every fixed finite β with γ>1/3, retaining the exact centering, variance constant and total variation profile. It additionally establishes the χ² profile and an explicit mixing-time expansion. No scope reduction or overclaim is apparent. The supplied proof ends during Lemma 3, and local file access was blocked, so this assessment does not certify the remaining proof.

## 2. Adversarial Stress-Test Record (What Tried to Break This Proof)
### Caught & Resolved During Pipeline Review
- `2026-12-29T16:23:15Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T16:26:50Z` — `audit_a_done` flagged **`REVISE`** (next stage: `PROVE`)
- `2026-12-29T16:29:47Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`

### Independent Cold-Review Clearances
- **[Cold Audit A (gpt-6.2-astra, Adversarial + Code)] Verdict: PASS**: The proof establishes both claimed limits for every fixed finite β with γ > 1/3 and every fixed real s, along even n. The strict inequality 1+γ > 2θ controls both the singular frequencies near π and the odd-sector contribution. At frequency zero, the half-grid and full-grid sums give the stated constant Vβ(s). The local coupling transfers the variance with o(1) error, the independent-block argument proves both Gaussian limits, and the truncated likelihood-ratio calculation justifies taking n→∞ before removing the truncation. Monotonicity then gives the order-one window and the displacement −3 log log n/(8θ). The new verify/audit_a_check.py passed 19 finite-cycle cases testing both sectors and the energy statistic, with worst scaled moment error 1.5×10⁻¹³. All nine independent low-frequency constant checks and the existing check_main.py passed.
- **[Cold Audit B (gpt-6.3-astra, Independent Math + Novelty)] Verdict: PASS**: The proof is mathematically sound. The sector decomposition, spectral weights, endpoint estimates, Gaussian variance constant, localization argument, and likelihood-ratio comparison all check out. Independent numerical checks for n=4,6,8,10 confirmed equations (1) and (6) to numerical precision. The literature search found no prior proof of the claimed displacement or limiting profiles. The contribution appears genuinely nontrivial.

## 3. Novelty Boundary & Prior-Work Comparison
Fresh searches found no prior theorem establishing this exact profile. [Lubetzky–Sly (2021)](https://arxiv.org/pdf/1701.06042) obtained an O(log log n) localization, while [Caddeo–Lubetzky (2025)](https://arxiv.org/pdf/2507.16188) established first-order optimality. The explicit negative displacement and simultaneous TV and χ² limits are substantive advances. Five recent published benchmarks support calibration. [Zhang (AOP 2024)](https://doi.org/10.1214/23-AOP1668) similarly sharpened existing cutoff to an exact profile, with deeper integrable-probability input. [Tran (AOP 2026)](https://doi.org/10.1214/25-AOP1803) established broader Glauber-exclusion results with greater methodological reach. [Olesker-Taylor–Schmid (AAP 2026)](https://doi.org/10.1214/26-AAP2305) provides the closest methodological benchmark through an explicit urn profile. [Nestoridi–Olesker-Taylor (EJP 2024)](https://doi.org/10.1214/24-EJP1207) developed a more transferable spectral approach. [Schmid–Sly (PTRF 2026)](https://doi.org/10.1007/s00440-026-01466-0) resolved a broader circle-mixing problem across particle densities. The present contribution is realistically L3 in mathematical substance, with an ambitious L4 submission justified by the classical model and sharp resolution. The saturation exclusions remove the natural specialist L2–L3 destinations. The different-publisher backup has a relevant [profile-cutoff precedent](https://doi.org/10.1016/j.spl.2020.108954) but requires substantial compression under its [six-page main-text limit](https://www.sciencedirect.com/journal/statistics-and-probability-letters/publish/guide-for-authors).

### Specific Prior Results Checked Against This Theorem
- Lubetzky and Sly, Theorem 1(i), locate alternating-start mixing to additive O(log log n), which leaves the claimed displacement and profile unresolved. https://arxiv.org/abs/1701.06042
- Caddeo and Lubetzky, Corollary 1.2, establish first-order optimality of the alternating start at every fixed positive noise level. https://arxiv.org/abs/2507.16188
- Felderhof gives the fermionic solution of the Ising-chain master equation, as also documented in the introduction of Mayer and Sollich. https://doi.org/10.1016/S0034-4877(71)80006-X
- Mayer and Sollich solve the multispin correlation hierarchy. https://arxiv.org/abs/cond-mat/0307214
- Karageorgiou and Prodromidis determine the high-temperature Curie–Weiss profile and discuss the open profile question for other geometries. https://arxiv.org/abs/2510.18793
- [Lubetzky and Sly, Fast initial conditions for Glauber dynamics, Theorem 1(i)](https://arxiv.org/pdf/1701.06042) establishes the alternating mixing time within O(log log n), leaving the claimed correction and profile unresolved.
- [Caddeo and Lubetzky, The noisy voter model with general initial conditions, Corollary 1.2](https://arxiv.org/pdf/2507.16188) establishes first-order optimality of alternating configurations.
- [Felderhof, Spin relaxation of the Ising chain (1971)](https://doi.org/10.1016/S0034-4877%2871%2980006-X) supplies classical spectral background for the master equation.
- [Mayer and Sollich, General Solutions for Multispin Two-Time Correlation and Response Functions in the Glauber-Ising Chain](https://arxiv.org/abs/cond-mat/0307214) establishes related correlation formulas.
- [Karageorgiou and Prodromidis, Limit Profile for the high-temperature Curie-Weiss model](https://arxiv.org/pdf/2510.18793) treats a different geometry and identifies the broader profile question.

## 4. Reproducible Computational Verification
All verification scripts are bundled in `./verify/` and were executed by the host in isolation:

| Script | Command | Exit | Key Output |
|---|---|---:|---|
| `audit_a_check.py` | `python3 verify/audit_a_check.py` | `0` | `19 finite spectra passed in both sectors; worst scaled moment error 1.5e-13 / 9 independent low-frequency constant checks passed` |
| `check_main.py` | `python3 verify/check_main.py` | `0` | `n=4, maximum scaled error 2.44e-15 / n=6, maximum scaled error 1.07e-14 / n=8, maximum scaled error 1.51e-13 / n=10, maximum scaled error 1.` |

## 5. Manuscript Build & Cold Referee Summary
- **LaTeX Build**: `pdflatex + bibtex` passed (`main.pdf`: `323,482` bytes, `0` undefined citations, `0` undefined references, `1` severe overfull boxes).
- **Cold Referee (`gpt-6.2-astra`)**: **`MINOR_REVISION`** — The proof establishes both distance profiles with the stated constant. The strict assumption γ>1/3 controls the singular spectral weights near π and the odd spin-flip sector. The Gaussian comparison then recovers the full total variation profile, and Corollary 1.2 correctly gives the order-one window and its displacement. The abstract and introduction stay within the proved scope and use an appropriate scholarly tone. The supplied citations are consistent with their uses, although their bibliographic details were not independently verified. Only presentation changes remain.
- **Minor Items Flagged Before Journal Submission**:
  - The host build reports one severe overfull box. Locate it in the LaTeX log and inspect the corresponding PDF line before sign-off.
  - In the abstract, replace “An exact factorization of the return probability” with “An exact product formula in each spin-flip sector.” Proposition 2.1 expresses the full return probability as a sum of the two sector contributions.

## 6. 20-Minute Human Expert Reading Map
1. Proposition 2.1. Trace the boundary sign c_n=−τc_0 and the normalization W_+=2π_n(a). Together they fix the momentum grids and the factor of two when the sector contributions are recombined.
2. Lemma 3.1. Check that the bound near π is O(n²e^(−4tb)) with b>2θ. At the opposite endpoint, the grid density n/(2π) and the quadratic coefficient e^(4β)/4 give the stated V_β(s).
3. Proposition 4.1. In the Gibbs derivative, U_k is independent of β. Combining its derivative with sine orthogonality gives the exact mode variance and explains why the mean shift and equilibrium variance of X both tend to V.
4. Proposition 5.1. Check that each truncated summand uses only the site processes in [i−R,i+2R]. This gives independence beyond 3R and makes the local discrepancy bound sufficient to transfer the variance before applying the block central limit argument.
5. Theorem 1.1 and Corollary 1.2. In the likelihood-ratio comparison, take n→∞ at fixed truncation level M before sending M→∞. The resulting continuous, strictly decreasing profile justifies the two-sided bracket for each mixing-time quantile.

---
_AI Assistance Transparency: This manuscript and verification dossier were developed with OpenAI Codex (`gpt-6.3-astra` / `gpt-6.2-astra`) under an isolated dual-model cold-audit pipeline. All artifacts are published openly for independent community inspection._

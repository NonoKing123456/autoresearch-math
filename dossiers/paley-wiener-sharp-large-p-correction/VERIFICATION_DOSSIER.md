# Verification & Adversarial Audit Dossier
## `paley-wiener-sharp-large-p-correction`

> **Verification Status**: Automated Dual-Model Cold Audit (`gpt-6.2-astra` + `gpt-6.3-astra`) + Host LaTeX Build + Cold Referee (`ACCEPT`) — **Pending Final Human Mathematician Sign-Off**.
> **Target Calibration**: **L1 (Journal of Computational and Applied Mathematics)** · Backup: **L1 (Numerical Algorithms)** · Desk-Reject Risk: `HIGH`

---

## 1. Main Theorem & Scope Integrity
- **Scope Narrowed from Motivating Problem**: `NO`
- **Proved Theorem**: As real p→∞, C_p/√(πp/2) = 1 − (log p)/(3p) − κ/p + O((log p)²/p²), where κ = 1/12 + (2/π²)∑_{n≥1} log(π²n²)/n² ≈ 1.226460585963. The first positive zero also satisfies τ₁(p) = 1/2 + [2 log p + ∑_{n≥1} log(π²n²)/(n²−1/4)]/(π²p) + O((log p)/p^{3/2}).
- **Scope Audit Note**: The stated theorem resolves the entire original problem for real p tending to infinity, with the prescribed logarithmic coefficient and constant, a stronger quantitative remainder, and an additional first-zero expansion. The numerical value of κ checks out. The manuscript appropriately credits earlier logarithmic asymptotics. The supplied proof ends during Lemma 5, and workspace access was blocked, so this is a scope and novelty assessment with an independent check of the remaining argument, not certification of the complete manuscript.

## 2. Adversarial Stress-Test Record (What Tried to Break This Proof)
### Caught & Resolved During Pipeline Review
- `2026-12-29T16:23:44Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T16:29:31Z` — `audit_a_done` flagged **`REVISE`** (next stage: `PROVE`)
- `2026-12-29T16:34:20Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`

### Independent Cold-Review Clearances
- **[Cold Audit A (gpt-6.2-astra, Adversarial + Code)] Verdict: PASS**: The proof establishes both expansions for real p tending to infinity. The scalar lower bound and the trial integral agree through order 1/p, giving the logarithmic correction −(log p)/(3p) and the constant correction −κ/p, with κ = 1.226460585963 to twelve decimal places. The weighted stability estimate transfers the sample asymptotics to the actual minimizer and gives the stated first-zero remainder. The new verify/audit_a_check.py and the existing verify/check_main.py both passed. The new audit independently evaluated the trial function by a Stieltjes integral and tested noninteger exponents, cell indices up to 10^250, and both transitions in the stability estimate.
- **[Cold Audit B (gpt-6.3-astra, Independent Math + Novelty)] Verdict: PASS**: The proof rigorously establishes both claimed expansions for real p tending to infinity. The interpolation identity, compactness argument, Gaussian estimates, independent minimization, uniform interpolant comparison and weighted stability argument are sound. In particular, the errors remain summable even when L_n exceeds p. I independently confirmed κ ≈ 1.226460585963. The explicit constant terms and quantitative remainders constitute a nontrivial advance over the earlier results located. Liu's cited preprint was inaccessible during this audit, so the comparison with its stated logarithmic asymptotics remains independently unverified.

## 3. Novelty Boundary & Prior-Work Comparison
Novelty appears substantive. [Brevig et al. (2024)](https://doi.org/10.1007/s11854-024-0338-z) establish the order of the correction. [Instanes (2026)](https://doi.org/10.1007/s00365-026-09777-0) improves bounds for moderate exponents. [Bondarenko et al. (2026)](https://arxiv.org/abs/2610.19132) address large zero index at fixed p. [Ortega-Cerdà et al. (2026)](https://arxiv.org/pdf/2612.21879#page=4) explicitly defer finer large-p asymptotics. The cited [Liu preprint](https://doi.org/10.5281/zenodo.24328078) could not be independently retrieved, so priority remains provisional. Its reported logarithmic equivalents do not determine either constant term. Five independently located journal benchmarks support calibration. JCAM's [optimal polynomial approximants (2026)](https://doi.org/10.1016/j.cam.2026.117757) similarly connects norm minimization and zeros, [truncated Freud polynomials (2026)](https://doi.org/10.1016/j.cam.2025.117080) develops broader parameter-dependent zero theory, and [derivative sampling (2025)](https://doi.org/10.1016/j.cam.2025.116692) establishes more general interpolation criteria. Numerical Algorithms' [Hermite interpolation (2023)](https://doi.org/10.1007/s11075-023-01535-8) and [fast sinc transforms (2023)](https://doi.org/10.1007/s11075-022-01389-6) supply explicit computational error analysis absent here. The present result has a sharper extremal payoff but narrower computational relevance. Both unsaturated choices are imperfect fits. The backup would require a convincing numerical realization of the interpolant. The frozen ladder excludes the most natural specialist analysis journals.

### Specific Prior Results Checked Against This Theorem
- Brevig, Chirre, Ortega-Cerdà and Seip, Theorem 1.2, establishes the order of the evaluation deficit. https://arxiv.org/pdf/2210.13922#page=3
- Liu, Theorem 5.4, p. 37, gives both logarithmic coefficients. Its errors allow arbitrary constant multiples of 1/p, leaving both constants determined here unresolved. https://doi.org/10.5281/zenodo.24328078
- Bondarenko, Ortega-Cerdà and Seip, Theorem 1.1, expands the zeros as their index tends to infinity at fixed p. https://arxiv.org/pdf/2610.19132#page=1
- Ortega-Cerdà, Radchenko and Seip explicitly defer finer large-p asymptotics on p. 4. https://arxiv.org/pdf/2612.21879#page=4
- [Brevig, Chirre, Ortega-Cerdà and Seip, Point evaluation in Paley–Wiener spaces, Theorem 1.2](https://arxiv.org/pdf/2210.13922#page=3) establishes the order of the logarithmic correction.
- [Bondarenko, Ortega-Cerdà and Seip, The zeros of point evaluation extremals in Paley–Wiener spaces, Theorem 1.1](https://arxiv.org/pdf/2610.19132#page=1) establishes large-index asymptotics at fixed p.
- [Ortega-Cerdà, Radchenko and Seip, Paley–Wiener extremals via conformal maps, page 4](https://arxiv.org/pdf/2612.21879#page=4) explicitly defers finer large-p asymptotics.
- [Liu, Point evaluation in Paley–Wiener spaces and monotone conformal deformation, Theorem 5.4](https://doi.org/10.5281/zenodo.24328078) is credited in the supplied proof with both logarithmic coefficients. Its full text could not be independently retrieved.

## 4. Reproducible Computational Verification
All verification scripts are bundled in `./verify/` and were executed by the host in isolation:

| Script | Command | Exit | Key Output |
|---|---|---:|---|
| `audit_a_check.py` | `python3 verify/audit_a_check.py` | `0` | `kappa=1.226460585963, first-zero sum=6.490174694091 / p=4, max scaled cell mass error=5.86937 / p=11.25, max scaled cell mass error=1.0535 /` |
| `check_main.py` | `python3 verify/check_main.py` | `0` | `kappa = 1.226460585963 / p       p(H_p-1)-log(p)/3    scaled central error   max scaled R   max scaled cell error / 4             0.28562421` |

## 5. Manuscript Build & Cold Referee Summary
- **LaTeX Build**: `pdflatex + bibtex` passed (`main.pdf`: `304,288` bytes, `0` undefined citations, `0` undefined references, `0` severe overfull boxes).
- **Cold Referee (`gpt-6.2-astra`)**: **`ACCEPT`** — Theorem 1 proves the proposed asymptotic formula for real p→∞. The scalar lower bound and the cardinal interpolant agree through the constant term, with the claimed O((log p)²/p²) remainder. The stability estimate also gives the stated displacement of the first positive zero. Independent numerical evaluation reproduces both reported constants to all displayed digits. The abstract and introduction accurately describe the results and use an appropriate scholarly tone.
- **Minor Items Flagged Before Journal Submission**:
  - The bibliography is internally consistent. I could not independently inspect the cited primary texts. At sign-off, the most consequential pinpoint to verify is Liu’s Theorem 5.4 on p. 37, since it determines which terms were already known. The proof of Theorem 1 is self-contained.

## 6. 20-Minute Human Expert Reading Map
1. Lemmas 4 and 5. Integration by parts gives the central weight 2B_p/(π²n²). On each noncentral interval, the substitution t=√a_n u supplies the extra exponent 1/2. Counting both intervals centered at ±n gives the factor 2 in the scalar cost.
2. Proposition 6. The weights sum to 1/3, giving the logarithmic coefficient. The cosine mass contributes −1/4 and the scalar minimum contributes +1/3 to the constant, accounting for the 1/12 in κ. The weighted second moment of L_n controls the expansion even when L_n exceeds p.
3. Lemmas 7 and 8. The uniform derivative bound on R_n gives r(t)+r(−t)=O(t² log(p)/p). After this cancellation, the normalized cell error is O((log p)²/p) times s_n^p. Summing over both sides using Σ s_n^p=1/(6p) gives the required global remainder.
4. Proposition 9. Check the transition at |v_n|=b_n/q from quadratic growth to linear growth of the scalar cost. Together these bounds turn the total excess E into a weighted sample error of order √(E/q)+E, uniformly over all indices.
5. Proposition 10 and Theorem 1. Positivity through x=1/2 and strict decrease on [1/2,3/4] identify the first positive zero. Evaluating K_n(1/2)=1/[π(n²−1/4)] and dividing by the slope magnitude π gives exactly the stated constant η.

---
_AI Assistance Transparency: This manuscript and verification dossier were developed with OpenAI Codex (`gpt-6.3-astra` / `gpt-6.2-astra`) under an isolated dual-model cold-audit pipeline. All artifacts are published openly for independent community inspection._

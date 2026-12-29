# Verification & Adversarial Audit Dossier
## Nonmonotonicity of Jacobi-weighted Chebyshev norms

- **Preprint DOI**: https://doi.org/10.5281/zenodo.24520155
- **Calibrated Venue**: `L2` — Proceedings of the American Mathematical Society (Submitted)
- **Audit Coverage**: Independent Code Verification (`PASS`) · **1** Isolated Cold Red-Team(s) · **2** Classical Reduction(s) Explicitly Checked

---

## 1. Strongest Adversarial Objections Tested & Clearances
### Independent Cold Red-Team #1 — Verdict: `PASS` · Confidence: `HIGH`
The quantitative claim depends on resolving second-order differences uniformly as ε tends to zero. The stationary polynomial has degree m, so the m disjoint sign-changing brackets exhaust its roots. Alternating displaced samples give the matching lower bound. The resulting error in each consecutive difference is at most 4×10⁻⁶ ε², below the smallest certified quadratic margin ε²/6000. The supplied Fraction certificate passed, and an independent exact integration recurrence reproduced all four coefficient inequalities and the bound on B₆. The floating-point sweep supplies no proof evidence.

## 2. Classical Reductions & Prior-Art Overlaps Explicitly Ruled Out
- **[CHECKED] Bernstein’s limit gives the tail conclusion directly. Once W₅ > L and Wₙ → L, take δ = (W₅ − L)/2 and choose M ≥ 6 so that |Wₙ − L| < δ for every n ≥ M. Since W₁ < W₂ and W_M < W₅, the sequence has both a strict rise and a strict fall. The classical limit leaves the finite-degree signs to be proved. [Christiansen–Rubin, Theorem 1.4](https://doi.org/10.1093/imrn/rnaf281)** (Cold Red-Team #1)
- **[CHECKED] The qualitative local result reduces to classical alternation and the implicit function theorem. Impose equal signed heights and stationarity at the m extrema of sin(mθ). At ε = 0, the height equations have an invertible block formed by the constant and discrete cosine columns, and the stationarity equations have diagonal node derivative −m². Differentiating twice gives the quadratic coefficient as the mean of k − h²/2 + D²/(2m²). The explicit radius 10⁻¹⁶ still requires a quantitative remainder bound and certified signs.** (Cold Red-Team #1)

## 3. Independent Computational & Symbolic Verification
Exact rational interval arithmetic certified all five quadratic margins by two independent routes: polynomial interpolation from the weighted norm and midpoint quadrature from the defining integral. Exact arithmetic verified the remainder budget and strict signs throughout the strip. The proof in verify/DERIVATION.md establishes limsup W_n ≤ L by polynomial approximation, which gives the eventual strict drop because W_5 > L.

Runnable standalone scripts bundled in [`./verify/`](./verify/):
- `python3 verify/check_substrip.py`

### Claims Independently Checked
- **`PASS`** Direct interpolation certifies all four cross-differences below 441/200 and B_6 above 89/40.
- **`PASS`** Rational quadrature independently certifies the same five inequalities from the integral definition of B_m.
- **`PASS`** The two-sided norm expansion has a uniform remainder below 2·10^10 ε^3.
- **`PASS`** The mixed endpoint conditions hold, and all four successive norm gaps and W_5 − L are strictly positive throughout the stated strip.

## 4. Independent Referee, Scope & Transparency Notes
- **Venue Calibration Note**: A short approximation-theory paper on two distinct failures of monotonicity for Jacobi-weighted Chebyshev norms. The audited theorem gives W₁ < W₂ < W₃ < W₄ < W₅ and Wₙ < W₅ for all sufficiently large n on an explicit mixed-exponent strip with 0 < ε ≤ 10⁻¹⁶, and on its reflection. The proof contribution is the second-order coefficient calculation and the uniform error bound that makes the strict signs certifiable. The qualitative perturbation uses classical alternation and the implicit function theorem. Bernstein’s limit supplies the tail. 预计 L2（Proceedings of the American Mathematical Society）/ 备选 L2（Journal of Approximation Theory，按与 Proceedings 最接近的档位映射）

---
_Published openly for peer scrutiny under AutoResearch 2.0 (Yiheng Fang, New York University). All code and audit records are archived alongside the Zenodo preprint._

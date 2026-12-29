# Verification & Adversarial Audit Dossier
## The Infinite Horizon Is Worst for the Two-Choice i.i.d. Prophet Inequality

- **Preprint DOI**: https://doi.org/10.5281/zenodo.24596109
- **Calibrated Venue**: `L3` — Mathematics of Operations Research (Preprint)
- **Audit Coverage**: Independent Code Verification (`PASS`) · **2** Isolated Cold Red-Team(s) · **4** Classical Reduction(s) Explicitly Checked · Mock Referee (`MAJOR_REVISION`)

---

## 1. Strongest Adversarial Objections Tested & Clearances
### Independent Cold Red-Team #1 — Verdict: `PASS` · Confidence: `HIGH`
The main theorem hinges on the derivative at the largest finite contact x₀. Clipping the forced cutoffs creates a kink exactly there, so using the right derivative would invalidate R6 and the large-horizon estimate. Appendix R uses the left derivative correctly. At the penultimate offer clipping preserves the combined probability of positive inventory entering the last offer, and both last-offer cutoffs cover all quantiles through x₀. Thus coverage and its left derivative are preserved on the needed domain. With this endpoint handled, R9–R17 give the margin 1529963/47730000 > 3/100, and the exact finite replay covers the remaining horizons.

### Independent Cold Red-Team #2 (Cross-Model) — Verdict: `PASS` · Confidence: `HIGH`
The decisive question is whether the online Euler surplus exceeds the offline binomial-to-Poisson surplus uniformly over finite minimizers. In Appendix R, clipping preserves coverage through the largest contact because both last-offer cutoffs coincide there. The left derivative at that contact gives (R6), including the forced states. The time brackets in (R14) then control the secant rates across atoms. The resulting rational lower bound in (R17) is 1529963/47730000 > 3/100, above the 2/100 required for the claimed gap from n=17501 onward. I also replayed the integer and rational coverage checks for every n from 2 through 17500. The occupation floors, kernel upper bounds, and curvature allowance cover the intervals between grid points. For the dense Poisson witness, the upward-rounded online bound is 1253972036488489/10¹⁵. Dividing by the rational offline lower bound leaves at least 69120585/10¹⁵ below 0.8371482. Thus strictness at the junction survives exact arithmetic.

## 2. Classical Reductions & Prior-Art Overlaps Explicitly Ruled Out
- **[CHECKED] No reduction of the two-choice main theorem to a classical result in 15 lines was found. The single-choice grouping argument preserves a maximum. For two choices, the global top two can both occur in one group, and a simulator with one acceptance per group loses the second selection. The explicit cell-maximum example in Appendix N §3 also reverses the desired ratio comparison.** (Cold Red-Team #1)
- **[CHECKED] The universal finite coverage policy in Appendix M §2 follows directly from Jiang, Ma and Zhang's occupancy LP. Substitute q=x/n and y=α/n in Eq. (25), which turns each coverage term into min(α,px)/n and the benchmark into B_{n,2}(x). Use the fixed-horizon characterization, then force acceptance when remaining offers equal remaining slots. Coupling on the same quantile sequence preserves the earlier selections and adds all still-available offers from that point. The forced policy therefore preserves every coverage constraint. [Jiang, Ma and Zhang, §4](https://arxiv.org/html/2205.00588v5#S4)** (Cold Red-Team #1)
- **[CHECKED] The qualitative part of Theorem 1 has a short reduction to the October 2026 preprint. For Poisson mark values vᵢ with rates λᵢ, arrange the vᵢ in decreasing order on consecutive quantile intervals of lengths λᵢ. The resulting step profile has the same Bellman field, ∑ᵢ λᵢ(vᵢ−z)⁺, and the same offline value by layer integration. Conversely, every nonzero bounded step profile in the prior theorem specifies such a finite mark law after trimming zeros. Its infimum is therefore exactly βₖ. The prior theorem yields limₙ γ(k,n)=βₖ directly. [Prior Theorem 2](https://raw.githubusercontent.com/ipitchford/iid-multiunit-prophet-limits/main/paper.md)** (Cold Red-Team #2)
- **[CHECKED] I found no corresponding short reduction for strict separation at k=2. Equal-mean Poissonization and Jensen give the online comparison, but the finite offline benchmark also increases. Appendix A §6.1 gives a concrete obstruction at n=4 where the Poisson policy achieves a strictly higher ratio than the finite optimum for the same mark law. The ratio comparison requires control of both changes.** (Cold Red-Team #2)

## 3. Independent Computational & Symbolic Verification
Reconstructed the coverage and witness certificates from the definitions and Markdown tables. Used directed integer rounding for occupation probabilities and Bellman updates, exact rational Taylor bounds for Poisson quantities, and exhaustive small-instance enumeration and polynomial identity checks for supporting claims. Analytically checked how the finite certificates and the uniform large-horizon margin cover every integer horizon for capacity two.

Runnable standalone scripts bundled in [`./verify/`](./verify/):
- `python3 verify/check_certificates.py`
- `python3 verify/check_math.py`

### Claims Independently Checked
- **`PASS`** The independent integer checker builds with static linking.
- **`PASS`** Every integer horizon from 2 through 17500 meets its stated lower bound across the full quantile domain.
- **`PASS`** The Poisson witnesses certify the claimed strict upper bounds, including beta_2 < 0.8371482. Auxiliary coverage proves beta_2 >= 0.83707 and supplies the uniform finite floor used in R17.
- **`PASS`** The effective comparison has sufficient uniform margin for every n >= 17501. The contact, cap, and sharp-coefficient checks pass.

## 4. Independent Referee, Scope & Transparency Notes
- **Mock Referee (`MAJOR_REVISION`)**: The paper proves that the optimal worst-case ratio for two-choice i.i.d. prophet selection is strictly above its limiting value at every finite horizon. It also gives a sharp first-order expansion and describes the finite and limiting extremizers. I found no mathematical defect in the main argument. In Appendices M, Q, and R, optimality forces contact with the binomial benchmark, and clipping the forced cutoffs preserves coverage through the largest contact. The left derivative at that contact gives (R6). The time comparison in (R14) controls the Bellman secants across atoms, and the resulting margin in (R17) is strictly greater than 0.03. The full certificate replay passed for every horizon through 17,500 and verified the strict Poisson upper bound needed at the junction. I used the supplied executable for that replay, checked the C++ source for syntax, and separately reproduced the dense witness and horizon 17,500 with the Python checkers. The read-only workspace prevented a fresh build.
- **Venue Calibration Note**: Full theorem paper in stochastic optimization with an exact computer-assisted component. It answers the horizon question posed by Jiang, Ma and Zhang at capacity two, proving that every finite horizon has a strictly better worst-case guarantee than the limit. Generalized extremizers, a one-sided Bellman comparison, and a variational formula for the positive first-order correction give the paper its depth. The result matters to researchers who use limiting guarantees to assess finite sequential allocation problems. [Jiang, Ma and Zhang, Tightness Without Counterexamples](https://doi.org/10.1287/moor.2023.0221)
- **Caveat [MINOR] (`Appendix A, §3`)**: The lower-transfer proof points to §2.2, which gives the older exponential-in-k constant. The stronger denominator stated in Theorem 1 follows by integrating §2.4 against the same tail. The note should cite that step explicitly.
- **Caveat [MINOR] (`verify/check_certificates.py and verify/exact_core.cpp`)**: The complete replay passed using the supplied executable, including every horizon from 2 through 17500 and the strict Poisson upper bound at 0.8371482. The C++ source passed a syntax check, and the pure-Python checker independently reproduced the dense witness and the endpoints 6201, 10000, 10001 and 17500. The read-only workspace prevented a fresh build for the complete replay, so the audit did not establish source-to-binary identity.

---
_Published openly for peer scrutiny under AutoResearch 2.0 (Yiheng Fang, New York University). All code and audit records are archived alongside the Zenodo preprint._

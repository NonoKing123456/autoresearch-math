# Verification & Adversarial Audit Dossier
## Revenue optimality of the straight-jacket auction for independent uniform goods

- **Preprint DOI**: https://doi.org/10.5281/zenodo.24549555
- **Calibrated Venue**: `L3` — Mathematics of Operations Research (Submitted)
- **Audit Coverage**: Independent Code Verification (`PASS`) · **2** Isolated Cold Red-Team(s) · **5** Classical Reduction(s) Explicitly Checked · Mock Referee (`MAJOR_REVISION`)

---

## 1. Strongest Adversarial Objections Tested & Clearances
### Independent Cold Red-Team #1 — Verdict: `PASS` · Confidence: `HIGH`
The critical mathematical risk was singular divergence at the collar interfaces in §G.2. Each tail replacement has the same saturated normal trace as the reference field, so its difference extends by zero without a boundary measure. Fubini applies because the level parameter is a nonconstant affine function of the fixed coordinates. Independent exact arithmetic reproduced the price signs and concavity through 82, the generator checks through length 95, and the duplication coefficients. Both supplied C++ sources passed syntax checking. One in-memory audit checker emitted a Python cleanup exception after all its comparisons passed and exited with status zero.

### Independent Cold Red-Team #2 (Cross-Model) — Verdict: `PASS` · Confidence: `HIGH`
The point most likely to invalidate Theorem 2 was a singular divergence measure where adjacent collar fields meet. A bound inside each open region alone would miss that measure. In §G.2 the correction to the Lipschitz reference field has zero active-coordinate components. On each fixed active-coordinate fiber its tail field has the same outward normal trace as the reference field, so extension by zero creates no boundary divergence. Fubini then gives the ambient bound, including across interfaces. The exceptional parameter values pull back to a null set because the level is a nonconstant affine function of the active coordinates. The subsequent uniqueness argument takes place strictly above the Cheeger threshold. I found no remaining major gap in this step or in its application to revenue.

## 2. Classical Reductions & Prior-Art Overlaps Explicitly Ruled Out
- **[CHECKED] The revenue implication has a short reduction once the suffix criterion is available. Factor each active allocation cell and reflect and rescale its sold coordinates to obtain K_j. The raw volume equations give D(K_j)=0 and nonnegative deficiency for every proper suffix. The suffix criterion then excludes every positive-deficiency subbody, so Theorem 4.9 gives global optimality over randomized mechanisms. [Giannakopoulos and Koutsoupias](https://yiannisgiannakopoulos.com/files/papers/DualityUniform_SICOMP.pdf)** (Cold Red-Team #1)
- **[CHECKED] Theorems 2.12 and 7.3 of Caselles, Chambolle, Moll and Novaga give the perimeter comparison once the rolling-cube condition and bounded-divergence collar field are established. The suffix field construction supplies the family-specific divergence bound. I found no short deduction of that bound or the finite price signs from the classical results alone. [Caselles et al.](https://ems.press/content/serial-article-files/15618)** (Cold Red-Team #1)
- **[CHECKED] The necessity direction of Theorem 2 has a short prior reduction. A maximum-deficiency body has maximum-deficiency extreme slices. The slice at the largest generator is the next suffix body. Iterate and compare each suffix with the empty set to obtain every required sign. The note supplies its own compact-set justification for the slice step. [Giannakopoulos and Koutsoupias, Lemmas 5.6 and 6.1](https://yiannisgiannakopoulos.com/files/papers/DualityUniform_SICOMP.pdf)** (Cold Red-Team #2)
- **[CHECKED] The final revenue implication also has a short reduction. Concavity identifies each active sold factor as a SIM-body. Face balance gives zero deficiency there and nonnegative deficiency on every suffix. Theorem 2 rules out a positive-deficiency compact subset. The published auction criterion then gives optimality against lotteries. The new premise in this argument is suffix sufficiency. [Giannakopoulos and Koutsoupias, Theorems 4.8–4.9](https://yiannisgiannakopoulos.com/files/papers/DualityUniform_SICOMP.pdf)** (Cold Red-Team #2)
- **[CHECKED] The classical anisotropic theorem expresses the whole-body threshold using perimeter, volume, and maximum anisotropic curvature. Applying it still requires bounding that curvature for these signed permutahedra. I found no reduction in 15 lines from the classical result to the suffix bound or the 82-good theorem. [Caselles, Chambolle, Moll and Novaga, Theorem 7.3](https://ems.press/content/serial-article-files/15618)** (Cold Red-Team #2)

## 3. Independent Computational & Symbolic Verification
Fresh implementations checked every decisive computational claim. The C++ checker used GMP integer arithmetic on a single 2^320 grid, transferring balanced generators where their certified bounds allowed and using signed volume brackets for the remaining prices. The Python checker integrated total-sum sections with exact rational polynomials and cross-checked the volume formula by integrating the raw three-dimensional subset constraints.

Runnable standalone scripts bundled in [`./verify/`](./verify/):
- `python3 verify/check_duplication.py`

### Claims Independently Checked
- **`PASS`** The independent range checker builds with static GMP linking.
- **`PASS`** Balanced generator brackets through length 95 certify strict duplication through prefix length 94 and all generator ceilings needed for Theorem 3.
- **`PASS`** For every m from 1 through 82, all raw-price brackets are certified, each next raw price is strictly below the normalized prefix extrapolation, and the full normalized increments are nonnegative and nonincreasing.
- **`PASS`** For Corollary 7, every coefficient of H_n is nonnegative for n=3 through 6 and the pure smallest-generator coefficient is strictly positive. The integrated volume formula also agrees with direct integration of the raw subset constraints on 84 three-dimensional cases.

### Recorded Verification Boundaries / Caveats
- The all-dimensional collar and perimeter argument in Theorem 2 and the revenue comparison for arbitrary lotteries received prose review only.
- The analytic price-transfer, facet, and generator error-bound arguments received prose review only. The cited CCMN variational and trace results were taken as premises under the permitted-input restriction.

## 4. Independent Referee, Scope & Transparency Notes
- **Mock Referee (`MAJOR_REVISION`)**: The main proof is correct and complete across the supplied note and appendices. Theorem 2 gives a necessary-and-sufficient suffix test for maximum deficiency in every dimension. For the auction, the allocation-cell balances give zero deficiency on active sold factors and nonnegative deficiency on their suffixes. The sublevel-set argument then compares revenue with every feasible direct mechanism, including arbitrary lotteries. The exact price certificate establishes the hypothesis through 82 goods. I reran the independent coefficient checker and the 82-good endpoint check, which also reproduced the generator bounds through length 95. For the intervening dimensions I reviewed the certificate logic and relied on the supplied full-range verification. The result has sufficient mathematical weight for this journal. The current presentation and certificate documentation require substantial revision before acceptance.
- **Venue Calibration Note**: Full-length mechanism-design theory paper. An all-dimensional necessary-and-sufficient deficiency criterion for symmetric polymatroid bodies supplies the main mathematical contribution. It yields global revenue optimality against arbitrary lotteries for one additive buyer with independent uniform [0,1] values through 82 goods, extending the published six-good result. 预计 L3（Mathematics of Operations Research）/ 备选 L3（Mathematical Programming）.
- **Caveat [MINOR] (`prove_work/check_facet_shell.py`)**: The auxiliary facet checker imports speedtest_work/check_prices.py, which is absent from the supplied audit inputs. Running the listed checker loaded that helper transitively. The main price-range and duplication certificates have no dependency on it.
- **Caveat [MINOR] (`prove_work/check_prices.cpp, verify_generators_by_total, and PRICE_CERTIFICATE.md §P.3`)**: The main checker prints the generator ceilings used in Theorem 3. An exit status of zero alone does not certify their stated values. The documented procedure requires reading the output, and verify/check_ranges.cpp asserts the values directly. My independent integer interval calculation recovered the stated ceilings at every length from 58 through 95.
- **Caveat [MINOR] (`prove_work/check_facet_shell.py, import from speedtest_work/check_prices.py`)**: The auxiliary facet checker imports four routines from a file outside the supplied audit inputs. I reran it with independently implemented exact routines. The 246 flat schedules and all four stated clipping examples passed. Theorems 1–3 do not depend on this script.

---
_Published openly for peer scrutiny under AutoResearch 2.0 (Yiheng Fang, New York University). All code and audit records are archived alongside the Zenodo preprint._

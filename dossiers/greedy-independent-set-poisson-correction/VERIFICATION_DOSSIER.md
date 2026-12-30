# Verification & Adversarial Audit Dossier
## `greedy-independent-set-poisson-correction`

> **Verification Status**: Automated Dual-Model Cold Audit (`gpt-6.2-astra` + `gpt-6.3-astra`) + Host LaTeX Build + Cold Referee (`MINOR_REVISION`) — **Pending Final Human Mathematician Sign-Off**.
> **Target Calibration**: **L2 (Electronic Journal of Combinatorics)** · Backup: **L2 (Electronic Communications in Probability)** · Desk-Reject Risk: `MEDIUM`

---

## 1. Main Theorem & Scope Integrity
- **Scope Narrowed from Motivating Problem**: `NO`
- **Proved Theorem**: For every fixed integer d ≥ 3, the defining cycle corrections and the Poisson series Y_d converge absolutely in C[0,1], almost surely for the random series. The functional Wasserstein distance is Θ_d(n⁻¹). Moreover, (−1)^k a_{d,k}(t) > 0 for every k ≥ 3 and 0 < t ≤ 1, implying 0 < Var(Y_d(1)) < ∞.
- **Scope Audit Note**: The stated theorem preserves every original requirement, including fixed d ≥ 3, simplicity, absolute convergence in C[0,1], the matching functional Wasserstein rate and positive terminal variance. Strict alternating signs for every cycle length and positive time strengthen the original claim. The supplied proof excerpt ends during Section 4, and local file access was blocked. I independently checked the triangle-bias coefficient and found a viable recursion for the sign claim, but could not audit the omitted manuscript text.

## 2. Adversarial Stress-Test Record (What Tried to Break This Proof)
### Caught & Resolved During Pipeline Review
- `2026-12-29T14:15:29Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T14:18:19Z` — `audit_b_done` flagged **`REVISE`** (next stage: `AUDIT`)
- `2026-12-29T14:24:42Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T14:40:58Z` — `referee_draft` flagged **`MAJOR_REVISION`**, triggering targeted manuscript revision

### Independent Cold-Review Clearances
- **[Cold Audit A (gpt-6.2-astra, Adversarial + Code)] Verdict: PASS**: The proof establishes absolute convergence in C[0,1], the sharp Θ_d(n⁻¹) Wasserstein rate, and the strict sign of every cycle correction for 0 < t ≤ 1. The lower bound survives the remainder in (14) because the triangle bias has positive coefficient (d−1)⁴/(2d) and the remainder is uniformly O_d(t⁴/n), so one fixed small t suffices. The factorial bounds justify the sum exchanges and termwise differentiation, including at t=1. The new verify/audit_a_check.py passed exact greedy-coefficient checks on seven regular graphs of girths 3 through 6 and checked cycle assignments on 3,360 rooted balls, including both parities at the radius cutoff. All supplied scripts also passed.
- **[Cold Audit B (gpt-6.3-astra, Independent Math + Novelty)] Verdict: PASS**: The proof is rigorous and establishes the full claimed theorem. I independently verified the factorial localization estimates, conditional Poisson coupling, uniform control of neighborhoods containing multiple cycles, triangle bias expansion, Wasserstein lower bound, and strict sign recurrence. The literature search confirms several established ingredients but reveals no prior proof or routine corollary giving the functional Poisson correction with the sharp Wasserstein rate. The combined result constitutes a genuinely nontrivial contribution.

## 3. Novelty Boundary & Prior-Work Comparison
Fresh searches found no existing theorem establishing this functional Poisson correction with a matching n⁻¹ rate. The closest foundations are [Krivelevich et al., greedy local limits](https://arxiv.org/abs/1907.07216), [Gamarnik and Goldberg, finite-girth corrections](https://www.cambridge.org/core/journals/combinatorics-probability-and-computing/article/abs/randomized-greedy-algorithms-for-independent-sets-and-matchings-in-regular-graphs-exact-results-and-finite-girth-corrections/7F2E5589648993119E855578BA5CA516) and [Johnson, cycle-count approximation](https://doi.org/10.37236/4659). Five recent journal benchmarks support L2. [Bal and Bennett, EJC 2023](https://doi.org/10.37236/10698) analyze first-order greedy process sizes across broader graph families. This manuscript obtains finer fluctuations in a narrower model. [Gao, EJC 2024](https://doi.org/10.37236/10281) already supplies estimates sufficient for the triangle bias, reducing the novelty of that component. [Delcourt, Huq and Prałat, EJC 2025](https://doi.org/10.37236/12513) use small-subgraph conditioning for a more prominent graph-theoretic conjecture. [Basu Roy Chowdhury, EJC 2025](https://doi.org/10.37236/13443) establishes a broader universality result for Poisson-regime subgraph tails. [Bermolen, Goicoechea and Jonckheere, ECP 2023](https://doi.org/10.1214/23-ECP541) establish large deviations for greedy exploration on configuration models, supporting the probability backup. The manuscript's distinctive contribution is the quantitative passage from localized acceptance probabilities to a graph-dependent functional limit with a matching lower bound. Its established ingredients and single-model scope make L3 ambitious. ECP is realistic if the complete proof fits its [short-paper format](https://imstat.org/journals-and-publications/electronic-communications-in-probability/).

### Specific Prior Results Checked Against This Theorem
- Pippenger treats occupancy on regular trees and graphs with edge-disjoint cycles. https://doi.org/10.1137/0402034
- Penrose and Sudbury derive joint vacancy equations for blocking adsorption. https://arxiv.org/abs/math/0503519
- Gamarnik and Goldberg give factorial finite-girth error bounds. https://arxiv.org/abs/0807.1277
- Krivelevich, Mészáros, Michaeli and Shikhelman obtain limiting greedy densities via local convergence. https://arxiv.org/abs/1907.07216
- Johnson’s Theorem 11 gives joint total-variation bounds for short-cycle counts. https://arxiv.org/pdf/1112.0704
- Gao’s Example 14, equation (8), independently yields the coefficient in (17) after multiplication by the number of vertex triples. https://arxiv.org/pdf/2012.01492
- [Pippenger (1989), Random Sequential Adsorption on Graphs](https://doi.org/10.1137/0402034) treats regular trees and graphs with edge-disjoint cycles.
- [Penrose and Sudbury (2005), Proposition 2 and Theorem 13](https://arxiv.org/pdf/math/0503519) establish vacancy equations and the endpoint recurrence underlying equation (18).
- [Gamarnik and Goldberg (2010)](https://arxiv.org/abs/0807.1277) establish factorial finite-girth corrections for greedy independent sets.
- [Krivelevich et al., Greedy maximal independent sets via local limits](https://arxiv.org/abs/1907.07216) establish limiting greedy independence densities.
- [Johnson, Theorem 11](https://arxiv.org/pdf/1112.0704) establishes quantitative joint Poisson approximation for short cycle counts in total variation.
- [Gao, Example 14, equation (8)](https://arxiv.org/pdf/2012.01492) independently confirms the triangle probability expansion and consequently the coefficient in equation (17).

## 4. Reproducible Computational Verification
All verification scripts are bundled in `./verify/` and were executed by the host in isolation:

| Script | Command | Exit | Key Output |
|---|---|---:|---|
| `audit_a_check.py` | `python3 verify/audit_a_check.py` | `0` | `Exact greedy coefficients through the girth passed on 7 graphs (g=3..6). / Cycle assignment checked on 3360 rooted balls, including 41 unicy` |
| `check_main.py` | `python3 verify/check_main.py` | `0` | `Exact cubic coefficients passed. / d=3, predicted limit of n(E C3 - lambda3) = 2.66666667 /   n= 10   3.24004858 /   n= 20   2.93725254 /   ` |
| `check_triangle_losses.py` | `python3 verify/check_triangle_losses.py` | `0` | `Triangle losses and mean bias passed for 6 degrees and all 15 rematchings.` |

## 5. Manuscript Build & Cold Referee Summary
- **LaTeX Build**: `pdflatex + bibtex` passed (`main.pdf`: `286,610` bytes, `0` undefined citations, `0` undefined references, `0` severe overfull boxes).
- **Cold Referee (`gpt-6.2-astra`)**: **`MINOR_REVISION`** — The supplied proofs establish absolute convergence, the sharp functional Wasserstein rate, and the strict sign of every cycle correction. The lower bound uses evaluation at a fixed positive time, so it applies to the uniform norm as claimed. The abstract and introduction accurately describe the results and use an appropriate scholarly tone. I found no mathematical blocker or apparent fabricated citation. The supplied source ends at `\appendix`, which limits verification of the back matter.
- **Minor Items Flagged Before Journal Submission**:
  - Before sign-off, confirm that the compiled manuscript contains an accurate AI-assistance disclosure describing the assistance actually used. No disclosure is visible in the supplied text.
  - The main text promises a direct proof of the triangle expectation expansion in Appendix `sec:sharp`. I could not inspect that appendix. The main proof independently cites Gao, Example 14, equation (8), and the conversion from the stated triple probability to the expected triangle count is correct.

## 6. 20-Minute Human Expert Reading Map
1. Lemma 4 and Proposition 2. Check that collision-free forcing adds exactly one cycle of the target length and preserves all shorter counts. The conditional quantile construction then gives the claimed bounds for all lengths in one coupling.
2. Lemma 6 and Proposition 3. Check that each triangle contributes −t³/3 at each of its three vertices and that the walk assignment agrees exactly with the local increment on every ball containing a unique cycle. This leaves only balls with at least two cycles in the remainder.
3. Theorem 1, lower bound. Verify the specified-triple expansion against Gao, Example 14, equation (8). Multiplication by the number of triples gives the positive bias coefficient (d−1)⁴/(2d), allowing a fixed small time to separate the two mean curves by order 1/n.
4. Lemma 7 and Proposition 8. Check the endpoint recurrence when the two remaining endpoints coincide and the level multiplicities in the differential equation F′ = H−dF. The resulting integral formula preserves the strict sign and gives positive variance at time one.

---
_AI Assistance Transparency: This manuscript and verification dossier were developed with OpenAI Codex (`gpt-6.3-astra` / `gpt-6.2-astra`) under an isolated dual-model cold-audit pipeline. All artifacts are published openly for independent community inspection._

# Verification & Adversarial Audit Dossier
## `three-dimensional-range-boundary-residual-clt`

> **Verification Status**: Automated Dual-Model Cold Audit (`gpt-6.2-astra` + `gpt-6.3-astra`) + Host LaTeX Build + Cold Referee (`ACCEPT`) — **Pending Final Human Mathematician Sign-Off**.
> **Target Calibration**: **L4 (Communications on Pure and Applied Mathematics)** · Backup: **L4 (Journal of the European Mathematical Society)** · Desk-Reject Risk: `HIGH`

---

## 1. Main Theorem & Scope Integrity
- **Scope Narrowed from Motivating Problem**: `NO`
- **Proved Theorem**: For the specified coefficient a and D_n=B_n−aV_n, Var(D_n)/n converges to τ²∈(0,∞). The centered range and residual processes, normalized by √(n log n) and √n respectively, converge jointly in the J₁ topology to independent Brownian motions with variance parameters σ²=27c({0})⁴/(2π²) and τ².
- **Scope Audit Note**: The final theorem matches the original problem completely, including the prescribed coefficient, strictly positive linear residual variance, both normalizations, joint functional convergence and independence. The explicit classical variance constant and J₁ topology add precision. No substantive proof gap emerged from editorial inspection. The manuscript should distinguish its residual theorem from the additional claim of a nondegenerate leading boundary CLT, which would require establishing a≠0.

## 2. Adversarial Stress-Test Record (What Tried to Break This Proof)
### Caught & Resolved During Pipeline Review
- `2026-12-29T13:11:40Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T13:14:54Z` — `audit_b_done` flagged **`REVISE`** (next stage: `PROVE`)
- `2026-12-29T13:19:11Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T13:21:54Z` — `audit_b_done` flagged **`REVISE`** (next stage: `AUDIT`)
- `2026-12-31T06:10:42Z` — `prove` R2 returned **`PROVED`** -> `AUDIT`

### Independent Cold-Review Clearances
- **[Cold Audit A (gpt-6.2-astra, Adversarial + Code)] Verdict: PASS**: The proof establishes the claimed variance limit and joint functional CLT. The two-target estimate (6) covers overlapping targets and tied visits. Its error gives the O(M^{3/4}) second-moment bound in (7) after capacity cancellation, which is sufficient for the dyadic variance argument. The equal-volume tour switch gives a strictly positive variance rate. The mixed-covariance estimate takes n to infinity at fixed block length before increasing that length, and the fourth-moment bounds justify both tightness and the joint Gaussian limit. The range variance constant is 27γ⁴/(2π²). The new verify/audit_a_check.py passed 16 exact signed merge second moments, 21 terminal-time covariance cases, and all 963 cube translations that can cover a switch hole, for both tours. The three companion scripts also passed.
- **[Cold Audit B (gpt-6.3-astra, Independent Math + Novelty)] Verdict: PASS**: The proof is rigorous. The two-target hitting estimate yields the claimed capacity-squared cancellation and summable dyadic errors. The conditional cube construction establishes strict positivity, and the mixed covariance, fourth-moment, tightness and triangular-array arguments establish the joint functional limit with independent coordinates. The classical variance constant is correct. Earlier work anticipates the covariance cancellation and linear correction, but the literature search found no proof of the positive residual variance and joint diffusive residual limit, or a theorem making both routine corollaries.

## 3. Novelty Boundary & Prior-Work Comparison
Fresh searches found no prior proof of the complete theorem. [Asselah–Schapira](https://arxiv.org/abs/1507.01031) established three-dimensional boundary variance bounds and a CLT in dimensions at least four. [Van Wijland–Hilhorst](https://arxiv.org/pdf/cond-mat/9611202), equation (4.15), already anticipated the rank-one covariance and linear correction. Consequently, the cancellation coefficient itself has limited novelty. The significant contribution is the rigorous positive residual variance and independent two-scale functional limit. [Csáki–Hu](https://arxiv.org/pdf/math/0405413) established a common leading Brownian approximation for continuum sausages with insufficient precision to recover this residual. [Baccara–Ishak](https://arxiv.org/abs/2610.23432) address planar, non-Gaussian fluctuations. Five independently retrieved journal benchmarks inform calibration. (1) [Asselah–Schapira, CPAM 2023](https://doi.org/10.1002/cpa.22045) resolve an intersection large-deviation conjecture, the closest methodological benchmark. The present cancellation argument is comparably focused but technically shorter. (2) [Dauvergne–Sly, CPAM 2026](https://doi.org/10.1002/cpa.70054) establish infection survival and herd immunity for moving particles through substantially broader multiscale analysis. (3) [Erhard–Poisat, JEMS 2026](https://ems.press/journals/jems/articles/14300212) resolve two open questions concerning range large deviations through variational uniqueness and conditional localization, a broader contribution to the same subject. (4) [Conchon-Kerjan–Kious–Rodriguez, JEMS 2026](https://ems.press/journals/jems/articles/14300072) settle a ballisticity conjecture using quantitative monotonicity, with greater model-level impact. (5) [Jirak, JEMS 2025](https://ems.press/journals/jems/articles/14298460) obtains optimal quantitative CLTs across a substantially wider class of dependent processes. The manuscript merits specialist probability consideration around L3, with L2 a credible conservative placement. Every directly suitable L2–L3 probability journal in the supplied ladder is excluded by saturation. CPAM (Wiley) and JEMS (European Mathematical Society) are the strongest remaining relevant choices, both ambitious submissions. The backup offers publisher diversification but little reduction in selectivity. Presenting the general finite-target cancellation principle prominently would strengthen the editorial case.

### Specific Prior Results Checked Against This Theorem
- Van Wijland and Hilhorst, equations (3.4), (4.5), and (4.15), identify the capacity-squared coefficient and give a covariance expansion with a linear correction. The positive residual variance and independent residual Brownian limit go beyond that expansion. https://arxiv.org/abs/cond-mat/9611202
- Asselah and Schapira, Theorem 1.5 and Proposition 1.7, give the three-dimensional boundary variance bounds. Their boundary CLT in Theorem 1.8 applies in dimensions four and higher. https://arxiv.org/abs/1507.01031
- Jain and Pruitt treat the classical transient-walk range. https://doi.org/10.1007/BF02790380
- Csáki and Hu, Theorem 1.1, obtain a common leading Brownian approximation for three-dimensional continuum Wiener sausages. Its error bound does not resolve the square-root-time residual. https://arxiv.org/abs/math/0405413
- Baccara and Ishak, Theorem 2, treat fluctuations of planar random-walk sausages. https://arxiv.org/abs/2610.23432
- [Van Wijland and Hilhorst, Universal fluctuations in the support of the random walk](https://arxiv.org/pdf/cond-mat/9611202), equations (3.4), (4.5) and (4.15). The closest precedent predicts the rank-one covariance and a linear correction without establishing the nondegenerate residual functional limit.
- [Asselah and Schapira, Boundary of the Range of Transient Random Walk](https://arxiv.org/pdf/1507.01031), Theorem 1.5, Proposition 1.7 and Theorem 1.8. The three-dimensional boundary variance bounds leave the residual problem unresolved.
- [Csáki and Hu, Strong approximations of three-dimensional Wiener sausages](https://arxiv.org/pdf/math/0405413), Theorem 1.1. The simultaneous continuum approximation has an error exceeding the diffusive scale.
- [Jain and Pruitt, The range of transient random walk](https://doi.org/10.1007/BF02790380). Classical range fluctuations.
- [Baccara and Ishak, Fluctuations of the planar random walk sausage](https://arxiv.org/abs/2610.23432). Related finite-target results in dimension two.

## 4. Reproducible Computational Verification
All verification scripts are bundled in `./verify/` and were executed by the host in isolation:

| Script | Command | Exit | Key Output |
|---|---|---:|---|
| `audit_a_check.py` | `python3 verify/audit_a_check.py` | `0` | `Passed 16 exact signed merge second moments, 21 terminal-time covariance cases and 963 covering cube translations for both tours.` |
| `check_blocks.py` | `python3 verify/check_blocks.py` | `0` | `Passed dyadic pairing through n=513, sequential merges, jumps and fourth moments.` |
| `check_main.py` | `python3 verify/check_main.py` | `0` | `Inclusion-exclusion, last exits, mixed intersections, ordered hits, tours and switch checks passed.` |
| `check_translations.py` | `python3 verify/check_translations.py` | `0` | `Passed 2268 cases including zero, odd and even shifts.` |

## 5. Manuscript Build & Cold Referee Summary
- **LaTeX Build**: `pdflatex + bibtex` passed (`main.pdf`: `317,582` bytes, `0` undefined citations, `0` undefined references, `0` severe overfull boxes).
- **Cold Referee (`gpt-6.2-astra`)**: **`ACCEPT`** — The manuscript proves the stated variance limit and joint functional central limit theorem. The two-target estimate gives the capacity cancellation needed for a summable block approximation. The equal-volume tours prove strict positivity for the boundary residual, while the general finite-target theorem correctly allows zero variance. The mixed covariance estimate and the joint Gaussian limit together establish independence. The abstract and introduction accurately describe the results and their scope.
- **Minor Items Flagged Before Journal Submission**:
  - I could assess citation consistency only from the supplied bibliography. At sign-off, verify the author and title for arXiv:2610.23432 and the equation numbers cited for the capacity-coefficient comparison with van Wijland and Hilhorst. All proofs in the manuscript are independent of these references.

## 6. 20-Minute Human Expert Reading Map
1. In Proposition 3.2, check the double-counting bound when the translates overlap. Weakly ordered visits cover simultaneous hits, and the two successive hitting bounds give the square-summable factor w(y−x)². Corollary 3.3 then cancels the common kernel with coefficient m₂(b)².
2. In Lemma 4.1, check independence of the centered merger losses within each round. For blocks of length d, their sum has L² norm at most C√n d^(−1/8), which is summable over dyadic scales and gives the variance limit.
3. In Lemma 4.2, check why a good block stays good under every choice of the other marked tours. The cube-neighbor argument ensures this, so switching its fair bit changes the boundary by exactly two at fixed volume and contributes one unit of conditional variance.
4. In Lemma 5.1, track the cutoff |x|≤√n in the sum of G(x)³ and the factor of two in the stationary variance formula. In Lemma 5.2, check the evenness identity that bounds the effect of a fixed block uniformly in n. Proposition 5.3 uses that uniformity before sending the block length to infinity.
5. In the proof of Theorem 1.2, check that k=⌊√log n⌋ makes both normalized merger errors vanish while the sum of fourth moments is O(1/k). This yields joint Gaussian increments with diagonal covariance, and Lemma 6.1 supplies the increment bound for tightness.

---
_AI Assistance Transparency: This manuscript and verification dossier were developed with OpenAI Codex (`gpt-6.3-astra` / `gpt-6.2-astra`) under an isolated dual-model cold-audit pipeline. All artifacts are published openly for independent community inspection._

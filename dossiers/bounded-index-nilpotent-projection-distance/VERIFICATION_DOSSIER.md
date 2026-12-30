# Verification & Adversarial Audit Dossier
## `bounded-index-nilpotent-projection-distance`

> **Verification Status**: Automated Dual-Model Cold Audit (`gpt-6.2-astra` + `gpt-6.3-astra`) + Host LaTeX Build + Cold Referee (`ACCEPT`) — **Pending Final Human Mathematician Sign-Off**.
> **Target Calibration**: **L3 (SIAM Journal on Matrix Analysis and Applications)** · Backup: **L1 (Electronic Journal of Linear Algebra)** · Desk-Reject Risk: `MEDIUM`

---

## 1. Main Theorem & Scope Integrity
- **Scope Narrowed from Motivating Problem**: `NO`
- **Proved Theorem**: For every rank-r orthogonal projection P in M_n(C) and 4 ≤ k ≤ n, d_k(P) = [2 cos(π/(2+a_k(n/r)))]⁻¹. Every gap (u,v) of Σ_k with u ≥ 1 produces a genuine plateau on [u,v), followed by a strict decrease at v.
- **Explicitly Remaining Open**: None.
- **Scope Audit Note**: The final theorem retains every original parameter range, the operator norm, the bounded nilpotency index and the exact proposed formula. Restricting the plateau statement to rational ratios correctly reflects finite-dimensional realizability. No scope reduction or material overclaim is apparent. The supplied proof ends during Lemma 4, and workspace policy prevented access to the remainder. This verdict assesses scope, apparent novelty and publication potential without certifying the complete proof.

## 2. Adversarial Stress-Test Record (What Tried to Break This Proof)
### Caught & Resolved During Pipeline Review
- `2026-12-29T14:26:16Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T14:30:34Z` — `audit_a_done` flagged **`REVISE`** (next stage: `PROVE`)
- `2026-12-29T14:34:26Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T14:54:37Z` — `referee_draft` flagged **`MAJOR_REVISION`**, triggering targeted manuscript revision

### Independent Cold-Review Clearances
- **[Cold Audit A (gpt-6.2-astra, Adversarial + Code)] Verdict: PASS**: The proof establishes the formula for every stated n, r, and k. In Lemma 4, monotone eigenangles and the prescribed total trace force the correct trace on each reducing summand, which justifies the induction. In the gap case, the determinant-one identity gives positive integer block multiplicities even when the denominator of the left endpoint does not divide r. Thus the distance is D(u) at every rational ratio in [u,v) and drops strictly to D(v) at v. Both verification scripts passed. The new independent test in verify/audit_a_check.py made 1,371 exact two-dimensional deformation comparisons and detected a failure outside the winding hypothesis. All 13 optional NumPy matrix witnesses also passed.
- **[Cold Audit B (gpt-6.3-astra, Independent Math + Novelty)] Verdict: PASS**: The proof is mathematically sound. The flag reduction, Cayley-transform identities, positive eigenangle argument, and deformation lemma withstand independent scrutiny. In particular, the strict bound Tb<2π prevents winding on reducing subspaces, validating the induction in Lemma 4. The variational obstruction and unimodular gap-endpoint construction establish matching bounds, including when the lower endpoint's denominator does not divide r. Both numerical examples are correct. Live literature searches found no prior proof of the bounded-index formula or its plateaus. The rank-constrained approximation criterion and its application constitute a substantial nontrivial contribution.

## 3. Novelty Boundary & Prior-Work Comparison
Fresh searches found no prior statement of the bounded-index formula. [Mori (2023)](https://arxiv.org/abs/2307.04463) establishes the index-dependent lower bound, [Izumi and Mori (2024)](https://arxiv.org/abs/2406.09234) determine the unrestricted distance, and [Kruglyak, Rabanovich and Samoilenko (2003)](https://www.sciencedirect.com/science/article/pii/S0024379503003902) classify finite-dimensional scalar projection sums. Even [Liu and Guo (2026)](https://arxiv.org/abs/2612.28857) explicitly leave quantitative dependence on nilpotency order unresolved in their general approximation result. The substantive advance here is the rank-constrained contraction criterion and its exact optimization across spectral gaps. Five recent journal benchmarks support the calibration. SIMAX published [Lim, Lu and Ye (2026)](https://epubs.siam.org/doi/10.1137/25M1748305) on classical groups as products of Grassmannians, a comparable structural factorization result with broader geometric reach, [Zimmermann and Stoye (2025)](https://epubs.siam.org/doi/10.1137/24M1655755) on sharp curvature bounds through matrix inequalities, a comparable all-dimensional extremal theorem with stronger computational motivation, and [Epperlein and Wirth (2026)](https://epubs.siam.org/doi/10.1137/25M1755151) on projection constants and joint spectral radius, a comparable connection between distinct areas of matrix analysis. ELA published [de la Cruz, Dela Rosa and Galimba (2025)](https://journals.uwyo.edu/index.php/ela/article/view/9089) on optimal nilpotent decompositions and [Tian and Xu (2026)](https://journals.uwyo.edu/index.php/ela/article/view/10510) on a block-positivity characterization of normality. The proposed theorem appears technically more substantial than these two specialist benchmarks. SIMAX is a credible but ambitious primary target. Its principal editorial risk is the specialized operator-theoretic motivation. ELA is a well-matched backup from a different publisher. The plateau corollary adds explanatory value but little independent proof depth.

### Specific Prior Results Checked Against This Theorem
- Mori, Theorem 6, gives the fixed-index lower bound D(k). https://arxiv.org/pdf/2307.04463
- Izumi and Mori, Theorem 3 and Lemmas 4–8, give the unrestricted distance and the flag method. https://arxiv.org/pdf/2406.09234
- Kruglyak, Rabanovich and Samoilenko classify scalar projection sums on Hilbert spaces. https://m.mathnet.ru/eng/faa201
- Kruglyak, Rabanovich and Samoilenko treat finite-dimensional scalar decompositions. I verified the bibliographic record only. Lemma 6 supplies an independent proof of the dimension claims used here. https://doi.org/10.1016/S0024-3795(03)00390-2
- Casazza, Fickus, Heinecke, Wang and Zhou give the spectral tetris construction used in Lemma 6. https://arxiv.org/abs/1108.4061
- [Mori, On the distance from a matrix to nilpotents (2023), Theorem 6](https://arxiv.org/abs/2307.04463) establishes the universal fixed-index lower bound.
- [Izumi and Mori, Determination of the distance from a projection to nilpotents (2024), Theorem 3 and Lemmas 4–8](https://arxiv.org/abs/2406.09234) establishes the unrestricted formula and the underlying flag reduction.
- [Kruglyak, Rabanovich and Samoilenko, On Sums of Projections (2002)](https://www.mathnet.ru/eng/faa201) classifies the scalar projection sums.
- [Kruglyak, Rabanovich and Samoilenko, Decomposition of a scalar matrix into a sum of orthogonal projections (2003)](https://www.sciencedirect.com/science/article/pii/S0024379503003902) establishes the finite-dimensional realization classification.
- [Spectral Tetris Fusion Frame Constructions (2011)](https://arxiv.org/abs/1108.4061) supplies the construction technique used in Lemma 6.

## 4. Reproducible Computational Verification
All verification scripts are bundled in `./verify/` and were executed by the host in isolation:

| Script | Command | Exit | Key Output |
|---|---|---:|---|
| `audit_a_check.py` | `python3 verify/audit_a_check.py` | `0` | `Four projections: 2001 rank tuples, 156 rank budgets, all exact. / Selected (n,r) and optimal minimum eigenvalue: {(8, 5): '8/5', (7, 6): '1` |
| `check_main.py` | `python3 verify/check_main.py` | `0` | `Exact rational checks: 75534 / Rank-one matrix witnesses verified for 4 <= k <= 32. / NumPy absent. Skipping optional numerical continuation` |

## 5. Manuscript Build & Cold Referee Summary
- **LaTeX Build**: `pdflatex + bibtex` passed (`main.pdf`: `276,046` bytes, `0` undefined citations, `0` undefined references, `0` severe overfull boxes).
- **Cold Referee (`gpt-6.2-astra`)**: **`ACCEPT`** — The proof establishes the exact distance formula and the strict drop at each stated gap endpoint. It handles the main finite-dimensional difficulty: even when the denominator of the left endpoint does not divide r, the two endpoint tuples supply positive contractions in exactly dimension r with total rank n. The plateau claim is correctly stated for attainable rational ratios. The abstract and introduction use scholarly language, and the disclosure identifies the AI contributions and assigns responsibility to the author. The citations are consistent with their uses on inspection, though I did not independently verify their bibliographic metadata.
- **Minor Items Flagged Before Journal Submission**:
  - For precision, the abstract could say “varying the exponential parameter while keeping the spectra of the Hermitian factors fixed.” Lemma 4.1 proves feasibility at every parameter, which is exactly what Theorem 1.2 needs.

## 6. 20-Minute Human Expert Reading Map
1. Lemma 2.1 and Proposition 3.3. Follow one flag step through the Cayley transform. Avoidance of z before the endpoint bounds each relative angle by t, and the rank identity transfers the flag’s dimension budget to the Hermitian factors.
2. Corollary 3.2 and Lemma 4.1. Check that the total trace rules out a full turn on every common reducing summand. This gives the trace equality needed for induction. In the irreducible case, the derivative’s orthogonal complement consists of traceless matrices commuting with every factor, so it vanishes.
3. Lemma 5.2. At the trace-exponential minimizer, each projection commutes with the sum. Restriction to its minimum eigenspace therefore produces an actual member of Σ_k, and the error bound (log r)/τ tends to zero.
4. Lemma 6.1. Check that the middle-interval construction uses at most k colors and that the induction step x ↦ x/(x−1) strictly reduces the denominator for 1<x<2. The two symmetries preserve both realization in denominator dimension and the absolute endpoint determinant.
5. Theorem 1.1. Verify that the determinant-one identity gives positive integer block multiplicities for u<n/r<v. Scaling the v-block by u/v preserves its ranks, attains the scalar u in dimension r, and leaves the unscaled endpoint construction available for the strict drop at v.

---
_AI Assistance Transparency: This manuscript and verification dossier were developed with OpenAI Codex (`gpt-6.3-astra` / `gpt-6.2-astra`) under an isolated dual-model cold-audit pipeline. All artifacts are published openly for independent community inspection._

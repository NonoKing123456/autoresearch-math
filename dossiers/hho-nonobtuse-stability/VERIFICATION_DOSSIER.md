# Verification & Adversarial Audit Dossier
## Hybrid high-order stability on nonobtuse triangles for degrees 0 <= p <= 8

- **Preprint DOI**: https://doi.org/10.5281/zenodo.24519844
- **Calibrated Venue**: `L2` — BIT Numerical Mathematics (Submitted)
- **Audit Coverage**: Independent Code Verification (`PASS`) · **1** Isolated Cold Red-Team(s) · **3** Classical Reduction(s) Explicitly Checked

---

## 1. Strongest Adversarial Objections Tested & Clearances
### Independent Cold Red-Team #1 — Verdict: `PASS` · Confidence: `HIGH`
The continuum claim would fail if the accepted leaves left a gap or if the trial fields changed between vertices of a leaf. Each band is partitioned by a diagonal and then by exact midpoint splits, giving disjoint leaf interiors and coverage of all shared edges. Every band floor lies strictly below its thin ceiling. Each leaf uses one frozen dyadic pair in the metric coordinates of its concavity argument. Both verifiers certify a rational lower form at all three vertices using entrywise error bounds, diagonal padding, and exact fraction-free elimination. The prover reproduced 3,338 leaves and exited successfully. The independent run certified 2,981 leaves and all 16 thin endpoint forms and also exited successfully.

## 2. Classical Reductions & Prior-Art Overlaps Explicitly Ruled Out
- **[CHECKED] The identity C_p = m_p follows in a few lines from CGT's Helmholtz decomposition. For unit q in Q, write q = g + Curl b with g in K. The squared norm of the projection onto K is 1 − ||curl q||²_{H⁻¹}. By adjointness this gives the same squared projection norm from K onto Q. The smallest squared denominator for a unit gradient defect is therefore min_{q in Q, ||q|| = 1} ||curl q||²_{H⁻¹} = m_p⁻². [CGT, Theorem 2.3](https://doi.org/10.1007/s00211-024-01407-w)** (Cold Red-Team #1)
- **[CHECKED] At p = 1, for constant physical load 1, the minimum affine lift has energy |T|³/(3Σℓ_i²). The cubic barycentric trial gives Dirichlet torsional rigidity at least |T|³/(5Σℓ_i²). Dividing gives 5/3, and equality requires the cubic's Laplacian to be constant, which forces an equilateral triangle. The cubic torsion lower bound already appears in the literature. [Ditommaso and Ponzo, 2026](https://doi.org/10.1016/j.ijengsci.2026.104643)** (Cold Red-Team #1)
- **[CHECKED] I found no classical reduction supplying √2 for every nonobtuse shape and degrees 2 through 8. Established polynomial liftings provide stability bounds without the required numerical constant uniformly down to arbitrarily thin triangles. [Costabel and McIntosh](https://arxiv.org/abs/0808.2614)** (Cold Red-Team #1)

## 3. Independent Computational & Symbolic Verification
Independently verified the local stability theorem, including the bound C_p(T) ≤ √2 for every nonobtuse triangle and every degree from 0 through 8. I checked the projection and Piola reductions algebraically, assembled exact rational moments, and certified the matrix signs with integer interval bounds and fraction-free elimination. I regenerated the regular-triangle cover and used concavity in the coordinates (1/c, a/c) to extend the vertex checks to entire cells. Floating-point solves supplied trial coefficients. A preliminary enclosure was too wide to certify one degree-eight cell. Increasing the integer precision by nine bits resolved that cell, and the full rerun passed.

Runnable standalone scripts bundled in [`./verify/`](./verify/):
- `python3 verify/verify.py`

### Claims Independently Checked
- **`PASS`** The degree-zero identity and the sharp degree-one bound C_1(T)^2 ≤ 5/3, with equality exactly for equilateral triangles.
- **`PASS`** The thin-triangle inequality holds for all loads at both metric endpoints in each of the eight degrees. Monotonicity and convexity extend these checks to the full thin region.
- **`PASS`** Every regular-triangle band is covered by certified cells, every accepted cell passes all three exact vertex tests, and each cover overlaps its thin region strictly.

### Recorded Verification Boundaries / Caveats
- The separate HHO eigenvalue corollary was not independently verified against the full hypotheses of the cited CGT theorem and diameter Poincaré result. The supplied proof note was the only research input.
- The author implementation’s leaf counts and rounding bounds were not reproduced. The independent cover supplied its own counts and rounding bounds.

## 4. Independent Referee, Scope & Transparency Notes
- **Venue Calibration Note**: Focused computer-assisted numerical analysis paper. The main theorem proves the √2 bound uniformly over every nondegenerate nonobtuse triangle for 0 ≤ p ≤ 8, including arbitrarily thin triangles. The thin-triangle argument and the certified cover of the remaining shape region supply enough new work for a compact specialist paper. The projection identity follows by a short argument from CGT, and the sharp degree-one bound uses a classical torsion trial. The independent verifier and cold red team passed the local theorem. The independent verification report leaves the eigenvalue corollary outside its audit.

预计 L2（BIT Numerical Mathematics）/ 备选 L2（Electronic Transactions on Numerical Analysis）。ETNA is a credible fallback for a paper centered on reproducible certification. Its adaptive space-time FEM and spectral preconditioning benchmarks have broader algorithmic scope. Its singular-value bounds, quadrature error bounds, and Gauss-type quadrature papers offer closer precedents for a focused computational result with explicit bounds or a reproducible procedure. [Space-time FEM](https://doi.org/10.1553/etna_vol65s387), [spectral preconditioning](https://doi.org/10.1553/etna_vol60s169), [singular-value bounds](https://doi.org/10.1553/etna_vol65s500), [quadrature error bounds](https://doi.org/10.1553/etna_vol65s308), [Gauss-type quadrature](https://doi.org/10.1553/etna_vol61s121).
- **Caveat [MINOR] (`Title and abstract`)**: State the degree cutoff explicitly. The certified result covers every nondegenerate nonobtuse triangle for 0 ≤ p ≤ 8. CGT Conjecture 2.5 quantifies over every nonnegative degree.
- **Caveat [MINOR] (`Projection identity and sharp degree-one estimate`)**: Credit CGT for the Helmholtz argument and the numerical observation C_p = m_p. Present the reverse inequality as a short projection argument and identify the 5/3 estimate as an affine minimum-energy calculation combined with the standard cubic torsion trial.
- **Caveat [MINOR] (`PROOF_NOTE.md §4, fixed-point arithmetic`)**: Make the overflow argument explicit. The signed high digit has magnitude at most 2^17, so the highest convolution group after its 19-bit shift is bounded by 256 × 2^34 × 2^19 = 2^61. The other groups and all partial sums fit in signed 64 bits.

---
_Published openly for peer scrutiny under AutoResearch 2.0 (Yiheng Fang, New York University). All code and audit records are archived alongside the Zenodo preprint._

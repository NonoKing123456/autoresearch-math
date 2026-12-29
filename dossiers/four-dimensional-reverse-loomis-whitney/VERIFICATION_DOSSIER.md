# Verification & Adversarial Audit Dossier
## The sharp reverse Loomis--Whitney bound for four-polytopes with at most six facets

- **Preprint DOI**: https://doi.org/10.5281/zenodo.24596411
- **Calibrated Venue**: `L2` — Proceedings of the American Mathematical Society (Preprint)
- **Audit Coverage**: Independent Code Verification (`PASS`) · **2** Isolated Cold Red-Team(s) · **4** Classical Reduction(s) Explicitly Checked · Mock Referee (`MAJOR_REVISION`)

---

## 1. Strongest Adversarial Objections Tested & Clearances
### Independent Cold Red-Team #1 — Verdict: `PASS` · Confidence: `HIGH`
The supplied project title overstates the proved scope. The proof leaves open whether a seven- through fourteen-facet member of the reduced class has volume greater than 512. The exact computation covers all 684 six-label polynomial cases, including tied magnitudes through zero successive gaps. The singleton-sign argument handles the smaller supports separately. Both verification scripts reproduced the coefficient totals, and 64 exact rational slice volumes agreed with the density formula.

### Independent Cold Red-Team #2 (Cross-Model) — Verdict: `PASS` · Confidence: `HIGH`
The supplied project title claims the sharp constant for all four-dimensional convex bodies. The proof establishes λ(4)≤1/32 and reduces equality to V₄(P)≤512 for every cube-centroid polytope with 7–14 facets. That universal bound remains open. I reproduced the three seven-label determinant tests, but each excludes only one rational array. The six-facet proof passes independently of that open claim.

## 2. Classical Reductions & Prior-Art Overlaps Explicitly Ruled Out
- **[CHECKED] The simplex value follows directly from Cauchy's projection formula and the classical binary determinant bound. For the standard four-simplex T, 6ΠT is the convex hull of the binary cube vertices and their negatives. Multilinearity reduces D(6ΠT) to the largest absolute 4-by-4 binary determinant. The bordered Hadamard bound gives 3, attained by J−I. Since V₄(T)=1/24, F₄(T)=3·24³/6⁴=32. Appendix A then gives the simplex infimum. [Hudelson–Klee–Larman](https://www.sciencedirect.com/science/article/pii/0024379595005412)** (Cold Red-Team #1)
- **[CHECKED] The converse in Appendix D is a short variant of Feng–Hu–Liu–Xu, Proposition 4.1. Their reconstruction for a section S with direction space E gives a polytope Q with ΠQ=P_E[-1/2,1/2]^m and V₄(Q)³V₄(S)≤4⁻⁴. The projections of the four centered binary rows of B lie in ΠQ. Their determinant has magnitude equal to the Jacobian of B restricted to E, which gives F₄(Q)≥256V₄(BS). The six-label cofactor inequality still requires a separate argument. [Feng–Hu–Liu–Xu](https://arxiv.org/pdf/2610.13953)** (Cold Red-Team #1)
- **[CHECKED] The simplex value F₄=32 has a short classical proof. For the standard simplex T, the generators of 6ΠT are the four negative coordinate vectors and the all-ones vector. Its endpoint sums are precisely the binary four-vectors and their negatives. Multilinearity therefore reduces D(6ΠT) to the largest absolute determinant of a binary 4×4 matrix. Bordering gives 16|det U|≤5^(5/2)<64, and J−I attains |det U|=3. Thus F₄(T)=(3/6⁴)/(1/24)³=32. The sharp infimum for Λ still requires the affine limiting argument.** (Cold Red-Team #2)
- **[CHECKED] The same facet-determinant shortcut fails already for six labels. The enumerated profile c=(−1,−1,−1,1,1,1) is realizable. Set h=c. The positive and negative exponential sums are independent Gamma(3,1) variables, so their difference has density 3/16 at zero. Equation (E1) gives 24V₄(BΣ)=6·3/16=9/8, exceeding every individual |cᵢ|=1. I found no short classical deduction of the six-facet bound or its strictness.** (Cold Red-Team #2)

## 3. Independent Computational & Symbolic Verification
Exhaustive enumeration, integer polynomial arithmetic, and exact rational linear algebra. The checker independently derived the density numerator by partial fractions and exact Vandermonde cancellation, then verified the published recurrence and every coefficient case. Nonnegative coefficients certify the inequality over the full ordered-magnitude domain. I reviewed the analytic reductions in the supplied proof text. The verdict covers Theorems 1–3 as stated. Commands below ran from the project run directory.

Runnable standalone scripts bundled in [`./verify/`](./verify/):
- `python3 verify/check_exact.py`
- `python3 verify/check_six.py`

### Claims Independently Checked
- **`PASS`** All six-label cofactor profile counts match Appendix F, and the maximum five-label determinant has magnitude 3.
- **`PASS`** The exponential density numerator satisfies the singleton formulas and every recurrence identity through six nonzero coordinates.
- **`PASS`** Every polynomial in the quantitative six-label bound has nonnegative coefficients after the ordered-magnitude substitution.
- **`PASS`** The equality witness has volume 512, contains the cube, and has the five stated facet centroids. Its binary label determinant is −3, and the simplex projection body gives F₄ = 32.
- **`PASS`** Each of the three displayed projective arrays has a positive-definite G22 block and the stated determinant bound below 1/8100.

### Recorded Verification Boundaries / Caveats
- The cited projection-body and discrete Minkowski results were used as premises. Their source proofs were outside the permitted inputs.
- The volume bound for members of C with 7–14 facets remains open, so the unrestricted value of λ(4) is unresolved. The projective tests cover the three displayed arrays.

## 4. Independent Referee, Scope & Transparency Notes
- **Mock Referee (`MAJOR_REVISION`)**: The paper proves the sharp reverse Loomis–Whitney infimum of 1/32 for four-polytopes with at most six facets, with strict inequality for every six-facet polytope. I checked the full argument in Appendices A–F. The anisotropic limit in Appendix A connects the orthonormal-frame problem to the affine determinant functional. The two-sided variations in Appendices B–C justify the fourteen-facet bound and the facet-centroid condition. The slack map in Appendix D transfers the determinant problem to section-image volume, and the repeated-label argument correctly forces a simplex in the equality case. I reran both exact checkers. They reproduced all 684 polynomial cases, with 920,671 positive coefficients, 222,833 zero coefficients and zero negative coefficients. The proof is complete for Theorems 1–3 as stated. The revision should make the decisive certificate auditable in the article and establish the paper's contribution against the closest prior work.
- **Venue Calibration Note**: A short convex-geometry paper proving the sharp reverse Loomis–Whitney bound of 1/32 for four-polytopes with at most six facets, with strictness for every six-facet polytope. The main new estimate controls the volume of six-coordinate simplex-section images through an exact integer certificate. A separate extremal reduction confines the unrestricted problem to a class with at most fourteen facets. 预计 L2（Proceedings of the American Mathematical Society）/ 备选 L1（Journal of Mathematical Analysis and Applications）
- **Caveat [MINOR] (`PROOF_NOTE.md §6`)**: The phrase 'for all convex bodies' is misplaced after λ(4) ≤ 1/32. This is an upper bound on a global infimum, proved by a sequence of affine images of a simplex.
- **Caveat [MINOR] (`prove_work/check_banked_six.py, final output message`)**: The checker prints “8,008 cofactor profiles.” It enumerates 8,008 six-element subsets, which yield ten profiles up to permutation and overall sign. The table and the arithmetic use the correct counts.

---
_Published openly for peer scrutiny under AutoResearch 2.0 (Yiheng Fang, New York University). All code and audit records are archived alongside the Zenodo preprint._

# Verification & Adversarial Audit Dossier
## Four-dimensional lattice-point bounds for separated moduli and the pairs $(2,3)$ and $(3,5)$

- **Preprint DOI**: https://doi.org/10.5281/zenodo.24596241
- **Calibrated Venue**: `L2` — Proceedings of the American Mathematical Society (Preprint)
- **Audit Coverage**: Independent Code Verification (`PASS`) · **2** Isolated Cold Red-Team(s) · **7** Classical Reduction(s) Explicitly Checked · Mock Referee (`MAJOR_REVISION`)

---

## 1. Strongest Adversarial Objections Tested & Clearances
### Independent Cold Red-Team #1 — Verdict: `PASS` · Confidence: `HIGH`
The finite equivalence gives no exclusion at the first unresolved tuple. At (4,4,4,3), the index-one coordinate box alone contains 191³×143=996,405,553 candidate vertices before pruning. The eight orbit representatives specify the size-193 tests, and every supplied checker leaves their outcome open. The project title can therefore be read as claiming a universal theorem beyond the scope of the proof.

### Independent Cold Red-Team #2 (Cross-Model) — Verdict: `PASS` · Confidence: `HIGH`
The project title promises the universal sharp bound, while the strongest surviving statements are conditional bounds and a finite decision procedure. At the first open tuple, the procedure identifies eight precise questions and answers none of them. I found no fatal or major flaw in the narrower theorems, but the parity branch and both planar grid exclusions have short reductions that materially narrow the novelty claim.

## 2. Classical Reductions & Prior-Art Overlaps Explicitly Ruled Out
- **[CHECKED] The divisibility branch is a direct specialization of Malikiosis. Set d=4 and n_i=q_i in Corollary 4.1.1. The only required divisibility is q_4∣q_3, and the conclusion is exactly # (K∩Λ)≤∏q_i. [Malikiosis, Corollary 4.1.1](https://arxiv.org/html/1001.3729v1#S4.SS1)** (Cold Red-Team #1)
- **[CHECKED] The projection branch is a short reduction to the classical rank-three bound. Project along the primitive first minimum vector. A projected difference a·x̄ outside the projected flag lifts to a point of B. Interpolating with the segment [−β_1v_1,β_1v_1] gives a lift interval of length b=2aβ_1/(2β_1+a) over b·x̄. Rounding along the primitive direction forces b≤β_i, hence a≤C_i. When C_i<q_i for i=2,3,4, the projected moduli are at most q_2,q_3,q_4. Apply the rank-three bound and multiply by the cap of q_1 points per fibre. [Malikiosis, rank-three case](https://arxiv.org/html/1001.3729v1#S3.SS2)** (Cold Red-Team #1)
- **[CHECKED] The lattice-hull reduction and the normalized cross-polytope types have classical precedents. The five-vertex witness uses the standard fact that a basic feasible solution of six equality constraints has at most six positive variables, one of which is the positive ray parameter. The finite reduction's substantive input is the cutoff that bounds q_1 and q_2 at each fixed q_4 cap. [Bey et al., lattice-hull reduction](https://arxiv.org/html/1006.5574v2#S1) [Mordell, cross-polytope classification](https://doi.org/10.4153/CJM-1960-025-4)** (Cold Red-Team #1)
- **[CHECKED] The entire (r,s)=(2,3) branch has a short proof. With at most two sections, Malikiosis’s Lemma 2.3 separates them modulo 3. Otherwise let t be the largest number of parities occupied by one section. If t≥6, the other sections each occupy one parity and are singletons by convexity. Lemma 2.4 moves those singletons into distinct classes modulo 3 missing the large section. If t≤5, select the least point of each class modulo 3. Within a parity their normalized differences are distinct modulo 2. Three such representatives force four occupied parities by taking midpoints, and five force all eight because a five-element subset of F₂³ sums with itself to F₂³. Thus sections using at most three parities contribute at most two representatives per parity, and the others at most four. With at least three sections, at most one uses four or more parities. The total is at most 16 if none does, and otherwise at most 4t+2(8−t)≤26. This recovers the group budget of 27 without the maximal lattice-free set argument. [Malikiosis, Lemmas 2.3–2.4](https://arxiv.org/html/1001.3729v1#S2)** (Cold Red-Team #2)
- **[CHECKED] Both grid searches in FIFTH_MODULUS.md §3 can be removed. For modulus five, a doubled class produces a full residue line. Two doubled classes producing the same residue line lie on the same real lattice line: each realizing progression meets the other class, whose fibre is collinear, giving two distinct common points. All selected representatives on that real line lie among its first five lattice points, so at most two parities of position modulo three repeat there. The five-point support contains only two full residue lines. Hence at most four classes double and N₅≤5+4=9.** (Cold Red-Team #2)
- **[CHECKED] For modulus four, use Xue’s residue-preserving reduction and 6-by-6 box in the generated rank-two lattice. Seven representatives on the five-point support force two doubled classes. Their length-three segments have distinct residue lines, since among four consecutive lattice points only one class modulo three repeats. Their primitive directions have coordinates in {−1,0,1}, so their absolute determinant is one or two. Determinant two forces all nine classes by Xue’s Lemma 4.2. For determinant one, injectivity modulo four forces the segments to meet at a lattice point w. Orient their steps u,v so that w+2u and w+2v lie on the respective segments. Their midpoint w+u+v occupies neither residue line, a contradiction. Thus N₄≤6. The remaining three-dimensional family argument at (3,5) still does substantive work. [Xue, Lemmas 3.1–3.2 and 4.2–4.3](https://arxiv.org/html/2610.39026v1)** (Cold Red-Team #2)
- **[CHECKED] Corollary 1’s divisibility branch is exactly Malikiosis’s Corollary 4.1.1 with n_i=q_i. Corollary 2 follows by applying Xue on each rank-two level and summing D_s≤(s/r)²D_r. The six normalized lattice types in Theorem 3 are Mordell’s equation (4). The part requiring a separate proof is that a cap on q₄ alone bounds the other moduli of a counterexample. [Malikiosis](https://arxiv.org/html/1001.3729v1#S4.SS1) [Xue](https://arxiv.org/html/2610.39026v1#S1) [Mordell](https://doi.org/10.4153/CJM-1960-025-4)** (Cold Red-Team #2)

## 3. Independent Computational & Symbolic Verification
I re-derived the finite certificates from the stated definitions using exact integers, Fraction arithmetic, and exhaustive enumeration. The checker builds affine planes from linear congruences, enumerates cyclic subgroups directly, and computes lattice hull closure with integer determinants. A separate signed-barycentric argument proves the five-vertex detection criterion in Theorem 3. This verdict covers the conditional results and the finite reduction. The residual hypergraph exclusions, including the eight size-193 searches, remain open.

Runnable standalone scripts bundled in [`./verify/`](./verify/):
- `python3 verify/check_moduli.py`
- `python3 verify/check_profiles.py`
- `python3 verify/check_residue_patterns.py`
- `python3 verify/verify.py`
- `python3 verify/verify_cutoffs.py`
- `python3 verify/verify_lattice_product.py`
- `python3 verify/verify_profiles.py`
- `python3 verify/verify_reduction.py`
- `python3 verify/verify_residue_geometry.py`

### Claims Independently Checked
- **`PASS`** The eight cutoff rows, their rounding witnesses, and the count of remaining modulus pairs at (r,s)=(3,4) are correct.
- **`PASS`** The normalized generator table is complete through order 24, and the eight stated representatives cover the first tuple.
- **`PASS`** The parity and joint residue budgets, all 82 tetrahedron complement patterns, and both planar grid exclusions hold over their full stated ranges.
- **`PASS`** The six footprint tables and the four- and five-level profile budgets reproduce the claimed maxima.
- **`PASS`** Exact small-grid tests agree with the simplex-edge criterion, and the five-vertex witness, stronger pruning example, and supplementary rational-body counts check out.

### Recorded Verification Boundaries / Caveats
- The cited results of Xue, Malikiosis, White, Averkov, and Minkowski were used in the forms stated in the supplied proof text. Their original sources and proofs were outside the permitted inputs.

## 4. Independent Referee, Scope & Transparency Notes
- **Mock Referee (`MAJOR_REVISION`)**: The proof establishes the sharp product bound in several four-dimensional regimes, including q₃ ≥ 2q₄, q₄ ≤ 2, and (q₄,q₃) = (3,5) with q₁ and q₂ unrestricted. I found no substantive gap in the conditional theorems or the fixed-cap equivalence. In particular, the height lift supplies the exclusion on full real differences required by the (3,5) family lemma, and equation (2) converts its 125-class bound into the claimed lattice-point bound using monotonicity only in ranks one and two. In Theorem 3, the maximal-ray argument gives a five-vertex witness, and compact thickening preserves the finitely many forbidden-difference tests needed for the converse. I reran the three proof checkers and the independent verifier. All reproduced their stated results. The restriction to specified regimes and the organization of the proof require major revision before publication.
- **Venue Calibration Note**: A short geometry-of-numbers paper on sharp bounds in specified four-dimensional regimes. The strongest material is the separation argument for q₃ > 2q₄ and the rank-three section-family estimate for (q₄,q₃) = (3,5), with q₁ and q₂ unrestricted in both. The fixed-cap finite reduction is secondary. 预计 L2（Proceedings of the American Mathematical Society）/ 备选 L2（European Journal of Combinatorics）.
- **Caveat [MINOR] (`PROOF_NOTE.md, Corollary 1, box precedent`)**: The cited theorem of Chao Wang treats origin-centered boxes. An integral box of the form ∏[0,b_i] can have a half-integral center, so translating it to the origin does not preserve the standard lattice. The note's direct count proves the asserted equality regardless. Bey, Henk, Henze and Linke also cover these integral boxes through their lattice-parallelepiped theorem. [Wang, Theorem 3](https://arxiv.org/html/2603.00007v2#S3) [Bey et al., Theorem 1.2](https://arxiv.org/html/1006.5574v2#S1)
- **Caveat [MINOR] (`PROOF_NOTE.md, coordinate-box equality example after Corollary 1`)**: Wang’s Theorem 3 treats boxes centered at the origin in the standard lattice. Translating [0,b_i] to its center can change the lattice count when b_i is odd. The note’s direct count is correct. Tointon explicitly records equality for the exact family ∏[0,a_i], including positive nonintegral side lengths. [Wang, Theorem 3](https://arxiv.org/html/2603.00007v2#S3) [Tointon, following Conjecture 1.1](https://arxiv.org/pdf/2303.07384)

---
_Published openly for peer scrutiny under AutoResearch 2.0 (Yiheng Fang, New York University). All code and audit records are archived alongside the Zenodo preprint._

# Verification & Adversarial Audit Dossier
## The dimension dependence of Koldobsky's central lattice slicing inequality

- **Preprint DOI**: https://doi.org/10.5281/zenodo.24596275
- **Calibrated Venue**: `L2` — Proceedings of the American Mathematical Society (Preprint)
- **Audit Coverage**: Independent Code Verification (`PASS`) · **2** Isolated Cold Red-Team(s) · **8** Classical Reduction(s) Explicitly Checked · Mock Referee (`MINOR_REVISION`)

---

## 1. Strongest Adversarial Objections Tested & Clearances
### Independent Cold Red-Team #1 — Verdict: `PASS` · Confidence: `HIGH`
A referee can recover the unrestricted linear bound from Regev, classical flatness and the published counting estimates using one short argument that the minimum-width central section retains at least half the ambient lattice width. The theorem survives that reduction, but a claim of a new covering or counting method would exceed the contribution.

### Independent Cold Red-Team #2 (Cross-Model) — Verdict: `PASS` · Confidence: `HIGH`
The limitation is proof novelty. Once Regev handles v≤4ⁿ, the remaining volume scale absorbs the exponential parity loss whenever the width is polynomial. Above that width, classical flatness and the published counting estimates suffice after one dual rounding argument. This gives a short derivation of the unrestricted linear bound. I found neither a mathematical counterexample nor direct prior coverage that would justify KILL.

## 2. Classical Reductions & Prior-Art Overlaps Explicitly Ruled Out
- **[CHECKED] The full linear upper bound has a short reduction from published results. Put v=|K|^(1/n), choose a primitive minimum-width normal y, and write w=2h_K(y), H=y⊥, and S=K∩H. Extend each nonzero section-dual functional by Hahn–Banach and round its value on a lattice vector b with y·b=1. The resulting ambient dual vector has support at most the section support plus w/4, so the section width is at least w/2. The classical Kannan–Lovász bound μw≤A m² in dimension m then gives covering radii at most 1/n for K and S whenever w≥2An³. The published count-volume sandwich, Brunn concavity and det(Zⁿ∩H)=‖y‖ give G(K)/G(S)≤e²w=O(nv), using Freyer–Henk's width estimate. If w<2An³ and v>4ⁿ, layer counting and the published parity inequality give G(K)/G(S)≤2^(n−1)(w+1)=O(n4ⁿ)=O(nv). If v≤4ⁿ, Regev's theorem gives O(nv) because v^(1/(n−1))≤16 and nv≥2. This route eliminates the covering induction. [Kannan–Lovász](https://annals.math.princeton.edu/1988/128-3/p06), [Freyer–Henk, parity inequality](https://link.springer.com/article/10.1007/s00454-021-00310-7), [Freyer–Henk, width and counting estimates](https://arxiv.org/html/2303.15976v2), [Regev](https://arxiv.org/html/1608.04945#S3).** (Cold Red-Team #1)
- **[CHECKED] The upper bound has a six-step reduction from published estimates. Write v=|K|^(1/n), choose a primitive minimum-width normal y, put w=2h_K(y), S=K∩y⊥, Λ=Zⁿ∩y⊥, and R=G(K)/G_Λ(S).** (Cold Red-Team #2)
- **[CHECKED] 1. The spanning cross-polytope gives nv≥2. For v≤4ⁿ, Regev gives a central section with ratio at most max{1,c⁻¹nv·v^(1/(n−1))}=O(nv), since the extra factor is at most 16. Regev's proof explicitly produces a nonzero dual vector. [Regev, Theorem 3.1](https://arxiv.org/pdf/1608.04945v1)** (Cold Red-Team #2)
- **[CHECKED] 2. Assume v>4ⁿ. There are at most w+1 integer layers. The discrete Brunn bound gives R≤(w+1)2^(n−1). Thus w≤A n³ already gives R=O(nv) for any fixed absolute A, since n²/2ⁿ is bounded. [Freyer–Henk, Lemma 1.3](https://doi.org/10.1007/s00454-021-00310-7)** (Cold Red-Team #2)
- **[CHECKED] 3. For nonzero u∈Λ*, extend u by Hahn–Banach with support norm h_S(u). Choose b∈Zⁿ with y·b=1 and round the extension's value on b to an integer by adding at most half a copy of y. The resulting nonzero integral covector has support at most h_S(u)+w/4 and at least w/2. Hence w_Λ(S)≥w/2.** (Cold Red-Team #2)
- **[CHECKED] 4. Classical flatness gives μ(B)w(B)≤C m² in dimension m for each body's own lattice and covering radius μ. If w>A n³ with A≥2C, both μ(K) and μ_Λ(S) are at most 1/n. This replaces the entire covering induction. [Kannan–Lovász](https://annals.math.princeton.edu/1988/128-3/p06)** (Cold Red-Team #2)
- **[CHECKED] 5. The covering-radius count bounds give R≤e²|K|det(Λ)/|S|. Brunn's principle gives |K|≤w|S|/‖y‖₂, and primitivity gives det(Λ)=‖y‖₂. Thus R≤e²w. [Freyer–Henk, equations (2.8) and (4.1)](https://arxiv.org/html/2303.15976v2)** (Cold Red-Team #2)
- **[CHECKED] 6. Freyer–Henk's Lemma 3.2 at m=1 gives w≤(8/π)(n!)^(1/n)v=O(nv). The known coordinate cross-polytope supplies the matching lower order and the stated n/(2e) constant. [Freyer–Henk, Lemma 3.2 and the example following Corollary 1.2](https://arxiv.org/html/2303.15976v2)** (Cold Red-Team #2)

## 3. Independent Computational & Symbolic Verification
Independent analytic verification for every n ≥ 2, supplemented by exhaustive integer and Fraction arithmetic. The analytic audit in verify/ANALYTIC_AUDIT.md rederives the width and covering arguments, obtains both upper-bound inputs from standard convex geometry inequalities, and verifies all three regimes and the lower bound. The planar checker finds normals by searching their integer coordinates and computes sections by clipping polygon edges.

Runnable standalone scripts bundled in [`./verify/`](./verify/):
- `python3 verify/check_exact.py`

### Claims Independently Checked
- **`PASS`** Reproduce the complete planar appendix and verify scaled planar count bounds and cross-polytope lower witnesses.

### Recorded Verification Boundaries / Caveats
- The all-dimension argument uses standard results, including Brunn–Minkowski, Hahn–Banach, and Kuperberg’s volume-product inequality. Their proofs were outside the audit.
- The original publication texts were outside the permitted inputs. The statements needed for the theorem were independently derived from standard results.

## 4. Independent Referee, Scope & Transparency Notes
- **Mock Referee (`MINOR_REVISION`)**: Theorem 1 correctly proves that the optimal constant in Koldobsky’s central lattice slicing inequality grows linearly with dimension for origin-symmetric convex bodies whose lattice points span the ambient space. In Step 1, primitivity gives the lattice splitting and section covolume. The support-preserving lift and rounding then show that the minimum-width central section retains at least half the ambient lattice width. The covering induction gives the stated factor in every dimension. In Step 3, the parity injection applies in each occupied layer, and the translation-equivariant fundamental cells justify both count–volume bounds. Brunn concavity and the covolume identity then give the large-width ratio bound. In Step 4, I checked the nonzero normal and volume exponent in Regev’s theorem, the identification of width with the polar first minimum, both threshold equalities, and the cross-polytope lower bound. The argument covers n = 2 and requires no computation. I also reproduced the independent exact checks. The revisions concern attribution and exposition.
- **Venue Calibration Note**: A short geometry-of-numbers paper establishing d_n = Θ(n) in every dimension for origin-symmetric convex bodies whose lattice points span the ambient space. The result closes the gap between the known cross-polytope lower bound and Freyer–Henk’s published O(n³ log² n) upper bound. The main proof step is that a minimum-width central section retains at least half the ambient lattice width. This lets the proof use classical covering and counting estimates where Regev’s bound alone loses linear dependence. [Freyer–Henk, Corollary 1.2](https://arxiv.org/html/2303.15976v2), [Regev, Theorem 3.1](https://arxiv.org/html/1608.04945#S3), [Alexander–Henk–Zvavitch](https://doi.org/10.1007/s11856-017-1589-5)
- **Caveat [MINOR] (`prove_work/check_planar.py`)**: Python optimization disables every assertion while leaving the PASS message in place. Both scripts passed under ordinary Python. The planar checks used exact integer and rational arithmetic across 62 bodies, 280 signed minimizing normals, and 40,320 rounding samples. The independent script also passed 560 scaled planar cases and the cross-polytope checks in dimensions 2–8. The theorem has an analytic proof.
- **Caveat [MINOR] (`prove_work/check_planar.py`)**: The script prints PASS when run with python -O, which disables its mathematical assertions. The documented invocation runs the assertions. Both supplied scripts passed independently with assertions enabled. This affects the reliability of the printed status under optimization only.

---
_Published openly for peer scrutiny under AutoResearch 2.0 (Yiheng Fang, New York University). All code and audit records are archived alongside the Zenodo preprint._

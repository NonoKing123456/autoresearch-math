# Verification & Adversarial Audit Dossier
## Uniform first-order energy convergence for Poisson $P_1$ elements on long, balanced interior cap paths

- **Preprint DOI**: https://doi.org/10.5281/zenodo.24596296
- **Calibrated Venue**: `L2` — Electronic Transactions on Numerical Analysis (Preprint)
- **Audit Coverage**: Independent Code Verification (`PASS`) · **2** Isolated Cold Red-Team(s) · **5** Classical Reduction(s) Explicitly Checked · Mock Referee (`MAJOR_REVISION`)

---

## 1. Strongest Adversarial Objections Tested & Clearances
### Independent Cold Red-Team #1 — Verdict: `PASS` · Confidence: `HIGH`
Theorem 2 provides no first-order criterion from the free patch tests alone. At r_g = O(h) the patch bound is automatic, while the repaired single-cap family has E = O(h) and Γ_g/h⁴ diverging even for the prescribed minimizing fits. The balanced equivalence therefore leaves the unrestricted high-contrast implication open.

### Independent Cold Red-Team #2 (Cross-Model) — Verdict: `PASS` · Confidence: `HIGH`
The vulnerable step is the sum over paths meeting one square. Summing a separate trace-error budget for each path would introduce an uncontrolled multiplicity factor. The proof avoids that loss: every path uses the same isotropic patch fit with E_P ≤ C√(1+K)h. Taking τ = Dh absorbs the E_P/τ term separately in each path inequality. What remains is H_b⁻¹ ≤ C E_b², where E_b uses only that path’s assigned cap interiors. Those interiors are disjoint even when trace squares overlap. Balance then gives mass_b(Q) ≤ C_{B,D}τ²/H_b, and summing yields M_h ≤ C_{B,K}h⁴. This step survives the objection, and I found no classical theorem giving it directly under the stated hypotheses.

## 2. Classical Reductions & Prior-Art Overlaps Explicitly Ruled Out
- **[CHECKED] Theorem 1's mass-to-energy implication follows from classical circumradius interpolation and smoothing. Smooth at scale h with the trace-preserving interior cutoff. On each enlarged grid square Q+, the squared Hessian supremum is bounded by C h⁻² times the squared local L² Hessian norm. The cap geometry gives |T_j|R_T² ≤ l_jw_j. Apply the elementwise estimate, sum the cap masses by square using bounded overlap, and use R_T ≤ Mh on the background. This gives E ≤ C[(1+M)h + √M_h/h]. [Kobayashi–Tsuchiya, Corollary 2](https://arxiv.org/pdf/1308.2113#page=4)** (Cold Red-Team #1)
- **[CHECKED] The disk corollary follows by taking the affine polynomial with the mean value and mean gradient on the buffer disk, applying Poincaré twice, and cutting off the replacement. This makes the exceptional interpolation error zero and leaves a broken Hessian bounded in L² for circumradius interpolation on the background. The same affine-repair mechanism appears in the local-damage literature. [Duprez–Lleras–Lozinski, Lemma 2.3 and Theorem 2.2](https://www.numdam.org/articles/10.1051/m2an/2019023/)** (Cold Red-Team #1)
- **[CHECKED] No direct classical reduction was found for the weighted converse. Its distinguishing step is to absorb the cutoff-adjoint error using a single patch fit, sum reciprocal-weight costs over disjoint cap interiors, and convert to direct local mass through interval balance.** (Cold Red-Team #1)
- **[CHECKED] The mass-to-energy implication has a short classical proof. The side-length formula gives l_j w_j/8 ≤ |T_j|R_T² ≤ l_j w_j. Smooth u at scale h on the interior paths, preserving its trace, at an energy cost of Ch‖D²u‖₂. On caps assigned to a square Q, the squared Hessian supremum is at most Ch⁻²‖D²u‖²_{L²(Q⁺)}. Circumradius interpolation and bounded overlap then give squared cap error at most C M_h h⁻²‖D²u‖₂². The background contributes at most CM²h²‖D²u‖₂². This proves E ≤ C(h + √M_h/h) without balance. [Kobayashi–Tsuchiya, Corollary 2](https://arxiv.org/pdf/1308.2113#page=4)** (Cold Red-Team #2)
- **[CHECKED] The necessary free-patch bound follows by cutting off a quadratic, restricting its global best fit and dropping the nonnegative within-triangle variance. The disk corollary also has a short proof: subtract the affine polynomial with matching mean and mean gradient on each buffer disk, apply Poincaré twice, cut off the residual, and interpolate on the background. Neither argument supplies the converse in Theorem 1.** (Cold Red-Team #2)

## 3. Independent Computational & Symbolic Verification
Used exact rational arithmetic, exact sign tests in Q(sqrt(2)), exhaustive fixture enumeration, and polynomial coefficient identities on whole knot intervals. Computed free-patch scores independently by weighted orthogonal projection of the nodal hat gradients. The independent analytic audit covers the arbitrary-mesh and limiting arguments for both theorems and the stated counterexamples. [Analytic audit](/D:/WorkSpace/Research/verify/GATE2A_20270118_ANALYTIC_AUDIT.md)

Runnable standalone scripts bundled in [`./verify/`](./verify/):
- `python3 verify/check_meshes.py`
- `python3 verify/check_patches.py`
- `python3 verify/check_paths.py`
- `python3 verify/check_splines.py`
- `python3 verify/exact_common.py`
- `python3 verify/gate2a_20270118_independent.py`
- `python3 verify/independent_gate2a.py`
- `python3 verify/mesh_checks.py`
- `python3 verify/path_checks.py`
- `python3 verify/run_verification.py`
- `python3 verify/spline_checks.py`
- `python3 verify/verify_exact.py`

### Claims Independently Checked
- **`PASS`** The cap forcing inequality, reciprocal-weight identity, secant adjoint, affine segment mass, and interval-balance checks agree with the definitions.
- **`PASS`** The free-patch Gram tests reproduce the rational scores and exhaustively verify admissibility, triangle selection, and thresholds for the square fixture in both windings.
- **`PASS`** The spline reproduction, Hessian cancellation, and product-rule identities hold on whole knot intervals. Both local-scale fixtures satisfy the support, stencil, and clearance conditions.
- **`PASS`** The boundary-band and single-cap mesh fixtures satisfy the exact geometry checks. The transfer-score projection constant and supplementary spline cancellations agree with the stated values.

### Recorded Verification Boundaries / Caveats
- The audit used the cited circumradius interpolation inequality and Sobolev extension, density, embedding, and trace results as stated in the permitted proof text. Those external results were not independently re-proved.

## 4. Independent Referee, Scope & Transparency Notes
- **Mock Referee (`MAJOR_REVISION`)**: I find the balanced interior cap-path equivalence correct under its stated hypotheses. The decisive step in Appendix B is to use one isotropic quadratic fit for all paths contributing to a grid square. Fixing the patch constant before choosing the window size makes the trace term absorbable on each path. The remaining energy terms sum over disjoint cap interiors, and interval balance converts the reciprocal-weight estimate into the direct mass bound. I also checked the spline Hessian cancellation, the bounded-overlap assembly in Theorem 2, and the boundary-band lower bound. The independent exact checker passed on rerun. The principal reason for major revision is that the paper has yet to demonstrate how the weighted converse changes the classification of a concrete balanced mesh family beyond the straight-band case.
- **Venue Calibration Note**: Focused full-length finite-element convergence paper. Its main contribution is the weighted converse that characterizes uniform first-order energy convergence on long, balanced interior cap paths. A single localized quadratic fit controls the reciprocal-weight cost across several paths, and interval balance converts that estimate into a necessary local mass bound. The boundary example explains the role of interior clearance. 预计 L2（Electronic Transactions on Numerical Analysis）/ 备选 L2（BIT Numerical Mathematics）
- **Caveat [MINOR] (`prove_work/SPLINE_PATCH_GLUE.md, §4, active-center justification`)**: Distance less than r/2 from the group does not establish that a mode is active. The chosen 11 mode is active because the rescaled base midpoint lies in [1,2) × [2,3), inside its [0,3] × [0,5] support rectangle. The lower bound for the transfer score survives this correction.
- **Caveat [MINOR] (`prove_work/PROOF_DETAILS.md, Appendix A, final paragraph under “Boundary triangles in Corollary 2”`)**: The bound for the squared Hessian supremum is missing a square on the local L² norm. Cauchy–Schwarz gives sup |D²(ρ_h*uᵒ)|² ≤ C h⁻² ‖D²uᵒ‖²_{L²} on the indicated enlarged square. The printed inequality fails under scalar multiplication of u. The subsequent sum uses the correct power. This paragraph concerns an earlier corollary and neither current theorem depends on it.

---
_Published openly for peer scrutiny under AutoResearch 2.0 (Yiheng Fang, New York University). All code and audit records are archived alongside the Zenodo preprint._

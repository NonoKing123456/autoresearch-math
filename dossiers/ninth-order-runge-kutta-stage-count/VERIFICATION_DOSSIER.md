# Verification & Adversarial Audit Dossier
## Defect-space restrictions for twelve-stage explicit Runge--Kutta methods of order nine

- **Preprint DOI**: https://doi.org/10.5281/zenodo.24596457
- **Calibrated Venue**: `L2` — Electronic Transactions on Numerical Analysis (Preprint)
- **Audit Coverage**: Independent Code Verification (`PASS`) · **2** Isolated Cold Red-Team(s) · **6** Classical Reduction(s) Explicitly Checked · Mock Referee (`MAJOR_REVISION`)

---

## 1. Strongest Adversarial Objections Tested & Clearances
### Independent Cold Red-Team #1 — Verdict: `PASS` · Confidence: `HIGH`
The pass applies to the conditional Theorems 1–4 in PROOF_NOTE.md. The project title promises the exact minimum, while the established bounds remain 12 ≤ s_min(9) ≤ 15. Twelve-stage feasibility is unresolved, and the thirteen-stage certificate leaves 400 exact equalities unproved.

### Independent Cold Red-Team #2 (Cross-Model) — Verdict: `PASS` · Confidence: `HIGH`
The project title promises the minimum stage count. Every twelve-stage structural conclusion is compatible both with existence and with nonexistence of a twelve-stage method. The thirteen-stage certificate also leaves 400 exact equations unresolved. The proof note’s narrower title accurately states what survived the audit.

## 2. Classical Reductions & Prior-Art Overlaps Explicitly Ruled Out
- **[CHECKED] The bound s ≥ 12 is classical. Let p ≥ 9 be the tableau's exact order, which is finite by the scalar test equation. If s ≤ 11, append zero rows and zero weights to reach p+2 stages without changing the map. Butcher's barrier excludes that tableau. Stepanov's 15-stage order-ten construction supplies the upper bound immediately. [Butcher's barrier](https://doi.org/10.1007/BF01935372), [Stepanov, §5](https://doi.org/10.1553/etna_vol63s609)** (Cold Red-Team #1)
- **[CHECKED] The weight-sign bound follows from standard inertia. Evaluations of quartics give a positive five-dimensional space. W_4 is totally isotropic in its orthogonal complement, so each sign index of that complement is at least dim W_4. Restriction loses at most z dimensions, and strict growth gives dim D_4 ≥ 3. This yields the two stated sign bounds.** (Cold Red-Team #1)
- **[CHECKED] The five-node quadrature rule containing zero is the classical left Gauss–Radau rule. Exactness makes its monic nonzero-node polynomial orthogonal to cubics with weight t on [0,1]. The new claims that use this rule depend on the stage restrictions and the exact exclusions.** (Cold Red-Team #1)
- **[CHECKED] The stage-count interval follows directly from published results. If a method of finite order p ≥ 9 had s ≤ 11 stages, appending zero rows and weights would give an order-p method with p+2 stages, contradicting Butcher. Stepanov’s exact fifteen-stage method has order ten and therefore order at least nine. Together these give 12 ≤ s_min(9) ≤ 15. [Butcher’s barrier](https://link.springer.com/article/10.1007/BF01935372) · [Stepanov, §5, equation (5.10)](https://etna.ricam.oeaw.ac.at/vol.63.2025/pp609-626.dir/pp609-626.pdf)** (Cold Red-Team #2)
- **[CHECKED] Theorem 4(1) has a shorter proof by inertia. Put v=Aτ. On the constant defect group S, its indicator is a degree-two defect, so the weighted sums of 1, v and v² on S vanish. On B, the resulting moment identities make span(v,cv) totally isotropic and orthogonal to polynomial evaluations of degree at most four. The first nonzero quadrature row gives v|B ≠ 0. Its moments through degree five and distinctness on B force at least seven support nodes, so v and cv are independent. The polynomial space is positive definite of dimension five. Its orthogonal complement must have dimension at least four to contain an isotropic plane. Hence |B| ≥ 9, and cancellation on S gives 2 ≤ |S| ≤ 3.** (Cold Red-Team #2)
- **[CHECKED] The filtration, its degree-two generator and its closure operations are Khashin’s. The weight-sign bound follows from strict growth by applying inertia to W₄ in the orthogonal complement of the five-dimensional polynomial space. I found no comparable short reduction of the two-defect-node exclusion or the distinct-node rank-two exclusion. [Khashin, Definitions 4.1–4.3 and Corollary 5.5](https://math.ivanovo.ac.ru/dalgebra/Khashin/articles/2012_09_Butcher_algebras_prelim.pdf)** (Cold Red-Team #2)

## 3. Independent Computational & Symbolic Verification
All computational claims used by Theorems 1–4 passed. The checker reconstructed the quadrature polynomial from its moment equations, isolated its roots by rational bisection, and exhaustively tested the stated cases with Fraction interval arithmetic. It derived the support equations by integrating monomials and verified the quadratic exclusion over Q[x] using a degree-one subresultant in place of the proof's cofactor construction.

Runnable standalone scripts bundled in [`./verify/`](./verify/):
- `python3 verify/check_exclusions.py`
- `python3 verify/verify_claims.py`

### Claims Independently Checked
- **`PASS`** The quadrature polynomial satisfies the four orthogonality equations, its four stated intervals isolate all roots, and both four-stage support inequalities hold for all 24 assignments.
- **`PASS`** The linear and quadratic polynomial systems in the four-stage support argument admit no solution with the required nonzero J0.
- **`PASS`** All 12 ordered pairs of distinct quartic roots satisfy the scaled-root inequality, and no pair has ratio 3/2.
- **`PASS`** The cardinal-integral difference exceeds 10^-9 in magnitude for each of the 12 choices.

### Recorded Verification Boundaries / Caveats
- The cited rooted-tree order criterion and Butcher stage barrier were taken as premises. The analytic proof was reviewed in prose without formalizing it.
- The proof note leaves the exact minimum stage count open. Its separate 15-stage upper bound and subsystem certificate were outside the computational dependencies of Theorems 1–4.

## 4. Independent Referee, Scope & Transparency Notes
- **Mock Referee (`MAJOR_REVISION`)**: The paper proves necessary conditions for real twelve-stage explicit Runge–Kutta tableaux of classical order at least nine. Its strongest results are the bound of two weighted defect abscissae, the opposite-weight pair structure when both abscissae occur, and the exclusion of degree-three weighted defect rank two when the weighted abscissae are distinct. The revised title accurately describes these results. I checked the proof note and its appendices and found no substantive gap in Theorems 1–4. The signed dimension bound reserves a five-dimensional positive polynomial subspace before bounding the isotropic defect space. The adjoint exclusions use strict triangularity and the nonzero final weight to obtain the terminal condition, then force a contradiction with the first quadrature moment. Both the author checker and the independent checker passed under `python -OB`, including the rational interval tests and the polynomial elimination over the rationals. Twelve-stage feasibility remains open.
- **Venue Calibration Note**: A full-length specialist paper on necessary conditions for real twelve-stage explicit Runge–Kutta tableaux of classical order at least nine. Its main contributions are the two-node cap for weighted second-order defects, the structure forced when both nodes occur, and complementary rank restrictions. The signed moment, adjoint, and exact exclusion arguments warrant a full paper. The venue ratings assume the restriction-based title and framing.
- **Caveat [MINOR] (`prove_work/certify_subsystem.py, prove_work/verify_row_elimination.py, and prove_work/verify_tableau.py`)**: These auxiliary scripts use Python assertions for essential checks. Python optimization can remove those checks while leaving success messages reachable. All three passed with assertions enabled. The standalone checker for Theorems 1–4 also passed under python -OB, and both independent exclusion checkers reproduced its exact arithmetic results.
- **Caveat [MINOR] (`prove_work/certify_subsystem.py, main(), especially line 154`)**: Python optimization removes the assertions that enforce the thirteen-stage certificate. I substituted the zero matrix for the approximate inverse in memory. With assertions enabled, the checker rejected it. With -O, it exited successfully and printed the certification message even though the derivative norm was exactly 1, violating the required bound of 1/4. The unmodified computation passed with assertions enabled. This issue is confined to the auxiliary certificate.

---
_Published openly for peer scrutiny under AutoResearch 2.0 (Yiheng Fang, New York University). All code and audit records are archived alongside the Zenodo preprint._

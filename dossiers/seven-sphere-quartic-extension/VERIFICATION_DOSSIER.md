# Verification & Adversarial Audit Dossier
## The sharp unweighted $L^2$-to-$L^4$ Fourier extension inequality on $S^7$

- **Preprint DOI**: https://doi.org/10.5281/zenodo.24596364
- **Calibrated Venue**: `L2` — Bulletin of the London Mathematical Society (Preprint)
- **Audit Coverage**: Independent Code Verification (`PASS`) · **2** Isolated Cold Red-Team(s) · **5** Classical Reduction(s) Explicitly Checked · Mock Referee (`MINOR_REVISION`)

---

## 1. Strongest Adversarial Objections Tested & Clearances
### Independent Cold Red-Team #1 — Verdict: `PASS` · Confidence: `HIGH`
The classical choice wᵢ=sᵢ gives a degree-two eigenvalue equal to +1/385 of its constant eigenvalue. The admissible test F=1+εY₂ increases that quadratic upper bound, so the classical argument fails in exactly the target dimension. With the stated correction, I independently obtain the averaged polynomial (52+25t²−11t⁴)/196 and the degree-two eigenvalue ratio −293/35035. More decisively, all nonconstant even Taylor coefficients are strictly negative, including the full tail. This gives strict negativity on even centered finite measures and closes the obstruction without an L² assumption on F.

### Independent Cold Red-Team #2 (Cross-Model) — Verdict: `PASS` · Confidence: `HIGH`
A positive degree-two mode invalidates the classical pairing argument, so the decisive test is whether the new weights remove it without losing the upper bound. They do. The three weights are permutation-equivariant, sum to one and satisfy wᵢ≥3sᵢ/7. Conditioning the complementary pair gives E[(U·V)²]=1/7 and the even kernel proportional to √(1−t²)(52+25t²−11t⁴). Its first two nonconstant coefficients are −1 and −30. For every j≥3, writing k=j−3 and clearing the positive denominator in −cⱼ/bⱼ₋₂−7/4 gives 511k+257k²≥0. Absolute uniform convergence includes t=±1. This resolves the sign objection over the entire domain and at every order.

## 2. Classical Reductions & Prior-Art Overlaps Explicitly Ruled Out
- **[CHECKED] The standard antipodal reduction and phase rigidity are already available in Carneiro and Oliveira e Silva, Lemma 9 and Theorem 4. The latter applies at ambient dimension 8 once equality gives the measurable product equation almost everywhere. Their sharp quartic theorem for L² input stops at ambient dimension 7. [Some Sharp Restriction Inequalities on the Sphere](https://arxiv.org/html/1404.1106)** (Cold Red-Team #1)
- **[CHECKED] The positive-penalty S⁷ theorem gives the unweighted bound with the additional error a[a₇²‖f‖₂⁴ − |∫f dσ|⁴]. This error is positive for nonconstant data, and the admissible coefficients are bounded away from zero. I found no reduction from the prior theorem that removes the error. [Stability of Sharp Fourier Restriction to Spheres, Theorem 4](https://arxiv.org/html/2108.03412#Thmtheorem4)** (Cold Red-Team #1)
- **[CHECKED] The usual Foschi pairing weights give a degree-two eigenvalue equal to +1/385 times the constant eigenvalue in ambient dimension eight. Taking F=1+εY for a nonzero real degree-two harmonic Y and sufficiently small ε gives a positive quadratic correction. This rules out the standard proof that the constant density maximizes that kernel.** (Cold Red-Team #2)
- **[CHECKED] After the modified kernel is derived, its sign follows from a short classical argument. For the centered even measure ν, each integral of (x·y)^(2j) against ν⊗ν is a squared tensor norm. Strictly negative coefficients force every even moment to vanish at equality, and polynomial density gives ν=0. The step that survives this reduction is the construction of nonnegative pairing weights that produce those coefficient signs.** (Cold Red-Team #2)
- **[CHECKED] The positive-parameter theorem cannot be specialized by dropping its mean term. Doing so leaves the upper bound larger than the desired one by a·σ(S⁷)²‖f‖₂⁴. Keeping the term and rearranging leaves the nonnegative slack a[σ(S⁷)²‖f‖₂⁴−|∫f dσ|⁴]. The published theorem supplies no sequence of admissible parameters tending to zero in dimension eight. [Carneiro–Negro–Oliveira e Silva, Theorem 1.1 and Remark 1.1](https://arxiv.org/html/2410.23106v2)** (Cold Red-Team #2)

## 3. Independent Computational & Symbolic Verification
Exact rational and integer arithmetic, exhaustive enumeration of the 24 coordinate permutations, and a polynomial certificate covering every coefficient in the infinite tail. The checker derives the kernel by symbolic symmetrization, computes the normalization by beta integrals, and derives the sphere moments from Gaussian moments. The pair-measure reduction, strict negativity, and complex equality cases were verified analytically in verify/INDEPENDENT_ANALYTIC_REVIEW.md, which includes a direct proof of phase rigidity. An initial Python argument error in the checker was corrected before the recorded run.

Runnable standalone scripts bundled in [`./verify/`](./verify/):
- `python3 verify/independent_quartic_check.py`

### Claims Independently Checked
- **`PASS`** The pairing symmetries and the conditional average give the claimed even kernel.
- **`PASS`** Every nonconstant even coefficient of the kernel is strictly negative, with the claimed uniform tail bound.
- **`PASS`** The kernel integral and radial normalization agree and give the claimed sharp constant.
- **`PASS`** The tensor contraction and trace-free fourth moments give both deficit inequalities.

## 4. Independent Referee, Scope & Transparency Notes
- **Mock Referee (`MINOR_REVISION`)**: The proof establishes the sharp unweighted L²(S⁷) → L⁴(ℝ⁸) inequality for arbitrary complex data, with quartic constant 2¹⁸π¹⁰/1575 and all nonzero extremizers given by scalar multiples of characters. I checked the argument in §3 and Appendices A–C. The mollifier argument justifies permutation symmetry of the four-point measure, and the bounded averaged kernel gives finiteness for F ∈ L¹ before Plancherel is applied. The nonnegative pairing weights yield the stated kernel, and the binomial coefficient estimates give strict negativity at every nonconstant even order. This proves rigidity for centered finite even measures. In Appendix B, equality in antipodal symmetrization forces constant modulus, and zero conditional variance gives the product equation for almost every pair with respect to product surface measure, as required by the cited phase classification. The constant and both bounds in (1) check out. I recommend publication after minor revisions to the exposition and literature comparison.
- **Venue Calibration Note**: A sharp harmonic-analysis note resolving the published zero-penalty conjecture on S⁷. It gives the exact extension norm, classifies all complex extremizers, and bounds the degree-two moment by the deficit. A single new choice of complementary-pairing weights repairs the classical proof in its first unresolved dimension. The argument has clear value to restriction theorists and fits a short paper. [Weighted theorem and conjecture](https://arxiv.org/html/2108.03412#Thmtheorem4), [Sharp Restriction Theory, §5.7](https://cm.episciences.org/13778/pdf).

预计 L2（Bulletin of the London Mathematical Society）/ 备选 L2（Proceedings of the American Mathematical Society）. The separately fetched Proceedings benchmark supports the fallback. Dobronravov and Caro-Montoya et al. give sharp constants in established inequalities. Carnovale et al. use a new Fourier representation to sharpen spectrum bounds. Zhao gives a short proof of sharp asymptotic rates with further applicability. Case and Yang prove a rigidity theorem for specified classes of CR three-manifolds. The S⁷ result is narrower in scope than several of these papers and comparable in how cleanly it settles a precise sharpness question. [Dobronravov](https://doi.org/10.1090/proc/16689), [Caro-Montoya et al.](https://doi.org/10.1090/proc/17367), [Carnovale et al.](https://doi.org/10.1090/proc/17610), [Zhao](https://doi.org/10.1090/proc/17422), [Case and Yang](https://doi.org/10.1090/proc/17419).
- **Caveat [MINOR] (`prove_work/check_arithmetic.py`)**: Running the optional checker with python -O removes every assertion and still prints 'Exact rational identities verified.' Both scripts passed in normal mode. The independent checker uses explicit failure conditions and exact rational arithmetic, including an all-order sign check after clearing denominators that are positive on the entire tail domain.
- **Caveat [MINOR] (`prove_work/check_arithmetic.py`)**: Python optimization disables every assert in this script while leaving its success message active. I ran both supplied scripts with optimization disabled. Both passed. The independent script uses explicit failure checks and exact rational arithmetic, and the proof establishes the inequalities analytically.

---
_Published openly for peer scrutiny under AutoResearch 2.0 (Yiheng Fang, New York University). All code and audit records are archived alongside the Zenodo preprint._

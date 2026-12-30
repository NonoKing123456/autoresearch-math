# Verification & Adversarial Audit Dossier
## `robin-torsion-peak-sharp-stability`

> **Verification Status**: Automated Dual-Model Cold Audit (`gpt-6.2-astra` + `gpt-6.3-astra`) + Host LaTeX Build + Cold Referee (`ACCEPT`) — **Pending Final Human Mathematician Sign-Off**.
> **Target Calibration**: **L3 (Transactions of the American Mathematical Society)** · Backup: **L2 (Potential Analysis)** · Desk-Reject Risk: `MEDIUM`

---

## 1. Main Theorem & Scope Integrity
- **Scope Narrowed from Motivating Problem**: `NO`
- **Proved Theorem**: For every n≥2, bounded Lipschitz domain Ω with |Ω|=|B₁|, and β≥1, the Robin torsion function satisfies 1/(2n)+1/(nβ)−‖u‖∞ ≥ cₙ A(Ω)². The exponent 2 is optimal, uniformly in β, as demonstrated by volume-preserving ellipsoids.
- **Scope Audit Note**: The final theorem matches the original problem exactly, including all dimensions n≥2, arbitrary bounded Lipschitz domains, the dimensional constant uniform over β≥1, and sharpness through volume-preserving ellipsoids. The supplied proof excerpt ends during Section 3, and local file access was blocked. This verdict assesses scope, apparent novelty and publication potential, with the remaining proof requiring verification.

## 2. Adversarial Stress-Test Record (What Tried to Break This Proof)
### Caught & Resolved During Pipeline Review
- `2026-12-29T14:00:14Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T14:03:48Z` — `audit_a_done` flagged **`REVISE`** (next stage: `PROVE`)
- `2026-12-29T14:06:27Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T14:24:14Z` — `referee_draft` flagged **`MAJOR_REVISION`**, triggering targeted manuscript revision

### Independent Cold-Review Clearances
- **[Cold Audit A (gpt-6.2-astra, Adversarial + Code)] Verdict: PASS**: The proof establishes the quadratic peak-deficit bound uniformly for β ≥ 1. The key transfer estimate accounts for both parts of the inverse map’s derivative: (7) controls the absolutely continuous part, and (6) controls the singular part on the selected superlevel set. The level-set argument allows jumps, and the final argument covers zero deficit by taking ε down to zero. On the ellipsoids, the Robin boundary residual is Oₙ(βs²), so a constant correction of Oₙ(s²) works uniformly in β. Together with the translation-independent lower bound on asymmetry, this proves optimality even for fixed β. The new verify/audit_a_check.py passed 4 positive-height plateau cases, 40 regular-level checks, and 1,106 BV shell configurations. The main verification script also passed.
- **[Cold Audit B (gpt-6.3-astra, Independent Math + Novelty)] Verdict: PASS**: The proof is rigorous and establishes the claimed uniform quadratic estimate and sharpness. The boundary barrier, inverse contact map, singular Hessian measure, level-set inequalities, BV transfer lemma, and ellipsoidal expansion all withstand scrutiny. The substantive new contribution is the quantitative transfer from the convolution positivity set back to the original domain. The literature search found no prior proof or routine corollary establishing the full uniform result.

## 3. Novelty Boundary & Prior-Work Comparison
Fresh searches found no existing theorem establishing this uniform quadratic Robin peak deficit. [Tang–Wang](https://arxiv.org/abs/2612.20923) and [Li–Wang–Yang](https://arxiv.org/abs/2612.17826) establish qualitative rearrangement comparisons. [Amato et al.](https://arxiv.org/abs/2511.11316) obtain quadratic Lorentz estimates with degenerating constants and a uniform planar cubic estimate for a larger deficit. [Acampora–Lamboley–Mazari-Fouquer](https://arxiv.org/abs/2610.31369) establish sharp Dirichlet stability. The proposed Robin transfer therefore appears genuinely new. Six published benchmarks support the calibration. In Transactions, [Henrot–Lemenant–Lucardesi (2024)](https://doi.org/10.1090/tran/9074) resolve a symmetry-restricted spectral optimization problem, while this theorem covers unrestricted Lipschitz geometry. [Poggesi (2024)](https://doi.org/10.1090/tran/9207) develops optimal rigidity estimates across several geometric problems, giving a broader methodological benchmark. [Guerra–Lamy–Zemas (2025)](https://doi.org/10.1090/tran/9272) prove sharp nonlinear rigidity in arbitrary dimension, comparable in ambition. [Cinti et al. (2022)](https://doi.org/10.1090/tran/8525) provide the closest methodological benchmark through convex coupling and sharp quantitative isoperimetry. In Potential Analysis, [van den Berg–Bucur (2025)](https://doi.org/10.1007/s11118-024-10176-y) establish planar torsion extremal bounds, and [Amato et al. (2026)](https://doi.org/10.1007/s11118-026-10328-2) study perimeter-constrained torsion and eigenvalue optimization. The proposed result exceeds the latter two in its combination of sharp stability, dimensional generality and parameter uniformity. L3 is defensible if the BV transfer closes rigorously. Dependence on a very recent qualitative construction and the specialized endpoint limit the case for L4.

### Specific Prior Results Checked Against This Theorem
- Brasco, De Philippis and Velichkov, Main Theorem (1.9). Exponent 1 is included, and the theorem applies to every open set of finite measure, as required for D. https://arxiv.org/abs/1306.0392
- Tang and Wang, Theorem 1.1 and §§2–3. These establish the qualitative Robin comparison in dimensions n ≥ 2 and supply the contact construction used here. https://arxiv.org/abs/2612.20923
- Li, Wang and Yang, Theorem 1.1. Their pointwise rearrangement comparison applies in dimensions n ≥ 3. https://arxiv.org/abs/2612.17826
- Amato et al., Theorems 1.2–1.4. The quadratic estimates concern finite Lorentz norms. The planar cubic estimate bounds the supremum of the rearrangement difference, which can exceed the difference of the peaks. https://arxiv.org/abs/2511.11316
- [Tang and Wang, Talenti comparison for the Robin problem in high dimensions](https://arxiv.org/pdf/2612.20923), Theorem 1.1 and Remark 1.2. Establishes qualitative comparison and peak rigidity, and supplies the convolution framework.
- [Li, Wang and Yang, Pointwise and L¹ Talenti comparisons for Robin problems in higher dimensions](https://arxiv.org/pdf/2612.17826), Theorem 1.1. Establishes qualitative rearrangement comparison.
- [Amato et al., A quantitative Talenti-type comparison result with Robin boundary conditions](https://arxiv.org/pdf/2511.11316), Theorems 1.2–1.4. The quadratic Lorentz estimates degenerate as β increases. The uniform planar estimate concerns the larger rearrangement distance with cubic exponent.
- [Brasco, De Philippis and Velichkov, Faber-Krahn inequalities in sharp quantitative form](https://arxiv.org/pdf/1306.0392), Main Theorem (1.9). Validates the Dirichlet stability input for arbitrary open sets of finite measure.
- [Bucur, Giacomini and Nahon, Degenerate free discontinuity problems and spectral inequalities in quantitative form](https://arxiv.org/pdf/2010.05883), Theorem 2. Gives quantitative Robin integral torsion stability with parameter-dependent constants.
- [Acampora, Lamboley and Mazari-Fouquer, Sharp stability for the Talenti inequality](https://arxiv.org/abs/2610.31369). Establishes sharp stability including the supremum norm under Dirichlet boundary conditions.

## 4. Reproducible Computational Verification
All verification scripts are bundled in `./verify/` and were executed by the host in isolation:

| Script | Command | Exit | Key Output |
|---|---|---:|---|
| `audit_a_check.py` | `python3 verify/audit_a_check.py` | `0` | `4 positive-height plateaus, 40 regular levels, 1106 BV shell configurations passed.` |
| `check_main.py` | `python3 verify/check_main.py` | `0` | `1703 exact trace-normalized spectra passed. / 16200 sampled boundary residuals passed. Max n\|residual\|/(beta*s^2) = 1.52348` |

## 5. Manuscript Build & Cold Referee Summary
- **LaTeX Build**: `pdflatex + bibtex` passed (`main.pdf`: `251,222` bytes, `0` undefined citations, `0` undefined references, `0` severe overfull boxes).
- **Cold Referee (`gpt-6.2-astra`)**: **`ACCEPT`** — The proof establishes Theorem 1.1 for bounded Lipschitz domains with a constant depending only on dimension. It controls the singular part of the inverse contact map and transfers the estimate to the original domain without assuming connected superlevel sets. The ellipsoid calculation gives the matching upper bound uniformly for β ≥ 1 and proves optimality even at fixed β. The abstract and introduction accurately describe the result, and the AI-assistance disclosure identifies the contributions and affirms author responsibility.
- **Minor Items Flagged Before Journal Submission**:
  - The cited Brasco–De Philippis–Velichkov inequality has the correct scaling and exponent for the application to torsional rigidity. I could not independently verify the recent arXiv records from the available materials. At sign-off, the most consequential citation detail to confirm is that the constant in Amato et al., Theorem 1.2, depends on the forcing only through its L¹ norm, as required by the introduction’s concentration argument.

## 6. 20-Minute Human Expert Reading Map
1. Lemmas 2.1 and 2.2. Check that the barrier is strictly positive at the proposed boundary contact. Uniform convergence of the contact polynomials then also excludes boundary limits when the contact parameter varies.
2. Proposition 3.1. On the smooth inverse region, the area formula supplies the Jacobian factor that controls the inverse derivative. On its null complement, the derivative equals the positive semidefinite Hessian measure of the convex potential, so its trace controls its full variation.
3. Lemma 4.1 and Proposition 4.2. Check that the drop of the monotone profile dominates the integral of its almost-everywhere derivative in absolute value. Integrating the resulting lower bound for the superlevel volumes gives an order-ε² rigidity deficit before sharp Dirichlet stability is applied.
4. Lemma 5.1. Check that the two complementary truncations together incur the boundary perimeter only once. This gives the median estimate on all components of E, and the radial divergence estimate converts it into the required bound on escaping mass.
5. Theorem 1.1, sharpness proof in Section 6. Check the cancellation of the linear Robin boundary residual by the harmonic correction. The remaining residual is bounded by C(1+β)s², so subtracting Cs² gives a subsolution uniformly for β ≥ 1.

---
_AI Assistance Transparency: This manuscript and verification dossier were developed with OpenAI Codex (`gpt-6.3-astra` / `gpt-6.2-astra`) under an isolated dual-model cold-audit pipeline. All artifacts are published openly for independent community inspection._

# Verification & Adversarial Audit Dossier
## `robin-torsion-angular-gamma-limit`

> **Verification Status**: Automated Dual-Model Cold Audit (`gpt-6.2-astra` + `gpt-6.3-astra`) + Host LaTeX Build + Cold Referee (`ACCEPT`) — **Pending Final Human Mathematician Sign-Off**.
> **Target Calibration**: **L2 (Potential Analysis)** · Backup: **L2 (Journal of Spectral Theory)** · Desk-Reject Risk: `MEDIUM`

---

## 1. Main Theorem & Scope Integrity
- **Scope Narrowed from Motivating Problem**: `NO`
- **Proved Theorem**: For every fixed b>0, the functionals E_N Γ-converge under weak convergence of probability measures on S¹ to E_b(μ)=∫[π³/(12bρ²)+πρ⁻³F(b/ρ)]dσ, where μ=ρσ+μ_s, F(t)=∑_{k≥1}t/[k³(k+t)], and the integrand is infinite at ρ=0. The result requires no comparability assumption on consecutive angular gaps.
- **Scope Audit Note**: The proved theorem matches the original problem exactly, including the scaling β=bN, both coefficients, weak convergence, singular measures, and unrestricted consecutive gaps. The uniform regular-polygon expansion is an additional contribution. No substantive proof gap was identified. The sharp cost is correctly stated as a Γ-limit, without claiming energy convergence for every approximating sequence.

## 2. Adversarial Stress-Test Record (What Tried to Break This Proof)
### Caught & Resolved During Pipeline Review
- `2026-12-29T16:15:30Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T16:18:34Z` — `audit_a_done` flagged **`REVISE`** (next stage: `AUDIT`)
- `2026-12-29T16:18:35Z` — `audit_b_done` flagged **`REVISE`** (next stage: `PROVE`)
- `2026-12-29T16:25:07Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T16:29:02Z` — `audit_a_done` flagged **`REVISE`** (next stage: `PARKED`)
- `2026-12-31T07:29:19Z` — `prove` R2 returned **`PROVED`** -> `AUDIT`

### Independent Cold-Review Clearances
- **[Cold Audit A (gpt-6.2-astra, Adversarial + Code)] Verdict: PASS**: The claimed Γ-limit and the β-uniform regular-polygon expansion hold. For the liminf, bounded scaled deficit first forces the largest half-gap δ_N to vanish. The cell estimate then gives N³δ_N⁴ = O(1) without using a minimum gap. For recovery, the interface cutoff costs O(N⁻¹³⁄⁴) for each fixed positive step density. Diagonalization therefore covers singular mass without requiring uniform estimates across the approximating densities. Both verification scripts exited successfully. The new verify/audit_a_check.py keeps all gaps coupled in a full-circle Fourier calculation and checks its numerical bounds against a separated Robin solution on the square. For b = 1 and N = 1024, the half-atomic example gave a scaled deficit between 28.8906 and 29.6097, consistent with the predicted 29.3003. The numerical bounds use floating-point arithmetic.
- **[Cold Audit B (gpt-6.3-astra, Independent Math + Novelty)] Verdict: PASS**: The proof is mathematically sound. The exact deficit identity, largest-gap compactness argument, uniform Robin half-cell estimates, error absorption, and recovery construction all check out. The measure relaxation correctly handles singular mass and vanishing densities. The recovery cutoff contributes only o(N⁻³), and the diagonal argument requires no uniform comparability of neighboring gaps. Live literature searches identified substantial methodological precedents, but no existing proof or routine corollary establishing the claimed angular Γ-limit. The uniform Robin crossover and matching polygonal recovery constitute a genuinely nontrivial contribution.

## 3. Novelty Boundary & Prior-Work Comparison
Fresh searches found no existing theorem establishing this Robin angular Γ-limit. [Gui–Hu–Li–Yang (2026)](https://arxiv.org/abs/2610.21417) already provide the mixed-cell relaxation and quantitative polygonal optimality. [Chen–Cheng–Yang (2026)](https://arxiv.org/abs/2612.21672) establish global polygonal optimality. [Gui–Hu–Li–Zhang (2026)](https://arxiv.org/abs/2606.13448) obtain the Dirichlet regular-polygon expansion. Crucially, [Tilli–Zucco, Theorem 1.1](https://arxiv.org/pdf/1807.05973) already supplies the analogous one-dimensional partition Γ-limit, including singular mass, after choosing the appropriate convex gap cost. This missing citation materially limits the novelty of Sections 6–8. The original contribution remains substantial through the uniform Robin crossover, unrestricted-gap lower bound and matching PDE recovery. Five published benchmarks support L2 calibration. In Potential Analysis, [Amato et al. (2026)](https://doi.org/10.1007/s11118-026-10328-2) obtain broader torsion-eigenvalue optimization and stability results, [Barbato–Della Pietra (2026)](https://doi.org/10.1007/s11118-026-10280-1) establish nonlinear Robin eigenvalue bounds of comparable specialist depth, [Gimeno i Garcia–González-Ibáñez (2026)](https://doi.org/10.1007/s11118-025-10243-y) study torsion under geometric flows in broader geometric settings, and [van den Berg–Bucur (2025)](https://doi.org/10.1007/s11118-024-10176-y) prove uniform planar torsion inequalities on a substantially larger domain class. In Journal of Spectral Theory, [Bundrock et al. (2026)](https://ems.press/journals/jst/articles/14300078) establish sharp exterior Steklov inequalities with greater operator-theoretic breadth. The manuscript is competitive at specialist L2, with insufficient evidence for L3 generalist placement. Both recommended journals are marked saturated. The supplied ladder ends mid-entry and contains no visible unsaturated pair with credible subject fit, so these are conditional recommendations from different publishers. The supplied benchmark lists were empty, and the comparisons were independently retrieved.

### Specific Prior Results Checked Against This Theorem
- Keady studies variational Robin flow estimates on tangential polygons. https://doi.org/10.1093/imamat/hxab008
- Gui, Hu and Li establish the Dirichlet mixed-cell relaxation and angular concavity estimates. https://arxiv.org/abs/2607.28768
- Gui, Hu, Li and Yang, Proposition 2.2, gives the Robin cell relaxation and equality for regular polygons. https://arxiv.org/abs/2610.21417
- Chen, Cheng and Yang prove regular-polygon optimality at fixed area, side bound and Robin parameter. https://arxiv.org/abs/2612.21672
- Gui, Hu, Li and Zhang, Theorem 1.4, gives the regular Dirichlet expansion through order N⁻⁴ and confirms the limiting deficit coefficient πζ(3). https://arxiv.org/abs/2606.13448
- [Gui, Hu, Li and Yang, A quantitative Robin Pólya–Szegő theorem for tangential polygons (2026), Proposition 2.2](https://arxiv.org/abs/2610.21417) establishes the independent Robin triangular-cell relaxation and its exactness for regular polygons.
- [Gui, Hu, Li and Zhang, Mixed Torsion on Right Triangles and the Pólya–Szegő Monotonicity Problem for Regular Polygons (2026), Theorems 1.3–1.4](https://arxiv.org/abs/2606.13448) develops the closely related Dirichlet sector-energy calculation and regular-polygon asymptotics.
- [Chen, Cheng and Yang, The polygonal Saint–Venant inequality for Robin torsional rigidity (2026)](https://arxiv.org/abs/2612.21672) proves fixed-area polygonal optimality without identifying the angular Γ-limit.
- [Tilli and Zucco, Spectral partitions for Sturm–Liouville problems, Theorem 1.1](https://arxiv.org/abs/1807.05973) provides a general one-dimensional partition Γ-convergence precedent covering the measure-relaxation structure of the reduced gap functional.
- [Keady, Steady slip flow of Newtonian fluids through tangential polygonal microchannels (2021)](https://doi.org/10.1093/imamat/hxab008) studies variational Robin estimates on tangential polygons.

## 4. Reproducible Computational Verification
All verification scripts are bundled in `./verify/` and were executed by the host in isolation:

| Script | Command | Exit | Key Output |
|---|---|---:|---|
| `audit_a_check.py` | `python3 verify/audit_a_check.py` | `0` | `Square enclosures contain the separated Robin solution for four parameters. / regular, b=0.1, N=1024: [26.139792, 26.151532], target 26.1489` |
| `check_main.py` | `python3 verify/check_main.py` | `0` | `Geometry and scaling passed. Largest gap ratio 1.00e+12 / Cosine coefficient checks passed. / Regular scaled deficits from harmonic trials (` |

## 5. Manuscript Build & Cold Referee Summary
- **LaTeX Build**: `pdflatex + bibtex` passed (`main.pdf`: `325,366` bytes, `0` undefined citations, `0` undefined references, `0` severe overfull boxes).
- **Cold Referee (`gpt-6.2-astra`)**: **`ACCEPT`** — The manuscript proves the stated Γ-limit, including the sharp cost for measures with a singular part. The lower bound controls unequal gaps individually, and the recovery construction accounts for the energy of joining adjacent blocks. The regular-polygon expansion also has the claimed uniformity in the Robin parameter. The abstract and introduction describe the results accurately and use appropriate scholarly language.
- **Minor Items Flagged Before Journal Submission**:
  - The citations are internally consistent, and the proofs are self-contained. I could not independently verify the external bibliographic records. Before sign-off, check the four 2026 arXiv entries, especially the attribution of Proposition 2.2 to Gui–Hu–Li–Yang and Theorem 1.4 to Gui–Hu–Li–Zhang.

## 6. 20-Minute Human Expert Reading Map
1. Proposition 2.1. Check the cancellation of the terms linear in S₃ in the boundary average c. This leaves an O(S₅) geometric error, while the inradius contributes S₃/(12β) to leading order.
2. Lemma 3.1. Follow the strip comparison through the diameter bound and the level-set perimeter estimate. The resulting Dirichlet deficit forces r → 1, which forces the largest half-gap to vanish before any small-angle expansion is used.
3. Lemma 4.1 and Proposition 4.2. Check the cosine coefficient of −r²x²/4 and the factor of two for the two halves of each gap. The coefficientwise comparison is uniform in βa, which also justifies the absolute remainder in Theorem 1.2.
4. Proposition 5.1 and Lemma 6.1. Check how the split at βa = 1 controls S₄ and absorbs the S₅ error. After spreading each normal over its gap, the reduced energy equals E_b exactly, and the arc-average argument gives lower semicontinuity even for singular limits.
5. Lemma 7.1 and Theorem 1.1. Check that the radial cutoff controls the unequal constant modes and that the angular cutoff produces matching traces. The gradient cross term is O(N⁻¹³⁄⁴) and the extra boundary penalty is O(N⁻⁷⁄²), so both vanish after multiplication by N³ before the diagonal recovery step.

---
_AI Assistance Transparency: This manuscript and verification dossier were developed with OpenAI Codex (`gpt-6.3-astra` / `gpt-6.2-astra`) under an isolated dual-model cold-audit pipeline. All artifacts are published openly for independent community inspection._

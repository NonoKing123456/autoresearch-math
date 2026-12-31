# Verification & Adversarial Audit Dossier
## `exterior-robin-second-local-stability`

> **Verification Status**: Automated Dual-Model Cold Audit (`gpt-6.2-astra` + `gpt-6.3-astra`) + Host LaTeX Build + Cold Referee (`ACCEPT`) — **Pending Final Human Mathematician Sign-Off**.
> **Target Calibration**: **L1 (Applied Mathematics Letters)** · Backup: **L4 (Communications on Pure and Applied Mathematics)** · Desk-Reject Risk: `HIGH`

---

## 1. Main Theorem & Scope Integrity
- **Scope Narrowed from Motivating Problem**: `NO`
- **Proved Theorem**: For every b>1, there exist c_b,C_b,ε_b>0 such that every real radial Lipschitz perturbation with perimeter 2π, û(1)=0 and ‖u‖_{W^{1,∞}}<ε_b satisfies c_b(|û(2)|+‖u‖_{H¹}²)≤λ₂(Bᵉˣᵗ)−λ₂(Ω_uᵉˣᵗ)≤C_b(|û(2)|+‖u‖_{H¹}²), without convexity assumptions.
- **Explicitly Remaining Open**: None for the stated local theorem. The global fixed-perimeter conjecture remains outside its scope.
- **Scope Audit Note**: The proved theorem matches the original problem exactly. The Lipschitz formulation is equivalent to the prescribed W^{1,∞} regularity. All parameter restrictions, centering, perimeter normalization, both quantitative bounds and absence of convexity are preserved. The manuscript explicitly leaves the global conjecture open. No substantive proof gap was identified in the supplied argument.

## 2. Adversarial Stress-Test Record (What Tried to Break This Proof)
### Caught & Resolved During Pipeline Review
- `2026-12-29T13:32:13Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T13:35:47Z` — `audit_a_done` flagged **`REVISE`** (next stage: `PROVE`)
- `2026-12-29T13:38:29Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T13:41:36Z` — `audit_a_done` flagged **`REVISE`** (next stage: `PARKED`)
- `2026-12-31T06:08:30Z` — `prove` R2 returned **`PROVED`** -> `AUDIT`

### Independent Cold-Review Clearances
- **[Cold Audit A (gpt-6.2-astra, Adversarial + Code)] Verdict: PASS**: The proof establishes both bounds for every fixed b>1. The trace decomposition leaves one scalar constraint, so every two-dimensional trial space contains a vector satisfying the lower estimate. For the upper estimate, inequality (20) includes the factor of two from pairing Fourier modes and remains strictly coercive at n=3. The second-harmonic splitting and the radial coupling estimate then give the claimed deficit, including when its linear and quadratic terms have comparable size. All smallness requirements depend only on b, and the boundary calculations require only Lipschitz regularity. Both verification scripts passed. The new independent tests in verify/audit_a_check.py cover four families of graphs with corners, including one whose slope is supported on just 0.02% of the circle.
- **[Cold Audit B (gpt-6.3-astra, Independent Math + Novelty)] Verdict: PASS**: The proof is rigorous and establishes the claimed two-sided estimate for every fixed b>1. The radial inequalities, Lipschitz coordinate transformation, trace coercivity, boundary expansions, Fourier corrections, and both min–max arguments check out. All error estimates are uniform over admissible perturbations, with constants allowed to depend on b. The finite-mode correction in (19)–(20) provides a substantive coercivity argument. Independent literature searches found no previous proof or routine implication of this quantitative fixed-perimeter result.

## 3. Novelty Boundary & Prior-Work Comparison
Fresh searches found no prior proof of this theorem. [Krejčiřík–Lotoreichik (2024)](https://doi.org/10.1007/s00526-024-02824-3) establish an isoelastic comparison and formulate the perimeter conjecture. Their [2026 preprint, Remark 6.3](https://arxiv.org/pdf/2610.34320#page=10) explicitly leaves fixed perimeter unresolved. [Bundrock (2024)](https://arxiv.org/abs/2404.10886) studies the first exterior Robin eigenvalue. The present contribution is genuinely nontrivial because it resolves local maximality with sharp two-sided control of a multiple eigenvalue under Lipschitz perturbations. Six published benchmarks were independently located. In Applied Mathematics Letters, [Gissler–Auger–Hansen (2024)](https://doi.org/10.1016/j.aml.2023.108951) derive matrix perturbation estimates, [Chorfi–Papageorgiou–Rădulescu (2025)](https://doi.org/10.1016/j.aml.2025.109548) characterize nonlinear spectral ranges, and [Biswas–Gambera–Guarnotta (2025)](https://doi.org/10.1016/j.aml.2025.109549) establish eigenfunction independence conditions. This manuscript compares favorably in mathematical substance but requires substantial compression to meet the journal's [six-page limit](https://www.sciencedirect.com/journal/applied-mathematics-letters). [Bundrock et al. (2026), Journal of Spectral Theory](https://ems.press/journals/jst/articles/14300078), establish broader exterior Steklov results including a global planar comparison, making L2 the natural substantive calibration. In CPAM, [Bucur et al. (2026)](https://doi.org/10.1002/cpa.70021) obtain sharp stability across the Dirichlet spectrum, while [Frank–Larson](https://doi.org/10.1002/cpa.70019) extend semiclassical inequalities across convex domains. Both substantially exceed this manuscript's breadth. The supplied ladder ends mid-entry and excludes the natural L2 specialist journals through saturation. Consequently CPAM is a nominal different-publisher stretch only. No genuinely realistic second unsaturated venue is identifiable on the visible ladder. The PASS reflects mathematical merit, with an honest underlying L2 assessment.

### Specific Prior Results Checked Against This Theorem
- Krejčiřík and Lotoreichik, Calc. Var. Partial Differential Equations 63, 223 (2024). Conjecture 1.2(b) states the fixed-perimeter comparison for simply connected obstacles. https://doi.org/10.1007/s00526-024-02824-3
- Krejčiřík and Lotoreichik, arXiv:2610.34320 (2026). Theorem 1.1 proves the fixed-area comparison for smooth convex obstacles. Remark 6.3 explicitly leaves the fixed-perimeter comparison open. https://arxiv.org/abs/2610.34320
- [Krejčiřík and Lotoreichik, 2024, Conjecture 1.2(b)](https://doi.org/10.1007/s00526-024-02824-3) formulates the fixed-perimeter comparison and proves related results under different geometric constraints.
- [Krejčiřík and Lotoreichik, 2026, Theorem 1.1 and Remark 6.3](https://arxiv.org/pdf/2610.34320#page=10) establishes the fixed-area comparison for smooth convex obstacles and explicitly identifies fixed perimeter as unresolved.
- [The exterior Steklov problem for Euclidean domains, 2025, §1](https://arxiv.org/pdf/2511.09490#page=9) establishes relevant comparisons for the critical Robin coupling. These do not imply the claimed estimate for fixed b>1.
- [Bundrock, Geometric Optimization of the First Robin Eigenvalue in Exterior Domains](https://arxiv.org/abs/2404.10886) treats local optimization of the first exterior eigenvalue under prescribed measure.
- [Chen, Song and Zou, Sharp stability on the second Robin eigenvalue with negative boundary parameters, Theorem 1.1](https://arxiv.org/pdf/2512.04584#page=3) treats bounded interior domains of fixed volume and a different parameter regime.

## 4. Reproducible Computational Verification
All verification scripts are bundled in `./verify/` and were executed by the host in isolation:

| Script | Command | Exit | Key Output |
|---|---|---:|---|
| `audit_a_check.py` | `python3 verify/audit_a_check.py` | `0` | `corner graph k=0.12, repeats=2, slope support=0.46, shifted form deficit/Delta=1.016819 / corner graph k=0.6, repeats=3, slope support=0.82,` |
| `check_main.py` | `python3 verify/check_main.py` | `0` | `k=0.01 b=1.00047225 D=0.0008447185 T=0.9996275 passed / k=0.2 b=1.07339673 D=0.1121805 T=0.9612162 passed / k=1.5 b=2.15617321 D=1.399083 T=` |

## 5. Manuscript Build & Cold Referee Summary
- **LaTeX Build**: `pdflatex + bibtex` passed (`main.pdf`: `238,211` bytes, `0` undefined citations, `0` undefined references, `0` severe overfull boxes).
- **Cold Referee (`gpt-6.2-astra`)**: **`ACCEPT`** — The proof establishes both deficit bounds for the stated centered Lipschitz graphs. The splitting of the double disk eigenvalue controls the second Fourier coefficient, and the finite-mode correction gives uniform quadratic control of the remaining frequencies. Neither argument uses convexity. The abstract and introduction accurately describe the local result and distinguish it from the global conjecture. The scholarly tone is appropriate.
- **Minor Items Flagged Before Journal Submission**:
  - The bibliography is internally consistent. I could not independently verify the cited source texts. At sign-off, confirm the pointer to Conjecture 1.2(b) in the 2024 paper and the pointers to Theorem 1.1 and Remark 6.3 in arXiv:2610.34320.

## 6. 20-Minute Human Expert Reading Map
1. Lemma 2. Check the two variance identities giving 0 < T < 1 and the direction of the log-convexity inequality giving d_m − b ≤ m − 1. Both enter the finite-mode estimate.
2. Lemma 3. Check that the radial energy decomposition gives coercivity when the trace coefficients at 0 and ±1 vanish. Vanishing of the mean trace alone gives the nonnegativity needed to identify the second disk level.
3. Lemma 4. Check the exterior-normal sign in the flux formula and the substitution of the perimeter constraint into the diagonal expansion. The resulting coefficient of ⟨u′²⟩ is −D/2, with remainder O(δh²) for Lipschitz data.
4. Theorem 1, lower bound on the level. After the two trace coefficients at ±1 determine Z, only one scalar constraint remains on v. The mass estimate on the common annulus then permits absorption of the error in the min–max bound.
5. Theorem 1, upper bound on the level. Check the factor of 1/2 when the correction from P_{1−n} is shared between the conjugate Fourier coefficients. In the final trial plane, the O(h²) coupling to G costs O(h⁴), which is absorbed by the negative term of order Δ.

---
_AI Assistance Transparency: This manuscript and verification dossier were developed with OpenAI Codex (`gpt-6.3-astra` / `gpt-6.2-astra`) under an isolated dual-model cold-audit pipeline. All artifacts are published openly for independent community inspection._

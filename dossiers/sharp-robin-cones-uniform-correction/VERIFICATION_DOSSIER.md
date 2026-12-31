# Verification & Adversarial Audit Dossier
## `sharp-robin-cones-uniform-correction`

> **Verification Status**: Automated Dual-Model Cold Audit (`gpt-6.2-astra` + `gpt-6.3-astra`) + Host LaTeX Build + Cold Referee (`ACCEPT`) — **Pending Final Human Mathematician Sign-Off**.
> **Target Calibration**: **L2 (Journal of Spectral Theory)** · Backup: **L2 (Potential Analysis)** · Desk-Reject Risk: `MEDIUM`

---

## 1. Main Theorem & Scope Integrity
- **Scope Narrowed from Motivating Problem**: `NO`
- **Proved Theorem**: For every integer sequence j→∞ with εj→0, the j-th discrete eigenvalue exists for sufficiently small ε and (E_j(ε)+A_ε²/d_j²−b)/(ε²d_j²)→3c/(4N). More strongly, uniformly for εd_j sufficiently small, E_j(ε)=−A_ε²/d_j²+b+cε(3d_j²−n(n−2))/(4A_ε)+O(ε²+ε⁴d_j⁴).
- **Scope Audit Note**: The theorem retains every original geometric hypothesis and sequence quantifier. The uniform remainder is strictly stronger than the requested limit, yielding a normalized error O(d_j⁻²+ε²d_j²). The manuscript correctly acknowledges that it does not determine the complete fixed-index ε² coefficient. No material proof gap was identified in the supplied argument.

## 2. Adversarial Stress-Test Record (What Tried to Break This Proof)
### Caught & Resolved During Pipeline Review
- `2026-12-29T15:57:30Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T16:00:18Z` — `audit_b_done` flagged **`REVISE`** (next stage: `AUDIT`)
- `2026-12-29T16:00:22Z` — `audit_a_done` flagged **`REVISE`** (next stage: `PROVE`)
- `2026-12-29T16:05:00Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T16:07:10Z` — `audit_b_done` flagged **`REVISE`** (next stage: `AUDIT`)
- `2026-12-29T16:07:54Z` — `audit_a_done` flagged **`REVISE`** (next stage: `PARKED`)
- `2026-12-31T07:22:55Z` — `prove` R2 returned **`PROVED`** -> `AUDIT`

### Independent Cold-Review Clearances
- **[Cold Audit A (gpt-6.2-astra, Adversarial + Code)] Verdict: PASS**: The proof establishes the uniform remainder and the claimed limit for every stated sequence. Hardy’s inequality covers the apex at n=2. The angular gap absorbs the radial coupling at a cost of O(ε²t²)|f′|², and the change g=√p f controls that cost uniformly. The moment bounds justify both hypervirial cutoff limits. Eigenvalue isolation is used only for pointwise differentiation, so shrinking radial gaps do not affect the integrated estimate. The finite-codimension argument places the j-th level strictly below the essential spectrum. The new independent verify/audit_a_check.py passed six full-cone Galerkin cases on two basis sizes, including translated disks. At j=32 it gave a scaled correction of −0.0312508 against the predicted limit −0.03125. The existing exact-arithmetic checks also passed.
- **[Cold Audit B (gpt-6.3-astra, Independent Math + Novelty)] Verdict: PASS**: The proof establishes the stated uniform expansion and the requested limit. The form-domain identification covers the vertex, including n=2. The angular gap, weighted kinetic comparison, moment identities, and eigenvalue interpolation give uniform error bounds without assuming uniform spectral spacing. The final min-max argument establishes discreteness at every admissible index. The closest literature gives fixed-index leading asymptotics or treats different spectral regimes. The uniform correction appears genuinely novel and mathematically nontrivial.

## 3. Novelty Boundary & Prior-Work Comparison
Fresh searches found no prior theorem giving the stated growing-index correction. The closest benchmark, [Pankrashkin–Vogel (2023)](https://ems.press/journals/jst/articles/11502182), establishes fixed-index leading asymptotics with O(ε⁻¹) error under weaker regularity assumptions. The present uniform correction is a substantial advance. [Benedetto (2026)](https://ems.press/journals/jst/articles/14299814) obtains complete semiclassical expansions through a technically deeper effective-operator reduction. [Mikkelsen (2025)](https://ems.press/journals/jst/articles/14298754) establishes sharp counting and Riesz-mean asymptotics for a broader operator class. [Bundrock et al. (2026)](https://ems.press/journals/jst/articles/14300078) combines exterior spectral theory with sharp geometric inequalities. [Barbato–Della Pietra (2026)](https://link.springer.com/article/10.1007/s11118-026-10280-1) establishes nonlinear principal Robin eigenvalue inequalities, while [Beceanu et al. (2026)](https://link.springer.com/article/10.1007/s11118-026-10283-y) develops domain-perturbation asymptotics and convergent spectral approximations. The manuscript is competitive at specialist L2 level. Its strongest contribution is uniform control despite shrinking radial spacings. Its narrow geometric setting and reliance on established variational techniques limit the L3 case. Both recommended journals are marked saturated, but the supplied truncated ladder contains no credible unsaturated spectral-analysis alternative. These are explicit saturation exceptions from different publishers, EMS Press and Springer.

### Specific Prior Results Checked Against This Theorem
- Pankrashkin and Vogel, “Asymptotics of Robin eigenvalues on sharp infinite cones,” Theorem 1.1. The cited theorem gives the leading Coulomb term with O(ε⁻¹) error for each fixed j. The present estimate resolves the cubic correction uniformly for growing j. https://arxiv.org/pdf/2203.11093
- Pankrashkin and Vogel, [Asymptotics of Robin eigenvalues on sharp infinite cones](https://arxiv.org/pdf/2203.11093), Theorem 1.1 (2023). Establishes the fixed-index leading term with O(ε⁻¹) remainder and explicitly anticipates improvements.
- Khalile and Pankrashkin, [Eigenvalues of Robin Laplacians in infinite sectors](https://arxiv.org/abs/1607.06848) (2017). Establishes full fixed-index expansions for planar sectors, outside the stated dimension range.
- Bruneau, Pankrashkin and Popoff, [Eigenvalue counting function for Robin Laplacians on conical domains](https://arxiv.org/abs/1602.07448) (2018). Studies accumulation at the essential-spectrum threshold for fixed three-dimensional cones, a different asymptotic regime.

## 4. Reproducible Computational Verification
All verification scripts are bundled in `./verify/` and were executed by the host in isolation:

| Script | Command | Exit | Key Output |
|---|---|---:|---|
| `audit_a_check.py` | `python3 verify/audit_a_check.py` | `0` | `j= 1  eps*d=0.25  offset=0.00  scaled Ritz correction=-0.0155041 / j= 1  eps*d=0.22  offset=0.96  scaled Ritz correction=-0.0153185 / j= 4  ` |
| `check_main.py` | `python3 verify/check_main.py` | `0` | `Passed 42 Coulomb moment cases and 6 ball and circular cone cases (exact arithmetic).` |

## 5. Manuscript Build & Cold Referee Summary
- **LaTeX Build**: `pdflatex + bibtex` passed (`main.pdf`: `291,922` bytes, `0` undefined citations, `0` undefined references, `0` severe overfull boxes).
- **Cold Referee (`gpt-6.2-astra`)**: **`ACCEPT`** — The proof establishes both the uniform remainder and the stated limit. The angular comparison preserves the exact Coulomb coefficient A_ε, and the radial moment estimates control the correction independently of adjacent eigenvalue gaps. The final min–max argument proves discreteness throughout the claimed range. The fixed-index discussion correctly places the c-term within the error at fixed j. The citations are consistent with the results attributed to them, and the abstract and introduction use an appropriate scholarly tone.

## 6. 20-Minute Human Expert Reading Map
1. In Lemma 2.1, check that the linear Taylor coefficient is exactly −N_s. The identity N_s = εA_ε then gives the Coulomb term −A_ε/r without a geometric approximation.
2. In Lemma 4.1, follow the absorption of the radial cross term by the angular gap γ/t². The resulting loss is O(ε²t²)|f′|² near the vertex, which is what allows the substitution g = √p f to cost only O(ε²) in energy.
3. In Lemma 6.1, check the cutoff argument for F = r and F = r², then substitute the first virial identity into the second. This gives the mean radius (3d_j² − 4L)/(4A) with error O(A/q₀²).
4. In Proposition 6.2, check that isolation is used only to differentiate the eigenvalue at a fixed interpolation parameter. The integrated error O(ε⁴d_j⁴) comes from Lemma 6.1 and εA ≍ 1.
5. In the proof of Theorem 1.1, check the finite-codimension lower bound on the essential spectrum against the upper bound for the j-th level. After discreteness is established, dividing the remainder by ε²d_j² gives O(d_j⁻² + ε²d_j²), which vanishes along every stated sequence.

---
_AI Assistance Transparency: This manuscript and verification dossier were developed with OpenAI Codex (`gpt-6.3-astra` / `gpt-6.2-astra`) under an isolated dual-model cold-audit pipeline. All artifacts are published openly for independent community inspection._

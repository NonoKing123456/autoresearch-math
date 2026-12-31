# Verification & Adversarial Audit Dossier
## `neumann-window-second-bound-state`

> **Verification Status**: Automated Dual-Model Cold Audit (`gpt-6.2-astra` + `gpt-6.3-astra`) + Host LaTeX Build + Cold Referee (`MINOR_REVISION`) — **Pending Final Human Mathematician Sign-Off**.
> **Target Calibration**: **L2 (Journal of Spectral Theory)** · Backup: **L2 (Potential Analysis)** · Desk-Reject Risk: `MEDIUM`

---

## 1. Main Theorem & Scope Integrity
- **Scope Narrowed from Motivating Problem**: `NO`
- **Proved Theorem**: As a→0, log(κ(a)D_c(a)/(2e^(−γ)))=(3/8)κ(a)²+o(κ(a)²). For D=(2e^(−γ)/κ(a))exp(tκ(a)²), there is exactly one bound state for fixed t<3/8 and exactly two for fixed t>3/8, with |log κ(a)|(1−λ₂)/κ(a)⁴→e^(2γ)(t−3/8).
- **Scope Audit Note**: The proved theorem resolves the entire original problem, including the coefficient 3/8, the infimum over all admissible separations, the transition constant e^(2γ), and the bound-state counts on both sides. The additional uniqueness statements strengthen the result. The case t=3/8 was never required. No substantive proof gap was identified in the supplied note.

## 2. Adversarial Stress-Test Record (What Tried to Break This Proof)
### Caught & Resolved During Pipeline Review
- `2026-12-29T15:49:27Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T15:55:40Z` — `audit_a_done` flagged **`REVISE`** (next stage: `PROVE`)
- `2026-12-29T15:59:54Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T16:03:44Z` — `audit_b_done` flagged **`REVISE`** (next stage: `AUDIT`)
- `2026-12-31T07:22:49Z` — `prove` R2 returned **`PROVED`** -> `AUDIT`

### Independent Cold-Review Clearances
- **[Cold Audit A (gpt-6.2-astra, Adversarial + Code)] Verdict: PASS**: The proof establishes both asymptotics with the stated constants. The two terms of size 3π²κ²/(20a) cancel at both constrained minimizers, and the remaining diagonal term gives F(0)−F(κ)=(3/8)κ²+o(κ²). The odd-sector interaction error is o(κ²) at the proposed separation. Dirichlet-wall monotonicity then excludes a second state at every smaller admissible separation, which justifies the infimum defining D_c. The strict spectral counts at the two probe energies give the claimed limit for λ₂ without requiring a conclusion at t=3/8. The new independent physical-space test in verify/audit_a_check.py and the existing verify/check_main.py both passed. The new test gave a diagonal difference quotient of −0.375260954 at a=1/1024 and recovered the predicted signs on both sides of the transition root.
- **[Cold Audit B (gpt-6.3-astra, Independent Math + Novelty)] Verdict: PASS**: The proof is rigorous and establishes both claimed asymptotics. I independently verified the boundary reduction, spectral count, disk minimizer, Fourier normalization, cancellation in Lemma 6, uniform interaction estimates, and final eigenvalue squeeze. The finite multiplier contribution is indeed −3/8, and the two terms of order κ²/a cancel with sufficiently small residual errors. Odd-sector monotonicity correctly establishes the global infimum. The literature search found related results but no previous proof or routine corollary yielding this exponentially precise critical separation and transition law.

## 3. Novelty Boundary & Prior-Work Comparison
Fresh searches found no prior proof of the stated joint asymptotics. [Hänel–Weidl](https://arxiv.org/abs/1511.05529) establish single-window asymptotics. [Popov](https://www.mathnet.ru/eng/tmf337) treats fixed-order separations and ground-state asymptotics. [Linton–Ratcliffe](https://doi.org/10.1063/1.1675932) investigate separation numerically at fixed radii. [Borisov–Exner](https://arxiv.org/abs/math-ph/0312013) study distant windows in a planar strip. The genuinely substantial contribution is the exponentially accurate diagonal cancellation producing 3/8. The subsequent Bessel transition is comparatively routine. Five independently retrieved journal benchmarks support L2 calibration. (1) [Chesnel–Nazarov–Taskinen, JST 2024](https://doi.org/10.4171/JST/493) is the closest comparison, establishing geometric existence thresholds for mixed-boundary layers. The present paper obtains finer quantitative information. (2) [Exner–Vugalter, JST 2024](https://ems.press/journals/jst/articles/14297845) treats broader soft-waveguide geometries with less precise threshold information. (3) [Exner–Spitzkopf, JST 2026](https://doi.org/10.4171/JST/583) establishes bound-state existence under local perturbations of potential-well arrays, comparable in specialization. (4) [Beceanu et al., Potential Analysis 2026](https://link.springer.com/article/10.1007/s11118-026-10283-y) develops a more reusable boundary-operator approach to eigenvalue asymptotics. (5) [Jarohs–Saldaña–Weth, Potential Analysis 2025](https://link.springer.com/article/10.1007/s11118-024-10162-4) provides a broader singular-limit theory with comparable analytical precision. The manuscript merits specialist consideration, although its restriction to identical disks limits broader impact. Both recommendations are disclosed saturation exceptions because the supplied ladder is truncated and contains no suitable unsaturated pair. The publishers are EMS Press and Springer, respectively. Neither venue has been re-tiered.

### Specific Prior Results Checked Against This Theorem
- Hänel and Weidl, Theorem 3.2 and the proof of (3.15), p. 26. The displayed disk integral omits the angular factor 2π. The proof note independently obtains the correct pole normalization. https://arxiv.org/pdf/1511.05529#page=26
- Linton and Ratcliffe, Fig. 6. The figure plots energies against separation for two circular windows at fixed radius a=d. https://doi.org/10.1063/1.1675932
- Bagmutov et al. prove bound-state existence for several Neumann windows, including zero external field. https://doi.org/10.17586/2220-8054-2022-13-2-156-163
- Exner and Vugalter give small-window bound-state estimates, including the single-window layer case. https://arxiv.org/abs/funct-an/9709003
- Popov studies eigenvalue and band asymptotics for layers coupled through small windows. https://doi.org/10.1023/A:1015975423500
- Borisov studies eigenvalues emerging as a coupling window passes through a critical shape. https://arxiv.org/abs/math-ph/0702023
- Najar and Chogle study spectral dependence on the axes of an elliptical window. https://arxiv.org/abs/2603.14121
- Borisov and Exner derive distant-window splitting for fixed windows in a planar strip. https://arxiv.org/abs/math-ph/0312013
- [Hänel and Weidl, Spectral asymptotics for the Dirichlet Laplacian with a Neumann window (2015)](https://arxiv.org/abs/1511.05529). Establishes the single-window Dirichlet-to-Neumann framework. The angular normalization discrepancy identified in the submitted proof is supported by the displayed calculation on page 26.
- [Popov, Asymptotic Series for the Spectrum of the Schrödinger Operator for Layers Coupled Through Small Windows (2002)](https://www.mathnet.ru/eng/tmf337). Treats ground-state asymptotics for finitely many small apertures and spectral bands for periodic arrangements.
- [Linton and Ratcliffe, Bound states in coupled guides. II. Three dimensions (2004)](https://doi.org/10.1063/1.1675932). Figure 6 investigates separation-dependent energies numerically for identical circular windows of fixed radius.
- [Exner and Vugalter, Bound-state asymptotic estimates for window-coupled Dirichlet strips and layers (1997)](https://arxiv.org/abs/funct-an/9709003). Provides weak-coupling bounds, including the three-dimensional single-window problem.
- [Borisov and Exner, Exponential splitting of bound states in a waveguide with a pair of distant windows (2004)](https://arxiv.org/abs/math-ph/0312013). Concerns distant windows in a planar strip.
- [Borisov, On the spectrum of two quantum layers coupled by a window (2007)](https://arxiv.org/abs/math-ph/0702023). Studies critical window geometry and threshold emergence for coupled layers.
- [Bagmutov et al., On the discrete spectrum of a quantum waveguide with Neumann windows in presence of exterior field (2022)](https://doi.org/10.17586/2220-8054-2022-13-2-156-163). Establishes existence results for multiple Neumann windows.

## 4. Reproducible Computational Verification
All verification scripts are bundled in `./verify/` and were executed by the host in isolation:

| Script | Command | Exit | Key Output |
|---|---|---:|---|
| `audit_a_check.py` | `python3 verify/audit_a_check.py` | `0` | `a=0.06250000  diagonal quotient=-0.391614762  mesh drift=3.2e-12 / a=0.01562500  diagonal quotient=-0.379170450  mesh drift=1e-12 / a=0.0039` |
| `check_main.py` | `python3 verify/check_main.py` | `0` | `Cartesian disk integral confirms the pole normalization. / P, J, S 0.75 0.3 0.8 / a = 2^-3, finite part -0.404480841792 / a = 2^-6, finite p` |

## 5. Manuscript Build & Cold Referee Summary
- **LaTeX Build**: `pdflatex + bibtex` passed (`main.pdf`: `309,553` bytes, `0` undefined citations, `0` undefined references, `1` severe overfull boxes).
- **Cold Referee (`gpt-6.2-astra`)**: **`MINOR_REVISION`** — The proofs establish both the critical-distance asymptotic and the second-eigenvalue law. The coefficient 3/8 survives the cancellation at both constrained minimizers, and the odd-sector interaction error is small enough to preserve it. Monotonicity then justifies the infimum over all admissible separations. The abstract and introduction accurately state the result, including the open case t = 3/8, and use an appropriate scholarly tone. I found no mathematical blocker.
- **Minor Items Flagged Before Journal Submission**:
  - The host build reports one severe overfull box. Its location could not be verified from the supplied build summary. Inspect the flagged line in the log and reflow it before sign-off.
  - The references are consistent with their uses on inspection, though I could not independently verify their metadata. The polar-coordinate calculation in Remark 3.2 is correct. Check the attribution of the missing factor against the cited preprint version, arXiv:1511.05529v1, since that sentence makes a specific claim about another paper.

## 6. 20-Minute Human Expert Reading Map
1. Lemmas 2.1 and 2.2. Check that the trace reduction counts eigenvalues strictly below the probe energy, and that zero extension through the old Dirichlet wall gives odd-sector monotonicity for every D > 2a. This is what makes the local sign test sufficient for the global infimum.
2. Lemmas 4.1 and 4.2. Verify P[f_*] = 3/4, J[f_*] = 3/10 and S[f_*] = 4/5, together with the O(a²) profile error. That error contributes only O(a) when multiplied by the singular coefficient of order 1/a.
3. Proposition 5.1. At each of f₀ and fκ, the two terms of magnitude 3π²/(20a) cancel. The remaining multiplier integral is −πh(0)/4 = −3/8, so the variational squeeze gives F(0) − F(κ) = 3κ²/8 + o(κ²).
4. Proposition 6.1. Radiality removes the term linear in a/D at the single-window minimizer. Completing the square controls the gain from varying the trace over the whole constraint space, giving an interaction error o(κ²) at D ∼ b/κ.
5. Lemma 3.1 and Theorem 1.1. At q_s = κ²√(s/|log κ|), the Bessel correction is e^(−2γ)sκ² + o(κ²). Check the direction of the two strict-count inequalities that bracket λ₂ and give the final coefficient e^(2γ)(t − 3/8).

---
_AI Assistance Transparency: This manuscript and verification dossier were developed with OpenAI Codex (`gpt-6.3-astra` / `gpt-6.2-astra`) under an isolated dual-model cold-audit pipeline. All artifacts are published openly for independent community inspection._

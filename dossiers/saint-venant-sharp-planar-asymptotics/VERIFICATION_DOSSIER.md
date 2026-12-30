# Verification & Adversarial Audit Dossier
## `saint-venant-sharp-planar-asymptotics`

> **Verification Status**: Automated Dual-Model Cold Audit (`gpt-6.2-astra` + `gpt-6.3-astra`) + Host LaTeX Build + Cold Referee (`ACCEPT`) — **Pending Final Human Mathematician Sign-Off**.
> **Target Calibration**: **L4 (Communications on Pure and Applied Mathematics)** · Backup: **L4 (Journal of the European Mathematical Society)** · Desk-Reject Risk: `HIGH`

---

## 1. Main Theorem & Scope Integrity
- **Scope Narrowed from Motivating Problem**: `NO`
- **Proved Theorem**: For all bounded open planar sets of area π, the conjectured small-asymmetry limit equals π²/(4π+8 log 2−π²) ≈ 1.197485060676, strictly below π²/8. The same limit holds for smooth strictly convex domains. The limiting extremal profile is characterized up to translation and rotation.
- **Explicitly Remaining Open**: None.
- **Scope Audit Note**: The theorem resolves the original problem with exactly the requested normalization, coefficient and unrestricted class of bounded open planar sets. Smooth strictly convex recovery and the characterization of asymptotically extremizing sequences strengthen the original claim. The profile conclusion correctly specifies first-order convergence in symmetric difference, without claiming boundary regularity. No substantive proof gap was identified in the supplied note.

## 2. Adversarial Stress-Test Record (What Tried to Break This Proof)
### Caught & Resolved During Pipeline Review
- `2026-12-29T16:53:54Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T16:57:40Z` — `audit_a_done` flagged **`REVISE`** (next stage: `PROVE`)
- `2026-12-29T17:02:32Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`

### Independent Cold-Review Clearances
- **[Cold Audit A (gpt-6.2-astra, Adversarial + Code)] Verdict: PASS**: The proof establishes the coefficient π²/(4π+8 log 2−π²) = 1.197485060676 for all bounded open sets of area π, with the same limit for smooth strictly convex domains. The compactness argument handles holes and escaping components: (18) controls the trace error after taking the sequence limit at fixed d, and the second bound in (23) rules out a vanishing normalized trace. The dual equality conditions, together with best-disk centering, determine the limiting profile up to rotation. Smooth recovery attains the coefficient, strictly below π²/8. The new verify/audit_a_check.py passed 2,500 radial interval tests, 126 subordination checks, and 15 domain tests. The existing check_main.py also passed.
- **[Cold Audit B (gpt-6.3-astra, Independent Math + Novelty)] Verdict: PASS**: The proof is rigorous and establishes the claimed coefficient, smooth strictly convex recovery, and limiting profile in measure. The localized energy identity, radial compactness argument, exclusion of a vanishing trace, sharp dual Fourier inequality, equality classification, and diagonal recovery all check out. The numerical coefficient independently evaluates to 1.197485060676142. Live literature searches found established quadratic stability estimates and related second-variation formulas, but no previous determination of this exact planar asymptotic coefficient or extremal profile. The arbitrary-domain compactness argument and sharp optimization constitute a genuinely nontrivial contribution.

## 3. Novelty Boundary & Prior-Work Comparison
The supplied literature and benchmark lists were empty. Independent searches found no prior determination of this exact coefficient or limiting profile. [Brasco–De Philippis–Velichkov](https://arxiv.org/abs/1306.0392) establish quadratic stability, [Barbato–Salerno](https://arxiv.org/abs/2606.27031) establish local stability for nearly spherical sets, and [Guerra–Machado–Ramos](https://arxiv.org/abs/2609.07772) obtain computable global constants without numerical optimization. The present result makes a substantive advance through its exact asymptotic coefficient and rigidity. Five independently located journal benchmarks inform calibration. (1) [Bucur–Lamboley–Nahon–Prunier, CPAM](https://doi.org/10.1002/cpa.70021) obtain sharp stability exponents for the Dirichlet spectrum, with considerably broader spectral scope. (2) [Milman, CPAM](https://doi.org/10.1002/cpa.70020) resolves substantial regimes of difficult isoperimetric conjectures through a more general geometric framework. (3) [Frank–Larson, CPAM](https://doi.org/10.1002/cpa.70019) extend semiclassical inequalities and derive spectral optimization consequences across dimensions. (4) [König, JEMS](https://ems.press/journals/jems/articles/14298462) proves attainment of the optimal Sobolev stability constant, including fractional variants. The present explicit coefficient is especially attractive by comparison, although its dimensional scope is narrower. (5) [Cavalletti–Manini, JEMS](https://doi.org/10.4171/JEMS/1532) classify isoperimetric equality cases across substantially more general geometric settings. The direct compactness argument for arbitrary open sets and the exact holomorphic dual optimization justify an ambitious submission. Nevertheless, the manuscript has narrower reach than most of these benchmarks. Both recommended journals are stretches, selected because the supplied ladder excludes the natural unsaturated intermediate alternatives. JEMS provides a different publisher, not a safer acceptance probability. Literature priority remains provisional.

### Specific Prior Results Checked Against This Theorem
- Brasco, De Philippis and Velichkov, Theorem 3.3 and Lemma 3.4, give local torsion stability and its second variation. https://arxiv.org/abs/1306.0392
- Barbato and Salerno, Theorem 1.2, gives local H^{1/2} stability for nearly spherical sets. https://arxiv.org/abs/2606.27031
- Guerra, Machado and Ramos, Theorem 1.2, gives a computable global Saint-Venant constant and explicitly leaves its numerical optimization open. https://arxiv.org/abs/2609.07772
- Bianchini, Croce and Henrot, Theorem 2.13, determines the analogous planar perimeter asymptotic. https://arxiv.org/abs/1507.08189
- Littlewood, On Inequalities in the Theory of Functions, is the cited source for subordination. Section 6 independently proves the comparison and its required equality condition. https://doi.org/10.1112/plms/s2-23.1.481
- [Brasco, De Philippis and Velichkov, Faber–Krahn inequalities in sharp quantitative form](https://arxiv.org/abs/1306.0392). Theorem 3.3 and Lemma 3.4 establish local coercivity and the relevant second variation, without optimizing the asymptotic Fraenkel quotient.
- [Guerra, Machado and Ramos, On the effective sharp stability of the Faber–Krahn inequality](https://arxiv.org/abs/2609.07772). Theorem 1.2 provides a computable global Saint-Venant stability constant. The authors explicitly leave numerical optimization aside.
- [Barbato and Salerno, Local stability for a class of Saint-Venant type inequalities](https://arxiv.org/abs/2606.27031). Theorem 1.2 establishes local Sobolev stability for nearly spherical domains.
- [Cicalese and Leonardi, Best constants for the isoperimetric inequality in quantitative form](https://arxiv.org/abs/1101.0169). Establishes analogous asymptotic results for perimeter.
- [Bianchini, Croce and Henrot, On the quantitative isoperimetric inequality in the plane](https://arxiv.org/abs/1507.08189). Theorem 2.13 concerns the planar perimeter deficit.
- [Littlewood, On Inequalities in the Theory of Functions](https://doi.org/10.1112/plms/s2-23.1.481). Classical subordination principle underlying the circle comparison in Section 6.

## 4. Reproducible Computational Verification
All verification scripts are bundled in `./verify/` and were executed by the host in isolation:

| Script | Command | Exit | Key Output |
|---|---|---:|---|
| `audit_a_check.py` | `python3 verify/audit_a_check.py` | `0` | `2500 radial interval profiles, largest extra length / energy = 0.99999974 / 126 radial subordination checks, R* = 5.246984295263 / 15 discon` |
| `check_main.py` | `python3 verify/check_main.py` | `0` | `Sharp quotient 1.197485060676, ellipse 1.233700550136 / N= 1  linearized 1.233700308  1.233529997  1.233689977  1.233700142 / N= 3  lineariz` |

## 5. Manuscript Build & Cold Referee Summary
- **LaTeX Build**: `pdflatex + bibtex` passed (`main.pdf`: `287,414` bytes, `0` undefined citations, `0` undefined references, `0` severe overfull boxes).
- **Cold Referee (`gpt-6.2-astra`)**: **`ACCEPT`** — The proof establishes the claimed constant for all bounded open planar sets of area π, realizes the same limit with smooth strictly convex domains, and identifies the first-order profile in measure for every choice of best disks. The compactness argument accounts for area far from the circle, and the dual circle inequality gives both the exact constant and the equality cases needed for rigidity. The numerical value and the strict comparison with ellipses check out. The abstract and introduction state the scope accurately and use appropriate scholarly language.
- **Minor Items Flagged Before Journal Submission**:
  - For clarity in Proposition 2.1, one sentence could specify that the initial subsequence may be chosen to realize the original liminf before the compactness extraction.
  - The external citation records were unavailable for independent verification. At sign-off, confirm the identifiers and theorem numbers for the 2026 Barbato–Salerno and Guerra–Machado–Ramos preprints. Both citations supply historical context, and the proof is self-contained.

## 6. 20-Minute Human Expert Reading Map
1. Lemma 2.3 and Proposition 2.1. On each ray, a positivity interval that starts at a zero has length at most its integral of |∂ₛv+χ|². Check that the O(t²) area error thereby contributes only O(dt²) to the moment on [−d,2d].
2. Proposition 2.1. Retaining the exterior area F_d gives the second lower bound for D/t². If a/t tends to zero, centering gives f=0, so that bound is at least one while D/t² tends to zero. This justifies normalization by the trace mass even for sequences of unbounded diameter.
3. Lemma 3.2. Check strictness in the integral-means comparison and in the subsequent optimization over the mean. Together they force the disk map to be a rotated square and the dual mean to vanish, giving precisely the rotations of sgn(cos 2θ).
4. Theorems 3.1 and 1.2. Antipodal pairing gives the centered L¹ norm. The two orthogonal zeros of the continuous extremal profile force the residual first harmonic to vanish, which yields the stated rigidity for any best disk.
5. Proposition 4.1 and Theorem 1.1. Check the exact negative moment term −τ²‖h‖₂² and the O_h(τ²) gradient error in the harmonic correction. The diagonal choice of τ for each Fourier truncation then gives smooth strictly convex recovery without uniform error estimates in the truncation degree.

---
_AI Assistance Transparency: This manuscript and verification dossier were developed with OpenAI Codex (`gpt-6.3-astra` / `gpt-6.2-astra`) under an isolated dual-model cold-audit pipeline. All artifacts are published openly for independent community inspection._

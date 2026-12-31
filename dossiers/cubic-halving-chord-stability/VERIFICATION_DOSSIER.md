# Verification & Adversarial Audit Dossier
## `cubic-halving-chord-stability`

> **Verification Status**: Automated Dual-Model Cold Audit (`gpt-6.2-astra` + `gpt-6.3-astra`) + Host LaTeX Build + Cold Referee (`ACCEPT`) — **Pending Final Human Mathematician Sign-Off**.
> **Target Calibration**: **L2 (Proceedings of the American Mathematical Society)** · Backup: **L3 (Discrete & Computational Geometry)** · Desk-Reject Risk: `HIGH`

---

## 1. Main Theorem & Scope Integrity
- **Scope Narrowed from Motivating Problem**: `NO`
- **Proved Theorem**: Every closed unit-speed Lipschitz planar curve of length 2π satisfies 1−M₃(γ) ≥ d(γ)⁴/25,000,000. The power four is optimal. The exact global critical exponent is three, with equality through that exponent precisely for once-traversed circles.
- **Explicitly Remaining Open**: None. The explicit constant is not optimized.
- **Scope Audit Note**: The theorem resolves the entire original problem, with an explicit universal constant, optimal power, and equality classification. No symmetry, convexity, smoothness, or perturbative assumption has been added. The manuscript correctly acknowledges that [Schubr, Corollary 1.2 and Proposition 5.2](https://research.luminaryoddities.org/LO-2026-0870/v/2/read) already establishes the qualitative critical exponent and that [blakestone-x](https://github.com/blakestone-x/math/blob/8992405ff05d85c60a58e468f447f774142457a8/Geometry/Exner-Fraas-Harrell-MeanChord-Local-Critical-Exponent-Correction-20261227/critical-line.md) obtains local quartic stability under uniform tangent closeness. The genuinely new contribution appears to be global quartic stability in the original L² tangent distance. Fresh searches found no earlier proof of that estimate.

## 2. Adversarial Stress-Test Record (What Tried to Break This Proof)
### Caught & Resolved During Pipeline Review
- `2026-12-29T13:50:16Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T13:53:08Z` — `audit_a_done` flagged **`REVISE`** (next stage: `PROVE`)
- `2026-12-29T13:55:54Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T13:58:21Z` — `audit_a_done` flagged **`REVISE`** (next stage: `AUDIT`)
- `2026-12-29T13:59:17Z` — `audit_b_done` flagged **`REVISE`** (next stage: `PARKED`)
- `2026-12-31T06:08:10Z` — `prove` R2 returned **`PROVED`** -> `AUDIT`
- `2026-12-31T06:20:33Z` — `audit_b_done` flagged **`REVISE`** (next stage: `AUDIT`)
- `2026-12-31T06:20:35Z` — `audit_a_done` flagged **`REVISE`** (next stage: `PROVE`)
- `2026-12-31T06:26:52Z` — `prove` R2 returned **`PROVED`** -> `AUDIT`

### Independent Cold-Review Clearances
- **[Cold Audit A (gpt-6.2-astra, Adversarial + Code)] Verdict: PASS**: The proof establishes 1−M₃ ≥ d⁴/25,000,000 for every closed unit-speed Lipschitz planar curve. The radial estimate covers zero and constant radii, and the nonnegative integral in (7) justifies the exchange at coalescing roots. The Fourier estimate recovers the original tangent in either orientation. Along the smooth test family, d² ∼ ε²/2 and 1−M₃ ∼ (34/225)ε⁴, so (1−M₃)/d⁴ → 136/225 and every smaller power fails. Equality and the critical exponent follow as stated. The new verify/audit_a_check.py and the existing verify/check_main.py both exited successfully.
- **[Cold Audit B (gpt-6.3-astra, Independent Math + Novelty)] Verdict: PASS**: The proof is mathematically sound. The radial comparison, integration at fixed angular momentum, endpoint cases, Fourier recovery, and sharpness expansion all check out. The stated constant is valid, and the limiting deficit ratio is 136/225. The qualitative critical exponent and equality classification were already established by Schubr, while local quartic stability was established by blakestone-x. The genuinely new contribution is the explicit global quartic stability estimate for the entire unit-speed Lipschitz class. I found no prior proof of that estimate or direct routine deduction from the cited results.

## 3. Novelty Boundary & Prior-Work Comparison
Five verified benchmarks support an L2 assessment. [Wang and Wang (2024)](https://doi.org/10.1090/proc/16555) establish two restricted cases of a planar isoperimetric conjecture. The present theorem has stronger global coverage. [Bevan (2026)](https://doi.org/10.1090/proc/17936) determines a sharp median Poincaré constant and extremals, comparable in focus and technical scale. [Barber et al. (2023)](https://doi.org/10.1090/proc/16439) establish lattice isoperimetric stability across a broader family of geometries. [Myroshnychenko et al. (2026)](https://doi.org/10.1007/s00454-025-00758-x) prove dimension-free simplex slicing stability, a particularly close methodological benchmark with substantially broader reach. [Hynd (2026)](https://doi.org/10.1007/s00454-025-00779-6) proves extremality for two families of constant-width bodies with greater geometric breadth. The manuscript merits publication as a focused quantitative refinement. Its reliance on Schubr's existing factorization limits the case for L3. The supplied ladder is truncated, and both named journals are saturated. These are conditional subject-fit recommendations from different publishers, with the backup a higher-risk stretch. No realistic unsaturated pair is identifiable from the visible ladder.

### Specific Prior Results Checked Against This Theorem
- Schubr, The sharp third moment of a closed curve about its centroid, edition 2, Corollary 1.2, Lemmas 4.2–4.3 and Proposition 5.2. The global qualitative inequality, equality cases, sharp threshold and strict inverse-branch comparison already appear here. https://research.luminaryoddities.org/LO-2026-0870/v/2/read
- blakestone-x, antipodal.md §2 and critical-line.md §§1–3, commit 8992405ff05d85c60a58e468f447f774142457a8. These notes give the tangent perturbation, its cubic quartic coefficient and stability under uniform tangent closeness. The present proof supplies the explicit global L² tangent estimate.
- Dietze, Kachmar and Lotoreichik, Theorem 1.3, Proposition 5.6 and Remark 5.7. Their centrally symmetric radial examples yield supercritical halving-chord counterexamples. https://doi.org/10.4171/JST/534
- Exner, Harrell and Loss, Proposition 2.1 and Theorem 2.2, give the global chord inequality through p=2. https://arxiv.org/pdf/math-ph/0508060
- Exner, Fraas and Harrell, Theorem 2, equation (7), report 5/2 at half separation. Page 7 prints a factor of 2 for the ordered integral. Ordering both pairs of variables gives 4, as equation (14) states. https://arxiv.org/pdf/math-ph/0703020v1
- [Schubr, The sharp third moment of a closed curve about its centroid, edition 2 (2026)](https://research.luminaryoddities.org/LO-2026-0870/v/2/read). Corollary 1.2 establishes the qualitative global theorem. Lemmas 4.2–4.3 supply the underlying inverse-branch comparison.
- [blakestone-x, Critical mean-chord exponent (2026)](https://github.com/blakestone-x/math/blob/8992405ff05d85c60a58e468f447f774142457a8/Geometry/Exner-Fraas-Harrell-MeanChord-Local-Critical-Exponent-Correction-20261227/critical-line.md). Establishes local quartic coercivity under uniform tangent closeness and the fourth-order perturbation coefficient.
- [blakestone-x, The local antipodal mean-chord critical exponent is 3, not 5/2 (2026)](https://github.com/blakestone-x/math/blob/8992405ff05d85c60a58e468f447f774142457a8/Geometry/Exner-Fraas-Harrell-MeanChord-Local-Critical-Exponent-Correction-20261227/antipodal.md). Gives the corrected Hessian and perturbation family.
- [Dietze, Kachmar and Lotoreichik, Isoperimetric inequalities for inner parallel curves (2024)](https://ems.press/content/serial-article-files/48818). Proposition 5.6 and Remark 5.7 establish the symmetric perturbation threshold and identify cubic degeneracy.
- [Exner, Fraas and Harrell, On the critical exponent in an isoperimetric inequality for chords (2007)](https://arxiv.org/pdf/math-ph/0703020v1). The factor-of-two error identified in Section 6 is confirmed by the ordered integral on page 7.
- [Exner, Harrell and Loss, Inequalities for means of chords, with application to isoperimetric problems (2006)](https://arxiv.org/pdf/math-ph/0508060). Establishes the earlier global range through exponent two.

## 4. Reproducible Computational Verification
All verification scripts are bundled in `./verify/` and were executed by the host in isolation:

| Script | Command | Exit | Key Output |
|---|---|---:|---|
| `audit_a_check.py` | `python3 verify/audit_a_check.py` | `0` | `Exact positivity certificate for (4) and the final constant passed. / Direct action passed at zero radius and at root separation 1e-14. / Ph` |
| `check_main.py` | `python3 verify/check_main.py` | `0` | `Polynomial identity and constant checks passed. / Smallest sampled (R-1)/(u(3-u)) = 0.004631441 / Exact Taylor coefficient checks passed. / ` |

## 5. Manuscript Build & Cold Referee Summary
- **LaTeX Build**: `pdflatex + bibtex` passed (`main.pdf`: `281,264` bytes, `0` undefined citations, `0` undefined references, `0` severe overfull boxes).
- **Cold Referee (`gpt-6.2-astra`)**: **`ACCEPT`** — Theorem 1 proves the stated global quartic bound for every closed unit-speed Lipschitz planar curve. The radial estimate covers curves with a vanishing halving chord, and the Fourier argument recovers the tangent distance in both orientations. Proposition 8 verifies optimality along a smooth, exactly closed family. The introduction credits the prior qualitative endpoint result and identifies the global stability estimate as the contribution. The abstract and introduction are appropriate for the venue.
- **Minor Items Flagged Before Journal Submission**:
  - I verified both blakestone-x notes at the cited GitHub revision. I could not independently inspect edition 2 of Schubr’s preprint. At sign-off, check the references to its Corollary 1.2, Lemmas 4.2–4.3, and Proposition 5.2 against that edition. The manuscript supplies the calculations needed for its own results.

## 6. 20-Minute Human Expert Reading Map
1. Lemma 4. When the minimum radius is zero, j vanishes. Splitting the half-period at a maximum still gives two copies of the radial integral without requiring an angular lift.
2. Lemma 5. The displayed polynomial factorization checks exactly. The quotient bound of 1/216 implies the claimed excess after taking the square root because u(3−u) ≤ 9/4.
3. Lemma 6 and Proposition 3. In the fixed-j integration, dy/dD = ℓ. The resulting remainder gives the coefficient 9η/32 = 27/256000 > 1/10000 in front of the fourth power of the radial oscillation.
4. Lemma 7 and Theorem 1. The frequency-two coefficient of |T|² controls the smaller circular mode. Combining d² ≤ 34E with the variance estimate gives a coefficient below 4545 in front of √(1−M₃), within the stated bound of 5000.
5. Proposition 8 and Corollary 2. The quartic deficit coefficient 34/225 and d² = ε²/2 + O(ε⁴) give the limiting ratio 136/225. The quadratic coefficient p(p−3)/9 is positive for every fixed p > 3.

---
_AI Assistance Transparency: This manuscript and verification dossier were developed with OpenAI Codex (`gpt-6.3-astra` / `gpt-6.2-astra`) under an isolated dual-model cold-audit pipeline. All artifacts are published openly for independent community inspection._

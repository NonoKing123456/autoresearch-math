# Verification & Adversarial Audit Dossier
## `pal-triangle-sharp-local-stability`

> **Verification Status**: Automated Dual-Model Cold Audit (`gpt-6.2-astra` + `gpt-6.3-astra`) + Host LaTeX Build + Cold Referee (`ACCEPT`) — **Pending Final Human Mathematician Sign-Off**.
> **Target Calibration**: **L3 (Discrete & Computational Geometry)** · Backup: **L2 (Proceedings of the American Mathematical Society)** · Desk-Reject Risk: `MEDIUM`

---

## 1. Main Theorem & Scope Integrity
- **Scope Narrowed from Motivating Problem**: `NO`
- **Proved Theorem**: As δ↓0, F(δ)=2δ/(3√3)+64δ²/(9√3)+O(δ³). The proposed width-one kites realize every sufficiently small positive Hausdorff distance and attain the infimum up to O(δ³).
- **Explicitly Remaining Open**: None for the requested asymptotics. Exact minimization by kites at fixed positive distance remains unresolved.
- **Scope Audit Note**: The theorem resolves the original conjecture for all planar convex bodies of minimum width one, strengthening the requested o(δ²) remainder to O(δ³). It also establishes realizability at every sufficiently small distance. The distinction between second-order optimality and exact kite minimization is stated honestly. No substantive proof gap emerged from the editorial review.

## 2. Adversarial Stress-Test Record (What Tried to Break This Proof)
### Caught & Resolved During Pipeline Review
- `2026-12-29T16:13:39Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T16:18:17Z` — `audit_a_done` flagged **`REVISE`** (next stage: `PROVE`)
- `2026-12-29T16:21:55Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T16:25:44Z` — `audit_a_done` flagged **`REVISE`** (next stage: `PARKED`)
- `2026-12-31T07:23:03Z` — `prove` R2 returned **`PROVED`** -> `AUDIT`

### Independent Cold-Review Clearances
- **[Cold Audit A (gpt-6.2-astra, Adversarial + Code)] Verdict: PASS**: The proof establishes the claimed expansion with a uniform O(δ³) remainder. The tilted-width argument covers every deepest point, including both endpoints of a flat face. For the kites, inequalities (21)–(22) force every optimal placement to have rotation O(t²), which gives the matching distance estimate through second order. Continuity then realizes every sufficiently small δ. The new independent script in verify/audit_a_check.py passed on 200 asymmetric width-one polygons, including 100 with flat deepest faces. At t = 10⁻¹², the axial kite fit gave a normalized quadratic coefficient of 7.111111111113, consistent with 64/9. The existing check_main.py also passed.
- **[Cold Audit B (gpt-6.3-astra, Independent Math + Novelty)] Verdict: PASS**: The proof rigorously establishes the claimed expansion with a uniform O(δ³) remainder. The maximum-area triangle argument, strict first-order localization, tilted-width cap estimates, and comparison-triangle bounds are valid. The kite calculation correctly accounts for arbitrary translations and rotations of the closest triangle and independently recovers both coefficients. Compactness, asymptotic uniformity, and realization of every sufficiently small distance are adequately justified. Live literature searches found no prior proof or routine corollary yielding these sharp coefficients. The result appears genuinely novel and nontrivial.

## 3. Novelty Boundary & Prior-Work Comparison
Fresh searches found no prior determination of either sharp local coefficient. [Lucardesi–Zucco (2025)](https://doi.org/10.1007/s12220-025-01931-7) establish the optimal exponent with an explicitly nonoptimal Hausdorff constant. [Fodor–Sagmeister (2026)](https://arxiv.org/abs/2606.02882) establish optimal-order stability for ball-convex bodies without determining this expansion. Five independently located journal benchmarks support the calibration. In Discrete & Computational Geometry, [Stability of Simplex Slicing (2026)](https://doi.org/10.1007/s00454-025-00758-x) has substantially greater dimensional breadth, [A Stability Version of the Jones Opaque Set Inequality (2026)](https://doi.org/10.1007/s00454-026-00835-9) is a particularly close planar stability benchmark, and [On the Banach–Mazur Distance in Small Dimensions (2025)](https://doi.org/10.1007/s00454-024-00641-1) resolves several exact distance problems with broader scope. In Proceedings of the American Mathematical Society, [Wang–Wang (2024)](https://doi.org/10.1090/proc/16555) establish two cases of a planar isoperimetric conjecture, while [Artstein-Avidan–Putterman (2025)](https://doi.org/10.1090/proc/17428) prove several multidimensional consequences of Godbersen’s conjecture. The present result has competitive precision and a genuinely nontrivial localization argument, although its narrow planar scope limits its reach. L3 is defensible and L2 is realistic. Both named venues are conditional recommendations because the supplied ladder is truncated and every visible suitable venue is saturated. No credible unsaturated pair is identifiable from the supplied entries. The publishers are distinct, Springer and AMS.

### Specific Prior Results Checked Against This Theorem
- Lucardesi and Zucco, Three Quantitative Versions of the Pál Inequality (2025). Theorem 1.2 and Remark 1.4 give the global constant 1/(25√5). Section 6 proves sharpness of the exponent using isosceles triangles and leaves the sharp local coefficients open. https://arxiv.org/pdf/2405.18294
- Fodor and Sagmeister, Optimal stability of Pál's isominwidth inequality for ball convex bodies in planes of constant curvature (2026). Theorem 1.2 and Corollary 5.4 establish optimal linear order for the ball-convex problem. https://arxiv.org/pdf/2606.02882
- I. Lucardesi and D. Zucco, [Three Quantitative Versions of the Pál Inequality](https://doi.org/10.1007/s12220-025-01931-7), Journal of Geometric Analysis 35, 102 (2025). Theorem 1.2, Remark 1.4 and Section 6 establish linear stability with an explicitly nonoptimal constant and sharp exponent.
- F. Fodor and Á. Sagmeister, [Optimal stability of Pál's isominwidth inequality for ball convex bodies in planes of constant curvature](https://arxiv.org/abs/2606.02882) (2026). Theorem 1.2 and Corollary 5.4 establish optimal stability order for ball convex bodies without determining the claimed Euclidean coefficients.

## 4. Reproducible Computational Verification
All verification scripts are bundled in `./verify/` and were executed by the host in isolation:

| Script | Command | Exit | Key Output |
|---|---|---:|---|
| `audit_a_check.py` | `python3 verify/audit_a_check.py` | `0` | `t=1e-2: axial normalized quadratic coefficient 7.133830184419 / t=1e-3: axial normalized quadratic coefficient 7.113304790884 / t=1e-5: axia` |
| `check_main.py` | `python3 verify/check_main.py` | `0` | `t=0.02000  distance coefficient 0.6008524  normalized area coefficient 7.1583663 / t=0.01000  distance coefficient 0.5919467  normalized are` |

## 5. Manuscript Build & Cold Referee Summary
- **LaTeX Build**: `pdflatex + bibtex` passed (`main.pdf`: `262,589` bytes, `0` undefined citations, `0` undefined references, `0` severe overfull boxes).
- **Cold Referee (`gpt-6.2-astra`)**: **`ACCEPT`** — The proof establishes the conjectured coefficients with a uniform O(δ³) remainder. The lower bound applies to every width-one convex body at distance δ, and the kite construction gives the matching upper bound at every sufficiently small prescribed distance. The manuscript correctly leaves exact kite optimality open. The abstract and introduction describe the result and its geometric argument in scholarly terms.
- **Minor Items Flagged Before Journal Submission**:
  - The bibliography is internally consistent. I could not independently verify the cited theorem numbers against the source texts. The proof of the new asymptotic formula is self-contained.

## 6. 20-Minute Human Expert Reading Map
1. Lemma 2 and Proposition 3. Check that the coefficient 1/2 can occur for at most one index at a given normal. Compactness then gives the strict gap that forces the two smaller cap heights to be O(δ²).
2. Lemma 4. At tilt r=t/4, the two-point area bound gives X₊−X₋=O(t) and locates every deepest point. At r=t−Mt², the inequality b−r≥r|X₀| absorbs the potentially negative term in the three-point bound and yields A/L≥t+3t²/2−O(t³).
3. Lemma 5 and Proposition 6. The segments from the base endpoints reach depth t²/3+O(t³) at x=±ℓ, giving the distance correction −t²/6. With this correction, minimizing max{β,3t²/2}−β/3 gives t² and hence the normalized coefficient 64/9.
4. Lemma 7 and Theorem 1. Taking the larger of the two lower-edge bounds first forces the rotation angle to be O(t²). Averaging them then cancels horizontal translation and recovers the matching distance expansion. Continuity between t=0 and t=3δ supplies a kite at the prescribed distance without requiring monotonicity.

---
_AI Assistance Transparency: This manuscript and verification dossier were developed with OpenAI Codex (`gpt-6.3-astra` / `gpt-6.2-astra`) under an isolated dual-model cold-audit pipeline. All artifacts are published openly for independent community inspection._

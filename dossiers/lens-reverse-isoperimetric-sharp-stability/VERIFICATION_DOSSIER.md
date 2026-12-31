# Verification & Adversarial Audit Dossier
## `lens-reverse-isoperimetric-sharp-stability`

> **Verification Status**: Automated Dual-Model Cold Audit (`gpt-6.2-astra` + `gpt-6.3-astra`) + Host LaTeX Build + Cold Referee (`ACCEPT`) — **Pending Final Human Mathematician Sign-Off**.
> **Target Calibration**: **L3 (Discrete & Computational Geometry)** · Backup: **L2 (Proceedings of the American Mathematical Society)** · Desk-Reject Risk: `MEDIUM`

---

## 1. Main Theorem & Scope Integrity
- **Scope Narrowed from Motivating Problem**: `NO`
- **Proved Theorem**: For every n ≥ 3 and η ≤ a ≤ 1−η, the stated hypotheses imply 0 ≤ r(K)−(1−a) ≍ Δ(K) and d(K) ≤ C(n,η)Δ(K)^(2/n). For each fixed admissible a, equal-area four-ball intersections K_h satisfy Δ(K_h) ≍ h^(n/2) and d(K_h) ≍ h. Consequently, the exponent 2/n is optimal.
- **Scope Audit Note**: The theorem retains every original hypothesis, the uniform estimate, arbitrary intersections, and optimality for every fixed admissible lens. It strengthens the original conclusion through two-sided comparability of the inradius and volume deficits. No substantive proof gap emerged from this editorial review.

## 2. Adversarial Stress-Test Record (What Tried to Break This Proof)
### Caught & Resolved During Pipeline Review
- `2026-12-29T14:05:46Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T14:07:38Z` — `audit_b_done` flagged **`REVISE`** (next stage: `AUDIT`)
- `2026-12-29T14:09:18Z` — `audit_a_done` flagged **`REVISE`** (next stage: `PROVE`)
- `2026-12-29T14:15:23Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T14:18:56Z` — `audit_a_done` flagged **`REVISE`** (next stage: `PARKED`)
- `2026-12-31T06:22:44Z` — `prove` R2 returned **`PROVED`** -> `AUDIT`

### Independent Cold-Review Clearances
- **[Cold Audit A (gpt-6.2-astra, Adversarial + Code)] Verdict: PASS**: The proof establishes the uniform exponent 2/n and its optimality for every fixed admissible a. Lemma 1 controls the area loss uniformly even when the contact directions approach an antipodal pair, and its estimates pass to infinite ball families with the contact set fixed. The cutoff argument covers the endpoint where the cutoff equals the inradius. In the sharpness construction, the area correction is O(h^{n/2}) = o(h), and the two half-width estimates give a lower bound uniform over all isometries. Both verification scripts passed. The new verify/audit_a_check.py independently integrated exposed sphere faces for 12 bodies, checked nine cutoff paths including both endpoints, and measured three-dimensional relative volume-excess powers between 1.49914 and 1.49996.
- **[Cold Audit B (gpt-6.3-astra, Independent Math + Novelty)] Verdict: PASS**: The proof is mathematically rigorous. The finite-family approximation, radial comparison, uniform slope gap in Lemma 1, cutoff differentiation, ridge-area estimate, and equal-area sharpness construction all withstand independent checking. The constants are uniform over the prescribed parameter range. The two width estimates correctly establish sharpness against arbitrary Euclidean isometries. Live literature searches confirmed the cited qualitative inequalities and planar stability results, but found no prior proof of the higher-dimensional sharp exponent or the linear inradius–volume deficit equivalence. The uniform slope gap and ridge analysis constitute a substantive quantitative advance beyond the existing cutoff argument.

## 3. Novelty Boundary & Prior-Work Comparison
Fresh searches found no prior proof of the final theorem. Drach–Tatarko established the [reverse inradius inequality](https://arxiv.org/abs/2303.02294), [planar stability](https://doi.org/10.1112/blms.70292), and [higher-dimensional volume minimization](https://arxiv.org/abs/2610.40291). Their cutoff comparison is substantial inherited machinery. The uniform slope gap, sharp ridge estimate and matching construction constitute meaningful new contributions. Five published benchmarks support the calibration. (1) [Stability of Simplex Slicing](https://doi.org/10.1007/s00454-025-00758-x), DCG 2026, is the closest analogue, with stronger dimension independence. (2) [Optimal Area-Sensitive Bounds for Polytope Approximation](https://doi.org/10.1007/s00454-025-00815-5), DCG, develops broader approximation machinery. (3) [Strengthened inequalities for the mean width and the ℓ-norm](https://doi.org/10.1007/s00208-025-03228-0), Mathematische Annalen 2025, covers multiple extremal inequalities with near-optimal stability, whereas this manuscript obtains exact sharpness for a narrower problem. (4) [On unbalanced difference bodies and Godbersen’s conjecture](https://doi.org/10.1090/proc/17428), Proc. AMS 2025, provides a comparable concise advance on a classical convex-geometric problem. (5) [Polynomial bounds in Koldobsky’s discrete slicing problem](https://doi.org/10.1090/proc/16753), Proc. AMS 2024, offers a comparable focused quantitative improvement. L3 is defensible and L2 is realistic after shortening the inherited arguments. Both selected journals are flagged as saturated. They are conditional recommendations because the supplied ladder is truncated and contains no credible unsaturated pair for this subject. Duke would be an excessive reach.

### Specific Prior Results Checked Against This Theorem
- Drach and Tatarko, Reverse isoperimetric problems under curvature constraints. Establishes the reverse inradius inequality in arbitrary dimension. https://arxiv.org/abs/2303.02294
- Drach and Tatarko, A complete solution to the reverse isoperimetric problem for λ-convex bodies. Sections 2–3 contain the spherical comparison and cutoff arguments credited in the proof. https://arxiv.org/html/2610.40291v1
- Drach and Tatarko, Stability of reverse isoperimetric inequalities in the plane. The stability results concern dimension two. https://doi.org/10.1112/blms.70292
- Badalov, Sharp Hausdorff stability of the planar reverse isoperimetric inequality. This manuscript reports a sharp linear estimate on compact interior perimeter ranges in dimension two. https://doi.org/10.6084/m9.figshare.35185606
- Drach and Tatarko, [Reverse isoperimetric problems under curvature constraints](https://arxiv.org/abs/2303.02294), Theorem B. Establishes the qualitative reverse inradius inequality in arbitrary dimension.
- Drach and Tatarko, [Stability of reverse isoperimetric inequalities in the plane](https://doi.org/10.1112/blms.70292). Establishes planar stability estimates.
- Drach and Tatarko, [A complete solution to the reverse isoperimetric problem for λ-convex bodies](https://arxiv.org/abs/2610.40291), Sections 2–3. Establishes the qualitative volume inequality and develops the spherical comparison and cutoff machinery. Its cutoff derivative degenerates at the lens endpoint, so the claimed linear deficit comparison requires additional arguments.

## 4. Reproducible Computational Verification
All verification scripts are bundled in `./verify/` and were executed by the host in isolation:

| Script | Command | Exit | Key Output |
|---|---|---:|---|
| `audit_a_check.py` | `python3 verify/audit_a_check.py` | `0` | `12 independent sphere-face tests, G/(M D) in [0.01859264, 0.47675477] / b=0.12 ridge area and relative excess powers [1.50064869 1.49914314]` |
| `check_main.py` | `python3 verify/check_main.py` | `0` | `n=3 a=0.20  powers for a-b, volume gap, area cut, volume cut: 1.5060 1.4917 1.5060 2.4917 / n=3 a=0.50  powers for a-b, volume gap, area cut` |

## 5. Manuscript Build & Cold Referee Summary
- **LaTeX Build**: `pdflatex + bibtex` passed (`main.pdf`: `295,742` bytes, `0` undefined citations, `0` undefined references, `0` severe overfull boxes).
- **Cold Referee (`gpt-6.2-astra`)**: **`ACCEPT`** — The proof establishes Theorem 1.1 for arbitrary intersections of unit balls, with constants uniform over the stated range of lens parameters. The four-ball construction preserves surface area exactly, and its Hausdorff lower bound holds over all isometries. I found no mathematical gap or scope overclaim. The abstract and introduction use appropriate scholarly language.
- **Minor Items Flagged Before Journal Submission**:
  - Workspace restrictions prevented independent verification of the arXiv and Crossref records. At sign-off, confirm the three bibliography entries, particularly that arXiv:2610.40291 has the stated title and that its Sections 2–3 support the attributions. The manuscript supplies its own proofs of both cited comparisons.

## 6. 20-Minute Human Expert Reading Map
1. Lemma 2.1 — In each spherical Voronoi cell, extending a meridian interval to a full hemisphere increases the weighted fraction above the radial threshold. Summing requires weighting by each original interval’s mass.
2. Proposition 3.1 — The cap estimate locates two nearly antipodal contacts. The patch bounded away from the ridge then gives t ≤ C(σ + G) for each defining center. Integrating this bound over active centers is what yields D ≤ CG despite the weight vanishing at the ridge.
3. Lemma 4.1 — Along the constant-area cutoff path, the truncated region contributes strictly positively to the volume derivative. On the untruncated region, the ratio ymτ/(n−1) ≥ Rβ(y) gives the required sign.
4. Lemma 5.1 — The flux identity accounts for the area added by the cutting plane. On the face with εγ ≤ 0, the integrand stays uniformly positive over a patch of area comparable to H^(n/2) for small H.
5. Theorem 1.1, Section 6 — The area correction shifts the lens parameter by order h^(n/2). The axial and transverse half-width estimates together give h ≤ C(δ + h^(n/2)) for every isometry, so the correction cannot absorb the order-h cut when n ≥ 3.

---
_AI Assistance Transparency: This manuscript and verification dossier were developed with OpenAI Codex (`gpt-6.3-astra` / `gpt-6.2-astra`) under an isolated dual-model cold-audit pipeline. All artifacts are published openly for independent community inspection._

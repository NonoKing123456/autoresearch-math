# Verification & Adversarial Audit Dossier
## `even-gon-banach-mazur-sharp-stability`

> **Verification Status**: Automated Dual-Model Cold Audit (`gpt-6.2-astra` + `gpt-6.3-astra`) + Host LaTeX Build + Cold Referee (`ACCEPT`) — **Pending Final Human Mathematician Sign-Off**.
> **Target Calibration**: **L3 (Discrete & Computational Geometry)** · Backup: **L2 (Proceedings of the American Mathematical Society)** · Desk-Reject Risk: `HIGH`

---

## 1. Main Theorem & Scope Integrity
- **Scope Narrowed from Motivating Problem**: `NO`
- **Proved Theorem**: For every admissible n, λ(Q) ≥ L_n with equality precisely on E_n. The exact finite-n minimum of (λ(Q)−L_n)/ρ_n(Q) is γ_n = s min{cC,S}/(2ch), with all parameters defined in PROOF_NOTE.md. Its minimizers are exactly the dihedral images of Q_*. Consequently, γ_n/t converges to 1/(2√2).
- **Scope Audit Note**: The theorem covers every original admissible n, preserves the prescribed vertex-set Hausdorff metric and both equality orbits, and proves the requested limit. It strengthens the problem by determining the exact finite-n minimum and every minimizing configuration. Section 6 correctly distinguishes affine-invariant Banach–Mazur distance from the Euclidean stability statement. I found no substantive proof gap.

## 2. Adversarial Stress-Test Record (What Tried to Break This Proof)
### Caught & Resolved During Pipeline Review
- `2026-12-29T14:54:17Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T14:56:42Z` — `audit_b_done` flagged **`REVISE`** (next stage: `AUDIT`)
- `2026-12-29T14:57:00Z` — `audit_a_done` flagged **`REVISE`** (next stage: `PROVE`)
- `2026-12-29T15:00:09Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T15:03:43Z` — `audit_a_done` flagged **`REVISE`** (next stage: `PARKED`)
- `2026-12-31T06:54:36Z` — `prove` R2 returned **`PROVED`** -> `AUDIT`

### Independent Cold-Review Clearances
- **[Cold Audit A (gpt-6.2-astra, Adversarial + Code)] Verdict: PASS**: The proof establishes the exact finite-n minimum γ_n and both equality classifications for every admissible n. The angular reduction covers δ=t and both incident-edge choices at polygon vertices. Lemma 4 forces strict inequality away from the endpoints and midpoint. Lemma 5 computes the midpoint’s Hausdorff distance against the full dihedral family, proving attainment. The limit 1/(2√2) follows directly from the finite-n formula. The Banach–Mazur corollary also holds. The new verify/audit_a_check.py passed 3,708 geometric tests at 90-digit precision, 198 segment-contact checks, and four large-n checks. The existing check_main.py passed independently.
- **[Cold Audit B (gpt-6.3-astra, Independent Math + Novelty)] Verdict: PASS**: The proof is rigorous and establishes the stronger finite-n theorem, including both equality classifications and the sharp asymptotic constant. The determinant estimate, dihedral reduction, uniform stability inequality, and exact Hausdorff-distance calculation all check out. Positivity, boundary cases, attainment, and both residue classes are handled correctly. The Banach–Mazur corollary is valid. Independent numerical checks for six admissible values of n corroborate the midpoint formulas. Live literature searches confirmed that the distance equalities were explicitly conjectured in 2021 and remained Problem 19 in the 2026 Lassak–Szarek survey. I found no prior proof of these equalities or the stronger stability theorem.

## 3. Novelty Boundary & Prior-Work Comparison
Novelty appears genuine. [Lassak (2021)](https://doi.org/10.1007/s00025-021-01368-8) explicitly conjectured both missing equalities, and [Lassak–Szarek (2026), Problem 19](https://arxiv.org/pdf/2611.21947#page=39) still lists them as open. Fresh searches found no subsequent solution or equivalent sharp stability theorem. Five recent benchmarks support calibration. (1) [On the Banach–Mazur Distance in Small Dimensions, DCG 2025](https://doi.org/10.1007/s00454-024-00641-1) resolves comparable exact-distance conjectures in dimensions three and four with greater technical breadth. (2) [Kobos–Swanepoel, PAMS 2025](https://doi.org/10.1090/proc/17323) establishes essentially optimal equilateral-set growth in the planar Banach–Mazur compactum, with broader implications. (3) [Wang–Wang, PAMS 2024](https://doi.org/10.1090/proc/16555) resolves two cases of a planar isoperimetric conjecture, comparable in geometric specialization. (4) [Artstein-Avidan–Putterman, PAMS 2025](https://doi.org/10.1090/proc/17428) proves several consequences of Godbersen’s conjecture in arbitrary dimensions, a substantially broader contribution. (5) [van Hintum–Keevash–Tiba, PAMS 2025](https://doi.org/10.1090/proc/17015) resolves Ruzsa’s discrete Brunn–Minkowski conjecture with sharp quantitative dependence, carrying greater general significance. This manuscript is a strong L2 contribution with a defensible L3 attempt because it settles a published conjecture and supplies exact global stability. Both named venues are saturated and are supplied only as fit benchmarks. The visible frozen ladder ends mid-entry and contains no realistic unsaturated pair from different publishers. A compliant submission pair therefore remains unresolved.

### Specific Prior Results Checked Against This Theorem
- M. Lassak, Results in Mathematics 76, 62 (2021), Theorem 2 (II) and (IV). Both upper bounds agree with L_n, and the paper explicitly conjectures equality. https://doi.org/10.1007/s00025-021-01368-8
- M. Lassak and S. J. Szarek, Banach–Mazur distance and related methods of comparing convex bodies (2026), §7.1, pp. 38–39. Problem 19 asks for equality in precisely the two bounds of Theorem 22 resolved by the corollary. https://arxiv.org/pdf/2611.21947#page=39
- [M. Lassak, Results in Mathematics 76, 62 (2021), Theorem 2 and subsequent conjecture](https://d-nb.info/1232716073/34#page=8). Establishes the two upper bounds and conjectures their sharpness.
- [M. Lassak and S. J. Szarek, Banach-Mazur distance and related methods of comparing convex bodies (2026), Theorem 22 and Problem 19](https://arxiv.org/pdf/2611.21947#page=39). Explicitly poses the two distance equalities as an open problem.

## 4. Reproducible Computational Verification
All verification scripts are bundled in `./verify/` and were executed by the host in isolation:

| Script | Command | Exit | Key Output |
|---|---|---:|---|
| `audit_a_check.py` | `python3 verify/audit_a_check.py` | `0` | `PASS: 3708 direct geometric tests, 90-digit arithmetic, 198 segment contacts, 4 large-n limit checks.` |
| `check_main.py` | `python3 verify/check_main.py` | `0` | `n  cases      sharp/t  sample min/t   midpoint/t /    10   1101   0.30853027   0.30853027   0.30853027 /    14   1101   0.31253629   0.31253` |

## 5. Manuscript Build & Cold Referee Summary
- **LaTeX Build**: `pdflatex + bibtex` passed (`main.pdf`: `245,400` bytes, `0` undefined citations, `0` undefined references, `0` severe overfull boxes).
- **Cold Referee (`gpt-6.2-astra`)**: **`ACCEPT`** — Theorem 1 proves the covering bound, classifies both optimal orbits, and establishes the stronger finite-n stability result. The midpoint attains the stated constant, and the strict inequalities in the global comparison exclude every other nonoptimal position up to symmetry. Corollary 2 justifies the Banach–Mazur distance claim for arbitrary affine images. The abstract and introduction accurately distinguish that affine-invariant result from stability in the fixed vertex metric. The tone is appropriate for the venue.
- **Minor Items Flagged Before Journal Submission**:
  - The two bounds attributed to Lassak simplify to the stated L_n in their respective residue classes. I could not independently verify the external bibliographic records. At sign-off, confirm in particular that arXiv:2611.21947 states the conjecture as Problem 19 following Theorem 22 in Section 7.1.

## 6. 20-Minute Human Expert Reading Map
1. In Lemmas 3 and 4, check the reflection for n ≡ 6 mod 8 and the convexity argument for the gauge numerator N. Its endpoint interpolation gives exactly Ks z(1−z), matching the two vertex tests along the entire segment.
2. In Lemma 5, check the five edge coordinates of the optimal vertices. Reflection across an endpoint ray rules out a closer site on another edge, which makes the matching bound an exact Hausdorff distance.
3. In Lemma 6, check that the incircle estimate is strict enough at δ = t. For δ < t, the strict 3t bound on the normal-angle discrepancy leaves exactly the two differences π/2 ± t, including when a half-diagonal ends at a polygon vertex.
4. In Lemma 7, check the positive coefficients of rw and Δ in the final estimate. They force a = b in {0, 1/2, 1}, and Lemma 5 gives positive distance at the midpoint. This is the uniqueness step for the sharp ratio in Theorem 1.
5. In Corollary 2, check that each optimal orbit has a contact vertex of P with both half-diagonal coefficients nonzero. This forces both radial expansion factors to equal one and completes the classification for centered parallelograms whose vertices were initially allowed in the interior.

---
_AI Assistance Transparency: This manuscript and verification dossier were developed with OpenAI Codex (`gpt-6.3-astra` / `gpt-6.2-astra`) under an isolated dual-model cold-audit pipeline. All artifacts are published openly for independent community inspection._

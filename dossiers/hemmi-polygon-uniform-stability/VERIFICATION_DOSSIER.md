# Verification & Adversarial Audit Dossier
## `hemmi-polygon-uniform-stability`

> **Verification Status**: Automated Dual-Model Cold Audit (`gpt-6.2-astra` + `gpt-6.3-astra`) + Host LaTeX Build + Cold Referee (`ACCEPT`) — **Pending Final Human Mathematician Sign-Off**.
> **Target Calibration**: **L3 (Discrete & Computational Geometry)** · Backup: **L2 (Proceedings of the American Mathematical Society)** · Desk-Reject Risk: `MEDIUM`

---

## 1. Main Theorem & Scope Integrity
- **Scope Narrowed from Motivating Problem**: `NO`
- **Proved Theorem**: There exist absolute constants 0<c<C such that c/n² ≤ c_n ≤ C/n² for every integer n≥2.
- **Scope Audit Note**: The theorem answers the original problem completely. Both bounds hold uniformly for every n≥2, with the original diameter, exact perimeter and Hausdorff-distance constraints. The lower bound covers arbitrary planar convex bodies. No substantive proof gap was identified in the supplied note.

## 2. Adversarial Stress-Test Record (What Tried to Break This Proof)
### Caught & Resolved During Pipeline Review
- `2026-12-29T16:41:28Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T16:44:23Z` — `audit_b_done` flagged **`REVISE`** (next stage: `AUDIT`)
- `2026-12-29T16:44:55Z` — `audit_a_done` flagged **`REVISE`** (next stage: `PROVE`)
- `2026-12-29T16:54:48Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`

### Independent Cold-Review Clearances
- **[Cold Audit A (gpt-6.2-astra, Adversarial + Code)] Verdict: PASS**: The proof establishes both bounds with constants independent of n. For the lower bound, smoothing preserves the disk constraint and passes the phase estimate to nonsmooth supports. The corner estimates then fix the phase relative to the same placement of the Reuleaux triangle. For sharpness, the chord split restores the perimeter exactly, and the two width-one directions give a Hausdorff lower bound for every isometric placement, including reflections. The construction works at n=2 and for odd n. Both verification scripts passed. The new verify/audit_a_check.py tested 40 admissible mixtures, including 16 in the fine-energy regime, and checked 36 sharpness examples through n=1,000,000,000,001.
- **[Cold Audit B (gpt-6.3-astra, Independent Math + Novelty)] Verdict: PASS**: The proof is mathematically sound. The exact deficit identity, uniform angular reconstruction, alignment through constant-width completion, and exact-perimeter perturbation establish both bounds with absolute constants. The smoothing argument covers nonsmooth bodies and zero energy, and the construction works for n=2. The appendix independently establishes the required constant-width facts. The literature search confirms the classical extremal inequality and related stability results but reveals no existing proof or routine corollary giving the claimed uniform n⁻² rate.

## 3. Novelty Boundary & Prior-Work Comparison
Fresh searches found no prior proof of the uniform n⁻² estimate. [Hemmi (1954), p. 792](https://projecteuclid.org/journals/proceedings-of-the-japan-academy/volume-30/issue-9/The-minimum-area-of-convex-curves-for-given-diameter-and/10.3792/pja/1195525912.pdf#page=2) gives the underlying area inequality. [Böröczky–Sagmeister](https://arxiv.org/abs/2203.16636) establish constant-width stability, while [Bogosel](https://arxiv.org/abs/2402.05648) characterizes disk-constrained extremizers. Neither supplies the required uniform polygonal stability. Five published benchmarks support the calibration. [Stability of Simplex Slicing](https://link.springer.com/article/10.1007/s00454-025-00758-x) is the closest methodological comparison, with stronger dimensional breadth. [On Extreme Constant Width Bodies in R³](https://link.springer.com/article/10.1007/s00454-025-00779-6) has comparable specialist appeal. [On the Banach–Mazur Distance in Small Dimensions](https://link.springer.com/article/10.1007/s00454-024-00641-1) resolves broader established conjectures. [Optimal Volume-Sensitive Bounds for Polytope Approximation](https://link.springer.com/article/10.1007/s00454-025-00780-z) has considerably wider applicability. [On Unbalanced Difference Bodies and Godbersen’s Conjecture](https://cris.tau.ac.il/en/publications/on-unbalanced-difference-bodies-and-godbersens-conjecture/) provides a credible short-paper benchmark for the mixed-area argument. The new deficit identity, uniform phase control and matching construction justify a specialist L3 attempt. Both recommended journals are saturated exceptions because the supplied ladder ends mid-entry and contains no comparably realistic unsaturated geometry venue at L1–L3. The backup would benefit from removing the appendix and citing the established constant-width theorem.

### Specific Prior Results Checked Against This Theorem
- D. Hemmi, The minimum area of convex curves for given diameter and perimeter (1954), p. 792. Substituting θ=π/(6n) gives the claimed minimum-area bound. https://doi.org/10.3792/pja/1195525912
- K. J. Böröczky and Á. Sagmeister, Convex bodies of constant width in spaces of constant curvature and the extremal area of Reuleaux triangles, Theorem 1.3. At unit width, its relative area excess gives exactly the linear Hausdorff estimate used in Section 3. https://arxiv.org/abs/2203.16636
- [Hemmi (1954), The Minimum Area of Convex Curves for Given Diameter and Perimeter, p. 792](https://projecteuclid.org/journals/proceedings-of-the-japan-academy/volume-30/issue-9/The-minimum-area-of-convex-curves-for-given-diameter-and/10.3792/pja/1195525912.pdf#page=2) establishes the classical sharp area bound at the specified perimeters.
- [Böröczky and Sagmeister, Theorem 1.3](https://arxiv.org/pdf/2203.16636) establishes linear Hausdorff stability for constant-width bodies relative to the Reuleaux triangle.
- [Bogosel, A reverse isoperimetric inequality for convex shapes with inclusion constraint, Theorem 6](https://arxiv.org/pdf/2402.05648) characterizes the related disk-constrained extremizers without the required uniform quantitative estimate.
- [Ting and Keller (2005), Extremal Convex Planar Sets](https://link.springer.com/content/pdf/10.1007/s00454-004-1145-z.pdf) treats the classical extremal diagram and Hemmi minimizers.

## 4. Reproducible Computational Verification
All verification scripts are bundled in `./verify/` and were executed by the host in isolation:

| Script | Command | Exit | Key Output |
|---|---|---:|---|
| `audit_a_check.py` | `python3 verify/audit_a_check.py` | `0` | `40 exact-perimeter mixtures, 16 fine-regime tests, max phase ratio 0.0408519, 2*disk excess / energy [0.959478, 0.998905] / 36 direct sharpn` |
| `check_main.py` | `python3 verify/check_main.py` | `0` | `Maximum disk identity error 5.9108273831043334e-12 / n, deficit/a^6, n^2 * deficit / distance_lower_bound^2 / 2 0.003677252404848784 16913.9` |

## 5. Manuscript Build & Cold Referee Summary
- **LaTeX Build**: `pdflatex + bibtex` passed (`main.pdf`: `317,311` bytes, `0` undefined citations, `0` undefined references, `0` severe overfull boxes).
- **Cold Referee (`gpt-6.2-astra`)**: **`ACCEPT`** — The manuscript proves both bounds for every n ≥ 2 with constants independent of n. The lower bound controls angular drift over a full turn and fixes the orientation using the corners of a single Reuleaux triangle. The sharpness construction preserves the perimeter exactly, and its distance estimate holds against every isometric copy of H_n. The equality statement and the claimed orders of the examples follow. The citations are consistent with their stated roles, the proof is self-contained, and the abstract and introduction accurately describe the result in scholarly terms.

## 6. 20-Minute Human Expert Reading Map
1. Proposition 3.1. Verify the double zero F(cos a) = F′(cos a) = 0 and the uniform bounds on F″ and G. Subtracting the identity for Q then gives control of both terms of E with absolute constants.
2. Lemma 4.1. Follow the interpolation on a/3 ≤ t ≤ a/2. Its derivative costs O(S/a²), and integrating the phase error once over the full turn gives O(√E/a²). The a-Lipschitz bound for q_a supplies the final factor of a.
3. Proposition 5.1, appendix proof. Check that the rotation makes M₀ = 0. Antiperiodicity and the two moment equations then bound every |Mⱼ| by O(J), which controls the support error and allows the area expansion to absorb its remainder.
4. Lemma 5.2 and Theorem 1.1, lower bound. Check how a support point chosen in the middle third of a corner interval comes within O(D) of the corner. Applying the estimate at two antipodal endpoints gives 1 − h(0) = O(D), fixing the phase required by Lemma 4.1.
5. Lemma 2.1 and Theorem 1.1, upper bound. Verify that the unique split angle r restores the lost perimeter even when m = 1. The two directions of width one are separated by 2δa modulo 2a, forcing an Ω(a²) Hausdorff discrepancy for every orientation while the area excess is O(a⁶).

---
_AI Assistance Transparency: This manuscript and verification dossier were developed with OpenAI Codex (`gpt-6.3-astra` / `gpt-6.2-astra`) under an isolated dual-model cold-audit pipeline. All artifacts are published openly for independent community inspection._

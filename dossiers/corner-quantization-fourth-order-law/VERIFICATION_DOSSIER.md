# Verification & Adversarial Audit Dossier
## `corner-quantization-fourth-order-law`

> **Verification Status**: Automated Dual-Model Cold Audit (`gpt-6.2-astra` + `gpt-6.3-astra`) + Host LaTeX Build + Cold Referee (`ACCEPT`) — **Pending Final Human Mathematician Sign-Off**.
> **Target Calibration**: **L3 (SIAM Journal on Numerical Analysis)** · Backup: **L2 (Proceedings of the American Mathematical Society)** · Desk-Reject Risk: `HIGH`

---

## 1. Main Theorem & Scope Integrity
- **Scope Narrowed from Motivating Problem**: `NO`
- **Proved Theorem**: For every fixed convex Jordan curve of perimeter one consisting of finitely many regular C⁴ arcs smooth up to their endpoints, the proposed expansion V_n = 1/(12n²) + n⁻³Σ_v min_k F_k(θ_v) + n⁻⁴ B_n + o(n⁻⁴) holds with exactly the stated B_n, including at ties in K_v. The first shared-cell transition satisfies 30.0006048° < θ* < 30.0006049°.
- **Scope Audit Note**: The proof covers the original conjecture under the standard interpretation of regular C⁴ arcs up to their endpoints. It preserves arbitrary fixed corner angles, unrestricted planar centers, the complete fourth-order coefficient, integer allocation and ties. It additionally establishes asymptotic shared-cell rigidity. The independently computed transition angle is approximately 30.0006048507°, within the claimed interval. The estimates are correctly restricted to fixed curves.

## 2. Adversarial Stress-Test Record (What Tried to Break This Proof)
### Caught & Resolved During Pipeline Review
- `2026-12-29T16:31:13Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T16:34:52Z` — `audit_b_done` flagged **`REVISE`** (next stage: `AUDIT`)
- `2026-12-29T16:42:28Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T16:45:36Z` — `audit_a_done` flagged **`REVISE`** (next stage: `PARKED`)
- `2026-12-31T07:29:12Z` — `prove` R2 returned **`PROVED`** -> `AUDIT`

### Independent Cold-Review Clearances
- **[Cold Audit A (gpt-6.2-astra, Adversarial + Code)] Verdict: PASS**: The expansion and transition bracket hold under the stated hypotheses. The delicate step is excluding a shared cell whose mass on one arm tends to zero. The limiting unit intervals on the two arms supply a competing center that is strictly closer at every possible limiting short-side point. Once those cells are excluded, the nonnegative two-ray excess gives the fourth-order lower bound without requiring a rate of convergence to the limiting intervals. This also covers ties in K_v. All supplied checks reproduced. The new verify/audit_a_check.py found the predicted unique minimum in four exact searches over unrestricted partitions of up to 13 ray intervals. It also checked 24 trial allocations on a curved lens with two tied corners, with fourth-order coefficient error below 0.00000321 for n above one million.
- **[Cold Audit B (gpt-6.3-astra, Independent Math + Novelty)] Verdict: PASS**: The proof is rigorous under the stated regularity and corner-angle hypotheses. The localization, two-ray minimization, exclusion of degenerating shared cells, curvature corrections, and integer allocation arguments withstand independent scrutiny. The treatment of ties is valid without a quantitative convergence rate for shared-cell shapes. Exact rational arithmetic confirms the transition bracket. Live literature searches identified leading-order results and special cases, but no existing theorem implying the general fourth-order expansion. The contribution appears genuinely nontrivial and novel.

## 3. Novelty Boundary & Prior-Work Comparison
Fresh searches found no prior theorem combining arbitrary-angle shared-cell classification, endpoint curvature corrections and fourth-order integer allocation. [Hansen et al. (2021)](https://doi.org/10.1016/j.spl.2021.109060) already imply both corrections for regular polygons along divisible subsequences. [Rosenblatt and Roychowdhury](https://arxiv.org/abs/1809.08364) and [Pena et al.](https://arxiv.org/abs/1902.03887) establish important special cases. [Aydin's rectifiable-measure theorem](https://arxiv.org/abs/2503.18779) supplies leading asymptotics. Five recent journal benchmarks support the calibration. [Aydin and Iacobelli (2025)](https://doi.org/10.1016/j.aim.2025.110311) have substantially broader geometric scope. [Agrell et al. (2025)](https://doi.org/10.1109/TIT.2025.3565218) and [Pook-Kolb et al. (2026)](https://doi.org/10.1109/TIT.2026.3721285) develop computational and exact lattice quantization results, whereas this manuscript proves unrestricted asymptotic optimality on a narrower class. [Li and Chen (2024)](https://doi.org/10.1137/23M1555417) and [An and Wu (2026)](https://doi.org/10.1137/24M1688370) connect geometric point configurations to numerical approximation methods more directly. The manuscript is a strong L2 contribution with a plausible L3 attempt if the constructive quantizer and its accuracy guarantee are foregrounded. SINUM carries substantial editorial fit risk under its [published scope](https://epubs.siam.org/sinum/about). The backup is an explicit saturation exception because the supplied ladder ends mid-entry and contains no second credible unsaturated journal from another publisher. Its precedent includes [Zhu's quantization paper](https://doi.org/10.1090/proc/13756). The supplied benchmark lists were empty, so these comparisons were independently researched.

### Specific Prior Results Checked Against This Theorem
- Aydin, Theorem 1.7, gives leading asymptotics for rectifiable measures under quantizability hypotheses. https://arxiv.org/abs/2503.18779
- Zhu, Theorem 1.1, gives local error estimates for Ahlfors–David measures. https://arxiv.org/abs/1708.07657
- Rosenblatt and Roychowdhury, Theorems 2.2.1 and 2.3.10, give exact circle and equilateral-triangle formulas, the latter for n divisible by three and at least six. https://arxiv.org/abs/1809.08364
- Pena et al., Theorem 3.8 and §4, treat regular hexagons and a semicircular boundary with equal probability on its diameter and arc. https://arxiv.org/abs/1902.03887
- Hansen, Marquez, Roychowdhury and Torres, Proposition 2.3 and Theorem 2.4, give the regular-polygon comparison. Their exact formula agrees through fourth order after perimeter normalization for the stated divisible counts. https://arxiv.org/abs/2008.02681
- [Aydin, Asymptotics of the quantization problem on metric measure spaces, Theorem 1.7](https://arxiv.org/abs/2503.18779) establishes leading-order rectifiable-measure asymptotics.
- [Zhu, Asymptotic local uniformity of the quantization error for Ahlfors-David probability measures](https://arxiv.org/abs/1708.07657) addresses local quantization estimates.
- [Rosenblatt and Roychowdhury, Uniform distributions on curves and quantization](https://arxiv.org/abs/1809.08364) gives circle and equilateral-triangle results.
- [Pena et al., Quantization for uniform distributions on hexagonal, semicircular, and elliptical curves](https://arxiv.org/abs/1902.03887) treats special geometries, including a semicircular boundary with unequal arclength densities.
- [Hansen et al., Quantization coefficients for uniform distributions on the boundaries of regular polygons, Proposition 2.3](https://arxiv.org/abs/2008.02681) gives the compatible exact formula for regular polygons when the number of centers is divisible by the number of sides.

## 4. Reproducible Computational Verification
All verification scripts are bundled in `./verify/` and were executed by the host in isolation:

| Script | Command | Exit | Key Output |
|---|---|---:|---|
| `audit_a_check.py` | `python3 verify/audit_a_check.py` | `0` | `Exact unrestricted partition minimum on 8 atoms: k=1, unique / Exact unrestricted partition minimum on 8 atoms: k=1, unique / Exact unrestri` |
| `check_main.py` | `python3 verify/check_main.py` | `0` | `Exact rational transition bracket (degrees): (30.0006048, 30.0006049) / Two-ray lower bound passed for 3300 ordered disconnected families / ` |
| `check_revision.py` | `python3 verify/check_revision.py` | `0` | `Independent sine and signed rational bounds certify the transition bracket / Exact regular polygon allocation minima passed for 1035 pairs (` |

## 5. Manuscript Build & Cold Referee Summary
- **LaTeX Build**: `pdflatex + bibtex` passed (`main.pdf`: `300,447` bytes, `0` undefined citations, `0` undefined references, `0` severe overfull boxes).
- **Cold Referee (`gpt-6.2-astra`)**: **`ACCEPT`** — The manuscript proves the stated fourth-order expansion, including at tied corner angles. The decisive step is Proposition 6.1, which uses the strict Voronoi inequality to exclude a shared cell whose mass vanishes on one arm. Once the actual counts are admissible, the nonnegative excess in Lemma 4.2 makes qualitative convergence of the corner cells sufficient for the fourth-order lower bound. The transition-angle enclosure and the construction’s accuracy claim are supported by their proofs. The abstract and introduction describe the results accurately and use appropriate scholarly language. The cited formulas are consistent with the examples. Bibliographic metadata was assessed from the supplied references.

## 6. 20-Minute Human Expert Reading Map
1. Lemma 2.1. Check that deleting any center and inserting a point of maximum nearest distance gives a deletion cost of at least ρ³/4. This yields both the uniform span bound and the positive lower bound on cell length used in the compactness argument.
2. Lemma 4.2. Follow the equality cases after retaining the negative terms. In particular, appending a pair of positive length to a minimizing block has strictly positive cost even when F_k equals F_{k+1}, because equality would require R_k/k and R_{k+1}/(k+1) to coincide.
3. Proposition 6.1. Verify that coverage forces the same unit-interval subdivision beyond R on both limiting arms. The corresponding center on the opposite arm then beats the putative shared center at a strict point of its vanishing side by a limiting squared-distance margin of 2yp(1−cos θ)>0.
4. Theorems 1.1 and 1.2. Trace how the squared-length budget gives bounded allocation discrepancies. This makes the o(1) uncertainty in the length removed at each corner contribute only o(n⁻¹) to the scaled lower bound, including when the minimizing corner counts vary with n.
5. Theorem 1.3. Check that strict decrease of R_{k+1}−R_k in k excludes every k≥3 at the first tie. Then verify the two rational sign bounds and their conversion to the stated degree enclosure.

---
_AI Assistance Transparency: This manuscript and verification dossier were developed with OpenAI Codex (`gpt-6.3-astra` / `gpt-6.2-astra`) under an isolated dual-model cold-audit pipeline. All artifacts are published openly for independent community inspection._

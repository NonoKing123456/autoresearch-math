# Verification & Adversarial Audit Dossier
## `maximal-matching-cyclomatic-extremal-gap`

> **Verification Status**: Automated Dual-Model Cold Audit (`gpt-6.2-astra` + `gpt-6.3-astra`) + Host LaTeX Build + Cold Referee (`ACCEPT`) — **Pending Final Human Mathematician Sign-Off**.
> **Target Calibration**: **L2 (Journal of Graph Theory)** · Backup: **L1 (Discrete Applied Mathematics)** · Desk-Reject Risk: `MEDIUM`

---

## 1. Main Theorem & Scope Integrity
- **Scope Narrowed from Motivating Problem**: `NO`
- **Proved Theorem**: For every c ≥ 3 and m ≥ 2c+1, the largest and second-largest distinct means are respectively m−1+1/(m−c) and m−1+1/(m−c+2/3). Equality holds exactly for the two constructions specified in the original problem.
- **Explicitly Remaining Open**: None. Both extremal values and their complete equality classifications are proved.
- **Scope Audit Note**: The proved theorem matches the original problem exactly, including the full parameter range, both distinct extremal values and both complete equality classifications. The proof establishes the stronger threshold statement that every graph attaining at least the second value belongs to one of the two constructions. I found no substantive logical gap. The computational checks are appropriately described as supplementary.

## 2. Adversarial Stress-Test Record (What Tried to Break This Proof)
### Caught & Resolved During Pipeline Review
- `2026-12-29T13:49:49Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T13:52:28Z` — `audit_b_done` flagged **`REVISE`** (next stage: `AUDIT`)
- `2026-12-29T13:55:51Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T14:01:12Z` — `audit_a_done` flagged **`REVISE`** (next stage: `PARKED`)
- `2026-12-31T06:07:54Z` — `prove` R2 returned **`PROVED`** -> `AUDIT`

### Independent Cold-Review Clearances
- **[Cold Audit A (gpt-6.2-astra, Adversarial + Code)] Verdict: PASS**: The proof establishes both claimed values and both equality classifications for every c ≥ 3 and m ≥ 2c+1. The reciprocal switch weights count each represented matching exactly once. The triangle bounds and cycle flips exhaust the cases with M/p ≤ m−c+2/3, and the link counts force the stated common endpoints. The boundary m=2c+1 is covered, including the case with no K₂ parts in the six-cycle argument. Both verification scripts passed. The new test in verify/audit_a_check.py checked every connected single-edge replacement of the three extremal templates at (c,m)=(3,7). Two independent counting methods agreed on all 2,979 cases including controls: 20 attained the maximum, 16 attained the second value, and 2,943 fell below it.
- **[Cold Audit B (gpt-6.3-astra, Independent Math + Novelty)] Verdict: PASS**: The proof is rigorous throughout. The reciprocal-multiplicity argument correctly controls overlapping switches, Lemma 1 exhausts all low-surplus configurations, and the alternating-cycle injections and link counts establish both equality classifications. The boundary condition m ≥ 2c+1 suffices for every counting argument. Independent computations reproduced the 179,456 switch tests, all 6,101 subdivision cases, and the claimed 512 and 32 extremal arrangements in the two principal families at (c,m)=(3,7). Live literature searches found no prior proof of the claimed theorem. The extension from bicyclic graphs to arbitrary c ≥ 3 and the sharp second-largest classification constitute substantial, nonroutine contributions.

## 3. Novelty Boundary & Prior-Work Comparison
Fresh literature searches found no prior proof of the stated theorem. [Engbers and Erey (2023)](https://doi.org/10.1016/j.dam.2023.08.022) established the tree and unicyclic extrema. [Zhang (2026), Sections 3–5](https://arxiv.org/pdf/2608.06818v2) established the bicyclic maximum and theta-core bound, explicitly raising the tricyclic problem. The present contribution goes substantially further by handling unbounded cyclomatic number through reciprocal switch multiplicities and alternating-cycle flips, including the global runner-up classification. Five additional journal benchmarks support the calibration. [Sui and Li (2025)](https://doi.org/10.1016/j.dam.2025.08.016) resolve selected fixed-diameter cases of the same invariant, a narrower advance. [Engbers and Erey (2025)](https://doi.org/10.1016/j.dam.2025.04.022) establish comparable extremal classifications for minimal edge covers. [Wang et al. (2025)](https://doi.org/10.1016/j.disc.2025.114545) characterize extremal trees for maximal dissociation-set counts, a comparable L1 structural enumeration result. [Li et al. (2024)](https://doi.org/10.1002/jgt.23128) resolve a local mean-order problem uniformly for k-trees, demonstrating a credible L2 precedent. [Beaton and Cameron (2024)](https://doi.org/10.1002/jgt.23143) prove a sharp average domination bound with full equality classification over a broader graph class, providing a stronger L2 benchmark. The manuscript merits an L2 attempt with a solid L1 fallback. Its specialized invariant and reliance on Zhang's switching framework limit the case for L3. Both recommended journals are marked saturated. The supplied ladder ends mid-entry and contains no suitable unsaturated graph-theory alternative, so these are conditional recommendations from different publishers, Wiley and Elsevier, respectively.

### Specific Prior Results Checked Against This Theorem
- John Engbers and Aysel Erey, “Extremal graphs for average sizes of maximal matchings,” Discrete Applied Mathematics 341 (2023), 308–321. The cited results cover trees and connected unicyclic graphs. https://doi.org/10.1016/j.dam.2023.08.022
- Kai Zhang, “Upper bounds for the average size of maximal matchings in bicyclic graphs,” arXiv:2608.06818v2 (2026). Theorems 1.1 and 4.1 give the stated bicyclic bounds and equality cases. Lemma 3.2 analyzes shared switches, and Section 5 raises the tricyclic maximization problem. https://arxiv.org/abs/2608.06818v2
- John Engbers and Aysel Erey, [Extremal graphs for average sizes of maximal matchings](https://doi.org/10.1016/j.dam.2023.08.022), Discrete Applied Mathematics 341 (2023), 308–321. Establishes the tree and unicyclic results.
- Kai Zhang, [Upper bounds for the average size of maximal matchings in bicyclic graphs](https://arxiv.org/pdf/2608.06818v2), arXiv:2608.06818v2 (2026), Theorems 1.1 and 4.1, Section 3.2 and Section 5. Establishes the bicyclic precedents and explicitly identifies tricyclic maximization as an open problem.
- Kai Zhang, [Extremal graphs for average size of maximal matchings in bicyclic graphs](https://arxiv.org/abs/2604.28033), arXiv:2604.28033 (2026). Addresses bicyclic minimization.

## 4. Reproducible Computational Verification
All verification scripts are bundled in `./verify/` and were executed by the host in isolation:

| Script | Command | Exit | Key Output |
|---|---|---:|---|
| `audit_a_check.py` | `python3 verify/audit_a_check.py` | `0` | `Leafless boundary: 15 kernels, {'lower': 6101} / Pendant extensions and controls: {'first': 15, 'lower': 469, 'second': 10} / Connected edge` |
| `check_main.py` | `python3 verify/check_main.py` | `0` | `Fixed matching: 179456 connected graphs. Low surplus counts: Counter({Fraction(0, 1): 3456, Fraction(1, 2): 576}) / squares 25088 Counter({'` |

## 5. Manuscript Build & Cold Referee Summary
- **LaTeX Build**: `pdflatex + bibtex` passed (`main.pdf`: `226,858` bytes, `0` undefined citations, `0` undefined references, `0` severe overfull boxes).
- **Cold Referee (`gpt-6.2-astra`)**: **`ACCEPT`** — The proof establishes both extremal values and both equality classifications throughout the stated range, including m = 2c+1. It classifies every graph whose mean reaches the proposed second value, then verifies the exact mean of each surviving construction. The abstract and introduction accurately describe the result and use appropriate scholarly language.
- **Minor Items Flagged Before Journal Submission**:
  - The bibliography and in-text attributions are internally consistent. I could not independently verify the two source records or Zhang’s theorem numbering. At sign-off, check Theorems 1.1 and 4.1 against arXiv:2608.06818v2, especially the theta-core restriction on the latter. The manuscript proves its own bounds independently.

## 6. 20-Minute Human Expert Reading Map
1. Lemma 2.1. In the tight case E = 2v−3 with all bundles single and v ≥ 4, the last vertex introduced has degree two. Its incident edges each have weight at least 1/2, and the remaining edges contribute at least one. This isolates the alternating triangle as the sole class with D_B < 1.
2. Lemma 2.2. Check the projection of a square containing zero or one matching edge. Excluding both possibilities identifies every square with an alternating double, so the number of squares determines the surplus of every perfect matching with surplus below one.
3. Proposition 3.1. For intersecting squares, flipping one preserves its own alternation, whereas flipping another square through the missing common edge destroys it. This makes the flip images disjoint. In the six-cycle case, uniqueness of that cycle makes the same flip available for every low-surplus matching.
4. Lemma 4.2. On a four-part path, adding the middle link when both endpoints are uncovered preserves injectivity because the internal edges recover the original choices. For a star with distinct attachment vertices, at least two disjoint link pairs supply the required extra p matchings even when the center is a square.
5. Lemmas 4.1 and 4.3 and Theorem 1.1. The no-link and prescribed one-link families already attain the threshold (b+2/3)p in the theta case. Their exhaustion forces all links to share a degree-three vertex of T. In both surviving constructions every nonperfect maximal matching leaves exactly two vertices uncovered, giving equality in the mean bound.

---
_AI Assistance Transparency: This manuscript and verification dossier were developed with OpenAI Codex (`gpt-6.3-astra` / `gpt-6.2-astra`) under an isolated dual-model cold-audit pipeline. All artifacts are published openly for independent community inspection._

# Verification & Adversarial Audit Dossier
## `disjoint-stars-even-path-two-components`

> **Verification Status**: Automated Dual-Model Cold Audit (`gpt-6.2-astra` + `gpt-6.3-astra`) + Host LaTeX Build + Cold Referee (`ACCEPT`) — **Pending Final Human Mathematician Sign-Off**.
> **Target Calibration**: **L4 (Journal of Combinatorial Theory, Series B)** · Backup: **L2 (Journal of Graph Theory)** · Desk-Reject Risk: `HIGH`

---

## 1. Main Theorem & Scope Integrity
- **Scope Narrowed from Motivating Problem**: `NO`
- **Proved Theorem**: For every fixed h≥2 and d≥h+1, the conjectured extremal formula holds for all sufficiently large n. Every extremal graph is a disjoint union J_h(s)⊔J_h(n−s). The proof gives an exact two-candidate rule for all maximizing component sizes. For h=2 and d=3, the maximizing unordered split is unique, with imbalance equal to the nearest integer of parity n to √(5n−59), choosing the larger integer at equal distances. In particular, |n−2s|=√(5n)+O(1).
- **Explicitly Remaining Open**: None for the stated sufficiently-large-n problem. No explicit threshold for extremality is claimed.
- **Scope Audit Note**: The theorem resolves the entire original problem with unchanged parameter ranges and quantifiers. It additionally characterizes every extremal graph, gives an exact two-candidate optimization rule, and strengthens the three-claw conjecture to unique parity-sensitive rounding. The absence of an explicit threshold is consistent with the original question.

## 2. Adversarial Stress-Test Record (What Tried to Break This Proof)
### Caught & Resolved During Pipeline Review
- `2026-12-29T13:10:46Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T13:13:57Z` — `audit_b_done` flagged **`REVISE`** (next stage: `PROVE`)
- `2026-12-29T13:19:21Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T13:22:37Z` — `audit_b_done` flagged **`REVISE`** (next stage: `PARKED`)
- `2026-12-31T06:10:33Z` — `prove` R2 returned **`PROVED`** -> `AUDIT`

### Independent Cold-Review Clearances
- **[Cold Audit A (gpt-6.2-astra, Adversarial + Code)] Verdict: PASS**: The proof establishes the extremal formula, the characterization of every extremal graph, and the two-candidate rule for each fixed h ≥ 2 and d ≥ h+1 once n is sufficiently large. The uniform tail bound justifies the limit exchange in (2). The strict merge gain excludes a third component of linear size, and the final leaf-count comparison excludes even one leftover vertex. For three claws, the discrete secant is strictly positive at an exact midpoint, confirming uniqueness and the larger-imbalance tie rule. All three scripts passed. The new verify/audit_a_check.py independently checked 60 graph counts and edge deletions, 7,972 forced-cycle cases, 1,680 merge comparisons, and every feasible three-claw split for 12 ≤ n ≤ 1500. It recovered exactly the seven reported small exceptions. The proof gives no explicit threshold for extremality among all graphs.
- **[Cold Audit B (gpt-6.3-astra, Independent Math + Novelty)] Verdict: PASS**: The proof is rigorous and establishes the claimed extremal formula, equality characterization, two-candidate rule, and exceptional parity-rounding formula. The compactness argument, strict uncovered-component bound, merging inequality, and transition from asymptotic stability to exact extremality are valid. Independent calculations reproduce every finite product-table entry, the exceptional quartic coefficients, the secant expansion, and the reported small-order exceptions. The literature search found related results but no previous proof or routine implication of the claimed theorem. The contribution appears genuinely nontrivial and novel.

## 3. Novelty Boundary & Prior-Work Comparison
Fresh searches found no prior theorem implying this result. The closest preprint, [Kittipassorn–Tulabadee (December 2026)](https://arxiv.org/abs/2612.43713), treats two stars under P6 exclusion, whereas this paper crosses the available-center threshold and requires two macroscopic components. [Huang–Qian (2022)](https://arxiv.org/abs/2112.13202) treats single stars. Five published benchmarks support the calibration. JCTB's [Every graph is eventually Turán-good](https://www.sciencedirect.com/science/article/abs/pii/S0095895623000485) has substantially greater generality. Its [Turán graphs with bounded matching number](https://www.sciencedirect.com/science/article/pii/S0095895623001107) achieves exact results throughout the admissible parameter range. Its [The inducibility of oriented stars](https://www.sciencedirect.com/science/article/abs/pii/S0095895624000285) offers a comparable family-wide optimization phenomenon, although the present result additionally resolves finite integer rounding. JGT's [Counting Cliques Without Generalized Theta Graphs (2026)](https://doi.org/10.1002/jgt.70001) is comparable in specialized exact extremal scope. Its [The Maximum Number of Triangles in Graphs Without Cycles of Length 0 mod 5 (2026)](https://doi.org/10.1002/jgt.70111) similarly obtains exact counts and extremal structure, with stronger coverage of small orders. My assessment is strong L2 to borderline L3. JCTB is an ambitious Elsevier submission justified by the structural transition and exceptional square-root imbalance. Wiley's JGT is the more realistic backup. It is saturated, an explicitly disclosed exception because the supplied ladder contains no second suitable unsaturated graph-theory journal from another publisher. The finite product table and exceptional secant coefficients were independently checked, but this is not a complete referee certification.

### Specific Prior Results Checked Against This Theorem
- Kittipassorn and Tulabadee, Theorem 3, treats two disjoint stars under P₆ exclusion for d ≥ 5. The present P₆ result counts three stars. https://arxiv.org/abs/2612.43713
- Győri, Salia, Tompkins and Zamora, Theorem 15, treats one star. Their path with 2h+1 edges has 2h+2 vertices, and their extremal graph in this case is J_h(n). https://arxiv.org/abs/1803.03240
- Huang and Qian, Theorem 1.1, counts a single star with a forbidden linear forest. https://arxiv.org/abs/2112.13202
- Gerbner, Theorem 2.3, counts matchings under path exclusion. https://dmlett.com/archive/v14/DML24_v14_pp44-49.pdf
- Gerbner, Methuku and Vizer study disjoint copies on the forbidden side. https://arxiv.org/abs/1712.07072
- Letzter determines the order of magnitude for a general forbidden tree. https://doi.org/10.1137/19M1239052
- [Kittipassorn and Tulabadee, Counting disjoint stars in graphs without long paths or large matchings, Theorem 3 (2026)](https://arxiv.org/pdf/2612.43713#page=2) treats two disjoint stars under P6 exclusion for d≥5. The present P6 case requires three stars and permits d≥3.
- [Győri, Salia, Tompkins and Zamora, Theorem 15](https://arxiv.org/pdf/1803.03240#page=12) determines the single-star extremal problem under path exclusion.
- [Huang and Qian, Theorem 1.1](https://arxiv.org/pdf/2112.13202#page=3) treats single stars with forbidden linear forests.
- [Gerbner, Generalized Turán results for matchings, Theorem 2.3 (2024)](https://www.dmlett.com/archive/v14/DML24_v14_pp44-49.pdf#page=4) determines matching counts under path exclusion.
- [Letzter, Many H-Copies in Graphs with a Forbidden Tree, Theorem 1](https://arxiv.org/pdf/1811.04287#page=2) establishes the general order of magnitude without determining the exact extremal structure or maximizing splits.

## 4. Reproducible Computational Verification
All verification scripts are bundled in `./verify/` and were executed by the host in isolation:

| Script | Command | Exit | Key Output |
|---|---|---:|---|
| `audit_a_check.py` | `python3 verify/audit_a_check.py` | `0` | `Graph counts and individual edge deletions: 60 / Ordered grid cases forcing an auxiliary cycle: 7972 / Exact merge comparisons, including ze` |
| `check_exceptional.py` | `python3 verify/check_exceptional.py` | `0` | `Exceptions to the rounding rule among splits for 12 <= n <= 1000: [12, 13, 14, 16, 17, 20, 31] / Expansion, derivatives, adjacent difference` |
| `check_main.py` | `python3 verify/check_main.py` | `0` | `k, product bound, maximizing m, ceiling(1000 * ratio) / 3 1/27 3 16 / 4 1/16 4 124 / 5 1/16 5 401 / 6 108/3125 7 135 / 7 1/32 8 177 / 8 1/32` |

## 5. Manuscript Build & Cold Referee Summary
- **LaTeX Build**: `pdflatex + bibtex` passed (`main.pdf`: `296,380` bytes, `0` undefined citations, `0` undefined references, `0` severe overfull boxes).
- **Cold Referee (`gpt-6.2-astra`)**: **`ACCEPT`** — The proofs establish the exact extremal count, characterize every equality case, and determine all maximizing splits for fixed h and d and sufficiently large n. I independently reproduced every row of Table 1 and the quartic coefficients that decide the three-claw rounding rule, including the sign at an exact tie. The abstract and introduction state the scope accurately and use appropriate scholarly language.
- **Minor Items Flagged Before Journal Submission**:
  - The Kittipassorn–Tulabadee title, arXiv identifier, and P₆ result are corroborated by secondary records. My citation check did not include direct inspection of every cited original.

## 6. 20-Minute Human Expert Reading Map
1. Lemma 3 and Proposition 4. Trace the greedy construction of the forbidden path, including h=2. Then check how the absence of an auxiliary h-cycle bounds the sum of the limiting normalized degrees by h−1.
2. Proposition 4. In the exceptional product estimate for k=6 and i=3, verify that an edge among indices 3 through 6 would complete a 5-cycle when x₂+x₆>1. This is the refinement used in the k=6 row of Table 1.
3. Lemma 5 and Theorem 1. Check that the coefficient surplus from the third join covers the loss at degree h+1. In the final absorption step, the gain Ω(qn^{D−1}) dominates the loss O(qᵈn^{D−d}) even for q=1. The edge-completion argument then gives the equality cases for the original graph.
4. Theorem 2(i). For k≥5, the summand bound excludes the interval from 3/(2k) to 1/2, and the variance bound makes the derivative change sign exactly once on the remaining candidate interval. Local strict concavity then justifies comparing the two adjacent integers.
5. Theorem 2(ii). At a midpoint m between feasible imbalances, put w=m²−5n+59. The secant slope is 1440n⁴+O(n³) at w=0 and −12n⁵+O(n⁴) at w=1. Its strict decrease and the integrality of w give uniqueness and select the larger imbalance at a tie.

---
_AI Assistance Transparency: This manuscript and verification dossier were developed with OpenAI Codex (`gpt-6.3-astra` / `gpt-6.2-astra`) under an isolated dual-model cold-audit pipeline. All artifacts are published openly for independent community inspection._

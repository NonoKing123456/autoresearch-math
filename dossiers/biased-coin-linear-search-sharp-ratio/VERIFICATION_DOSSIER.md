# Verification & Adversarial Audit Dossier
## `biased-coin-linear-search-sharp-ratio`

> **Verification Status**: Automated Dual-Model Cold Audit (`gpt-6.2-astra` + `gpt-6.3-astra`) + Host LaTeX Build + Cold Referee (`ACCEPT`) — **Pending Final Human Mathematician Sign-Off**.
> **Target Calibration**: **L3 (ACM Transactions on Algorithms)** · Backup: **L3 (Theory of Computing)** · Desk-Reject Risk: `HIGH`

---

## 1. Main Theorem & Scope Integrity
- **Scope Narrowed from Motivating Problem**: `NO`
- **Proved Theorem**: For every 1/2 ≤ p < 1 and q = 1 − p, the sharp competitive ratio over arbitrary deterministic trajectory pairs is R(p) = 1 + min_{r>1} [r² + r√((2p−1)²r² + 4pq)]/(r−1). The infimum is attained.
- **Scope Audit Note**: The theorem resolves the original conjecture exactly for every prescribed bias, retains arbitrary continuous deterministic trajectories, and additionally proves attainment. The excursion reduction preserves first-visit costs in the required direction. The distinction between strict competitive ratios and additive-constant formulations is correctly addressed. No material scope restriction or overclaim was identified.

## 2. Adversarial Stress-Test Record (What Tried to Break This Proof)
### Caught & Resolved During Pipeline Review
- `2026-12-29T16:40:38Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T16:43:00Z` — `audit_b_done` flagged **`REVISE`** (next stage: `AUDIT`)
- `2026-12-29T16:43:16Z` — `audit_a_done` flagged **`REVISE`** (next stage: `PROVE`)
- `2026-12-29T16:46:43Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`

### Independent Cold-Review Clearances
- **[Cold Audit A (gpt-6.2-astra, Adversarial + Code)] Verdict: PASS**: The conjectured formula holds for every 1/2 ≤ p < 1, and the geometric pair in Section 2 attains the infimum. The excursion reduction preserves or improves every first-visit cost. In the lower bound, record-high prefixes contain every selected weight change even when matched indices move backward. The boundary terms stay bounded, while the strict margin grows with the number of events. Both verification scripts passed. The new verify/audit_a_check.py independently recovered both coefficient minima by exact interpolation, checked 16,807 polygonal paths and 1,467 record prefixes, and verified first visits and right limits at the fair bias and at biases approaching one.
- **[Cold Audit B (gpt-6.3-astra, Independent Math + Novelty)] Verdict: PASS**: The proof establishes the claimed sharp ratio and attainment for every prescribed bias. The trajectory reduction, treatment of ties, logarithmic inequality, interval selection, compensation for nonmonotone matched indices, and uniform finite-prefix bounds are sound. I independently reproduced both polynomial certificates using exact integer arithmetic, obtaining the stated degrees, initial zero counts, and minimum coefficients. Live literature searches found no prior proof of the biased case. The unequal-weight lower bound constitutes a substantial original contribution.

## 3. Novelty Boundary & Prior-Work Comparison
Fresh literature searches found no prior proof of the prescribed-bias formula. [Krizanc (2026), Section 5](https://arxiv.org/pdf/2612.17040#page=14) explicitly leaves the biased-coin case open. The weighted lower bound constitutes a substantial advance over his uniform-probability argument. Six independently retrieved journal benchmarks inform calibration. [Online Euclidean Spanners (2025)](https://doi.org/10.1145/3681790) establishes tight one-dimensional bounds and higher-dimensional extensions. [Near-optimal Algorithms for Stochastic Online Bin Packing (2025)](https://doi.org/10.1145/3728642) settles multiple stochastic regimes. [Online Coalition Formation under Random Arrival or Coalition Dissolution (2026)](https://doi.org/10.1145/3758324) develops competitive guarantees across two models. [Online Metric Algorithms with Untrusted Predictions (2023)](https://doi.org/10.1145/3582689) offers a considerably broader framework. [Pinning Down the Strong Wilber-1 Bound for Binary Search Trees (2023)](https://theoryofcomputing.org/articles/v019a008/) combines lower-bound separation with new algorithms. [Nearly Optimal Bounds for Sample-Based Testing and Learning of k-Monotone Functions (2026)](https://theoryofcomputing.org/articles/v022a008/) establishes nearly matching bounds across several settings. The submitted result compares favorably in exactness and proof originality but has substantially narrower applicability. Its natural strength is specialist L2, with a credible stretch to L3. The saturation exclusions remove the natural L2 algorithmic outlets. Both recommended venues are therefore ambitious, and the backup is a different-publisher alternative rather than a safer acceptance prospect. I independently reproduced both integer coefficient certificate rows using exact arithmetic. Workspace restrictions prevented execution of the supplied verification scripts.

### Specific Prior Results Checked Against This Theorem
- Danny Krizanc, A Time-randomness Trade-off for Search on a Line, arXiv:2612.17040v1. Theorems 3.1–3.2 establish the fair-coin optimum. Definition 2.2 allows an additive constant, Lemma 3.3 uses the merged turn lists, and Section 5, open problem 1, explicitly asks about a single biased coin. https://arxiv.org/pdf/2612.17040v1
- Danny Krizanc, [A Time-randomness Trade-off for Search on a Line](https://arxiv.org/pdf/2612.17040), arXiv:2612.17040v1 (2026), Theorems 3.1–3.2 and Section 5, open problem 1. Establishes the fair-coin case and explicitly leaves the biased-coin problem open.
- AFTD, [Optimal biased competitive ratio symmetry](https://rainwangphy.github.io/aftd-platform/d/op_3492_optimal_ratio_symmetry/), December 2026. Establishes only symmetry under exchanging the probabilities.
- Konstantinos Georgiou and Jesse Lucier, [Weighted group search on a line and implications to the priority evacuation problem](https://www.sciencedirect.com/science/article/abs/pii/S0304397522005953). Studies related weighted objectives with communication between searchers, which changes the admissible strategies.

## 4. Reproducible Computational Verification
All verification scripts are bundled in `./verify/` and were executed by the host in isolation:

| Script | Command | Exit | Key Output |
|---|---|---:|---|
| `audit_a_check.py` | `python3 verify/audit_a_check.py` | `0` | `Interpolated degree 28, order 2, minimum 393884330772775989961728000 / Interpolated degree 34, order 1, minimum 1044626027025558348763279310` |
| `check_main.py` | `python3 verify/check_main.py` | `0` | `order, degree, first, min positive, last, degree of denominator: 2 28 6075000000000000000000000000 393884330772775989961728000 3938843307727` |

## 5. Manuscript Build & Cold Referee Summary
- **LaTeX Build**: `pdflatex + bibtex` passed (`main.pdf`: `301,645` bytes, `0` undefined citations, `0` undefined references, `0` severe overfull boxes).
- **Cold Referee (`gpt-6.2-astra`)**: **`ACCEPT`** — Theorem 1 proves the conjectured ratio for arbitrary continuous trajectory pairs and gives an explicit pair attaining it. The lower bound handles tied radii, backward steps in the matched indices, and unequal turn counts. Independent exact-integer recomputation reproduced both coefficient tables in the proof of Lemma 9, including the reported minimum coefficients. Corollary 2 follows from the formula. The abstract and introduction state the contribution accurately and use appropriate scholarly language.
- **Minor Items Flagged Before Journal Submission**:
  - The bibliographic records are corroborated, and Krizanc’s arXiv announcement confirms the fair-bit results quoted in the introduction. At sign-off, check the exact theorem numbers and the wording of Section 5, Open Problem 1, against v1. The announcement does not contain those details.

## 6. 20-Minute Human Expert Reading Map
1. Lemma 5. For a target first reached during a run of record excursions on one side, compare the cost of the preceding runs and the distance traveled within the hit run separately. This establishes pointwise domination even for a path with infinitely many small returns.
2. Lemmas 6 and 7. Check that the strict gap H₀ < H yields a positive margin uniform over turns. At a record prefix, both successor values are comparable to the final radius X, so a+b=2 cancels the 2 log X boundary term.
3. Lemma 8. In the minimal subcover, nonconsecutive intervals are disjoint. Check that overlaps of at most two disappear after trimming and that the internal overlaps in each larger block pay for selecting alternate intervals.
4. Lemma 9. Trace the signs of the logarithm bounds into G₀ and J₀ before checking the polynomial table. In particular, the negative coefficient of log u requires the upper bound U(u) in both expressions.
5. Lemma 10 and Theorem 1. Check the two predecessor comparisons at the ends of a selected interval and the negative mixed derivative at a shared B turn. Together they let the gains add to at least m(I−N)−O(1), leaving the uniform positive margin to force the contradiction.

---
_AI Assistance Transparency: This manuscript and verification dossier were developed with OpenAI Codex (`gpt-6.3-astra` / `gpt-6.2-astra`) under an isolated dual-model cold-audit pipeline. All artifacts are published openly for independent community inspection._

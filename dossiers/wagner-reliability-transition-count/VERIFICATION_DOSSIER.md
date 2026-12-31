# Verification & Adversarial Audit Dossier
## `wagner-reliability-transition-count`

> **Verification Status**: Automated Dual-Model Cold Audit (`gpt-6.2-astra` + `gpt-6.3-astra`) + Host LaTeX Build + Cold Referee (`ACCEPT`) — **Pending Final Human Mathematician Sign-Off**.
> **Target Calibration**: **L1 (Discrete Applied Mathematics)** · Backup: **L1 (Graphs and Combinatorics)** · Desk-Reject Risk: `MEDIUM`

---

## 1. Main Theorem & Scope Integrity
- **Scope Narrowed from Motivating Problem**: `NO`
- **Proved Theorem**: For connected simple graphs with 12s−4 vertices and 12s edges, the number of distinct reliability polynomials optimal throughout some nonempty open probability interval satisfies N_s = 4(1−3/√10)s + O(1).
- **Scope Audit Note**: The proved theorem matches the original problem exactly, including the graph class, open-interval optimality, distinct-polynomial convention, proposed leading constant and bounded additive error. It makes no unsupported claim about the exact number of envelope transitions.

## 2. Adversarial Stress-Test Record (What Tried to Break This Proof)
### Caught & Resolved During Pipeline Review
- `2026-12-29T15:16:02Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T15:18:58Z` — `audit_a_done` flagged **`REVISE`** (next stage: `AUDIT`)
- `2026-12-29T15:19:57Z` — `audit_b_done` flagged **`REVISE`** (next stage: `PROVE`)
- `2026-12-29T15:25:07Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T15:28:29Z` — `audit_a_done` flagged **`REVISE`** (next stage: `AUDIT`)
- `2026-12-31T07:16:07Z` — `prove` R2 returned **`PROVED`** -> `AUDIT`

### Independent Cold-Review Clearances
- **[Cold Audit A (gpt-6.2-astra, Adversarial + Code)] Verdict: PASS**: The proof establishes N_s = 4(1−3/√10)s + O(1). For su(t) ≥ 1, the Taylor error divided by the quadratic comparison gap is uniformly O(s⁻¹ᐟ²), so all four winning totals survive even in the first interior period. The simple switch between the two four-transfer arrangements affects only O(1) period indices. Strict separation from other totals at each witness gives an open interval and ensures distinct winning polynomials. All three scripts passed. The new exact check in verify/audit_a_check.py certified transfer totals 8, 10, 12, and 14 at four rational parameters for s = 8192 over all nonnegative Wagner length vectors, without assuming the candidate table.
- **[Cold Audit B (gpt-6.3-astra, Independent Math + Novelty)] Verdict: PASS**: The proof establishes the claimed asymptotic rigorously. Independent exact recomputation confirmed the core bounds, deletion counts, quadratic comparison tables, positive-definiteness certificates, and switch resultant. The localization, uniform Taylor remainder, interpolation gaps, bounded switch ambiguity, and distinction between winning polynomials are valid. The literature establishes related endpoint results and the continuous spanning-tree ratio, but the four-winning-totals argument and sharp asymptotic appear genuinely new.

## 3. Novelty Boundary & Prior-Work Comparison
Novelty survives a substantial recent overlap. The December 29, 2026 preprint [Optimal reliability at excess four](https://hexagonmath.org/pdf/2612.11017v1), Theorem 4 and Section 10.2, already establishes linear growth for the same distinct-polynomial statistic across all residue classes. Its Section 13 explicitly leaves the leading constant for envelope changes open. The present theorem supplies a sharp coefficient and O(1) remainder for distinct winners in one residue class. This is a genuine but specialized advance. The preprint must be cited prominently. Five recent journal benchmarks support L1 calibration. [Romero and Safe (2026)](https://doi.org/10.1016/j.dam.2025.10.028) establish nonexistence of uniform optima in another corank-five residue class. [Romero (2026)](https://doi.org/10.1016/j.dam.2025.10.057) treats every corank-five size near zero and proves eventual nonexistence of uniform optima. The manuscript obtains substantially finer probability-dependent information within a narrower family. [Brown and McMullin (2026)](https://doi.org/10.1016/j.dam.2026.03.037) obtain broader distributional results about reliability roots. [The Cycle Counts of Graphs (2026)](https://doi.org/10.1007/s00373-026-03047-3) combines structural arguments and finite computation for a complete classification. [Linear Recurrences for Non-Log-Concave Independence Polynomials of Trees (2026)](https://doi.org/10.1007/s00373-026-03054-4) provides a comparable specialized graph-polynomial contribution. The manuscript's uniform lattice analysis is technically substantial, although the recent preprint reduces its conceptual novelty. Both recommended journals are marked saturated. I retain them as calibration choices because every suitable graph-theory journal in the supplied ladder is saturated. They have different publishers, Elsevier and Springer. I independently reproduced the core bounds, all 100 positive pivots, lattice comparison tables and resultant sign pattern. Workspace restrictions prevented execution of the supplied Python scripts.

### Specific Prior Results Checked Against This Theorem
- Landgren and Steif, Section 10.1, Proposition 10.4, derives the symmetric spanning-tree ratio √10−2. The proposition does not count reliability polynomials on the upper envelope. https://arxiv.org/html/2407.20217v2
- Brand et al., On the most reliable graphs with fixed redundancy, studies optimality near zero failure probability. https://arxiv.org/abs/2603.01256
- Romero, Infinitely Many Counterexamples to Conjectures by Boesch and Ath-Sobel, addresses existence of uniformly most reliable graphs. https://doi.org/10.1002/net.70022
- [Landgren and Steif, Section 10.1, Theorem 10.2 and Proposition 10.4](https://arxiv.org/pdf/2407.20217) establish endpoint behavior and the continuous optimal rung-to-rail ratio.
- [Romero, Theorem 33](https://arxiv.org/pdf/2412.20684) establishes eventual nonexistence of uniformly most reliable graphs of corank five.
- [Brand, Cohen, Haber and Barzel, On the most reliable graphs with fixed redundancy](https://arxiv.org/abs/2603.01256) study near-zero optimality and uniform nonexistence for fixed redundancy.

## 4. Reproducible Computational Verification
All verification scripts are bundled in `./verify/` and were executed by the host in isolation:

| Script | Command | Exit | Key Output |
|---|---|---:|---|
| `audit_a_check.py` | `python3 verify/audit_a_check.py` | `0` | `Five-loop bouquet: all 5 same-loop pairs create a bridge; all 40 distinct-loop pairs give cut size 3. / Graph-derived stationarity and four-` |
| `check_main.py` | `python3 verify/check_main.py` | `0` | `3 212 212 53 floor(1000*upper) 212000 / 4 408 408 136 floor(1000*upper) 408000 / 5 384 384 160 floor(1000*upper) 384000 / 3 211 210953491114` |
| `check_splits.py` | `python3 verify/check_splits.py` | `0` | `2 vertices: 1 distinct labeled graphs / 3 vertices: 2 distinct labeled graphs / 4 vertices: 5 distinct labeled graphs / 5 vertices: 15 disti` |

## 5. Manuscript Build & Cold Referee Summary
- **LaTeX Build**: `pdflatex + bibtex` passed (`main.pdf`: `302,302` bytes, `0` undefined citations, `0` undefined references, `0` severe overfull boxes).
- **Cold Referee (`gpt-6.2-astra`)**: **`ACCEPT`** — The proof establishes the claimed leading constant. Lemma 8.1 forces four distinct transfer totals in every full interior period, and Lemma 7.1 limits the extra polynomials from the two arrangements at four transfers to O(1) overall. I independently reproduced the deletion counts, supporting-point bounds, path derivatives, and all matrix and scalar certificates in the appendices. Proposition 6.2 supports the abstract’s claim about realization of optimal polynomials, including at isolated ties. The abstract and introduction use appropriate scholarly language.
- **Minor Items Flagged Before Journal Submission**:
  - The citations are consistent with their uses in the argument. External bibliographic records and the cited theorem numbers were not independently verified.

## 6. 20-Minute Human Expert Reading Map
1. In Lemma 2.1 and Proposition 6.2, follow coefficientwise domination through contraction and zero-length splitting. Equality at one positive t forces polynomial identity because every coefficient of the difference is nonnegative.
2. In Lemmas 4.1, 5.1, and 6.1, check uniqueness at the spanning-tree endpoint. Concavity of the fifth root makes a second maximizer yield a segment of maxima, while the certified tangent curvature excludes that segment. This closes the compactness argument for uniform localization.
3. In Lemmas 5.1 and 6.3, check the comparison in the first interior period. The omitted displacements have a gap of order at least ρ², and a ≥ 1 gives ρ ≥ c/√s, so the O(ρ/s) Taylor error is uniformly smaller.
4. In Lemma 7.1, check the derivative along the path t ↦ (g(t),y(t)) at a zero of J. The strict downward crossing gives the bound that confines both four-transfer arrangements to O(1) potentially exceptional period indices.
5. In Lemma 8.1 and Theorem 1.1, check the midpoint choice with t-dependent crossings. It gives a strict gap to every other total. That gap persists on a neighborhood, which ensures interval optimality and prevents double counting even when two arrangements of the same total tie at the witness.

---
_AI Assistance Transparency: This manuscript and verification dossier were developed with OpenAI Codex (`gpt-6.3-astra` / `gpt-6.2-astra`) under an isolated dual-model cold-audit pipeline. All artifacts are published openly for independent community inspection._

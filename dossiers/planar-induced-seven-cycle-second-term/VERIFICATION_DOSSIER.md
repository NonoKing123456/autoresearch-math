# Verification & Adversarial Audit Dossier
## `planar-induced-seven-cycle-second-term`

> **Verification Status**: Automated Dual-Model Cold Audit (`gpt-6.2-astra` + `gpt-6.3-astra`) + Host LaTeX Build + Cold Referee (`ACCEPT`) — **Pending Final Human Mathematician Sign-Off**.
> **Target Calibration**: **L2 (Journal of Graph Theory)** · Backup: **L1 (Graphs and Combinatorics)** · Desk-Reject Risk: `MEDIUM`

---

## 1. Main Theorem & Scope Integrity
- **Scope Narrowed from Motivating Problem**: `NO`
- **Proved Theorem**: For simple planar graphs, M₇(n)=(n−2)³/27+o(n²). Consequently, lim_{n→∞}(M₇(n)−n³/27)/n²=−2/9.
- **Scope Audit Note**: The theorem answers the original problem exactly, retaining unrestricted simple planar graphs and induced seven-element vertex sets. Expansion gives the requested coefficient −2/9. The additional stability theorem strengthens the result. No exact finite-n extremal formula is claimed.

## 2. Adversarial Stress-Test Record (What Tried to Break This Proof)
### Caught & Resolved During Pipeline Review
- `2026-12-29T15:14:31Z` — `prove` R1 returned **`NARROWED_PROVED`** -> `AUDIT`
- `2026-12-29T15:17:05Z` — `audit_b_done` flagged **`REVISE`** (next stage: `AUDIT`)
- `2026-12-29T15:18:59Z` — `audit_a_done` flagged **`REVISE`** (next stage: `PROVE`)
- `2026-12-29T15:33:47Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T15:36:16Z` — `audit_b_done` flagged **`REVISE`** (next stage: `AUDIT`)
- `2026-12-29T15:38:36Z` — `audit_a_done` flagged **`REVISE`** (next stage: `PARKED`)
- `2026-12-31T07:17:07Z` — `prove` R2 returned **`PROVED`** -> `AUDIT`

### Independent Cold-Review Clearances
- **[Cold Audit A (gpt-6.2-astra, Adversarial + Code)] Verdict: PASS**: The proof establishes the limit −2/9. The weighted stability argument recovers two adjacent edges in the original graphs, and the proof then counts all cycles afresh at the quadratic scale. For bounded r, the first estimate in Lemma 5 covers the product deficit because h≥1. For diverging r, the second estimate forces a fourth hub, where Lemma 4 gives an error of o(n²). I found no gap in either case. The new verify/audit_a_check.py exhaustively checked 16,384 pairs of end-face spoke sets. With n=3k+12, the maximum coefficient of k² was 10, exactly the coefficient in (n−2)³/27. Twelve direct seven-set counts agreed with the computed polynomials. Both existing verification scripts also passed.
- **[Cold Audit B (gpt-6.3-astra, Independent Math + Novelty)] Verdict: PASS**: The expanded proof establishes the claimed asymptotic formula and limit. I found no substantive gap in the weighted inequality, compactness and stability argument, planar encoding, or the second-order counting arguments in Lemmas 4 and 5. The error estimates remain sufficient in both regimes for the remainder size r. The lower bound is previously known and correctly attributed. Live literature searches found no prior proof of the unrestricted matching upper bound or result from which it follows routinely. The upper bound represents a substantial original contribution.

## 3. Novelty Boundary & Prior-Work Comparison
Fresh searches found no prior proof of the unrestricted second term. [Richard Wang (2026), Section 5 and Corollary 2](https://hexagonmath.org/pdf/2612.04695) already supplies the lower bound. [Wang–Győri–He (2026)](https://arxiv.org/abs/2607.09624) require exclusion of shorter odd cycles. [Liu–Wu (2026)](https://arxiv.org/abs/2608.13162) count ordinary cycles. The apparent novelty is the matching unrestricted upper bound and structural stability. Six published benchmarks support L2 calibration. [Ghosh et al., JGT 2022](https://doi.org/10.1002/jgt.22745) determine the exact induced C5 maximum. [Cox–Martin, JGT 2022](https://doi.org/10.1002/jgt.22838) develop broader planar counting reductions. [Heath–Martin–Wells, JGT 2025](https://doi.org/10.1002/jgt.23197) obtain leading asymptotics for several ordinary odd cycles. [Savery, Electronic Journal of Combinatorics 2023](https://doi.org/10.37236/11944) determines the exact induced C6 maximum and classifies extremizers. [Savery, Graphs and Combinatorics 2024](https://doi.org/10.1007/s00373-024-02773-w) settles induced C4 and C5 exactly. [Lv et al., JCTB 2024](https://doi.org/10.1016/j.jctb.2024.01.005) resolve the entire even-cycle asymptotic family. The manuscript offers substantial technical depth and unusually precise asymptotics for one cycle length, with narrower reach than the family-wide L4 benchmark. Both recommended journals are saturated exceptions because every suitable graph-theory venue on the supplied ladder is flagged. Their publishers are Wiley and Springer respectively. PASS concerns scope and apparent novelty, conditional on full proof verification.

### Specific Prior Results Checked Against This Theorem
- Richard Wang, Counterexamples to the balanced blow-up conjecture for induced odd cycles in planar graphs, equation (1), §5 and Corollary 2. Establishes the two-disk lower bound used in §1. https://hexagonmath.org/pdf/2612.04695
- Yichen Wang, Ervin Győri and Zhen He, The maximum number of odd cycles in planar graphs forbidding shorter odd cycles, Theorem 1 and Observation 6. The seven-cycle upper bound assumes triangles and five-cycles are forbidden. https://arxiv.org/abs/2607.09624
- Emily Heath, Ryan R. Martin and Chris Wells, The maximum number of odd cycles in a planar graph, Theorem 1.1. Counts all seven-cycles, including those with chords. https://arxiv.org/abs/2307.00116
- [Richard Wang, Counterexamples to the balanced blow-up conjecture for induced odd cycles in planar graphs (2026)](https://hexagonmath.org/pdf/2612.04695). Equation (1), Section 5 and Corollary 2 establish the lower bound used here. The preprint explicitly leaves the unrestricted maximum open.
- [Wang, Győri and He, The maximum number of odd cycles in planar graphs forbidding shorter odd cycles (2026)](https://arxiv.org/abs/2607.09624). Theorem 1 requires exclusion of shorter odd cycles, a restriction violated by the supplied lower-bound construction.
- [Heath, Martin and Wells, The maximum number of odd cycles in a planar graph](https://arxiv.org/abs/2307.00116). Provides related high-degree reduction methods for counting cycles without the induced restriction.
- [Liu and Wu, A sharp asymptotic bound for odd cycles in planar graphs (2026)](https://arxiv.org/abs/2608.13162). Establishes sharp leading asymptotics for non-induced cycle counting, which does not imply the claimed induced second term.

## 4. Reproducible Computational Verification
All verification scripts are bundled in `./verify/` and were executed by the host in isolation:

| Script | Command | Exit | Key Output |
|---|---|---:|---|
| `audit_a_check.py` | `python3 verify/audit_a_check.py` | `0` | `16384 disk pairs: maximum quadratic coefficient 10, attained by 4; 12 direct seven-set cross-checks passed.` |
| `check_main.py` | `python3 verify/check_main.py` | `0` | `Bundle sizes 2 through 8: 343 instances, extra cycles beyond the bound: 0 to 0 / All 59049 colorings checked. Nonempty pair-covered systems:` |
| `check_second_term.py` | `python3 verify/check_second_term.py` | `0` | `Hub words (including repetitions by symmetry) {'error': 4856, 'two specified edges': 80, 'principal': 56} / 2050 plane drawings checked, lar` |

## 5. Manuscript Build & Cold Referee Summary
- **LaTeX Build**: `pdflatex + bibtex` passed (`main.pdf`: `295,623` bytes, `0` undefined citations, `0` undefined references, `0` severe overfull boxes).
- **Cold Referee (`gpt-6.2-astra`)**: **`ACCEPT`** — The lower construction and upper bound establish Theorem 1 through the quadratic term, giving the stated limit of −2/9. Theorem 2 supplies the leading-order structure, and Propositions 10 and 11 account for the cycles its error term can hide. I found no blocking mathematical gap or scope overclaim. The abstract and introduction use appropriate scholarly language.
- **Minor Items Flagged Before Journal Submission**:
  - In Proposition 10, naming the inward neighbor of each extreme tip would clarify the joint charge count. In case 1 the weight belongs to that inward neighbor, while in case 2 it belongs to the extreme tip itself. Only case 2 uses the fact that one extreme tip has zero surplus degree.
  - I could check the lower construction directly from the manuscript. I could not independently verify the external bibliographic records for the three 2026 preprints. At sign-off, confirm their identifiers and the equation, section, and corollary cited for R. Wang’s construction.

## 6. 20-Minute Human Expert Reading Map
1. Lemmas 5 and 6. Check why two varying outer-edge parts force a K₃,₃, and why marking forest vertices that see C keeps ordinary representatives disjoint from the forest. The latter gives the weight budget W ≤ n.
2. Lemmas 7–9 and Theorem 2. Trace the case of positive limiting tail mass. The fixed pair avoids the replacement pendant edge, and the derivative estimate then shows that triples missing either selected edge have negligible weight in the original graphs.
3. Proposition 10. Follow one end face through both applications of the path count. Check the two bounds of two on overlapping charges and the two bundle charges, which give six extra units per end.
4. Proposition 11. For a fixed pair of edges counted by p and q, inspect the three required and forbidden adjacencies in the final table. At most one row can occur, giving the coefficient max(a,b,c) on pq.
5. Theorem 1. Check the split between bounded r and r tending to infinity. In the latter case the deficit forces m = n/3 + o(n), yielding a fourth hub with d = o(n). Proposition 11 then gives the required o(n²) error.

---
_AI Assistance Transparency: This manuscript and verification dossier were developed with OpenAI Codex (`gpt-6.3-astra` / `gpt-6.2-astra`) under an isolated dual-model cold-audit pipeline. All artifacts are published openly for independent community inspection._

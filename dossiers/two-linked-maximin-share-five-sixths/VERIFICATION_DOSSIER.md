# Verification & Adversarial Audit Dossier
## `two-linked-maximin-share-five-sixths`

> **Verification Status**: Automated Dual-Model Cold Audit (`gpt-6.2-astra` + `gpt-6.3-astra`) + Host LaTeX Build + Cold Referee (`MINOR_REVISION`) — **Pending Final Human Mathematician Sign-Off**.
> **Target Calibration**: **L2 (SIAM Journal on Discrete Mathematics)** · Backup: **L1 (Graphs and Combinatorics)** · Desk-Reject Risk: `MEDIUM`

---

## 1. Main Theorem & Scope Integrity
- **Scope Narrowed from Motivating Problem**: `NO`
- **Proved Theorem**: Every finite 2-linked graph G of order at least four and every nonnegative additive vertex weight function w satisfy C_G(w) ≥ (5/6)M(w). The constant is sharp on K₅ minus an edge.
- **Explicitly Remaining Open**: None under the standard definition of 2-linkedness. If graphs with fewer than four vertices are admitted vacuously, the three-vertex path with weights 1,2,1 is a counterexample.
- **Scope Audit Note**: The main theorem resolves the entire problem under the standard definition of 2-linkedness, which requires at least four vertices. The manuscript explicitly handles the alternative vacuous convention with a valid three-vertex counterexample. It retains arbitrary nonnegative real weights and the sharp constant. The algorithmic claims are appropriately restricted. No substantive scope loss or overclaim was identified.

## 2. Adversarial Stress-Test Record (What Tried to Break This Proof)
### Caught & Resolved During Pipeline Review
- `2026-12-29T13:11:34Z` — `prove` R1 returned **`NARROWED_PROVED`** -> `AUDIT`
- `2026-12-29T13:14:17Z` — `audit_b_done` flagged **`REVISE`** (next stage: `AUDIT`)
- `2026-12-29T13:15:17Z` — `audit_a_done` flagged **`REVISE`** (next stage: `PROVE`)
- `2026-12-29T13:31:59Z` — `prove` R1 returned **`NARROWED_PROVED`** -> `AUDIT`
- `2026-12-29T13:35:14Z` — `audit_b_done` flagged **`REVISE`** (next stage: `AUDIT`)
- `2026-12-31T06:21:35Z` — `prove` R2 returned **`NARROWED_PROVED`** -> `AUDIT`
- `2026-12-31T06:24:56Z` — `audit_b_done` flagged **`REVISE`** (next stage: `AUDIT`)
- `2026-12-31T07:12:51Z` — `prove` R2 returned **`PROVED`** -> `AUDIT`
- `2026-12-31T07:17:41Z` — `audit_b_done` flagged **`REVISE`** (next stage: `AUDIT`)
- `2026-12-31T07:25:15Z` — `prove` R2 returned **`PROVED`** -> `AUDIT`

### Independent Cold-Review Clearances
- **[Cold Audit A (gpt-6.2-astra, Adversarial + Code)] Verdict: PASS**: The proof establishes the sharp 5/6 bound for every finite 2-linked graph of order at least four. In the three-heavy case, the partition from Theorem 4 forces three disjoint light sets with total weight strictly greater than 2q_bc + q_ac, while 2q_bc + q_ac ≥ L. The contradiction holds even at equality. The four-heavy argument, the auxiliary results, and the alternative proof also check out. All eight verification scripts passed. The new independent audit in verify/audit_a_check.py computed the exact worst C/M over all nonnegative real weights with M > 0 on every labeled 3-connected graph of orders four and five. It recovered 5/6 on all ten labelings of K₅ minus an edge and 3/4 on the five-vertex wheel. The order hypothesis matters: under a vacuous definition of 2-linkedness below order four, the path weighted (1,2,1) violates the bound.
- **[Cold Audit B (gpt-6.3-astra, Independent Math + Novelty)] Verdict: PASS**: The main theorem is rigorously proved. The normalization, forced-set sweep, four-heavy-vertex exclusion, three-heavy-vertex inequalities, and local linkage criterion all withstand independent scrutiny. The extremal-path and contraction arguments are valid, as is the alternative proof using Chen–Gould–Yu. The sharp example is correct. Live literature searches found no earlier proof or routine corollary establishing the general five-sixths bound. The weighted reduction constitutes a substantive contribution resolving the k=3 case of Bei et al.'s conjecture. The computational checks were not independently rerun and are unnecessary for the proof.

## 3. Novelty Boundary & Prior-Work Comparison
Fresh searches found no prior proof of the general 5/6 bound. [Bei et al. (2022)](https://arxiv.org/pdf/1908.05433) establish the biconnected 3/4 guarantee and special cases. The [October 2026 AFTD report](https://rainwangphy.github.io/aftd-platform/blog/2026-10-06-op-68/) explicitly leaves k=3 open after refuting k=4. The present theorem settles that surviving case. [Chen–Gould–Yu](https://yu.math.gatech.edu/Papers/tightpath.pdf) already supply the global structural ingredient, while [Wu](https://arxiv.org/pdf/1105.5915) anticipates the ordering approach. The weighted obstruction argument therefore carries the main novelty. Five independently retrieved journal benchmarks support L2 calibration. SIDMA's [Dividing a Graphical Cake (2025)](https://doi.org/10.1137/22M1500502) has broader connected-allocation results. Its [Proportional Allocation of Indivisible Goods up to the Least Valued Good on Average (2025)](https://doi.org/10.1137/24M1631407) provides a stronger algorithmic contribution. Its [Asymptotic Fair Division (2026)](https://doi.org/10.1137/25M180161X) establishes several probabilistic thresholds. The submitted result is narrower but competitive through sharpness and resolution of an explicit conjecture case. Graphs and Combinatorics' [Note on extremal problems about connected subgraph sums (2026)](https://doi.org/10.1007/s00373-026-03026-8) and [Note on the Thickness of the Cartesian Product of a Complete Graph and a Path (2026)](https://doi.org/10.1007/s00373-026-03073-1) demonstrate comparable focused conjecture resolution. The manuscript has sufficient substance for that backup. Both recommended venues are saturation exceptions because every supplied L1–L2 journal is saturated and the remaining unsaturated choices lack realistic editorial fit. Their publishers are SIAM and Springer respectively. Shortening the redundant special-case proofs would improve submission readiness.

### Specific Prior Results Checked Against This Theorem
- Bei, Igarashi, Lu and Suksompong, The Price of Connectivity in Fair Division. Proposition 3.9 gives the matching lower bound on M/C for graphs failing (2,3)-linkedness. Theorem 3.11 covers the sharp example. Conjecture 3.10 identifies the k = 3 case. https://arxiv.org/abs/1908.05433
- Chen, Gould and Yu, Graph Connectivity After Path Removal. Theorems 5–6 and Lemma 1.2 supply the nonseparating paths in the alternative proof. Their fixed-pair characterization requires linkage against every opposing pair. https://yu.math.gatech.edu/Papers/tightpath.pdf
- Wu, Algorithms for the minimum non-separating path and the balanced connected bipartition problems on grid graphs. Lemma 12 covers the two-heavy case. The erratum also compares two paths between the lighter terminals with a third path in the grid setting. https://arxiv.org/abs/1105.5915
- The October 2026 AFTD report refutes the k = 4 conjecture and explicitly lists k = 3 as open. https://rainwangphy.github.io/aftd-platform/blog/2026-10-06-op-68/
- [Bei, Igarashi, Lu and Suksompong, The Price of Connectivity in Fair Division (2022)](https://arxiv.org/pdf/1908.05433). Proposition 3.9, Conjecture 3.10 and Theorem 3.11 establish the relevant lower bound, conjecture and sharp special case.
- [AFTD, Refutation of the Linkedness Conjecture for the Two-Agent Price of Connectivity (October 2026)](https://rainwangphy.github.io/aftd-platform/blog/2026-10-06-op-68/). Refutes k=4 and explicitly identifies k=3 as open.
- [AFTD: An Open Programme for Auto-Formalizing Theoretical Domains (December 2026)](https://arxiv.org/pdf/2612.25922). Reports the counterexample and finite verification through seven vertices.
- [Chen, Gould and Yu, Graph Connectivity After Path Removal (2003)](https://yu.math.gatech.edu/Papers/tightpath.pdf). Lemma 1.2 and Theorems 5–6 support the alternative structural argument. The weighted bound requires additional reasoning.
- [Wu, Algorithms for the minimum non-separating path and the balanced connected bipartition problems on grid graphs (with errata)](https://arxiv.org/pdf/1105.5915). Lemma 12 covers the light-vertex sweep special case. Claim 14 uses a stronger heavy-weight threshold.

## 4. Reproducible Computational Verification
All verification scripts are bundled in `./verify/` and were executed by the host in isolation:

| Script | Command | Exit | Key Output |
|---|---|---:|---|
| `audit_a_check.py` | `python3 verify/audit_a_check.py` | `0` | `Exact worst C/M over all real weights by order and ratio {(4, '1'): 1, (5, '3/4'): 15, (5, '5/6'): 10, (5, '1'): 1} / Independent spanning-f` |
| `check_cycle.py` | `python3 verify/check_cycle.py` | `0` | `{'3-connected': 157, 'ordered triples': 9318, 'neither condition': 804, 'two common, linked, no universal': 42}` |
| `check_linkage.py` | `python3 verify/check_linkage.py` | `0` | `{'graphs': 157, 'missing linkage': 804, 'local linkage': 8514, 'quotients': 19718, 'nontrivial contractions': 7916} / {'nonedges': 945, 'non` |
| `check_main.py` | `python3 verify/check_main.py` | `0` | `Sharp graph, positive equalities among 3125 weight vectors 4 / Normalized triple inequalities passed` |
| `check_nesting.py` | `python3 verify/check_nesting.py` | `0` | `Induced path families checked by connectivity {3: 1080, 4: 1}` |
| `check_separator.py` | `python3 verify/check_separator.py` | `0` | `{'connected': 2792, 'at least three': 30, 'partition': 84, 'flow': 26, 'flow path triples': 55}` |
| `search.py` | `python3 verify/search.py` | `0` | `2-linked samples passing by order (duplicates possible) {8: 5877, 9: 9812, 10: 6135}` |
| `test_paths.py` | `python3 verify/test_paths.py` | `0` | `All 2-linked graphs passed by order {4: 1, 5: 2, 6: 12, 7: 95}` |

## 5. Manuscript Build & Cold Referee Summary
- **LaTeX Build**: `pdflatex + bibtex` passed (`main.pdf`: `274,969` bytes, `0` undefined citations, `0` undefined references, `0` severe overfull boxes).
- **Cold Referee (`gpt-6.2-astra`)**: **`MINOR_REVISION`** — Theorem 1 is sound. The normalization transfers a balanced cut back to the original weights, Proposition 7 isolates the three-heavy-vertex obstruction, and Theorem 3 excludes it under precisely the linkages that 2-linkedness supplies. The example on K₅ minus an edge attains C_G(w)=5 and M(w)=6. Corollary 2 therefore settles the stated k=3 case. I found no mathematical gap in the further consequences or constructions. The abstract and introduction accurately describe the result and use an appropriate scholarly tone.
- **Minor Items Flagged Before Journal Submission**:
  - Correct the parenthetical in Wu’s bibliography entry to “(With erratum)”, the title indexed for arXiv:1105.5915v2.
  - The bibliographic records and the OP-68 report are identifiable. The exact numbering of the Chen–Gould–Yu results used in Proposition 10 remains to be checked against the cited author manuscript.

## 6. 20-Minute Human Expert Reading Map
1. In Lemmas 5 and 6, check why a sweep prefix attaches to X and the remaining suffix to Y without using the added terminal edge, and why first contact in G−v gives the forced-set intersection exactly {v}.
2. In Proposition 7, trace the four-heavy-vertex fan argument using U_jk and D_ik as the disjoint complementary pair. For three heavy vertices, check that the disjoint forced light sets have total weight strictly greater than 2q_bc+q_ac, even when 2q_bc+q_ac=L.
3. In Lemma 9, check why every off-path component attached to the interior of a segment between consecutive marks has all its attachments in that closed segment. Deleting the two marks then contradicts 3-connectivity.
4. In Theorem 3, check that for each internal vertex v of the chosen path, the path selected for y=v survives in K−v. Then trace the unused-fan-endpoint case in Lemma 8 that gives R its required contact with c.
5. For the alternative proof in Proposition 10, compare Theorems 5 and 6 and Lemma 1.2 of Chen–Gould–Yu with the two applications, paying particular attention to edge-maximality and the nonedge bc.

---
_AI Assistance Transparency: This manuscript and verification dossier were developed with OpenAI Codex (`gpt-6.3-astra` / `gpt-6.2-astra`) under an isolated dual-model cold-audit pipeline. All artifacts are published openly for independent community inspection._

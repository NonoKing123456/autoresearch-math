# Verification & Adversarial Audit Dossier
## `outer-five-planar-sharp-density`

> **Verification Status**: Automated Dual-Model Cold Audit (`gpt-6.2-astra` + `gpt-6.3-astra`) + Host LaTeX Build + Cold Referee (`ACCEPT`) — **Pending Final Human Mathematician Sign-Off**.
> **Target Calibration**: **L3 (Mathematics of Computation)** · Backup: **L1 (Information Processing Letters)** · Desk-Reject Risk: `HIGH`

---

## 1. Main Theorem & Scope Integrity
- **Scope Narrowed from Motivating Problem**: `NO`
- **Proved Theorem**: For every integer n ≥ 3, M₅(n) ≤ ⌊(37n−64)/10⌋. Equality holds for n = 10t+2 with t ≥ 1, and lim M₅(n)/n = 37/10.
- **Scope Audit Note**: The theorem resolves the original problem in full, retaining every hypothesis and the exact floor bound for all n ≥ 3. Equality on the specified arithmetic progression and the asymptotic limit are legitimate consequences. No claim of exact values in every residue class is made. The matching construction is appropriately credited to prior work. I independently reproduced all nine computational passes, including all 16,807 states, 5,793,060 patterns, 2,142,173 feasible patterns, and the unchanged final potential sum of −943580. I also independently verified a 38-edge dodecagon construction. Workspace restrictions prevented inspection of the supplied appendix implementations.

## 2. Adversarial Stress-Test Record (What Tried to Break This Proof)
### Caught & Resolved During Pipeline Review
- `2026-12-29T16:19:09Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T16:26:22Z` — `audit_a_done` flagged **`REVISE`** (next stage: `PROVE`)
- `2026-12-29T16:36:49Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`

### Independent Cold-Review Clearances
- **[Cold Audit A (gpt-6.2-astra, Adversarial + Code)] Verdict: PASS**: The proof establishes the bound for every n ≥ 3. Lemma 1 handles empty and repeated endpoint multisets and splits at boundary-adjacent vertices. Lemma 2 accounts for every crossing partner of a newly complete edge. I regenerated all 16,807 potential entries and reproduced the pass-eight fixed point. The independent checker verified the potential inequality for every admissible load assignment across all 5,793,060 patterns, of which 2,142,173 admit loads. Summing over the n−2 splits gives 10|E| ≤ 10(n−1)+27(n−2) = 37n−64. Gluing t dodecagons gives exactly 37t+1 edges on 10t+2 vertices, and padding by at most nine isolated vertices proves the limit for all n. All verification scripts passed. A new independent geometric search in verify/audit_a_check.py found exact maxima 3, 6, 10, 15, 19, 22, and 26 for n = 3 through 9.
- **[Cold Audit B (gpt-6.3-astra, Independent Math + Novelty)] Verdict: PASS**: The proof is mathematically sound. I independently implemented the finite recurrence and reproduced every reported pass total, including all 5,793,060 patterns, 2,142,173 zero-load feasible patterns, and the entrywise equality P₈=P₉ across all 16,807 states. I also verified reflection symmetry and all 26 dodecagon crossing counts. The splitting lemma, state transitions, potential summation, gluing argument and asymptotic conclusion are valid. Live literature searches found no previous matching upper bound or routine derivation. The supplied appendix was truncated and workspace access was blocked, but independent recomputation establishes the essential computational claim.

## 3. Novelty Boundary & Prior-Work Comparison
Fresh searches found no prior proof of the sharp bound. [Büngener et al., Theorems 1–2](https://arxiv.org/pdf/2505.24364) establish 4n−9 and the matching lower construction. [Pfister](https://arxiv.org/abs/2505.24490) addresses general k without settling this case. [Firman et al.](https://arxiv.org/pdf/2408.04264) already establish the underlying triangulation principle, so the principal methodological novelty is the finite potential certificate. Five real journal benchmarks were independently retrieved because the supplied benchmark list was empty. Mathematics of Computation published [Cambie–Jooken, occupancy fraction counterexamples (2026)](https://doi.org/10.1090/mcom/4121), a close computational extremal-graph precedent resolving several conjectures, [Grasegger–El Hilany–Lubbes, rigid graph realizations (2024)](https://doi.org/10.1090/mcom/3886), which offers substantially broader algorithmic machinery, and [Dietzel–Menchón–Vendramin, finite L-algebras (2023)](https://doi.org/10.1090/mcom/3814), combining structural enumeration with computational classification. Information Processing Letters published [Gima et al., spectral treewidth bound (2025)](https://doi.org/10.1016/j.ipl.2024.106536), a comparable focused inequality with near-tight examples, and [Alemany-Puig et al., maximum linear arrangements (2024)](https://doi.org/10.1016/j.ipl.2023.106400), combining extremal graph results with linear-time algorithms. The present theorem has convincing sharpness and computational substance, but limited demonstrated generality. Its natural mathematical strength is approximately L2. The unsaturated AMS primary is an ambitious but defensible computational submission. The Elsevier backup is realistic with a concise proof and supplementary certificate, respecting its [usual nine-page limit](https://shop.elsevier.com/journals/information-processing-letters/0020-0190).

### Specific Prior Results Checked Against This Theorem
- Büngener, Franz, Kaufmann and Pfister, Theorems 1 and 2, establish the previous upper bound 4n−9 and the dodecagon lower construction. https://doi.org/10.4230/LIPIcs.GD.2026.33
- Firman, Gutowski, Kryven, Okada and Wolff, Lemmas 6 and 7, establish related bounded-piercing triangulation results. https://arxiv.org/pdf/2408.04264
- Ábrego, Dandurand, Fernández-Merchant, Lagoda and Sapozhnikov determine the convex extremal edge count for local crossing numbers through four. https://arxiv.org/abs/1607.00131
- [Büngener, Franz, Kaufmann and Pfister, A First View on the Density of 5-Planar Graphs, Theorems 1–2](https://arxiv.org/pdf/2505.24364) establishes the previous upper bound 4n−9 and the matching lower-bound construction 3.7n−6.4.
- [Firman et al., Bounding the Treewidth of Outer k-Planar Graphs via Triangulations, Lemmas 6–7](https://arxiv.org/pdf/2408.04264) establishes related bounded-piercing triangulation results.
- [Pfister, On the maximum number of edges of outer k-planar graphs](https://arxiv.org/abs/2505.24490) gives general density bounds without resolving the sharp k=5 case.

## 4. Reproducible Computational Verification
All verification scripts are bundled in `./verify/` and were executed by the host in isolation:

| Script | Command | Exit | Key Output |
|---|---|---:|---|
| `audit_a_check.py` | `python3 verify/audit_a_check.py` | `0` | `Independent exact maxima for n=3 through 9: [3, 6, 10, 15, 19, 22, 26] / 5793060 joins, 2142173 with admissible loads. All inequalities hold` |
| `check_drawings.py` | `python3 verify/check_drawings.py` | `0` | `3 vertices, 1 feasible with full hull, maximum 3 / 4 vertices, 4 feasible with full hull, maximum 6 / 5 vertices, 32 feasible with full hull` |
| `check_main.py` | `python3 verify/check_main.py` | `0` | `Block crossings [5, 4, 4, 3, 5, 5, 1, 2, 4, 5, 4, 4, 5, 4, 2, 5, 3, 4, 4, 3, 5, 4, 5, 4, 5, 3] / 32 shapes, 16807 entries / 5793060 patterns` |

## 5. Manuscript Build & Cold Referee Summary
- **LaTeX Build**: `pdflatex + bibtex` passed (`main.pdf`: `295,824` bytes, `0` undefined citations, `0` undefined references, `0` severe overfull boxes).
- **Cold Referee (`gpt-6.2-astra`)**: **`ACCEPT`** — The proof establishes all three claims of Theorem 1. An independent implementation reproduced the counts of 5,793,060 patterns and 2,142,173 feasible at zero loads, the sum of finite entries at every pass, and entrywise equality of passes 8 and 9 with empty-state value zero. I also recomputed all 26 diagonal crossing counts in the dodecagon. The abstract and introduction accurately describe the result and its attribution. I found no internal citation inconsistency. External bibliographic records and the supplementary Python archive were unavailable for direct inspection.
- **Minor Items Flagged Before Journal Submission**:
  - In the finite recurrence subsection, change “a finite table” to “an everywhere-finite iterate P_t” in the sentence asserting leastness. The domination argument proves leastness when an iterate from the specified initialization is unchanged by the next pass.

## 6. 20-Minute Human Expert Reading Map
1. Lemma 2. Check that maximality of [x,y] makes the edges counted by H(x) and H(y) disjoint crossing partners of xy. When x=a or y=b, the span inequality bounds the cut at the other endpoint directly.
2. Lemma 3. Trace a newly complete edge from each child group to the opposite side. Its crossing count includes both child loads, alternating new edges, and surviving copies strictly between its endpoints. Copies at w enter through r_w.
3. Lemma 4. Check the pruning comparison at D₀. Every completion has parent loads at least D₀ and weight at most B, so the coordinatewise closure preserves the bound even when the two child upper-load vectors are jointly infeasible.
4. Theorem 1. At the root, the induction sets aside at most n−1 consecutive edges and counts the distinguished hull side in F if present. For sharpness, each attached dodecagon contributes ten vertices and 37 edges, and at most nine isolated vertices suffice to obtain the lower bound for the full limit.

---
_AI Assistance Transparency: This manuscript and verification dossier were developed with OpenAI Codex (`gpt-6.3-astra` / `gpt-6.2-astra`) under an isolated dual-model cold-audit pipeline. All artifacts are published openly for independent community inspection._

# Verification & Adversarial Audit Dossier
## `planar-induced-even-cycle-extremal-gap`

> **Verification Status**: Automated Dual-Model Cold Audit (`gpt-6.2-astra` + `gpt-6.3-astra`) + Host LaTeX Build + Cold Referee (`ACCEPT`) — **Pending Final Human Mathematician Sign-Off**.
> **Target Calibration**: **L4 (Journal of Combinatorial Theory, Series B)** · Backup: **L4 (Journal of the European Mathematical Society)** · Desk-Reject Risk: `MEDIUM`

---

## 1. Main Theorem & Scope Integrity
- **Scope Narrowed from Motivating Problem**: `NO`
- **Proved Theorem**: For every fixed k ≥ 4 and sufficiently large n, the largest and second-largest distinct induced C₂ₖ counts in simple planar graphs are M and M−D. The maximizers are precisely the balanced alternating blow-ups with optional linear forests within classes. A single edge between inward-facing vertices of consecutive largest classes attains M−D.
- **Explicitly Remaining Open**: None.
- **Scope Audit Note**: The theorem answers every part of the original problem, preserving all quantifiers, both exact extremal values, the complete maximizer characterization and the proposed second-value construction. It additionally establishes a sharp stability threshold. No substantive proof gap was identified in the supplied note.

## 2. Adversarial Stress-Test Record (What Tried to Break This Proof)
### Caught & Resolved During Pipeline Review
- `2026-12-29T12:57:41Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T13:01:00Z` — `audit_b_done` flagged **`REVISE`** (next stage: `AUDIT`)
- `2026-12-29T13:01:52Z` — `audit_a_done` flagged **`REVISE`** (next stage: `PROVE`)
- `2026-12-29T13:06:07Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T13:08:28Z` — `audit_b_done` flagged **`REVISE`** (next stage: `AUDIT`)
- `2026-12-31T06:08:11Z` — `prove` R2 returned **`PROVED`** -> `AUDIT`

### Independent Cold-Review Clearances
- **[Cold Audit A (gpt-6.2-astra, Adversarial + Code)] Verdict: PASS**: The proof establishes both extremal values and the full characterization of maximizers. The decisive estimate is Lemma 3. Once the stability argument removes exceptional vertices, two distinct interclass edges destroy at least (2−o(1))D transversals, while nontransversal cycles contribute only O_k(n^{k−3}) = o(D). With zero or one interclass edge, every induced cycle is a transversal, so the final counts are exact. I also verified the strict stability threshold and its isolated-vertex counterexample at equality. The new verify/audit_a_check.py passed 116,688 integer-weight tests at both k=4 and k=5 and 810 exact graph counts across k=4 through 8. Both companion scripts passed.
- **[Cold Audit B (gpt-6.3-astra, Independent Math + Novelty)] Verdict: PASS**: The proof is mathematically sound. The weighted optimization, compactness argument, planar decomposition, connector counting, stability threshold, integer product gap and planar constructions all check out, including k=4. The decisive contribution is Lemma 3, which bounds nontransversal induced cycles by O_k(n^{k-3}) once exceptional vertices are eliminated and proves their absence with at most one interclass edge. This resolves the exact gap beyond existing asymptotic and structural results. Live literature searches found no prior proof of the claimed theorem or direct routine corollary establishing it.

## 3. Novelty Boundary & Prior-Work Comparison
Fresh searches found no prior proof of the complete theorem. [Savery (2024)](https://doi.org/10.1007/s00373-024-02773-w) settled induced C4 and C5, and [Savery (2023)](https://doi.org/10.37236/11944) settled C6. This manuscript resolves the remaining even cases of his conjecture and determines the exact second value. [Lv et al. (JCTB, 2024)](https://doi.org/10.1016/j.jctb.2024.01.005) established the asymptotic ordinary-cycle maximum, providing the closest primary-venue precedent. [Lou et al. (2026)](https://arxiv.org/abs/2612.20698) already developed weighted stability, hub decomposition and exceptional-cycle estimates for triangle-free hosts. Consequently, the principal original contribution is Lemma 3 and its application at two distinct deficit scales. [Lo and Zamfirescu (JCTB, 2025)](https://doi.org/10.1016/j.jctb.2024.10.002) obtained substantial cycle-counting bounds in planar triangulations. [Hu et al. (JCTB, 2024)](https://doi.org/10.1016/j.jctb.2024.04.001) established oriented-star inducibility and stability. [Yuster (JCTB, 2026)](https://doi.org/10.1016/j.jctb.2025.11.006) developed broader inducibility results for forbidden-subgraph classes. These benchmarks support a credible JCTB submission, although methodological overlap with Lou et al. creates editorial risk. [Morris (JEMS, 2025)](https://doi.org/10.4171/JEMS/1388) illustrates the substantially broader impact typically expected at the backup venue. JEMS is an ambitious alternative, not a safer fallback. The supplied ladder leaves no suitable unsaturated lower-tier graph-theory journal from another publisher. The benchmark lists were empty, so these comparisons were independently sourced.

### Specific Prior Results Checked Against This Theorem
- Savery, Conjecture 3, proposes the balanced construction for the maximum. https://arxiv.org/abs/2108.00526
- Savery, Theorem 3, proves the exact induced-cycle maximum and characterizes maximizers for length six. https://arxiv.org/abs/2110.07319
- Cox and Martin, Lemma 2.5, gives the weighted reduction for ordinary even cycles. https://arxiv.org/abs/2101.05911
- Lv et al., Theorems 1–2, establish the ordinary-cycle asymptotic and the weighted optimum with its equality case. https://arxiv.org/abs/2205.15810
- Lou et al., Lemma 3.7 and Theorem 3.8, establish weighted stability and a hub decomposition for ordinary-cycle counts. Section 4 treats residual vertices in triangle-free planar graphs. https://arxiv.org/abs/2612.20698
- [Savery, Planar graphs with the maximum number of induced 4-cycles or 5-cycles, Conjecture 3](https://arxiv.org/pdf/2108.00526#page=4) proposes the balanced construction.
- [Savery, Planar graphs with the maximum number of induced 6-cycles, Theorem 3 and Section 5](https://arxiv.org/pdf/2110.07319#page=4) settles length six and discusses obstacles for longer cycles.
- [Cox and Martin, Counting paths, cycles, and blow-ups in planar graphs, Lemma 2.5](https://arxiv.org/pdf/2101.05911#page=6) establishes the weighted reduction for ordinary even cycles.
- [Lv et al., The maximum number of copies of an even cycle in a planar graph, Theorems 1–2](https://arxiv.org/pdf/2205.15810) establishes the weighted optimum and asymptotic ordinary-cycle maximum.
- [Lou et al., The maximum number of C₂ₖ in C₃-free planar graphs, Lemma 3.7, Theorem 3.8 and Section 4](https://arxiv.org/pdf/2612.20698#page=10) establishes closely related weighted stability, hub decomposition and counting techniques. Its exact extremal theorem concerns ordinary cycles in triangle-free hosts and does not establish the induced-cycle gap.

## 4. Reproducible Computational Verification
All verification scripts are bundled in `./verify/` and were executed by the host in isolation:

| Script | Command | Exit | Key Output |
|---|---|---:|---|
| `audit_a_check.py` | `python3 verify/audit_a_check.py` | `0` | `116688 measures checked exactly at k=4 and k=5 / 810 exact graph counts checked for k=4 through 8` |
| `check_constructions.py` | `python3 verify/check_constructions.py` | `0` | `180 drawings and induced counts passed for k = 4 through 8` |
| `check_main.py` | `python3 verify/check_main.py` | `0` | `Checked 43472 integer products / Checked 45816 graphs without exceptions, 526 extra cycles / Checked 1000 graphs with exceptions, 2933 extra` |

## 5. Manuscript Build & Cold Referee Summary
- **LaTeX Build**: `pdflatex + bibtex` passed (`main.pdf`: `283,731` bytes, `0` undefined citations, `0` undefined references, `0` severe overfull boxes).
- **Cold Referee (`gpt-6.2-astra`)**: **`ACCEPT`** — The proofs establish the two largest distinct counts, the full characterization of maximizers, and the sharp stability threshold for every fixed k ≥ 4 and sufficiently large n. The decisive estimate is Proposition 7: once there are no exceptional vertices, nontransversal cycles contribute only O_k(n^{k−3}), too few to offset a second interclass edge. The manuscript claims attainment of the second value without claiming to classify all graphs attaining it. The abstract and introduction are appropriate for the venue.
- **Minor Items Flagged Before Journal Submission**:
  - The citation attributions are internally consistent. I could not independently verify the external bibliographic records. In particular, confirm that arXiv:2612.20698 identifies the listed Lou–Song–Yan–Zhou preprint and that its Lemma 3.7 and Theorem 3.8 are the intended citations. The manuscript proves the weighted stability and hub-location results it needs.

## 6. 20-Minute Human Expert Reading Map
1. Lemma 4. In the first-index argument with S_t > t/k, the reversed path determines the deleted first edge by its last vertex. This justifies the bound on P_t. In the equality case, the fixed-terminal path estimate forces the entire positive support after deletion to be one path.
2. Lemma 5. The unordered sink cycle and one source per sink pair determine each surviving copy, so the leading term n^k F(w) needs no symmetry factor. An edge between two selected hubs is a chord in every realization on that sink cycle.
3. Lemma 6 and Proposition 7. Contracting the connected set W_i leaves at most two interclass-edge endpoints in B_i. For s=0, check especially the case of k−1 hubs on the cycle: counting hub incidences gives 2(k−1)=k+1+r, hence r=k−3. This yields the stronger alternate-edge count.
4. Theorem 2. For 1 ≤ s=o(n), the error O_k(n^{k−2}(s+1)^2) is o(sn^{k−1}), so even one exceptional vertex exceeds the allowed deficit. The isolated-vertex construction satisfies the endpoint hypothesis and defeats every hub choice with the asserted class sizes.
5. Theorem 1 and Lemmas 3 and 8. Two distinct interclass edges exclude families of transversals with overlap at most n^{k−3}. With at most one edge, Lemma 3 gives the exact count. For unbalanced sizes, the last balancing transfer alone gains at least D because its unchanged factors belong to the final balanced multiset.

---
_AI Assistance Transparency: This manuscript and verification dossier were developed with OpenAI Codex (`gpt-6.3-astra` / `gpt-6.2-astra`) under an isolated dual-model cold-audit pipeline. All artifacts are published openly for independent community inspection._

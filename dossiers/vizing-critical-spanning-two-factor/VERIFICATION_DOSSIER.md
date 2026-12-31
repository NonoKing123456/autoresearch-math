# Verification & Adversarial Audit Dossier
## `vizing-critical-spanning-two-factor`

> **Verification Status**: Automated Dual-Model Cold Audit (`gpt-6.2-astra` + `gpt-6.3-astra`) + Host LaTeX Build + Cold Referee (`MINOR_REVISION`) — **Pending Final Human Mathematician Sign-Off**.
> **Target Calibration**: **L2 (Journal of Graph Theory)** · Backup: **L1 (Graphs and Combinatorics)** · Desk-Reject Risk: `MEDIUM`

---

## 1. Main Theorem & Scope Integrity
- **Scope Narrowed from Motivating Problem**: `YES`
- **Proved Theorem**: Let G be a finite simple edge-chromatic-critical graph, n its order, d its maximum degree, δ its minimum degree, D=dn−2|E(G)| its total deficiency, and λ the maximum number of common neighbors of two distinct vertices. Then G has a spanning 2-factor if (1) d=2, (2) n is even and D≤2d−2, or (3) n is odd and either d=3 with D≤3 or d≥4 with D≤d+2. For even n, d≥4 and D≤2d, the conclusion also holds if δ≤d−2 or n<4d²−d−7. For even n, d≥4 and D≤2d, two further sufficient conditions hold independently. The common-neighbor bound requires d≥8 and n<4d²−4d−1+[d(d−1)−12+2F_d/d]/λ, where k₀=⌈2d/3⌉ and F_d=[k₀(d−3)³−(d−1)³]/(k₀−1). The girth bound requires an odd integer s≥3 such that the girth is at least 2s+2 and n<4d²−4d−2+2∑_{i=0}^s(d−3)^i+2(d−2)(d−3)^{s−1}.
- **Explicitly Remaining Open**: The unrestricted conjecture remains unresolved. At even order with d≥4 and D=2d, the remaining obstruction has exactly 2d independent deficient vertices of degree d−1 and a single exceptional component with six real boundary positions. The proof does not exclude this configuration at arbitrary order or establish the requested uniform bound D≤2d+2. Other uncovered ranges begin at D=6 for even order and d=3, and at D=5 for odd order and d=3 or D=d+4 for odd order and d≥4.
- **Scope Audit Note**: The original unrestricted conjecture remains open. The manuscript proves deficiency-dependent sufficient conditions and explicitly acknowledges the unresolved six-position obstruction. The uniform even-order bound improves from 2d−6 to 2d−2, adding two admissible deficiency values, but misses the proposed 2d+2 fallback target. The D=2d results require additional hypotheses. The genuinely additional odd-order range relative to the corrected published bound is d≥4, D=d+2 and σ=2d−1. The title, theorem and remaining-question section accurately disclose these limitations.

## 2. Adversarial Stress-Test Record (What Tried to Break This Proof)
### Caught & Resolved During Pipeline Review
- `2026-12-29T12:36:43Z` — `prove` R2 returned **`NARROWED_PROVED`** -> `AUDIT`
- `2026-12-29T12:40:29Z` — `audit_b_done` flagged **`REVISE`** (next stage: `AUDIT`)
- `2026-12-29T12:45:46Z` — `audit_a_done` flagged **`REVISE`** (next stage: `PROVE`)
- `2026-12-29T12:54:22Z` — `prove` R2 returned **`NARROWED_PROVED`** -> `AUDIT`
- `2026-12-29T12:58:14Z` — `audit_b_done` flagged **`REVISE`** (next stage: `AUDIT`)
- `2026-12-31T06:11:57Z` — `prove` R2 returned **`NARROWED_PROVED`** -> `AUDIT`
- `2026-12-31T06:23:06Z` — `audit_a_done` flagged **`REVISE`** (next stage: `PROVE`)
- `2026-12-31T06:29:50Z` — `prove` R2 returned **`NARROWED_PROVED`** -> `AUDIT`

### Independent Cold-Review Clearances
- **[Cold Audit A (gpt-6.2-astra, Adversarial + Code)] Verdict: PASS**: The proof establishes the stated sufficient conditions. The minimum-barrier inequalities support the simultaneous matching choices, the deletion arguments preserve the port constraints they use, and the final counts give the claimed strict order thresholds. The unrestricted conjecture and the uniform even-order target D ≤ 2d+2 remain open here. I added an independent exact test to verify/audit_a_check.py. It verified a simple 22-vertex graph at d=4, D=2d−2: the graph has no four-edge-coloring, all 41 single-edge deletions have one, and a spanning cycle exists. It also verified the Petersen graph minus one vertex at d=D=3. All six verification scripts passed.
- **[Cold Audit B (gpt-6.3-astra, Independent Math + Novelty)] Verdict: PASS**: The claimed partial theorem survives independent mathematical audit. The barrier accounting, deletion projections, simultaneous matching exclusions, six-port analysis, deficiency separation and final counting estimates are consistent. The unrestricted conjecture remains open. The unconditional even-order bound D≤2d−2 and the additional results at D=2d constitute substantial advances over the published deficiency criterion. Live literature searches found no result subsuming the complete claimed theorem.

## 3. Novelty Boundary & Prior-Work Comparison
Fresh searches found no publication subsuming the complete theorem. [Bej–Steffen, Theorem 3.4](https://dimie.unibas.it/site/home/info/documento3016672.html#page=6) confirms the earlier deficiency bounds. [Chen–Føl​z–Shan, Corollary 12.1](https://arxiv.org/pdf/2611.32763v3#page=77) requires sufficiently large order and n≤(5−c)d, leaving the unbounded-ratio contribution intact. Six real journal benchmarks support the calibration. [Shan (2026)](https://doi.org/10.1002/jgt.70030) achieves a broader advance on the Overfull Conjecture. [The odd-order overfull paper (2024)](https://doi.org/10.1002/jgt.23077) establishes a substantial dense-graph regime. [Pseudo-Multifan and Lollipop (2025)](https://doi.org/10.1002/jgt.23258) develops more broadly reusable coloring structures. [Shan (2025)](https://doi.org/10.1002/jgt.23209) resolves an exact toughness boundary by counterexample. [Sanka (2023)](https://doi.org/10.1002/jgt.22916) proves a sharp restricted 2-factor theorem. [Steffen–Wolf (2022)](https://doi.org/10.1007/s00373-022-02506-x) obtains the weaker even-factor conclusion under a divalent-vertex bound. The present manuscript has comparable specialist interest, with substantial structural work but modest uniform numerical improvement, considerable proof length and no sharpness result. L2 is defensible, L1 is realistic, and L3–L4 is unsupported. Both recommended journals are saturated exceptions because every suitable L1–L2 graph-theory venue supplied is marked saturated. Their publishers are Wiley and Springer, respectively. This assessment is a novelty and scope screen, not independent certification of the full proof.

### Specific Prior Results Checked Against This Theorem
- Jensen and Toft, Graph Coloring Problems (1994), Chapter 12, DOI 10.1002/9781118032497.ch12. I verified the chapter record. The cited scan of p. 193 was inaccessible, so I cross-checked the conjecture and criticality definition against Bej and Steffen, Conjecture 1.5, p. 38.
- Grünewald and Steffen, Journal of Graph Theory 45 (2004), 113–118, DOI 10.1002/jgt.10141. Bej and Steffen, Theorem 3.4, p. 42, confirm the even bound 2d−6 and the corrected odd bound 5d−2σ−1. The latter already covers the claimed odd subcubic range.
- Chen and Shan, arXiv:1404.6299v2, Theorem 1.2, prove the conclusion for d ≥ n/2.
- Chen, Folz and Shan, arXiv:2611.32763v3, Corollary 12.1(1)–(2), p. 77, require sufficiently large n and n ≤ (5−c)d in the simple case. That restriction leaves the unbounded n/d deficiency results uncovered.
- [Bej–Steffen, Factors of edge-chromatic critical graphs, Theorem 3.4](https://dimie.unibas.it/site/home/info/documento3016672.html) confirms the earlier even-order bound D≤2d−6 and the corrected odd-order criterion.
- [Grünewald–Steffen, Independent sets and 2-factors in edge-chromatic-critical graphs (2004)](https://doi.org/10.1002/jgt.10141) is the principal deficiency-based predecessor.
- [Chen–Shan, Vizing’s 2-factor Conjecture Involving Large Maximum Degree](https://arxiv.org/abs/1404.6299) establishes a degree-relative-to-order condition.
- [Chen–Folz–Shan, Sharp bounds for the Overfull Conjecture, Corollary 12.1](https://arxiv.org/pdf/2611.32763v3#page=77) requires sufficiently large order and n≤(5−c)d in the simple-graph setting. It does not subsume the claimed unrestricted deficiency ranges.
- [Bej–Steffen, Theorem 2.3 and Lemma 2.9](https://dimie.unibas.it/site/home/info/documento3016672.html) document the classical Meredith extension used in Part A §5.

## 4. Reproducible Computational Verification
All verification scripts are bundled in `./verify/` and were executed by the host in isolation:

| Script | Command | Exit | Key Output |
|---|---|---:|---|
| `audit_a_check.py` | `python3 verify/audit_a_check.py` | `0` | `Petersen minus one vertex: n=9, d=3, D=3, all 12 single-edge deletions colorable, verified Hamiltonian cycle / Expanded G4: n=22, d=4, D=6, ` |
| `check_main.py` | `python3 verify/check_main.py` | `0` | `labeled graphs, minimum degree >=2: 12332 critical: 53 factor failures checked against barriers: 1685 / even-order budgets agree for d = 4..` |
| `direct_check.py` | `python3 verify/direct_check.py` | `0` | `d=3 m=1 \|P\|=3 networks=93 red sets=93 failed=0 / d=4 m=1 \|P\|=3 networks=3110 red sets=3110 failed=0 / d=3 m=3 \|P\|=3 networks=157 red sets=47` |
| `free_position_check.py` | `python3 verify/free_position_check.py` | `0` | `d=4, \|X\|=1, blocks=2, feasible by pattern=[2, 0, 2, 2] / d=4, \|X\|=2, blocks=57, feasible by pattern=[47, 0, 54, 54] / d=5, \|X\|=1, blocks=3, ` |
| `proof_parts.py` | `python3 verify/proof_parts.py` | `0` | `13 parts match 123609 bytes, 551 lines, SHA-256 0df78a571cfc10ca1148780ef2fd78788e103cf16dfca1b96a9b294074c3760b` |
| `revision_check.py` | `python3 verify/revision_check.py` | `0` | `degree 3 lists modulo zero-cost types: 4 / degree 4 lists modulo zero-cost types: 19 / common deletion cases: 56037 multiple splits: 23328 /` |

## 5. Manuscript Build & Cold Referee Summary
- **LaTeX Build**: `pdflatex + bibtex` passed (`main.pdf`: `339,567` bytes, `0` undefined citations, `0` undefined references, `0` severe overfull boxes).
- **Cold Referee (`gpt-6.2-astra`)**: **`MINOR_REVISION`** — The proof supports Theorem 1.1 at the stated deficiency levels. In particular, the argument at even order distinguishes the unconditional bound D ≤ 2d−2 from the conditional results at D = 2d. The abstract and discussion accurately state that scope and leave the unrestricted conjecture open. I found no blocking mathematical error or internal audit language.
- **Minor Items Flagged Before Journal Submission**:
  - In Section 7, qualify the sentence introducing the pattern table with “In every local coloring of K”. The even-multiplicity argument classifies interior patterns. An exterior coloring considered on its own need not satisfy that parity condition.
  - Update the Chen–Shan reference to the published Journal of Graph Theory article, 86 (2017), 422–438, DOI 10.1002/jgt.22135. The remaining source check before sign-off is the precise statement attributed to Chen–Folz–Shan, Corollary 12.1, including the range of c and the deficiency conclusion. Workspace policy blocked inspection of local source records, so I could not independently verify that citation. The proof of Theorem 1.1 does not invoke it.

## 6. 20-Minute Human Expert Reading Map
1. Lemma 3.1 and Proposition 3.2. In the five-contact case, apply the cut inequality to the unions and intersections of the two witness pairs. Their neighborhood surpluses sum to four, while the two inequalities require at least five.
2. Lemma 4.6. In the failure on Q with |M| = |Y|+1 and the spared position i ending in Y, check that only its color can appear on the internal edge e. This forces distinct outgoing colors and justifies the replacement used to invoke Lemma 4.5.
3. Lemmas 7.2 and 8.4. Trace the balanced block after freezing a cross color present at x. Its residual ports have different colors in the deletion coloring, so the restored edge xq must lie in the block. Residual fullness at q then forces degree d−1.
4. Lemma 9.3. Check that the alternating path switched from z avoids both the frozen block and K. This preserves the edges defining J_q when the second block is chosen again, which is essential to the separation conclusion.
5. Theorem 1.1(iii)(c)–(d). In the common-neighbor count, check that the link-size contribution covers the loss of walks stopped at their first link. In the girth count without links, check that discarding the branch containing r leaves distinct odd-distance endpoints in P₀.

---
_AI Assistance Transparency: This manuscript and verification dossier were developed with OpenAI Codex (`gpt-6.3-astra` / `gpt-6.2-astra`) under an isolated dual-model cold-audit pipeline. All artifacts are published openly for independent community inspection._

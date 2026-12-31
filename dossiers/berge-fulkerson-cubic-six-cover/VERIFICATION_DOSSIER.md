# Verification & Adversarial Audit Dossier
## `berge-fulkerson-cubic-six-cover`

> **Verification Status**: Automated Dual-Model Cold Audit (`gpt-6.2-astra` + `gpt-6.3-astra`) + Host LaTeX Build + Cold Referee (`ACCEPT`) — **Pending Final Human Mathematician Sign-Off**.
> **Target Calibration**: **L2 (Journal of Graph Theory)** · Backup: **L1 (Ars Mathematica Contemporanea)** · Desk-Reject Risk: `MEDIUM`

---

## 1. Main Theorem & Scope Integrity
- **Scope Narrowed from Motivating Problem**: `YES`
- **Proved Theorem**: Every minimum-order counterexample is simple, connected, of girth at least five and cyclically five-edge-connected. Its pentagons are vertex-disjoint, and each meets at most one hexagon, along exactly one edge. The five outside neighbours of any pentagon have pairwise distance at least three in its complement, with at most one three-edge path in total, necessarily between consecutive positions. The four possible boundary relations and their stronger position-specific distance restrictions are given in Table 2. Every nontrivial cyclic five-cut has the complementary relations Y30 and Y26, terminal separation at least six on each shore, at least 45 vertices per shore, and crossing circuits of length at least 14. Cyclic five-cuts do not cross. Distinct nontrivial ones share at most one edge, and when at least two exist their unique smaller shores are pairwise disjoint, equally large and equivalent in boundary relation. The independent enumeration gives order at least 30 when a pentagon exists. The published Petersen-colouring computation strengthens the minimum order to 40.
- **Explicitly Remaining Open**: The general Berge–Fulkerson conjecture remains unresolved. Neither the four surviving pentagon relations nor the independently classified nontrivial five-cut relation pair has been eliminated. Graphs of girth at least six without cyclic five-cuts also remain untreated.
- **Scope Audit Note**: The original problem asks for a universal existence theorem. The manuscript establishes necessary structural conditions on a hypothetical minimum counterexample. It explicitly preserves the unresolved cases and correctly distinguishes independent computational bounds from stronger external results. The principal contribution is the geometry of pentagon neighbourhoods and nontrivial cyclic five-cuts. The four surviving pentagon relations are already reported by Li. The independent order bound of 30 has little publication value given the existing bounds of 38 and 40. The latter is supported by [Goedgebeur et al., Observation 10](https://arxiv.org/pdf/2608.10028v4#page=12), although I could verify only its preprint status.

## 2. Adversarial Stress-Test Record (What Tried to Break This Proof)
### Caught & Resolved During Pipeline Review
- `2026-12-29T12:59:33Z` — `prove` R2 returned **`NARROWED_PROVED`** -> `AUDIT`
- `2026-12-29T13:05:44Z` — `audit_b_done` flagged **`REVISE`** (next stage: `AUDIT`)
- `2026-12-29T13:10:33Z` — `audit_a_done` flagged **`REVISE`** (next stage: `PROVE`)
- `2026-12-29T13:25:43Z` — `prove` R2 returned **`NARROWED_PROVED`** -> `AUDIT`
- `2026-12-29T13:33:03Z` — `audit_b_done` flagged **`REVISE`** (next stage: `AUDIT`)
- `2026-12-29T13:38:04Z` — `audit_a_done` flagged **`REVISE`** (next stage: `PARKED`)
- `2026-12-31T06:23:06Z` — `prove` R2 returned **`NARROWED_PROVED`** -> `AUDIT`

### Independent Cold-Review Clearances
- **[Cold Audit A (gpt-6.2-astra, Adversarial + Code)] Verdict: PASS**: All seven necessary conditions for a minimum-order counterexample pass the audit. The unrestricted five-cut search returned exactly the claimed 12 ordered pairs. Full enumeration without deletion certificates reproduced the joint-path projection sizes 0, 0, 15 and 34, all below the required 37. Both nontrivial five-cut relations gave zero projections at distance five. A new independent test in verify/audit_a_check.py enumerated matchings of the two-pentagon fragment and its replacement cap. It recovered 216 surviving boundary states, none compatible with the cap. All seven verification scripts passed. The order-40 bound follows from the cited Petersen-colouring computation and the verified Petersen six-cover. I checked the published bound and its application without repeating the external graph census. The general Berge–Fulkerson conjecture remains open.
- **[Cold Audit B (gpt-6.3-astra, Independent Math + Novelty)] Verdict: PASS**: The narrowed theorem is rigorous and contains substantial apparently novel structural restrictions. Independent computations reproduced the boundary classifications, all four joint projection sizes, both nine-terminal distance exclusions, the shared-edge obstruction, and all seven order-enumeration rows. The minimality, switching, restoration and cut arguments are sound. The general Berge–Fulkerson conjecture remains open. Workspace restrictions prevented execution of the supplied verification files, so I independently reimplemented the essential calculations in memory. I verified the external order-40 bound and Li’s public account, but could not directly inspect the original Case XIII appendix or Li’s v6 manuscript.

## 3. Novelty Boundary & Prior-Work Comparison
Fresh searches found no prior work establishing the combined short-path, pentagon-intersection and multiple-cut restrictions. Six relevant published benchmarks support a specialist-journal submission. (1) [Máčajová, Mazzuoccolo and Tabarelli, AMC](https://doi.org/10.26493/1855-3974.3409.c13) classify thirteen candidate pairs. This manuscript substantially develops their geometric consequences. (2) [Karabáš and Škoviera, JGT 2025](https://doi.org/10.1002/jgt.23231) establish Berge's five-matching conjecture for defect-three graphs, a stronger positive conclusion within a restricted class. (3) [Luo et al., JGT 2026](https://doi.org/10.1002/jgt.70097) establish exact six-covers for permutation graphs with short alternating circuits, offering a stronger constructive benchmark. (4) [Luo et al., JGT 2026](https://doi.org/10.1002/jgt.70140) give sufficient conditions for matching cover index at most four, comparable in specialist relevance. (5) [Li et al., JGT 2026](https://doi.org/10.1002/jgt.70080) establish conditional bisection results for Halin snarks using multipole structure, comparable in methodological scope. (6) [Pereira and Campos, AMC 2025](https://doi.org/10.26493/1855-3974.3285.dc4) obtain parameter bounds for particular snark families, a credible L1 benchmark. [Hongmin Li's public manuscript discussion](https://rstation.ai/r/math/posts/11) creates a material priority issue concerning Case XIII. I independently reproduced the unique route assignments for all 11,700 and 11,520 labelled boundaries of the proposed complementary relations, their stability under switches, and the 701-state shared-edge exclusion. I could not independently inspect the printed appendix or execute the complete project verification suite. Both recommended journals are marked saturated, but every suitable graph-theory journal in the supplied ladder is saturated. These are explicit exceptions to that preference, from different publishers. L2 is defensible with a focused presentation and fully auditable computations. L3 is unsupported by the present results.

### Specific Prior Results Checked Against This Theorem
- Máčajová and Mazzuoccolo established the cyclic five-edge-connectivity reduction. https://doi.org/10.1090/proc/15057
- Máčajová, Mazzuoccolo and Tabarelli, Proposition 4.4 and Appendix. Cases I–XII match the manuscript’s transcription. Printed Case XIII repeats [45] on the left, and its right relation differs from Y26 under every terminal permutation. https://doi.org/10.26493/1855-3974.3409.c13
- Hongmin Li, v6, already identifies the four surviving pentagon relations. Proposition 4.1 eliminates the printed Case XIII. Its switch obstruction permits (13)(45) in Y26, so the manuscript correctly retains that possibility. https://rstation.ai/api/v1/papers/math_7/versions/6/download
- Brinkmann, Goedgebeur, Hägglund and Markström, Corollary 8.5, exclude counterexamples through order 36. https://arxiv.org/pdf/1206.6690#page=26
- Goedgebeur et al., Observation 10 and the preceding computation, give the external lower bound of 40 for a graph without a Petersen colouring. https://arxiv.org/pdf/2608.10028v4#page=12
- [Máčajová and Mazzuoccolo, Reduction of the Berge-Fulkerson conjecture to cyclically 5-edge-connected snarks (2020)](https://doi.org/10.1090/proc/15057) establishes the basic connectivity reduction.
- [Máčajová, Mazzuoccolo and Tabarelli, Cycle separating cuts in possible counterexamples (2026)](https://repozitorij.upr.si/IzpisGradiva.php?id=22692&lang=eng) establishes the thirteen-candidate classification.
- [Hongmin Li, Route-coherent Kempe closure, public discussion and version history](https://rstation.ai/r/math/posts/11) reports the four surviving pentagon classes and an isolation conclusion conditional on the printed classification.
- [Goedgebeur et al., Observation 10](https://arxiv.org/pdf/2608.10028v4#page=12) establishes the external 40-vertex lower bound through Petersen colouring.

## 4. Reproducible Computational Verification
All verification scripts are bundled in `./verify/` and were executed by the host in isolation:

| Script | Command | Exit | Key Output |
|---|---|---:|---|
| `audit_a_check.py` | `python3 verify/audit_a_check.py` | `0` | `Petersen graph: all six perfect matchings, two uses on each of fifteen edges / Double pentagon: 147 initially forbidden, 216 Boolean survivo` |
| `check_comparison.py` | `python3 verify/check_comparison.py` | `0` | `rules 350 Counter({9: 190, 3: 140, 6: 20}) / Counter({'calls': 153, 'leaves': 71}) / I 25 [401040, 46350, 37530, 37440] 24 / II 28 [467100, ` |
| `check_cuts.py` | `python3 verify/check_cuts.py` | `0` | `common edges 30 154 34 0 / common edges 26 158 34 0 / path 30 (0, 1) 1 0 19 0 0 / path 30 (0, 1) 2 0 453 34 0 / path 30 (0, 1) 3 0 7046 3927` |
| `check_joint.py` | `python3 verify/check_joint.py` | `0` | `count 2 40 (0, 1) (7654, 6141, 40) / 8 119610 83638 83638 / 39023 / 21875 / 20165 / 20113 / 20113 / live 901 15 / 9 1718536 1496802 1496802 ` |
| `check_main.py` | `python3 verify/check_main.py` | `0` | `rules 22 Counter({3: 12, 9: 6, 6: 4}) / Counter({'calls': 16}) / rules 350 Counter({9: 190, 3: 140, 6: 20}) / Counter({'calls': 153, 'leaves` |
| `check_order.py` | `python3 verify/check_order.py` | `0` | `26 1 720 1332 442 0 / 28 0 192 700393 170392 0 / 28 0 240 345622 112366 0 / 28 1 96 489638 47790 0 / 28 1 24 981396 119503 0 / 28 1 48 31219` |
| `check_paths.py` | `python3 verify/check_paths.py` | `0` | `path 40 (0, 2) 1 2 30 0 0 / path 40 (0, 2) 2 1 558 157 22 / path 40 (0, 1) 2 2 554 216 37 / path 37 (0, 4) 3 0 7565 4335 18 / path 37 (2, 3)` |

## 5. Manuscript Build & Cold Referee Summary
- **LaTeX Build**: `pdflatex + bibtex` passed (`main.pdf`: `296,330` bytes, `0` undefined citations, `0` undefined references, `0` severe overfull boxes).
- **Cold Referee (`gpt-6.2-astra`)**: **`ACCEPT`** — The manuscript is ready for human author review. Theorem 1 gives necessary conditions on a minimum counterexample and leaves the Berge–Fulkerson conjecture open. I found no blocking mathematical error. Independent enumeration reproduced the 12 ordered pairs for nontrivial five-cuts, the 71 candidates opposite a pentagon, and the 16 relations in four dihedral classes that survive the route test. It also reproduced both empty projection unions in Proposition 11 through path length four and the shared-edge calculation in Proposition 14. The abstract and introduction describe the contribution accurately and use appropriate scholarly language.
- **Minor Items Flagged Before Journal Submission**:
  - I could not access the local verifier bundle or inspect the cited PDFs directly. The nine-terminal certificate runs, the completion totals in Proposition 15, and the page-level attributions to MMT, Li, and the Petersen-colouring preprint remain outside my independent checks.
  - In the five-terminal path-cap test, writing the middle label explicitly as the intersection of the two unions would remove a small ambiguity introduced by the preceding sentence about their complements.

## 6. 20-Minute Human Expert Reading Map
1. Proposition 6 and Theorem 1(v). Compare page 22 and Figure 7 of MMT directly with the transcription of Case XIII. Then trace the star switch at position 2. The state (13)(45) belongs to the corrected Y26 and is the specific reason Li’s printed-case exclusion does not carry over.
2. Lemmas 7 and 8. Check the universal quantifier in the restoration test and the six-leg order in the cap for a two-edge path at consecutive positions. The contradiction requires that none of the 216 surviving states satisfies the necessary cap conditions.
3. Proposition 9 and Theorem 1(ii)–(iii). Trace case 4 in both restoration orders, especially the second terminal order 23401. The certificate gives an upper bound of 34 projected states, while Lemma 8 requires at least 37. This strict inequality proves uniqueness of the three-edge path.
4. Proposition 11 and Theorem 1(v). Check the two length-five certificate outputs. Once both projection unions are empty, endpoint separation follows. The five radius-two balls then contain 35 vertices and send at least 30 edges to at least ten further vertices.
5. Corollary 2. Verify that Observation 10 in the cited version covers the simple bridgeless cubic graphs allowed by Theorem 1(i) through order 38. The explicit Petersen matchings and their pullbacks supply the rest of the order-40 deduction.

---
_AI Assistance Transparency: This manuscript and verification dossier were developed with OpenAI Codex (`gpt-6.3-astra` / `gpt-6.2-astra`) under an isolated dual-model cold-audit pipeline. All artifacts are published openly for independent community inspection._

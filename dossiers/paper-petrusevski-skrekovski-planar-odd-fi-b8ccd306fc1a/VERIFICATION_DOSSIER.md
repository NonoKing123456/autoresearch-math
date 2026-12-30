# Verification & Adversarial Audit Dossier
## `paper-petrusevski-skrekovski-planar-odd-fi-b8ccd306fc1a`

> **Verification Status**: Automated Dual-Model Cold Audit (`gpt-6.2-astra` + `gpt-6.3-astra`) + Host LaTeX Build + Cold Referee (`MINOR_REVISION`) — **Pending Final Human Mathematician Sign-Off**.
> **Target Calibration**: **L1 (Discrete Mathematics)** · Backup: **L1 (Graphs and Combinatorics)** · Desk-Reject Risk: `MEDIUM`

---

## 1. Main Theorem & Scope Integrity
- **Scope Narrowed from Motivating Problem**: `NO`
- **Proved Theorem**: Inserting one new vertex adjacent to the three corners of every face of any simple plane triangulation on at least four vertices produces an odd five-colourable graph.
- **Explicitly Remaining Open**: No mathematical gap remains in the registered theorem. The parent project's publication status remains unverified, and no stable public citation was identified.
- **Scope Audit Note**: The proved theorem matches the independently registered problem exactly, including all faces, retained original edges, n ≥ 4, and freely chosen original colours. The proof makes no claim to resolve the general planar odd-colouring conjecture. The prescribed-colouring obstruction correctly distinguishes a stronger extension problem.

## 2. Adversarial Stress-Test Record (What Tried to Break This Proof)
### Caught & Resolved During Pipeline Review
- `2026-12-29T12:26:15Z` — `audit_a_done` flagged **`REVISE`** (next stage: `PROVE`)
- `2026-12-29T12:29:36Z` — `prove` R3 returned **`PROVED`** -> `AUDIT`

### Independent Cold-Review Clearances
- **[Cold Audit A (gpt-6.2-astra, Adversarial + Code)] Verdict: PASS**: The proof establishes the registered theorem for every simple plane triangulation on at least four vertices, including K4 and triangulations with separating triangles. In Step 1, the two test vectors force both modified-row coefficients to vanish, and propagation from their common edge eliminates every remaining row relation. In Step 2, each contributing matching gives coordinatewise inequalities whose two sides have the same integer sum. This forces equality in every coordinate and proves the selected switch matrix is nonsingular. Step 3 then gives an odd witness at every old vertex while preserving properness. The new independent verifier in verify/audit_a_check.py passed both with NetworkX and on the Linux host using only the standard library. Across all nine triangulations of orders 4–7 and all 204 repair/colouring choices, every target parity vector occurred exactly once on the selected basis. The verifier also confirmed the 14-vertex prescribed-colour obstruction.
- **[Cold Audit B (gpt-6.3-astra, Independent Math + Novelty)] Verdict: PASS**: The proof is rigorous and establishes the registered theorem. The colouring lemma, incidence relations, two-row rank repair, determinant argument and final parity system are all valid. The prescribed-colouring obstruction is also correct. Independent enumeration reproduced the nine small triangulations, relation-space counts (5,3,1), and 204 colouring choices, each with a unique successful switch pattern for the selected witnesses. Live literature searches found no published proof or routine implication covering the full construction. The rank repair and witness-selection argument constitute a substantive contribution. The acknowledged internal parent-project precedent leaves publication priority uncertain.

## 3. Novelty Boundary & Prior-Work Comparison
Fresh searches found no public result establishing the full registered theorem. The closest overlap is [Kashima–Ozeki, Odd coloring of k-trees (2026)](https://doi.org/10.1016/j.dam.2026.03.033), whose five-colour theorem covers 3-trees. Arbitrary stellated triangulations retain their original triangulation as an induced subgraph and have unbounded treewidth, so that result does not subsume this theorem. [Liu–Qi–Zhang (2026)](https://doi.org/10.1016/j.dam.2025.08.064) establish five colours for 2-boundary planar graphs, a comparable restricted-family contribution. [Kashima et al. (2025)](https://doi.org/10.1016/j.disc.2025.114556) establish odd four-list-colourability for maximal outerplanar graphs, the closest primary-venue benchmark. [Kashima–Zhu (2024)](https://link.springer.com/article/10.1007/s00373-024-02842-0) give a more comprehensive outerplanar characterization. [Cho et al. (2023)](https://doi.org/10.1016/j.disc.2022.113305) resolve broader sparse-graph questions. [Dai–Ouyang–Pirot (2024)](https://www.combinatorics.org/ojs/index.php/eljc/article/view/v31i4p57) establish substantially broader degree-dependent bounds, illustrating the higher L2 threshold. The present contribution merits L1 through its original-looking binary rank repair and determinant argument. Five colours are sharp already for S(K4), where every proper four-colouring gives each original vertex two neighbours of each other colour. The acknowledged parent manuscript remains a material priority uncertainty. Its publication status could not be established, and the complete local attribution section was inaccessible. Novelty is therefore provisional.

### Specific Prior Results Checked Against This Theorem
- The note credits the same statement and incidence approach to Theorem 4 and Appendix D3–D4 of the internal parent project. Its public status remains unverified, so priority remains open.
- Petruševski and Škrekovski, Conjecture 1.1, states the broader planar conjecture. https://doi.org/10.1016/j.dam.2022.07.018
- Kainen’s published abstract confirms the stronger two-edge-deletion colouring lemma. https://doi.org/10.1090/S0002-9939-1974-0345861-4
- Kashima and Ozeki, Theorem 5, covers stacked bases. The fully stellated octahedron falls outside the 3-tree class because it contains the octahedron as a subgraph of minimum degree four. https://arxiv.org/abs/2504.20573
- Liu, Qi and Zhang, Theorems 2 and 4.1, give the two-boundary result and its 2N edge bound. Every graph constructed here has 3N−6 edges with N at least eight, exceeding that bound. https://arxiv.org/abs/2205.09317
- The cited general planar bounds are eight in Petr and Portier, Theorem 1.5, and seven in Jiménez, Lintzmayer and Sambinelli, Corollary 3.8. https://arxiv.org/abs/2201.12381 and https://arxiv.org/abs/2608.00555v1
- [Petruševski and Škrekovski, Colorings with neighborhood parity condition, Conjecture 1.1](https://arxiv.org/pdf/2112.13710) states the broader conjecture.
- [Kainen, A generalization of the 5-color theorem](https://doi.org/10.1090/S0002-9939-1974-0345861-4) establishes the stronger auxiliary colouring lemma.
- [Kashima and Ozeki, Odd coloring of k-trees, Theorem 5](https://arxiv.org/pdf/2504.20573) covers 3-trees. The stellated octahedron falls outside this class.
- [Liu, Qi and Zhang, Odd coloring of 2-boundary planar graphs and beyond, Theorems 2 and 4.1](https://arxiv.org/pdf/2205.09317) covers a class excluded here by the edge count.
- [Petr and Portier, The Odd Chromatic Number of a Planar Graph is at Most 8, Theorem 1.5](https://doi.org/10.1007/s00373-023-02617-z) gives eight colours.
- [Jiménez, Lintzmayer and Sambinelli, Proper conflict-free 7-coloring of planar graphs, Corollary 3.8](https://arxiv.org/pdf/2608.00555) gives seven colours.
- The proof note acknowledges internal parent-project Theorem 4 and Appendix D3–D4. No stable public publication of that precedent was identified.

## 4. Reproducible Computational Verification
All verification scripts are bundled in `./verify/` and were executed by the host in isolation:

| Script | Command | Exit | Key Output |
|---|---|---:|---|
| `audit_a_check.py` | `python3 verify/audit_a_check.py` | `0` | `Triangulations by order: {4: 1, 5: 1, 6: 2, 7: 5} / Triangulations by incidence nullity: {0: 5, 1: 3, 2: 1} / Repair/colouring choices with ` |

## 5. Manuscript Build & Cold Referee Summary
- **LaTeX Build**: `pdflatex + bibtex` passed (`main.pdf`: `194,861` bytes, `0` undefined citations, `0` undefined references, `0` severe overfull boxes).
- **Cold Referee (`gpt-6.2-astra`)**: **`MINOR_REVISION`** — Theorem 1 proves the registered claim for every simple plane triangulation on at least four vertices, including the exterior face. The rank argument and the selection of witness colours are sound. The tetrahedral sharpness example and Proposition 6 are also correct. The abstract and introduction use scholarly language, and the AI declaration describes the assistance received. The manuscript is ready for human author review.
- **Minor Items Flagged Before Journal Submission**:
  - Make the acknowledgment of the parent project traceable. Give the source a title, author or project name, and version or date, identifying it as unpublished if appropriate. Retain the attribution of both the theorem statement and the incidence-matrix approach.
  - The bibliography supplies identifiers for all six references. I could not independently verify the source records. At sign-off, check in particular that Corollary 3.8 of the cited arXiv version supports the planar bound of seven, and update the AI declaration to record the human review actually completed.

## 6. 20-Minute Human Expert Reading Map
1. Lemma 3. In the converse determinant argument, each contributing bijection gives a coordinatewise inequality. Both sums equal the sum of the list minima over the same column set J, so equality holds at every vertex. This shows that the chosen odd-sized group accounts for every nonzero determinant term.
2. Lemma 4. The degree sum gives at least ten vertices of degree five, so one can choose w away from the deleted edge. Contracting w with two nonadjacent neighbours preserves planarity after that deletion, and their shared colour leaves a colour available for w when lifting the colouring.
3. Lemma 5. A row relation vanishing at both ends of an edge vanishes on every face by propagation. For the chosen edge uv, alternation gives even degrees at both ends. Distinguishing the colours of the opposite corners then gives zero diagonal and unit off-diagonal entries in the displayed test matrix, forcing both modified-row coefficients to vanish.
4. Lemma 2 and Theorem 1. The initial parity vector counts old and new neighbours. Solving the switching system with target all ones supplies a witness at every old vertex, and the three distinctly coloured corners supply witnesses at each new vertex.
5. Proposition 6. Each of the nine vertices of H must see colour 4 an odd number of times, yet each new vertex of colour 4 contributes exactly twice to their total. This contradiction applies to the prescribed three-colouring, as claimed.

---
_AI Assistance Transparency: This manuscript and verification dossier were developed with OpenAI Codex (`gpt-6.3-astra` / `gpt-6.2-astra`) under an isolated dual-model cold-audit pipeline. All artifacts are published openly for independent community inspection._

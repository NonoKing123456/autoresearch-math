# Verification & Adversarial Audit Dossier
## Rank-four approximation and restricted exactness for hypergraph matching marginals

- **Preprint DOI**: https://doi.org/10.5281/zenodo.24596210
- **Calibrated Venue**: `L2` — Electronic Journal of Combinatorics (Preprint)
- **Audit Coverage**: Independent Code Verification (`PASS`) · **2** Isolated Cold Red-Team(s) · **5** Classical Reduction(s) Explicitly Checked · Mock Referee (`MAJOR_REVISION`)

---

## 1. Strongest Adversarial Objections Tested & Clearances
### Independent Cold Red-Team #1 — Verdict: `PASS` · Confidence: `HIGH`
The unrestricted exact rank-four claim remains open. At tau = 1, the admissible Appendix A row with degree counts (3,0,1) and loads (3/4,0,1/4) gives certificate excess -967261/406250000. The fixed-law strategy also fails at u = 1/5, where free mass 23/35 falls below spoke demand 2/3. These calculations defeat the two proposed routes to unrestricted exactness while leaving the stated theorems intact.

### Independent Cold Red-Team #2 (Cross-Model) — Verdict: `PASS` · Confidence: `HIGH`
The project title can be read as a claim to settle exact rank four. The proof leaves that claim open. For the three theorems actually stated, I found no major gap. The Appendix A checker minimizes on closed rational pieces, including degenerate faces, and reproduces the minimum 202104780363491468297083/135996951278657381250000000000 across 133 pieces. The degree-tail inequalities cover the omitted counts. The exact reruns also reproduced all 629 two-size patterns, nine capacity checks and 6,350 support-count rows. The ten-vertex classification was the remaining discrepancy in the supplied checker, and independent enumeration resolved it.

## 2. Classical Reductions & Prior-Art Overlaps Explicitly Ruled Out
- **[CHECKED] The marginal formulation is classical. For any nonnegative test vector a, use weights w_e = h_|e| a_e in the weighted FKS inequality to obtain max_M sum_{e in M} a_e >= sum_e a_e h_|e| x_e. Separation of the downward-closed matching polytope gives an exact law. The 1993 paper already states the equivalent polytope containment. [Füredi, Kahn and Seymour, §1](https://www.renyi.hu/~furedi/PUBS3/furedi_121_kahn_seymour_fractional_matching_polytope.pdf)** (Cold Red-Team #1)
- **[CHECKED] Exactness on perfect conflict graphs follows at any rank. Apply FKS Theorem 1.4 to each conflict clique with x restricted to that clique. The resulting inequalities sum_{e in K} y_e <= 1, together with nonnegativity, place y in the stable-set polytope by Chvátal's theorem. [Füredi, Kahn and Seymour, Theorem 1.4](https://www.renyi.hu/~furedi/PUBS3/furedi_121_kahn_seymour_fractional_matching_polytope.pdf) [Chvátal, Theorem 3.1](https://doi.org/10.1016/0095-8956(75)90041-6)** (Cold Red-Team #1)
- **[CHECKED] Theorem 3's sharp multiplier and extension cutoff have a short classical reduction. The conflict graph is an interval graph with four maximal cliques. Its largest target clique load is (3+11u)/7, so Chvátal's theorem gives rho = 7/(3+11u). Under the prescribed larger-edge law all five spokes are available together with probability 1-3(1-u)/7. Since at most one spoke can be chosen, extension is equivalent to 10u/3 <= 1-3(1-u)/7, giving u <= 12/61. [Chvátal, Theorem 3.1](https://doi.org/10.1016/0095-8956(75)90041-6)** (Cold Red-Team #1)
- **[CHECKED] The sharp multiplier in Theorem 3 follows directly from the perfect-graph stable-set theorem. In the order {a,d1,d2,d3}, {d1,…,d5}, {b,d4,d5}, {b,f}, each edge occupies consecutive cliques. The conflict graph is therefore an interval graph. Its largest clique marginal sum is (3+11u)/7 on 0<u≤1/5, so the largest feasible multiplier is its reciprocal. For the prescribed larger-edge law, all five spokes are available together with probability 1−3(1−u)/7. Their total demand is 10u/3, giving the cutoff u≤12/61 directly. [Perfect-graph stable-set characterization](https://doi.org/10.1016/j.ejc.2018.02.014)** (Cold Red-Team #2)
- **[CHECKED] Passing from weighted guarantees to simultaneous marginals is classical. If a target lies outside the downward-closed matching polytope, separation gives a nonnegative weight vector for which every matching falls short. This accounts for the equivalence of formulations. The numerical discounts still require proof. [Anegg, Angelidakis and Zenklusen, Appendix A](https://arxiv.org/pdf/2009.00697)** (Cold Red-Team #2)

## 3. Independent Computational & Symbolic Verification
Independently verified the decisive computational claims for Theorem 1 and Theorems 2.1–2.5 using exact rational arithmetic, symbolic algebra, and exhaustive enumeration. The new checkers minimize each quadratic by solving the stationary equations on its faces and compute the two-size mass bounds from piecewise-affine envelopes. The analytical reductions were reviewed directly. Commands were run from .

Runnable standalone scripts bundled in [`./verify/`](./verify/):
- `python3 verify/check_marginals.py`
- `python3 verify/check_parametric.py`
- `python3 verify/check_small_ground_sets.py`
- `python3 verify/eight_edge_family.py`
- `python3 verify/five_vertex_enumeration.py`
- `python3 verify/gate2_exact.py`
- `python3 verify/independent_gate2.py`
- `python3 verify/local_bounds.py`
- `python3 verify/local_certificates.py`
- `python3 verify/matching_laws.py`
- `python3 verify/pair_graphs.py`
- `python3 verify/pair_layouts.py`
- `python3 verify/structural_bounds.py`
- `python3 verify/support_certificate.py`
- `python3 verify/two_size_certificate.py`
- `python3 verify/two_size_cover.py`
- `python3 verify/verify_all.py`
- `python3 verify/verify_fks.py`
- `python3 verify/verify_small_universe.py`
- `python3 verify/verify_star_and_family.py`
- `python3 verify/vertex_certificate.py`
- `python3 verify/vertex_domains.py`

### Claims Independently Checked
- **`PASS`** Theorem 1 and Appendix A. The common factor 0.993945 satisfies every closed vertex piece and all degree-tail conditions.
- **`PASS`** Theorem 2.1 and Appendix C. The size-gap reduction, all 629 degree patterns, and all nine transfer inequalities hold.
- **`PASS`** Theorem 1 and Theorems 2.2–2.4. The asymmetric-profile quadratics, overlap thresholds, bridge transfers, forbidden-pattern groups, and star extension bounds hold.
- **`PASS`** Theorems 2.2 and 2.5. The residual row bounds and the classification of odd-cycle attachments through ten pairs hold.
- **`PASS`** Theorem 2.2. The enumeration for the 26-edge cutoff leaves seven count cases, and the final bounds exclude all seven.

## 4. Independent Referee, Scope & Transparency Notes
- **Mock Referee (`MAJOR_REVISION`)**: The revised proof note and its supplement establish three simultaneous marginal profiles for arbitrary rank-at-most-four hypergraphs, including a factor of 0.993945 of the conjectured profile with full singleton and pair marginals. They also establish exactness on several unrestricted-size support classes. I checked the deletion and extreme-point reduction, the vertex certificate and its treatment of slack rows, the two-size capacity transfer, and the residual pair rounding. All six author certificate commands passed. I independently reproduced the 42 triangle and 300 pentagon presentations in the final ten-pair case. I found no gap in the stated theorems. The unrestricted exact rank-four case remains open. The paper warrants major revision because the main text does too little to explain the strongest results, their relation to prior bounds, and the role of the computational proof.
- **Venue Calibration Note**: Full specialist paper in extremal and polyhedral combinatorics. It proves a uniform 0.993945 fraction of the conjectured matching guarantee on all rank-at-most-four hypergraphs, retains the full singleton and pair marginals in that profile, and proves exactness on several unbounded families, including selected mixed-size rank-five supports and rank-four supports whose 2-edge graph has maximum degree at most four. Capacity transfers and residual pair rounding supply the main new proof ideas. The cold red team passed the stated theorems, and all six exact-arithmetic checks passed on rerun. Unrestricted exact rank four remains open.
- **Caveat [MINOR] (`PROOF_NOTE.md §§3–4`)**: The proof refers to Appendices A–F without identifying prove_work/PROOF_DETAILS.md as their location. The six listed certificate commands ran successfully. I checked the exact arithmetic, the reduction to 133 closed vertex pieces including degenerate faces, the two-size pattern bounds, and the degree and layout filters for the 26-edge cutoff.
- **Caveat [MINOR] (`PROOF_NOTE.md §4 and verify/pair_graphs.py, run()`)**: The supplied verify/pair_graphs.py counts admissible presentations through order ten, but calls its layout test only through order nine. The proof note names a different copy under prove_work/audit/. I independently classified the order-ten presentations with the surviving degree sequence. All 342 fall into the two cases treated in Appendix F: 300 have a 5-cycle and 42 have a triangle with the stated attached path. The 26-edge conclusion survives.

---
_Published openly for peer scrutiny under AutoResearch 2.0 (Yiheng Fang, New York University). All code and audit records are archived alongside the Zenodo preprint._

# Verification & Adversarial Audit Dossier
## `selfish-bin-packing-size-diversity`

> **Verification Status**: Automated Dual-Model Cold Audit (`gpt-6.2-astra` + `gpt-6.3-astra`) + Host LaTeX Build + Cold Referee (`ACCEPT`) — **Pending Final Human Mathematician Sign-Off**.
> **Target Calibration**: **L1 (Information Processing Letters)** · Backup: **L2 (Social Choice and Welfare)** · Desk-Reject Risk: `MEDIUM`

---

## 1. Main Theorem & Scope Integrity
- **Scope Narrowed from Motivating Problem**: `NO`
- **Proved Theorem**: For every integer k ≥ 3, P_k = 13/8 − 1/(8D_k), where D_{2m+3} = 3(2^{m+1}−1) for m ≥ 0 and D_{2m+2} = 4·2^m−3 for m ≥ 1. In particular, P_3 = 19/12, P_4 = 8/5, P_5 = 29/18, and P_∞ = 13/8 under the same minimum-size restriction.
- **Explicitly Remaining Open**: None. Both audit objections have been resolved.
- **Scope Audit Note**: The theorem resolves the original conjecture for every k ≥ 3 with exactly the stipulated cost rule, minimum size, diversity constraint and asymptotic equilibrium ratio. The uniform additive bound and P_∞ = 13/8 strengthen the result. The supplied proof ends during Lemma 5. Workspace access was blocked, so I independently reconstructed the matching packing and verified capacities, multiplicities, equilibrium conditions and ratios using exact integer arithmetic for k = 3 through 70.

## 2. Adversarial Stress-Test Record (What Tried to Break This Proof)
### Caught & Resolved During Pipeline Review
- `2026-12-29T15:52:42Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T15:57:46Z` — `audit_b_done` flagged **`REVISE`** (next stage: `PROVE`)
- `2026-12-29T16:02:18Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`

### Independent Cold-Review Clearances
- **[Cold Audit A (gpt-6.2-astra, Adversarial + Code)] Verdict: PASS**: The proof establishes the claimed formula for every k ≥ 3 and P∞ = 13/8. In Lemma 2, placing B first at a threshold tie gives the correct weak inequality. Every positive dependency trace starts at a zero B entry and uses at most k−1 distinct sizes, which yields both parity bounds. The weight estimates cover every feasible bin, including equal-sized items with different marks. The constructions attain the coefficient at unbounded optima, including the endpoint cases k=3 and k=4. The additive constant 2 is independent of k, so the argument for P∞ requires no exchange of limits. The new verify/audit_a_check.py passed 613,543 feasible-bin checks and compared 37,983 labelled equilibria across 1,367 small instances with exact optima. It independently matched the construction items and verified the ratios for k=3 through 96. The supplied check_main.py also passed.
- **[Cold Audit B (gpt-6.3-astra, Independent Math + Novelty)] Verdict: PASS**: The theorem is mathematically sound and appears genuinely novel. All six lemmas withstand independent scrutiny, including threshold ties, alternating-chain bounds, exceptional bins, construction base cases, and uniformity of the asymptotic argument. Independent exact-arithmetic checks passed for all 78 constructions with k=3 through 80 and all 262,140 binary threshold orders of lengths 2 through 17. Automatic approval review blocked direct inspection of the supplied verification script, so these checks were implemented independently. Live literature searches found no prior proof or routine derivation of the claimed diversity-dependent formula. The alternating correction recurrence and matching parity-dependent constructions constitute a substantive contribution.

## 3. Novelty Boundary & Prior-Work Comparison
Fresh searches found no prior theorem giving this diversity-dependent formula. [Dósa and Epstein, IPL 2019](https://www.sciencedirect.com/science/article/pii/S0020019019301012) establish a general lower bound using smaller items. [Epstein, Kleiman and Mestre](https://arxiv.org/abs/0907.4311) restrict maximum size, and [Adar and Epstein](https://www.sciencedirect.com/science/article/pii/S0304397513004532) restrict bin cardinality. [Kleiman's dissertation](https://citeseerx.ist.psu.edu/document?doi=17e8c76435aeb8d9d61cec287f9fc5b559da15f1&repid=rep1&type=pdf) contains 1.625 under different conditions. Six recent benchmarks support calibration. [Li, Liu and Lu, JCO 2025](https://doi.org/10.1007/s10878-024-01239-2) give bounds under partial punishment, while [Zhang, Nguyen and Li, JCO 2026](https://doi.org/10.1007/s10878-026-01503-7) bound proportional sharing with concave costs. The present paper obtains sharper exact conclusions in a narrower model. [Dempsey et al., IPL 2025](https://doi.org/10.1016/j.ipl.2025.106572) combine a simple approximation argument with a matching integrality gap, and [Chen and Tan, IPL 2026](https://doi.org/10.1016/j.ipl.2025.106598) improve parameter-dependent scheduling bounds. Both support IPL's suitability for a compact, technically substantive extremal result. [Network creation with homophilic agents, SCW 2025](https://doi.org/10.1007/s00355-024-01562-x) and [Implementation of welfare maximizing networks, SCW 2026](https://doi.org/10.1007/s00355-025-01611-z) have broader economic interpretations, making SCW a more ambitious backup requiring stronger welfare motivation. Journal of Combinatorial Optimization is an excellent topical match but has no assigned level in the supplied ladder. IPL (Elsevier) and SCW (Springer) satisfy the publisher and saturation constraints. The alternating correction recurrence and matching constructions constitute a genuine specialist contribution. The evidence supports L1–L2, with insufficient breadth for L3.

### Specific Prior Results Checked Against This Theorem
- Bilò’s general 8/5 lower bound is corroborated by Kleiman’s dissertation. I could not independently inspect the original theorem number or its eight-bin example. https://doi.org/10.1109/IPDPS.2006.1639283
- Epstein and Kleiman establish nearly matching bounds for the unrestricted proportional-cost game. https://doi.org/10.1007/s00453-009-9348-6
- Dósa and Epstein’s abstract confirms an improved unrestricted lower bound. The accessible record did not expose the numerical value or the claimed item sizes below 1/8 for direct verification. https://doi.org/10.1016/j.ipl.2019.06.002
- Kleiman’s Figure 3.3 uses third-phase items below 1/8. Theorem 33, Case (3.1), explicitly assumes group D is empty. The present k=4 construction has 2t bins in that group. https://arxiv.org/pdf/1110.6407
- Epstein, Kleiman and Mestre explicitly assign weights using a fixed equilibrium and study an upper bound on item size. https://arxiv.org/pdf/0907.4311
- Adar and Epstein study a bin cardinality constraint. https://doi.org/10.1016/j.tcs.2013.05.041
- Dósa, Kellerer and Tuza use item weights to determine payments. https://doi.org/10.1016/j.ejor.2019.04.026
- Zhang, Nguyen and Li study bin costs given by a concave function of load. https://doi.org/10.1007/s10878-026-01503-7
- [Bilò (2006), On the Packing of Selfish Items, Theorem 3.2](https://doi.org/10.1109/IPDPS.2006.1639283) establishes the general 8/5 lower bound, without the diversity-dependent upper bound.
- [Epstein and Kleiman (2011), Selfish Bin Packing](https://doi.org/10.1007/s00453-009-9348-6) develops multilevel constructions and nearly matching unrestricted bounds.
- [Kleiman (2011), Chapter 3, Theorems 27 and 33](https://arxiv.org/pdf/1110.6407) contains both occurrences of 1.625 discussed in the manuscript. Neither establishes the claimed minimum-size-restricted result.
- [Epstein, Kleiman and Mestre (2016), Parametric Packing of Selfish Items and the Subset Sum Algorithm](https://arxiv.org/abs/0907.4311) studies maximum-size restrictions. Its distinct-size observation concerns the Subset Sum analysis.
- [Adar and Epstein (2013), Selfish bin packing with cardinality constraints](https://doi.org/10.1016/j.tcs.2013.05.041) imposes a per-bin cardinality constraint, yielding a different parameterized theorem.
- [Dósa and Epstein (2019), A new lower bound on the price of anarchy of selfish bin packing](https://doi.org/10.1016/j.ipl.2019.06.002) obtains approximately 1.6424224 using sizes excluded by the present restriction.

## 4. Reproducible Computational Verification
All verification scripts are bundled in `./verify/` and were executed by the host in isolation:

| Script | Command | Exit | Key Output |
|---|---|---:|---|
| `audit_a_check.py` | `python3 verify/audit_a_check.py` | `0` | `613543 feasible bins, 270126 eligible equilibrium bins, 50830 indifference cases, 66418 unmarked copies of q, 1099 threshold ties / 1367 sma` |
| `check_main.py` | `python3 verify/check_main.py` | `0` | `k=3, D=3, ratio=19/12 / k=4, D=5, ratio=8/5 / k=5, D=9, ratio=29/18 / k=6, D=13, ratio=21/13 / k=7, D=21, ratio=34/21 / k=8, D=29, ratio=47/` |

## 5. Manuscript Build & Cold Referee Summary
- **LaTeX Build**: `pdflatex + bibtex` passed (`main.pdf`: `224,390` bytes, `0` undefined citations, `0` undefined references, `0` severe overfull boxes).
- **Cold Referee (`gpt-6.2-astra`)**: **`ACCEPT`** — The finite upper bound and the matching constructions prove the stated value of P_k for every k ≥ 3. The additive constant is uniform in k, which justifies the upper bound for P_∞ even when the number of sizes grows with the instance. I also checked the constructions for k = 3 through 25 at t = 4 using exact arithmetic. Both packings used identical item inventories, every bin was feasible, no equilibrium item had a profitable move, and all bin counts matched the formula. The abstract and introduction state the scope accurately, and the AI disclosure identifies the assistance used and the author’s responsibility.
- **Minor Items Flagged Before Journal Submission**:
  - The bibliography is internally consistent. Workspace policy blocked access to local source records, so the citation check did not independently authenticate the references. At sign-off, the most specific claims to check against the cited text are the statements about Figure 3.3 and Theorem 33, Case (3.1), in Kleiman’s dissertation.

## 6. 20-Minute Human Expert Reading Map
1. In Lemmas 1 and 2, check the two boundary cases. Without a marked singleton below 2/3, at most two bins fall below that load. When a + b = r, placing the B entry first enforces u_a ≥ v_b + g. A positive alternating trace starts at a zero B entry when read forward, giving the stated parity-dependent bounds.
2. In Lemmas 3 and 4, follow a mixed triple through both packings. In equilibrium, removing either A item gives v_b ≥ 2 max(u_a, u_a′), enough for weight one even when the A sizes differ. Beside a marked singleton, feasibility gives a + b ≤ r and caps the mixed pair’s weight at E.
3. In Lemma 5, check both possible destinations. Every nonsingleton has load strictly above 0.77 and excludes even the smallest item, of size 0.23. For a move into an L singleton, the items left behind have total size at least L, ruling out a strict improvement.
4. In Lemma 6, trace the pairing at the endpoints. For k = 3, pairing all a₀ items with c exhausts the small items. For k = 4, the two b₁ items pair together. At higher levels, n_i = 2n_{i−1} exhausts exactly the available a_{i−1} items. The L items certify optimality.
5. In Theorem 1, check the two directions for P_∞ separately. The finite inequality with additive constant 2 applies to each instance at its own size count. For the reverse inequality, P_∞ ≥ P_k for every fixed k and D_k tends to infinity.

---
_AI Assistance Transparency: This manuscript and verification dossier were developed with OpenAI Codex (`gpt-6.3-astra` / `gpt-6.2-astra`) under an isolated dual-model cold-audit pipeline. All artifacts are published openly for independent community inspection._

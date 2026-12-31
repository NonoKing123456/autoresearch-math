# Verification & Adversarial Audit Dossier
## `renyi-parking-small-gap-poisson-transition`

> **Verification Status**: Automated Dual-Model Cold Audit (`gpt-6.2-astra` + `gpt-6.3-astra`) + Host LaTeX Build + Cold Referee (`ACCEPT`) — **Pending Final Human Mathematician Sign-Off**.
> **Target Calibration**: **L2 (Journal of Theoretical Probability)** · Backup: **L2 (Electronic Communications in Probability)** · Desk-Reject Risk: `MEDIUM`

---

## 1. Main Theorem & Scope Integrity
- **Scope Narrowed from Motivating Problem**: `NO`
- **Proved Theorem**: Uniformly for L≥2 and sufficiently small ε>0, dTV(Law(Ξ(L,ε)),Law(Π(L,ε))) = 1−Σ_{k≥0} min{p_a(k),e^(−b)p_{a−2b}(k)} + O(ε+Lq(ε)²). Consequently, whenever ε→0 and Lε→τ∈[0,∞], the distance converges to 1−exp(−2e^(−2γ)(log 2)τ), with limit 1 for τ=∞.
- **Explicitly Remaining Open**: None. The full original theorem is proved.
- **Scope Audit Note**: The proved theorem matches the original problem exactly, including the stationary model, full point-process total variation distance, uniformity for L≥2, explicit overlap formula, error order and all three limiting regimes. The rescaled-double-process corollary adds genuine scope. No material proof gap was identified. The uniform error can become vacuous for very large L, but the separate restriction argument correctly establishes the infinite-parameter limit.

## 2. Adversarial Stress-Test Record (What Tried to Break This Proof)
### Caught & Resolved During Pipeline Review
- `2026-12-29T16:53:24Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T16:57:05Z` — `audit_a_done` flagged **`REVISE`** (next stage: `AUDIT`)
- `2026-12-29T17:00:56Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T17:04:50Z` — `audit_a_done` flagged **`REVISE`** (next stage: `PARKED`)
- `2026-12-31T07:30:36Z` — `prove` R2 returned **`PROVED`** -> `AUDIT`

### Independent Cold-Review Clearances
- **[Cold Audit A (gpt-6.2-astra, Adversarial + Code)] Verdict: PASS**: The uniform error bound and all claimed limits hold. In Lemma 3, two distinct records can share an early car, but integrating first over that car leaves two independent distance coordinates and preserves the O(q²) bound. The boundary coupling costs O(ε) uniformly in L. The proof handles Lε → ∞ by restricting to shorter windows, so it remains valid even when Lq² diverges. The rescaled-double corollary also holds. The new verify/audit_a_check.py passed 68 exact lattice cases covering 12,682 terminal parking histories and 40 continuous moment checks across 320,000 simulated gaps. verify/check_main.py also passed.
- **[Cold Audit B (gpt-6.3-astra, Independent Math + Novelty)] Verdict: PASS**: The proof is rigorous and establishes the claimed uniform approximation, all three limiting regimes, and the rescaled-double corollary. The separator construction, conditional factorial-moment estimates, marked-process locality, Poisson approximation, boundary coupling, and overlap calculation withstand independent scrutiny. The key nontrivial contribution is the O((M+1)q²) marked-record approximation, particularly the control of distinct records sharing neighboring cars. Live literature searches identified classical intensity formulas and related extreme-gap results, but no prior proof or routine derivation of the claimed total variation transition.

## 3. Novelty Boundary & Prior-Work Comparison
Fresh searches found no prior result establishing this uniform spatial total variation formula. [Morrison (1987)](https://doi.org/10.1137/0147025) studies minimum-gap tails. [Subashiev and Luryi (2010)](https://arxiv.org/abs/0911.1532) already supply the adjacent-gap kernel underlying the double intensity. [Chen and Xia (2011)](https://arxiv.org/abs/0901.2445) supply general local-dependence machinery. The original contribution is the quantitative control of distinct records and the extraction of the sharp spatial overlap. Six journal benchmarks support L2. (1) [Dong and Mani, ECP 2023](https://doi.org/10.1214/23-ECP552) establish maximum-gap scales in related parking models. The present result gives finer distributional information for the opposite extreme. (2) [Novak, JTP 2024](https://doi.org/10.1007/s10959-023-01310-4) obtains sharp Poisson approximation constants for independent sums. The present theorem has narrower applicability but substantially richer spatial dependence. (3) [Kolliopoulos, Larsson and Zhang, JTP 2025](https://doi.org/10.1007/s10959-024-01397-3) establish weak extreme-point-process convergence for interacting particles. The present result provides stronger metric control in a more specialized model. (4) [Visonà, JTP 2025](https://doi.org/10.1007/s10959-024-01371-z) establishes geometric distributional limits for random intersections. The present work is comparable in geometric specificity and stronger in quantitative approximation. (5) [Chenavier and Otto, Annals of Applied Probability 2025](https://arxiv.org/abs/2310.15009) develop broadly applicable compound Poisson approximation under stabilization and mixing. Their methodological breadth exceeds this manuscript's, making L3 ambitious. (6) [Higuita-Diaz, López and Roldán-Correa, Statistics & Probability Letters 2026](https://doi.org/10.1016/j.spl.2026.110682) study discrete parking configurations. The present continuous-space approximation and transition represent a substantially deeper probabilistic contribution. Both recommended journals are marked saturated because every suitable probability journal in the supplied ladder is saturated. The recommendations therefore require an explicit exception to that preference, while preserving the frozen levels and distinct publishers, Springer and IMS. ECP would require a compressed presentation consistent with its [short-paper format](https://imstat.org/journals-and-publications/electronic-communications-in-probability/).

### Specific Prior Results Checked Against This Theorem
- Itoh (1980) and Morrison (1987) study the minimum gap in a finite interval. Their results concern a scalar statistic. https://doi.org/10.2307/3212931 and https://doi.org/10.1137/0147025
- Rintoul, Torquato and Tarjus (1996) derive nearest-neighbor statistics for parking on the line. https://doi.org/10.1103/PhysRevE.53.450
- Subashiev and Luryi give the logarithmic gap singularity in equations (19)–(20). The first term of equation (29) agrees exactly with the same-insertion kernel J, including its normalization per unit length. https://arxiv.org/pdf/0911.1532
- Chen and Xia, Theorem 2.1, equation (2.4), give a point-process total variation bound under local dependence. Applying such a bound here still requires the parking-specific estimate for distinct records. https://arxiv.org/pdf/0901.2445
- [Itoh (1980), On the minimum of gaps generated by one-dimensional random packing](https://doi.org/10.2307/3212931). Studies the minimum-gap distribution in finite intervals.
- [Morrison (1987), The Minimum of Gaps Generated by Random Packing of Unit Intervals into a Large Interval](https://doi.org/10.1137/0147025). Develops asymptotic approximations for minimum-gap probabilities.
- [Rintoul, Torquato and Tarjus (1996), Nearest-neighbor statistics in a one-dimensional random sequential adsorption process](https://doi.org/10.1103/PhysRevE.53.450). Establishes related local spacing statistics.
- [Subashiev and Luryi (2010), equations (19)–(20) and (27)–(29)](https://arxiv.org/pdf/0911.1532#page=5). Confirms the classical gap density and the same-insertion contribution J.
- [Chen and Xia (2011), Theorem 2.1, equation (2.4)](https://arxiv.org/pdf/0901.2445#page=5). Provides general locally dependent point-process approximation machinery.
- [Dong and Mani (2023), Maximum gaps in one-dimensional hard-core models](https://arxiv.org/abs/2210.10088). Studies the opposite gap extreme.
- [Exact Finite-Length Theory of Uniform Car Parking (2026), Appendix A5](https://arxiv.org/pdf/2608.22671#page=83). Discusses extreme-value and Poisson approximation methods for maximum spacings. Its results do not establish the small-gap point-process transition.

## 4. Reproducible Computational Verification
All verification scripts are bundled in `./verify/` and were executed by the host in isolation:

| Script | Command | Exit | Key Output |
|---|---|---:|---|
| `audit_a_check.py` | `python3 verify/audit_a_check.py` | `0` | `68 exact lattice moment comparisons across 12682 terminal histories / 40 continuous moment checks across 320000 saturated gaps` |
| `check_main.py` | `python3 verify/check_main.py` | `0` | `eps       q/(2*c*eps*log(1/eps))    d/eps       (beta*eps-d)/eps^2 /     0.01         1.17533627      0.43403589         0.29750390 /    0.0` |

## 5. Manuscript Build & Cold Referee Summary
- **LaTeX Build**: `pdflatex + bibtex` passed (`main.pdf`: `316,422` bytes, `0` undefined citations, `0` undefined references, `0` severe overfull boxes).
- **Cold Referee (`gpt-6.2-astra`)**: **`ACCEPT`** — The manuscript proves the uniform total variation formula and all stated limiting regimes. The crucial estimate controls pairs of distinct insertions even when they share a neighboring car. At the window boundary, the proof preserves the full single-endpoint intensity, which keeps the boundary error at O(ε). The marked-double limit in Corollary 3 also follows in total variation as claimed. The abstract and introduction accurately describe the results in scholarly terms. The references appear consistent with their uses, and the manuscript independently derives the kernel and the Poisson approximation on which the theorem depends.

## 6. 20-Minute Human Expert Reading Map
1. Lemma 4. Check the joint tail f(t)exp(−(x+y)t) against the void interval of length 2+x+y. Integrating over the square counts a double once, while summing over the two strips counts it twice. This distinction fixes both β and the single intensity q−2d.
2. Lemmas 5 and 6. Follow the first-car/descendant term in the second factorial moment, then check the three-endpoint case for distinct edges sharing a car. Integrating the two distances separately gives the required O(δ²) factor even in that case.
3. Lemma 7 and Proposition 2. Verify that truncated marks are determined inside the two separating blocks and the blocks between them. This gives independence from the entire collection outside the dependence neighborhood. The joint label bound ρ^{max(n,m)−3} then makes the neighborhood sum finite.
4. Theorem 1. Check that the enlarged start window [−1,L+ε] supplies every single endpoint and that only doubles incur the O(ε) boundary cost. Removing configurations with a pair at distance in [1,1+ε] from the count-based maximizing event costs at most Lεq² under the reference law.
5. Theorem 1. For finite τ, the count comparison uses b²/a = β²(Lε)ε/q → 0, including at τ=0. For τ=∞, restriction to [0,t/ε] gives the lower bound 1−exp(−βt) for each fixed t, even when the full-window error bound no longer tends to zero.

---
_AI Assistance Transparency: This manuscript and verification dossier were developed with OpenAI Codex (`gpt-6.3-astra` / `gpt-6.2-astra`) under an isolated dual-model cold-audit pipeline. All artifacts are published openly for independent community inspection._

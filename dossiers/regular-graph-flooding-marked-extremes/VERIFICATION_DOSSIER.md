# Verification & Adversarial Audit Dossier
## `regular-graph-flooding-marked-extremes`

> **Verification Status**: Automated Dual-Model Cold Audit (`gpt-6.2-astra` + `gpt-6.3-astra`) + Host LaTeX Build + Cold Referee (`MINOR_REVISION`) — **Pending Final Human Mathematician Sign-Off**.
> **Target Calibration**: **L3 (Combinatorica)** · Backup: **L1 (Statistics & Probability Letters)** · Desk-Reject Risk: `HIGH`

---

## 1. Main Theorem & Scope Integrity
- **Scope Narrowed from Motivating Problem**: `NO`
- **Proved Theorem**: For every fixed d ≥ 3, the stated marked point process converges vaguely in distribution to the Cox process with conditional intensity d W^(−d/a) exp(−dx) dx φ(z) dz. For every fixed k, the ordered top k points converge jointly to ((−log(W)/a − log(S_i)/d, Q_i)) for i = 1,…,k, where S_i are unit-rate Poisson arrival times and Q_i are independent standard normals, independent of W. Consequently, the centered flooding time converges to −log(W)/a + G/d with G an independent standard Gumbel.
- **Explicitly Remaining Open**: None for the original problem.
- **Scope Audit Note**: The final theorem retains every original hypothesis, both centering constants, the marked Cox limit, joint convergence of every fixed number of ordered extremes, and the independent Gumbel representation. No scope reduction or overclaim is apparent. The result addresses the regular-graph flooding component of [van der Hofstad's Open Problem 5.3](https://rhofstad.win.tue.nl/Saint_Flour_SPoRG_Grundlehre.pdf#page=155). The general configuration-model and weighted-diameter questions remain open in this manuscript. The supplied proof ends midway through Section 6, and workspace access was blocked, so the final convergence argument could not be fully audited.

## 2. Adversarial Stress-Test Record (What Tried to Break This Proof)
### Caught & Resolved During Pipeline Review
- `2026-12-29T15:15:01Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T15:18:17Z` — `audit_b_done` flagged **`REVISE`** (next stage: `AUDIT`)
- `2026-12-29T15:26:35Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`

### Independent Cold-Review Clearances
- **[Cold Audit A (gpt-6.2-astra, Adversarial + Code)] Verdict: PASS**: The proof establishes the marked Cox limit, joint convergence of every fixed number of top-ranked points, and the stated flooding-time law. The conditioning step holds: the early exponential clock increments are independent of the matching, the empirical Gaussian mark estimate transfers through conditioning on simplicity and connectedness, and the terminal arrival times remain independent Exp(d) variables given the matching, exploration history, and winning partners. The centering constants and Cox intensity agree with the resulting rank representation. All three supplied scripts reproduced their reported results. The new verify/audit_a_check.py independently matched passage times and hopcounts against Dijkstra on 21,270 weighted matchings, checked all remaining marked arrivals at 14,083 eligible stopping boundaries, and verified the uniform winning-partner law by exact enumeration in four cases.
- **[Cold Audit B (gpt-6.3-astra, Independent Math + Novelty)] Verdict: PASS**: The proof is rigorous and establishes the claimed theorem, including the centering constant, Gamma mixing law, independent Gaussian marks, joint ordered extremes, and vague convergence. The stopped martingale estimates are uniform over the required range. The residual-clock construction and conditioning on simplicity are valid. The active-depth concentration argument supplies the crucial control of late-arrival marks. Independent literature searches found no existing proof or routine corollary yielding this marked extremal limit. The flooding fluctuation result addresses the regular exponential case of van der Hofstad's Open Problem 3.5.

## 3. Novelty Boundary & Prior-Work Comparison
Fresh searches found no prior theorem establishing this marked extremal process. [Amini, Draief and Lelarge](https://arxiv.org/abs/1011.5994) establish first-order flooding asymptotics. [Amini and Peres](https://arxiv.org/abs/1210.2657) study maximal hopcounts, a different extremal statistic. [Bhamidi, van der Hofstad and Hooghiemstra](https://arxiv.org/abs/1210.6839) establish typical-pair limits. The closest conceptual precedent, [Daly, Schulte and Shneer (2025)](https://arxiv.org/abs/2308.12149), obtains a marked Cox process for low-weight paths between two typical Erdős–Rényi vertices. The present theorem selects the last vertices reached from one source and requires new control of their depths. Five recent venue benchmarks support calibration. Combinatorica's [Isoperimetric Inequalities and Supercritical Percolation on High-Dimensional Graphs (2024)](https://link.springer.com/article/10.1007/s00493-024-00089-0) has broader structural consequences. [Clique packings in random graphs (2025)](https://link.springer.com/article/10.1007/s00493-025-00188-6) resolves a sharp extremal-order question through a technically demanding random process. [Explosive appearance of cores and bootstrap percolation on lattices (2026)](https://link.springer.com/article/10.1007/s00493-026-00213-2) develops methods applicable across multiple growth rules. The present paper offers comparably precise conclusions in a narrower model, with less methodological breadth. Statistics & Probability Letters' [isolated-node Poisson limit (2023)](https://www.sciencedirect.com/science/article/pii/S0167715222002085) treats a single graph statistic, while [A law of thin processes with neighbour-count thinning (2026)](https://www.sciencedirect.com/science/article/pii/S0167715226001045) establishes a dependent-thinning Poisson limit. The present combination of random intensity, extremal ordering and Gaussian marks exceeds those benchmarks in scope. Combinatorica is an ambitious but defensible primary choice. The Elsevier backup requires compression to its [six-page limit](https://www.sciencedirect.com/journal/statistics-and-probability-letters/publish/guide-for-authors).

### Specific Prior Results Checked Against This Theorem
- Amini, Draief and Lelarge, Theorem 2.1, and Amini and Lelarge, equation (1.6), establish the leading flooding coefficient. https://arxiv.org/abs/1011.5994 and https://arxiv.org/abs/1112.6330
- Mountford and Saliba, Theorem 3.1, establish first-order flooding asymptotics for more general weight tails. https://arxiv.org/abs/1909.04563
- Van der Hofstad explicitly asks for flooding and diameter fluctuations in Open Problem 3.5. The proof resolves the fixed-degree exponential flooding case. https://rhofstad.win.tue.nl/SaintFlour_SPoRG.pdf#page=151
- Salez studies joint limits of recentered point-to-point distances. https://doi.org/10.1239/jap/1378401241
- Bhamidi, van der Hofstad and Hooghiemstra, Theorems 1.2 and 1.5, rank paths between two uniformly selected vertices. https://arxiv.org/abs/1210.6839
- Bhamidi, van der Hofstad and Komjáthy, equation (2.6), give a Gaussian generation profile at typical infection times. Amini and Peres, Theorem 1, maximize hopcount over destinations. Neither result identifies the hopcounts of the latest arrivals. https://arxiv.org/abs/1401.0914 and https://arxiv.org/abs/1210.2657
- [Van der Hofstad, Open Problem 3.5](https://rhofstad.win.tue.nl/SaintFlour_SPoRG.pdf#page=151) explicitly asks for weighted flooding and diameter fluctuations.
- [Amini, Draief and Lelarge, Theorem 2.1](https://arxiv.org/pdf/1011.5994) establishes the first-order flooding coefficient.
- [Amini and Lelarge, equation (1.6)](https://arxiv.org/pdf/1112.6330) establishes first-order flooding asymptotics for broader degree sequences.
- [Mountford and Saliba](https://arxiv.org/abs/1909.04563) extend first-order asymptotics to general exponential-tail weights.
- [Salez, Theorem 1.1](https://doi.org/10.1239/jap/1378401241) establishes recentered distance-array convergence, which does not control growing-index extremes.
- [Bhamidi, van der Hofstad and Hooghiemstra, Theorems 1.2 and 1.5](https://arxiv.org/pdf/1210.6839) concern typical vertex pairs and multiple paths between them.
- [Bhamidi, van der Hofstad and Komjáthy, equation (2.6)](https://arxiv.org/pdf/1401.0914) establishes generation profiles at fixed offsets from typical infection times, insufficient for the extremal window.
- [Amini and Peres, Theorem 1](https://arxiv.org/pdf/1210.2657) concerns maximal hopcounts over destinations, a different extremal statistic.

## 4. Reproducible Computational Verification
All verification scripts are bundled in `./verify/` and were executed by the host in isolation:

| Script | Command | Exit | Key Output |
|---|---|---:|---|
| `audit_a_check.py` | `python3 verify/audit_a_check.py` | `0` | `Direct shortest paths agree on 21270 weighted matchings and 14083 terminal boundaries. / Exact counts with uniform ordered winning partners:` |
| `check_main.py` | `python3 verify/check_main.py` | `0` | `Clock races matched the crossing-edge law on 6 graphs. / d=3 matched single and pair depth laws for 152 histories. / d=4 matched single and ` |
| `check_revision.py` | `python3 verify/check_revision.py` | `0` | `Exact mean and variance identities passed for 987 depth multisets. / n=4, d=3: 10395 matchings, 2736 overlaps, 2736 sharing edges / n=3, d=4` |

## 5. Manuscript Build & Cold Referee Summary
- **LaTeX Build**: `pdflatex + bibtex` passed (`main.pdf`: `267,044` bytes, `0` undefined citations, `0` undefined references, `0` severe overfull boxes).
- **Cold Referee (`gpt-6.2-astra`)**: **`MINOR_REVISION`** — The proofs through Lemma 4.2 are sound. The clock calculation gives the stated centering constant and gamma shift, and the depth calculation gives the stated Gaussian normalization. The abstract and introduction accurately distinguish flooding from diameter and use appropriate scholarly language. The recommendation is provisional because the available manuscript ends mid-proof in Lemma 5.1.
- **Minor Items Flagged Before Journal Submission**:
  - Supply the compiled PDF or the remainder of main.tex from Lemma 5.1 onward. Workspace reads were blocked, so I could not verify the manuscript’s final conditioning and point-process arguments or the presence and wording of its AI-assistance disclosure.
  - The bibliography is consistent with the surrounding discussion, and I found no indication of a fabricated citation. I did not independently verify the exact statement and page attributed to van der Hofstad’s Open Problem 3.5.

## 6. 20-Minute Human Expert Reading Map
1. Lemma 2.1. Check that the relative estimate for the active count holds at the capped exhaustion index itself. Positivity there rules out premature exhaustion and justifies using the estimates all the way to J.
2. Lemma 3.1. Track the lower endpoint of the clock integral, where q_h^(−a/2)−1 is asymptotic to ah/N. This factor supplies log(d/a)/a in b_n. The beta identity then gives the shift −log(W)/a with W of rate one.
3. Lemma 4.1. Check the cancellation of the log(n/ℓ) terms in log(A_J/d) + 2Σ_i 1/A_i. It gives Σ_i p_i = c_n + O(1). The separate variance bound is what transfers the Gaussian limit from the conditional mean to the empirical depth distribution.
4. Lemmas 4.2 and 5.1. Positive limiting probability of simplicity and connectedness transfers convergence in probability of the empirical marks. For the random shift, check separately that X_n depends only on the holding-time exponentials and is independent of the matching.
5. Theorem 1.1 and Corollary 1.2. At the final ranking step, the variables exp(−dB_v) are uniform. Their smallest order statistics determine the Poisson arrival times, and their independent uniform ordering samples the marks without replacement. Check that the proof also passes from fixed ranks to vague convergence by bounding the probability that a rank beyond k enters a fixed compact time window.

---
_AI Assistance Transparency: This manuscript and verification dossier were developed with OpenAI Codex (`gpt-6.3-astra` / `gpt-6.2-astra`) under an isolated dual-model cold-audit pipeline. All artifacts are published openly for independent community inspection._

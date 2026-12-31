# Verification & Adversarial Audit Dossier
## `randomized-star-search-turn-cost-frontier`

> **Verification Status**: Automated Dual-Model Cold Audit (`gpt-6.2-astra` + `gpt-6.3-astra`) + Host LaTeX Build + Cold Referee (`ACCEPT`) — **Pending Final Human Mathematician Sign-Off**.
> **Target Calibration**: **L3 (SIAM Journal on Computing)** · Backup: **L3 (ACM Transactions on Algorithms)** · Desk-Reject Risk: `MEDIUM`

---

## 1. Main Theorem & Scope Integrity
- **Scope Narrowed from Motivating Problem**: `NO`
- **Proved Theorem**: For every integer m ≥ 2, d > 0, and 1 < r ≤ r_m, the exact unrestricted randomized frontier is B_m(1 + 2P_m(r)/(m ln r)) = (P_m(r) − m)/(m ln r). The infimum is attained. No finite additive coefficient exists below the critical multiplicative slope.
- **Explicitly Remaining Open**: None.
- **Scope Audit Note**: The theorem resolves the entire original conjecture for every m ≥ 2 and every requested parameter, including arbitrary adaptive ray orders. It additionally establishes attainment and impossibility below the critical slope. Cyclicity is derived within the lower-bound argument, so it introduces no restriction on admissible strategies. The proof appears internally consistent. Fresh literature searches found no prior resolution of the full frontier. [Demaine, Fekete and Gal (2006)](https://arxiv.org/pdf/cs/0406045) explicitly leave the randomized additive tradeoff open. [Angelopoulos, Arsénio and Dürr (2017)](https://doi.org/10.1016/j.tcs.2017.01.013) correct the earlier infinite-LP analysis. [Ma and Yin (2026)](https://arxiv.org/abs/2610.10253) establish classical cyclicity. The genuinely new contribution appears to be the finite-mean adversarial distribution and matching potential that certify the complete additive frontier. Literature searches cannot conclusively establish priority.

## 2. Adversarial Stress-Test Record (What Tried to Break This Proof)
### Caught & Resolved During Pipeline Review
- `2026-12-29T13:37:34Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T13:40:21Z` — `audit_b_done` flagged **`REVISE`** (next stage: `AUDIT`)
- `2026-12-29T13:40:39Z` — `audit_a_done` flagged **`REVISE`** (next stage: `PROVE`)
- `2026-12-29T13:43:20Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T13:46:38Z` — `audit_a_done` flagged **`REVISE`** (next stage: `PARKED`)
- `2026-12-31T06:08:20Z` — `prove` R2 returned **`PROVED`** -> `AUDIT`

### Independent Cold-Review Clearances
- **[Cold Audit A (gpt-6.2-astra, Adversarial + Code)] Verdict: PASS**: The equality holds for every stated m, d and r, including r_m, and the geometric strategy attains it. The lower bound covers adaptive ray orders: fixing the seed gives one failure sequence, and the adjacent exchange preserves or improves every later frontier after relabeling. The atom at y=1 is handled by the shift to Y+ε. At the critical slope, the proof takes a limit of scalar bounds from finite-mean distributions. Below that slope, those bounds diverge. Both verification scripts passed. The new independent test in verify/audit_a_check.py computed unrestricted lower bounds from four finite target distributions at strictly positive distances. Their additive gaps from the claimed frontier ranged from 0.00984 to 0.07399.
- **[Cold Audit B (gpt-6.3-astra, Independent Math + Novelty)] Verdict: PASS**: The proof is mathematically rigorous. The measurable reduction to deterministic failure sequences, compactness argument, one-sided variation, adjacent exchange, telescoping potential, and critical-slope limit all check out. The formal threshold at 1 is handled correctly despite its atom. The finite-mean adversarial distribution and matching potential establish a genuinely nontrivial additive lower bound for unrestricted randomized strategies. Independent literature searches found no prior proof or routine corollary establishing this frontier.

## 3. Novelty Boundary & Prior-Work Comparison
Five independently retrieved journal benchmarks support a credible, ambitious L3 submission. (1) [Competitive Analysis with a Sample and the Secretary Problem, SICOMP 2025](https://doi.org/10.1137/24M1650223) obtains optimal guarantees across sample sizes, closely comparable to the parameterized exact frontier here. (2) [Order-Competitive Ratio, SICOMP 2026](https://doi.org/10.1137/24M1708917) develops a broader competitive-analysis framework, making its conceptual reach stronger. (3) [Online Euclidean Spanners, TALG 2025](https://doi.org/10.1145/3681790) establishes geometric online bounds across multiple dimensions and norms. The submitted result is narrower but achieves exact constants throughout. (4) [Near-optimal Algorithms for Stochastic Online Bin Packing, TALG 2025](https://doi.org/10.1145/3728642) settles a substantial stochastic packing question with greater algorithmic breadth. (5) [Online Coalition Formation under Random Arrival or Coalition Dissolution, TALG 2026](https://doi.org/10.1145/3758324) obtains asymptotic competitive guarantees in two models. The submitted theorem offers stronger exactness in one classical model. Overall, resolving a twenty-year-old explicit question with a nontrivial distributional lower bound supports L3 consideration. The specialized problem and inherited upper-bound strategy limit broader impact. Both selected journals are unsaturated and have distinct publishers. TALG is the more natural specialist fallback, although neither venue is a safe acceptance.

### Specific Prior Results Checked Against This Theorem
- Kao, Reif and Tate (1996), Theorem 3.1. The proof gives the exact SmartCow expectation, including the constant used in equation (2). https://srtate.github.io/publications/1996-CowPath.pdf
- Kao, Ma, Sipser and Yin (1998), Theorem 3.3. This establishes the classical randomized multiplicative lower bound for one searcher on any number of rays. https://arxiv.org/pdf/cs/0101028
- Demaine, Fekete and Gal (2006), Section 5, Theorem 8. They establish the critical randomized slope on the line and explicitly leave the optimal additive coefficient and its tradeoff open. https://arxiv.org/pdf/cs/0406045
- Ma and Yin (2026), Sections 4–6. Their cyclicity result treats the classical power-law target distribution. Lemma 3 proves the exchange inequality for the different distribution used here. https://arxiv.org/pdf/2610.10253
- Angelopoulos, Arsénio and Dürr (2017) correct the infinite-LP argument for deterministic star search with turn cost. The present randomized lower bound uses a direct telescoping inequality. https://doi.org/10.1016/j.tcs.2017.01.013
- [Kao, Reif and Tate (1996), Theorem 3.1](https://srtate.github.io/publications/1996-CowPath.pdf) establishes SmartCow and its exact expected cost, supplying the upper-bound calculation.
- [Kao, Ma, Sipser and Yin (1998), Theorem 3.3](https://arxiv.org/pdf/cs/0101028) establishes the classical optimal randomized multiplicative ratio.
- [Demaine, Fekete and Gal (2006), Section 5, Theorem 8](https://arxiv.org/pdf/cs/0406045) explicitly leaves the randomized additive coefficient and tradeoff open.
- [Angelopoulos, Arsénio and Dürr (2017)](https://doi.org/10.1016/j.tcs.2017.01.013) corrects the infinite-LP argument for deterministic turn-cost search.
- [Ma and Yin (2026), Sections 4–6](https://arxiv.org/pdf/2610.10253) establishes cyclicity for the classical power-law adversary. The submitted proof extends the exchange argument to its newly constructed survival functions.

## 4. Reproducible Computational Verification
All verification scripts are bundled in `./verify/` and were executed by the host in isolation:

| Script | Command | Exit | Key Output |
|---|---|---:|---|
| `audit_a_check.py` | `python3 verify/audit_a_check.py` | `0` | `27 labeled finite games passed (including the critical slope). / 48 fixed-phase Bayes equalities passed. / Finite-adversary lower bound: m=2` |
| `check_main.py` | `python3 verify/check_main.py` | `0` | `m= 2 r_m=3.591121477 phase checks passed DP states checked=126 / m= 3 r_m=2.010915520 phase checks passed DP states checked=735 / m= 4 r_m=1` |

## 5. Manuscript Build & Cold Referee Summary
- **LaTeX Build**: `pdflatex + bibtex` passed (`main.pdf`: `278,224` bytes, `0` undefined citations, `0` undefined references, `0` severe overfull boxes).
- **Cold Referee (`gpt-6.2-astra`)**: **`ACCEPT`** — Theorem 1 proves the stated frontier for arbitrary adaptive ray orders. The geometric strategy attains the claimed cost for each fixed target. The lower bound covers every deterministic all-failure sequence, survives averaging over the private seed, and extends to the critical slope. Corollary 6 follows by differentiation. The abstract and introduction accurately describe the result and use appropriate scholarly language.
- **Minor Items Flagged Before Journal Submission**:
  - I could not independently verify the bibliography against external records. At sign-off, confirm the Ma–Yin arXiv identifier 2610.10253 and the cited section and theorem numbers. The manuscript supplies the full cyclic-reduction proof.

## 6. 20-Minute Human Expert Reading Map
1. Lemma 2. Check the right derivative of the balance equation at y = r^j, where the lower integration limit crosses the atom at 1. Right continuity gives the stated derivative and the convexity estimate used in the exchange.
2. Lemmas 3 and 4. In Lemma 3, an unchanged ray bounds each radius in a minimizing sequence. In Lemma 4, deletion and a one-sided increase together give the strict inequality S(q) − S(b) > b(−S′₊(b)). This makes an adjacent decrease strictly more expensive even when the exchanged first step is redundant.
3. Proposition 5. Check that the increment r^j occurs in exactly j potential weights, giving initial potential AM. For a ray still unvisited at step n < j, the inequality r^(n+U) < r^j gives equality in the step comparison before the first full cycle.
4. Theorem 1. The shift to Y + ε applies the guarantee only at admissible thresholds and requires a limit only in the scalar upper bound. At the critical slope the support correction is nonnegative. Below it, the positive slope gap and the divergence of M rule out every finite additive coefficient.

---
_AI Assistance Transparency: This manuscript and verification dossier were developed with OpenAI Codex (`gpt-6.3-astra` / `gpt-6.2-astra`) under an isolated dual-model cold-audit pipeline. All artifacts are published openly for independent community inspection._

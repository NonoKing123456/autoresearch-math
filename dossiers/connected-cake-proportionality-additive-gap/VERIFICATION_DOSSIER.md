# Verification & Adversarial Audit Dossier
## `connected-cake-proportionality-additive-gap`

> **Verification Status**: Automated Dual-Model Cold Audit (`gpt-6.2-astra` + `gpt-6.3-astra`) + Host LaTeX Build + Cold Referee (`ACCEPT`) — **Pending Final Human Mathematician Sign-Off**.
> **Target Calibration**: **L3 (SIAM Journal on Computing)** · Backup: **L3 (Theory of Computing)** · Desk-Reject Risk: `HIGH`

---

## 1. Main Theorem & Scope Integrity
- **Scope Narrowed from Motivating Problem**: `YES`
- **Proved Theorem**: For r=√n≥1000, the exact connected envy-free price is E_n=max (k+(n−k)/n)/((n−k)/n+Σ_i 1/(d_i+1)), over positive integer counts summing to n−1, and equals r/2+1+O(1/r). Unconditionally, r/2+3/4−O(1/r)≤P_n≤r/2+1+O(1/r). Restricted to profiles admitting an optimal allocation and grid satisfying condition (1b), the proportionality price is r/2+3/4+O(1/r), with explicit upper remainder 42/r.
- **Explicitly Remaining Open**: The unrestricted proportionality additive constant remains unresolved. Theorem 3 establishes a necessary matching obstruction for any asymptotic counterexample, but the welfare cost of overcoming that obstruction by moving cuts remains unknown.
- **Scope Audit Note**: The original unrestricted proportionality conjecture remains unresolved. The manuscript establishes an unconditional additive gap of 1/4, closes that gap under condition (1b), and derives a necessary matching obstruction for counterexamples. Its strongest independent contribution is the exact connected envy-free price for n ≥ 10^6. The title, theorem statements and concluding discussion accurately distinguish these results. The paper merits consideration as an exact envy-freeness result with partial progress on proportionality.

## 2. Adversarial Stress-Test Record (What Tried to Break This Proof)
### Caught & Resolved During Pipeline Review
- `2026-12-29T14:44:44Z` — `prove` R1 returned **`NARROWED_PROVED`** -> `AUDIT`
- `2026-12-29T14:47:59Z` — `audit_b_done` flagged **`REVISE`** (next stage: `AUDIT`)
- `2026-12-29T14:56:33Z` — `prove` R1 returned **`NARROWED_PROVED`** -> `AUDIT`
- `2026-12-29T14:59:11Z` — `audit_b_done` flagged **`REVISE`** (next stage: `AUDIT`)
- `2026-12-29T15:00:59Z` — `audit_a_done` flagged **`REVISE`** (next stage: `PARKED`)
- `2026-12-31T06:57:22Z` — `prove` R2 returned **`NARROWED_PROVED`** -> `AUDIT`
- `2026-12-31T07:09:33Z` — `audit_a_done` flagged **`REVISE`** (next stage: `AUDIT`)
- `2026-12-31T07:13:35Z` — `prove` R2 returned **`NARROWED_PROVED`** -> `AUDIT`

### Independent Cold-Review Clearances
- **[Cold Audit A (gpt-6.2-astra, Adversarial + Code)] Verdict: PASS**: The stated theorems pass. The original problem remains open: the proof places the liminf and limsup of P_n − √n/2 between 3/4 and 1, and proves convergence to 3/4 under condition (1b). Theorem 3 identifies a Hall obstruction that any sequence exceeding 3/4 by a fixed margin must exhibit. It does not rule out such a sequence. I found no gap in the exact envy-free formula, the fixed-n limit as a approaches 1 from below, or the restricted upper remainder 42/√n. The new verify/audit_a_check.py passed exact cut-count checks for 45 values of n and checked all 450 agent orders with arbitrary real cuts across nine private-prefix profiles, including a=1. Both existing companion scripts also passed.
- **[Cold Audit B (gpt-6.3-astra, Independent Math + Novelty)] Verdict: PASS**: The claimed partial results are mathematically sound and appear genuinely novel. I verified the exact envy-free formula, the rigidity construction, the private-prefix proportionality lower bound, the exchange and matching arguments, the asymptotic estimates, and the explicit 42/r remainder. The original unrestricted proportionality problem remains unresolved, as the proof correctly acknowledges. This verdict applies to the claimed final theorem.

## 3. Novelty Boundary & Prior-Work Comparison
Fresh literature searches found no prior statement of the exact connected envy-free formula or the restricted proportionality constant. [Aumann and Dombb](https://ccc.cs.uni-duesseldorf.de/COMSOC-2010/papers/26-aumann.pdf) already establish the leading term and additive upper bound. [Arzi, Aumann and Dombb](https://arxiv.org/pdf/1101.4401) anticipate the boundary-counting and forced-grid arguments. The December 2026 [entitlements paper](https://arxiv.org/pdf/2612.44728) permits disconnected pieces. The principal novelty is realizing the optimized integer bound through a rigid construction, supported by the private-prefix lower bound and quantitative exchange analysis. Five published comparisons support calibration. (1) [Dividing a Graphical Cake](https://epubs.siam.org/doi/10.1137/22M1500502), SIAM Journal on Discrete Mathematics 2025, establishes sharp connected proportionality guarantees across graphs. This is the closest benchmark in mathematical depth. (2) [Nearly tight bounds on the price of fairness for indivisible items under budget constraints](https://www.sciencedirect.com/science/article/abs/pii/S0304397526002860), Theoretical Computer Science 2026, studies comparable extremal welfare ratios across several fairness regimes. The exact envy-free formula is competitive with this contribution. (3) [FIXP-Membership via Convex Optimization](https://epubs.siam.org/doi/10.1137/22M1472656), SIAM Journal on Computing 2023, contributes a broadly applicable computational framework and cake-cutting completeness results, exceeding this manuscript's methodological reach. (4) [Consensus-Halving: Does It Ever Get Easier?](https://epubs.siam.org/doi/10.1137/20M1387493), SIAM Journal on Computing 2023, combines new reductions, hardness and algorithms across valuation classes, offering substantially broader computational significance. (5) [Max-Min Greedy Matching](https://theoryofcomputing.org/articles/v018a006/), Theory of Computing 2022, resolves a matching guarantee constructively with a polynomial-time algorithm. The present matching obstruction remains conditional and supplies no comparable algorithm. (6) [Constant Inapproximability for PPA](https://epubs.siam.org/toc/smjcat/54/1), SIAM Journal on Computing 2025, establishes hardness with consequences across multiple problems, well above the present paper's breadth. Overall calibration is strong L1 to credible L2. Every explicitly listed L1 and L2 journal is saturated, and the supplied ladder ends mid-entry. The two selected unsaturated journals have different publishers and are ambitious options with high desk-rejection risk. Neither is a genuinely safe backup. PASS reflects mathematical novelty and honest scope, rather than likely L3 acceptance.

### Specific Prior Results Checked Against This Theorem
- Aumann and Dombb, COMSOC 2010, Theorem 1, Corollary 2 and Proposition 3. Page 5 explicitly gives the integer cut-count inequality. The new step in Theorem 1 is realizing the optimized bound against every envy-free allocation of the constructed profile. https://ccc.cs.uni-duesseldorf.de/COMSOC-2010/papers/26-aumann.pdf
- Aumann and Dombb, The Efficiency of Fair Division with Connected Pieces (2015). I verified the journal record and abstract. The theorem-level comparison above uses the accessible COMSOC text. https://doi.org/10.1145/2781776
- Arzi, Aumann and Dombb, Throw One’s Cake — and Eat It Too, Theorems 6–7. These establish the boundary-count obstruction to strict improvement for every agent and an earlier forced-grid example. https://arxiv.org/pdf/1101.4401
- Caragiannis et al., The Efficiency of Fair Division, Theorem 2. Its lower-bound construction uses specialists and uniform background agents for divisible goods. https://ora.ox.ac.uk/objects/uuid%3Ac3914713-dc3f-4109-aaa9-20b84eb89a1a/files/mf6e5879c6e3ed45e21e9e84287f66f8a
- Su, Rental Harmony, Sections 2–4. These sections give the Sperner argument and Simmons’s connected cake-cutting construction used for existence. https://math.hmc.edu/su/wp-content/uploads/sites/10/2019/06/Rental-harmony.pdf
- [Aumann and Dombb, The Efficiency of Fair Division with Connected Pieces (2010), Theorem 1, Corollary 2 and Proposition 3](https://comsoc-community.org/archive/comsoc-2010/papers/26-aumann.pdf) establish the earlier cut-count upper bound and specialist construction. The exact integer optimum and matching rigidity construction go beyond these results.
- [Arzi, Aumann and Dombb, Throw One’s Cake — and Eat It Too (2011), Theorems 6–7](https://arxiv.org/pdf/1101.4401#page=12) establish the boundary-count obstruction and an earlier forced-grid example. The balanced specialist construction requires additional arguments.
- [Caragiannis et al., The Efficiency of Fair Division, Theorem 2](https://ora.ox.ac.uk/objects/uuid%3Ac3914713-dc3f-4109-aaa9-20b84eb89a1a/files/mf6e5879c6e3ed45e21e9e84287f66f8a#page=5) provide the classical divisible-goods specialist example.
- [The Price of Fairness for Cake Cutting with Entitlements (2026)](https://arxiv.org/pdf/2612.44728#page=2) permits finite unions of intervals. Its exact characterizations do not establish the connected results here.

## 4. Reproducible Computational Verification
All verification scripts are bundled in `./verify/` and were executed by the host in isolation:

| Script | Command | Exit | Key Output |
|---|---|---:|---|
| `audit_a_check.py` | `python3 verify/audit_a_check.py` | `0` | `Cut relaxation attained the balanced formula for all 45 tested n. / Exact mesh welfare passed on all 9 profiles. / Continuous-cut searches s` |
| `check_main.py` | `python3 verify/check_main.py` | `0` | `All cut partitions for n=2..25 passed. / Checked 91125 shared-cell combinations. / Robust matching equivalence passed on all 4-cell graphs. ` |
| `check_remainder.py` | `python3 verify/check_remainder.py` | `0` | `r=1000: 21952 local cases, 368 feasible moves, bounds passed / r=1001: 21952 local cases, 368 feasible moves, bounds passed / r=10000: 21952` |

## 5. Manuscript Build & Cold Referee Summary
- **LaTeX Build**: `pdflatex + bibtex` passed (`main.pdf`: `283,744` bytes, `0` undefined citations, `0` undefined references, `0` severe overfull boxes).
- **Cold Referee (`gpt-6.2-astra`)**: **`ACCEPT`** — The proofs support the exact finite formula for the connected envy-free price and its additive constant of 1. For proportionality, the private-prefix construction gives the unconditional lower constant 3/4, and the matching argument proves the corresponding upper bound with remainder 42/r under condition (1b). The manuscript accurately states that the unrestricted constant remains open. The abstract and introduction present these distinctions clearly and use appropriate scholarly language.
- **Minor Items Flagged Before Journal Submission**:
  - The citations are consistent with their stated uses. In particular, the introduction credits Aumann and Dombb for the cut inequality and identifies the integer optimization and sharpness construction as the new steps. I did not independently verify the cited theorem and page numbers.

## 6. 20-Minute Human Expert Reading Map
1. Theorem 1 and Lemma 3.1 (4 minutes). Check both directions of the exact formula. Moving a cut to a smallest count in K gains at least 1/n in the upper estimate. For sharpness, a displaced grid cut forces every background agent above 1/n, and the constant-density interior then forces each specialist above its grid maximum.
2. Theorem 2, private-prefix lower bound (3 minutes). Check that every proportional piece needs positive suffix length, so at most one background agent can collect private mass. The common quantile grid witnesses condition (1), and taking a up to 1 from below preserves the lower-bound argument.
3. Proposition 7.1 and Lemma 7.2 (4 minutes). Check why deleting distinct chosen cells costs a background set S at most ρ(S) neighbors, even when specialists choose the same cell. In a two-cell exchange, the right specialist's qualifying fragment accounts for the shared cell used by both participants.
4. Lemmas 5.1 and 6.1 in the proof of Theorem 2 (5 minutes). Trace the excess D−n through the shared-cell estimate and the two alternating edge classes. Each class uses at most G in positive gains, and retaining the negative U term gives the quadratic bound that yields 42/r.
5. Theorem 3 (4 minutes). Check that 2rV covers the number of edges discarded for outside high owners up to o(r). Then check the final welfare comparison for a nonempty selection of exchanges. The possible loss on L₀ is charged only once, so even one selected exchange suffices to force the Hall deficiency.

---
_AI Assistance Transparency: This manuscript and verification dossier were developed with OpenAI Codex (`gpt-6.3-astra` / `gpt-6.2-astra`) under an isolated dual-model cold-audit pipeline. All artifacts are published openly for independent community inspection._

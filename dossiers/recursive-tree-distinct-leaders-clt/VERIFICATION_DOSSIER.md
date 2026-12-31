# Verification & Adversarial Audit Dossier
## `recursive-tree-distinct-leaders-clt`

> **Verification Status**: Automated Dual-Model Cold Audit (`gpt-6.2-astra` + `gpt-6.3-astra`) + Host LaTeX Build + Cold Referee (`ACCEPT`) — **Pending Final Human Mathematician Sign-Off**.
> **Target Calibration**: **L3 (Random Structures & Algorithms)** · Backup: **L2 (Journal of Theoretical Probability)** · Desk-Reject Risk: `MEDIUM`

---

## 1. Main Theorem & Scope Integrity
- **Scope Narrowed from Motivating Problem**: `NO`
- **Proved Theorem**: For the random recursive tree with the specified tie rule, there exist constants a > 0 and σ² > 0 such that E[D_n] = a ln n + O(1), Var(D_n) = σ² ln n + O(√ln n), and (D_n − a ln n)/√(σ² ln n) converges in distribution to N(0,1). In the stationary Poisson particle representation, a = E[A_0]/ln 2 and σ² = (Var(A_0) + 2∑_{r≥1} Cov(A_0,A_r))/ln 2. The covariance series converges absolutely, and both constants admit exponentially accurate finite-window approximations.
- **Scope Audit Note**: The theorem resolves the entire original problem under exactly the specified child-count convention and tie rule. It strengthens the variance asymptotic to an O(√ln n) remainder and supplies absolutely convergent probabilistic representations with exponentially accurate finite-window approximations. No substantive proof gap was identified in the supplied note.

## 2. Adversarial Stress-Test Record (What Tried to Break This Proof)
### Caught & Resolved During Pipeline Review
- `2026-12-29T12:54:22Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T12:56:46Z` — `audit_b_done` flagged **`REVISE`** (next stage: `AUDIT`)
- `2026-12-29T12:57:18Z` — `audit_a_done` flagged **`REVISE`** (next stage: `PROVE`)
- `2026-12-29T12:59:55Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T13:02:20Z` — `audit_b_done` flagged **`REVISE`** (next stage: `AUDIT`)
- `2026-12-31T06:09:53Z` — `prove` R2 returned **`PROVED`** -> `AUDIT`

### Independent Cold-Review Clearances
- **[Cold Audit A (gpt-6.2-astra, Adversarial + Code)] Verdict: PASS**: The proof establishes all three asymptotics. Lemma 2 gives exponential mixing for the infinite-future last-visit indicators, which yields absolute convergence of the covariance series and the block CLT. The conditional covariance identity in Lemma 5 gives a strictly positive variance rate. The shared-clock coupling and random endpoint each contribute a uniformly bounded L² error, sufficient for the claimed mean and variance remainders. The finite-window error bound also holds. All three verification scripts passed. The new verify/audit_a_check.py checked all 46,234 distinct tree prefixes through size nine, four bridge covariance identities in exact arithmetic, 720 certified pairs of coupled minima, and two second-ceiling sampler cases.
- **[Cold Audit B (gpt-6.3-astra, Independent Math + Novelty)] Verdict: PASS**: The proof is rigorous and establishes the claimed theorem, including the stronger variance remainder and exponentially accurate finite-window representations. All eight lemmas withstand independent scrutiny. In particular, the coupling does not require independence between birth times and vertex clocks, the mixing argument controls the infinite future in the last-visit indicators, and the conditional bridge argument establishes strictly positive asymptotic variance. The random endpoint contributes a uniformly bounded L² error. Live literature searches found an earlier heuristic prediction of logarithmic mean growth and related results on extreme degrees and stationary Poisson particles, but no proof of the claimed theorem or result making it a routine corollary. The coupling and variance-positivity arguments constitute substantial contributions.

## 3. Novelty Boundary & Prior-Work Comparison
Fresh literature searches found no existing proof of the complete theorem. [Godrèche, Grandclaude and Luck, §2.5](https://arxiv.org/pdf/0911.3057) explicitly present logarithmic mean growth as a heuristic, with fitted coefficient approximately 0.29. [Addario-Berry and Eslava](https://arxiv.org/abs/1507.05981) establish fixed-size extreme-degree limits, while [Banerjee and Bhamidi](https://arxiv.org/abs/2004.13785) study hub persistence and maximal-degree vertex location. Neither supplies the historical distinct-count CLT. The stationary particle construction has established antecedents in [Engelke and Kabluchko](https://arxiv.org/abs/1412.7444). The substantial original contribution appears to be the summable coupling of successive degree winners, control of returning leaders, and strict variance positivity. Five independently retrieved recent journal benchmarks support the calibration. (1) [Leaf Stripping on Uniform Attachment Trees, RSA 2025](https://doi.org/10.1002/rsa.70023) establishes a focused root-detection theorem in the same model, comparable in scope. (2) [Fringe Trees for Random Trees With Given Vertex Degrees, RSA 2025](https://doi.org/10.1002/rsa.70001) proves broader families of counting CLTs, with less emphasis on historical dependence. (3) [Uniform Temporal Trees, RSA 2025](https://doi.org/10.1002/rsa.70040) develops several structural limit laws in a new tree model, broader than this manuscript. (4) [Random Friend Trees, RSA 2026](https://doi.org/10.1002/rsa.70082) establishes substantially broader structural results about hubs, degrees and diameter. (5) [A Random Walk Approach to Broadcasting on Random Recursive Trees, JTP 2026](https://doi.org/10.1007/s10959-026-01519-z) uses a probabilistic representation across multiple growing-tree families, comparable in methodological ambition. Overall, this is a credible specialist L3 submission with a strong L2 fallback. Both recommended journals are marked saturated, an explicit exception because the supplied ladder contains no comparably suitable unsaturated probability or probabilistic-combinatorics alternative. The publishers are Wiley and Springer respectively. Literature searches establish reasonable evidence of novelty, not exhaustive priority certification.

### Specific Prior Results Checked Against This Theorem
- Godrèche, Grandclaude and Luck, §2.5, equation (2.22), study the same tie rule and explicitly present logarithmic mean growth as a heuristic prediction. https://arxiv.org/abs/0911.3057
- Addario-Berry and Eslava prove fixed-size high-degree results. Their normal limit concerns counts of vertices at specified degrees. https://arxiv.org/abs/1507.05981
- Engelke and Kabluchko give the stationary Lévy-particle construction cited as background for Lemma 1. https://arxiv.org/abs/1412.7444
- [Godrèche, Grandclaude and Luck (2010), Statistics of leaders and lead changes in growing networks, §2.5](https://arxiv.org/pdf/0911.3057) studies the same observable under uniform attachment and gives a heuristic logarithmic mean with fitted coefficient approximately 0.29. The variance asymptotics and CLT remain unproved there.
- [Addario-Berry and Eslava, High degrees of random recursive trees](https://arxiv.org/abs/1507.05981) establishes fixed-size extreme-degree asymptotics and related normal limits. These do not determine the historical distinct-leader count.
- [Banerjee and Bhamidi, Persistence of hubs in growing random networks](https://arxiv.org/abs/2004.13785) studies persistence and changes in maximal-degree identities without establishing the claimed distinct-leader fluctuation theorem.
- [Engelke and Kabluchko, Max-stable processes and stationary systems of Lévy particles](https://arxiv.org/abs/1412.7444) supplies the broader stationary particle framework underlying Lemma 1.
- [Dombry and Eyi-Minko, Strong mixing properties of max-infinitely divisible random fields, Theorem 3.1](https://arxiv.org/pdf/1201.4645) gives related mixing bounds for extremal point processes. The submitted proof independently handles the last-visit indicators.
- [Dombry and Kabluchko, Random tessellations associated with max-stable random fields](https://arxiv.org/abs/1410.2584) studies the partition induced by common extremal particles, closely related to the winner equality pattern.

## 4. Reproducible Computational Verification
All verification scripts are bundled in `./verify/` and were executed by the host in isolation:

| Script | Command | Exit | Key Output |
|---|---|---:|---|
| `audit_a_check.py` | `python3 verify/audit_a_check.py` | `0` | `Tree identity: 46234 distinct prefixes, 40320 at size 9, including returning leaders / gap: 0.33450, analytic 0.33333, SE 0.00471 / adjacent` |
| `check_main.py` | `python3 verify/check_main.py` | `0` | `Checked 40320 parent sequences through n=9, including all prefixes / mean exp(min) = 0.96784, target 1.00000, SE 0.01353 / adjacent repeat =` |
| `check_transfer.py` | `python3 verify/check_transfer.py` | `0` | `Conditional covariance and variance bound passed for 1 to 6 odd levels / Endpoint and distinct-count inequalities passed at all 16,448 prefi` |

## 5. Manuscript Build & Cold Referee Summary
- **LaTeX Build**: `pdflatex + bibtex` passed (`main.pdf`: `291,145` bytes, `0` undefined citations, `0` undefined references, `0` severe overfull boxes).
- **Cold Referee (`gpt-6.2-astra`)**: **`ACCEPT`** — The proof establishes all three claims for the stated tie rule, including the bounded error in the mean, the variance remainder, and strict positivity of both constants. The coupling controls the distinct count in L², and the conditional variance argument supplies the nondegeneracy needed for the Gaussian limit. The finite-window formulas have the claimed accuracy. The abstract and introduction describe the results accurately and use appropriate scholarly language.
- **Minor Items Flagged Before Journal Submission**:
  - The citations appear consistent with their uses. I did not independently verify the bibliographic records or the attribution of the fitted coefficient 0.29 to Section 2.5 of Godrèche, Grandclaude and Luck.

## 6. 20-Minute Human Expert Reading Map
1. Lemma 3.1 and Proposition 3.2. Once both winners have index at least N, subtracting the common shift W leaves a score error of at most 4N⁻¹ᐟ⁴ per candidate. A gap exceeding twice that error preserves the winner even though the tree birth times depend on the clocks.
2. Lemmas 4.1 and 4.2. The return bound makes the truncation errors summable over the entire left half-line. The path-overlap estimate then controls the error from replacing the shared Poisson restriction by an independent copy.
3. Lemma 5.1 and Proposition 5.2. Check the positive-probability event on which a winner is unique to one level, then the identity E[R(p_t−C_t)] = E[p_tF_t]. Together they give a positive lower bound uniform in t and m, and hence v > 0.
4. Lemma 3.3, Proposition 4.3, and Theorem 1.1. The random endpoint and the last-win boundary each contribute a uniformly bounded L² error. This gives O(1) error in the mean, O(√ln n) error in the variance, and a negligible error after CLT normalization.
5. Proposition 7.1. Every retained covariance uses only levels 0 through 2b. Summing the indicator replacement errors contributes O(b exp(−cb)), and exponential mixing bounds the omitted covariance tail.

---
_AI Assistance Transparency: This manuscript and verification dossier were developed with OpenAI Codex (`gpt-6.3-astra` / `gpt-6.2-astra`) under an isolated dual-model cold-audit pipeline. All artifacts are published openly for independent community inspection._

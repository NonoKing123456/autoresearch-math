# Verification & Adversarial Audit Dossier
## `nonamenable-cayley-saw-ballisticity`

> **Verification Status**: Automated Dual-Model Cold Audit (`gpt-6.2-astra` + `gpt-6.3-astra`) + Host LaTeX Build + Cold Referee (`MINOR_REVISION`) — **Pending Final Human Mathematician Sign-Off**.
> **Target Calibration**: **L4 (Geometric and Functional Analysis)** · Backup: **L4 (Journal of the European Mathematical Society)** · Desk-Reject Risk: `HIGH`

---

## 1. Main Theorem & Scope Integrity
- **Scope Narrowed from Motivating Problem**: `YES`
- **Proved Theorem**: For every nonamenable Cayley graph, finiteness of the critical SAW bubble is equivalent to the existence of k≥1 with ‖C_k‖₂→₂<μ^k. This condition implies exponential ballisticity. If it fails, then B(1−1/N)≥c_X N^{a/(2a+2b)} for all sufficiently large N, where a=−log ρ and b=log(1+ρ). The manuscript also proves sufficient weighted-quotient and tree-action criteria for exponential ballisticity.
- **Explicitly Remaining Open**: Nonamenability alone has not been shown to force finite critical bubble or exclude the stated polynomial divergence. The universal Grimmett–Li Question 9.1 remains unresolved.
- **Scope Audit Note**: The original [Grimmett–Li Question 9.1](https://www.statslab.cam.ac.uk/~grg1000/papers/rev-final11.pdf) asks for unconditional exponential ballisticity on every nonamenable Cayley graph. Theorem A establishes an equivalent operator criterion for finite critical bubble, a quantitative obstruction when that criterion fails, and conditional ballisticity. Theorems B–C establish additional sufficient hypotheses. Sections 1 and 17 explicitly acknowledge the unresolved universal question and correctly distinguish failure of (K) from failure of ballisticity. This is substantial partial progress with honest scope.

## 2. Adversarial Stress-Test Record (What Tried to Break This Proof)
### Caught & Resolved During Pipeline Review
- `2026-12-29T12:32:18Z` — `prove` R2 returned **`NARROWED_PROVED`** -> `AUDIT`
- `2026-12-29T12:39:33Z` — `audit_b_done` flagged **`REVISE`** (next stage: `AUDIT`)
- `2026-12-29T12:42:54Z` — `audit_a_done` flagged **`REVISE`** (next stage: `PROVE`)
- `2026-12-29T12:56:00Z` — `prove` R2 returned **`NARROWED_PROVED`** -> `AUDIT`
- `2026-12-29T13:00:06Z` — `audit_b_done` flagged **`REVISE`** (next stage: `AUDIT`)
- `2026-12-31T06:11:36Z` — `prove` R2 returned **`NARROWED_PROVED`** -> `AUDIT`

### Independent Cold-Review Clearances
- **[Cold Audit A (gpt-6.2-astra, Adversarial + Code)] Verdict: PASS**: Theorems A–C pass as stated. The marked join in §8 accounts for both deleted pieces and counts repeated occurrences by position. Its cutoff limit is taken at fixed subcritical weight and connector length. In §9 the strict inequality b_* < b absorbs the logarithmic factors, giving the claimed exponent for every sufficiently large integer N. The tree argument also covers repeated projections, unvisited junctions, and infinite-degree vertices under the finite-edge-stabilizer hypothesis. All four verification entry points passed. The new independent tests in verify/audit_a_check.py checked 36,522 weighted segment bounds and 1,442 infinite-degree junctions across 784 bridges. The previous checks are preserved in verify/audit_a_regressions.py. Grimmett–Li Question 9.1 remains unresolved by this manuscript because nonamenability alone has not been shown to force finite critical bubble or positive speed.
- **[Cold Audit B (gpt-6.3-astra, Independent Math + Novelty)] Verdict: PASS**: The claimed Theorems A–C withstand independent mathematical scrutiny. The weighted joining lemma correctly accounts for both deleted pieces, intersection costs and inverse multiplicities. The quantitative bubble bound follows with the stated exponent and uniform constants. The tree argument handles arbitrary generator jumps, infinite fibers and finite edge stabilizers, with a valid contraction at finite cutoff. The effective searches are sound under their stated hypotheses. The literature search found related results and methodological precedents, but no existing theorem establishing the claimed bubble equivalence, quantitative obstruction or general tree-quotient criterion. These constitute substantial contributions. The original unrestricted Grimmett–Li question remains unresolved, as the manuscript explicitly acknowledges. The supplementary computational checks were not independently executed and are unnecessary for the mathematical conclusions.

## 3. Novelty Boundary & Prior-Work Comparison
The supplied benchmark and prior-work lists were empty. Independent searches found no existing proof of the complete bubble equivalence, polynomial divergence alternative, or tree-quotient theorem. [Hutchcroft](https://arxiv.org/abs/1709.10515) establishes bubble convergence and ballisticity under nonunimodularity. [Panagiotis, JGT 2024](https://doi.org/10.1002/jgt.23087) already supplies the polygon-gap implication for ballisticity. [Lehner–Lindorfer–Panagiotis, Forum Math. Sigma 2025](https://arxiv.org/abs/2403.13121) requires infinitely many ends upstairs. Theorem C reaches one-ended extensions. [Pei 2026](https://hexagonmath.org/pdf/2611.00251v1) provides related percolation machinery, making the SAW-specific weighted reconstruction central to novelty. Five verified candidate-journal benchmarks inform calibration. (1) [Easo, GAFA 2025](https://doi.org/10.1007/s00039-025-00726-w) establishes substantially broader sharpness and locality results. (2) [Dembin–Elboim–Peled, GAFA 2024](https://doi.org/10.1007/s00039-024-00672-z) offers a comparable combination of geometric techniques and quantitative conditional conclusions. (3) [Hutchcroft–Tointon, JEMS 2025](https://doi.org/10.4171/JEMS/1453) derives a major percolation conclusion from geometric hypotheses across broad graph families. (4) [Salez, JEMS 2024](https://ems.press/journals/jems/articles/10525918) demonstrates the editorial value of a powerful conditional criterion with broad applications. (5) [Salehi Golsefidy–Srinivas, JEMS 2026](https://ems.press/journals/jems/articles/14298293) establishes a structurally comparable transfer of expansion through group projections. The manuscript's strongest contribution is the combination of Theorems A and C. Its natural calibration is strong L3, but the supplied ladder excludes the relevant L3 specialist journals through saturation. Both selected unsaturated L4 venues are ambitious, particularly the backup. A complete independent proof audit remains outstanding.

### Specific Prior Results Checked Against This Theorem
- Grimmett–Li, §9 and Question 9.1, give the exponential lower-tail definition and the unrestricted question. Duminil-Copin–Hammond pose the nonamenable case in Question 5. https://arxiv.org/pdf/1704.05884v2 and https://arxiv.org/pdf/1205.0401
- Nachmias–Peres prove high-girth ballisticity in Theorem 2 and the high-girth bubble condition in Theorem 4. https://arxiv.org/pdf/1207.1480v2
- Hutchcroft, Lemmas 3.2 and 3.4, supply the susceptibility and coefficient arguments used in §7. https://arxiv.org/pdf/1709.10515v2
- Panagiotis, Theorem 4, gives ballisticity from a polygon growth gap. Grimmett, Theorem 3.3, gives the uniform equivalence. https://arxiv.org/pdf/1908.00127v2 and https://arxiv.org/pdf/2601.01128v1
- Lehner–Lindorfer–Panagiotis, Theorem 1.3, proves ballisticity when the transitive graph itself has infinitely many ends. Its hypothesis does not cover the one-ended examples in §13. https://arxiv.org/pdf/2403.13121
- Pei, Propositions 6.8 and 6.12, concerns site percolation and explicitly identifies the corresponding bond-percolation arguments in reference [15]. The cited results give methodological precedent for §8. https://hexagonmath.org/pdf/2611.00251v1
- [Grimmett–Li, Self-Avoiding Walks and Connective Constants, Question 9.1](https://arxiv.org/pdf/1704.05884v2) establishes the original problem and earlier spectral criteria.
- [Nachmias–Peres, Non-amenable Cayley graphs of high girth have critical probability less than uniqueness probability and mean-field exponents](https://arxiv.org/pdf/1207.1480v2) proves ballisticity and bubble convergence under additional spectral and girth hypotheses.
- [Hutchcroft, Self-avoiding walk on nonunimodular transitive graphs](https://arxiv.org/pdf/1709.10515v2) establishes ballisticity and bubble convergence for nonunimodular actions and supplies the susceptibility estimates used here.
- [Panagiotis, Self-avoiding walks and polygons on hyperbolic graphs, Theorem 4](https://arxiv.org/pdf/1908.00127v2) establishes the polygon-growth-gap implication for ballisticity.
- [Grimmett, On counting polygons in a crystal, Theorem 3.3](https://arxiv.org/pdf/2601.01128v1) establishes the corresponding uniform polygon-growth equivalence.
- [Lehner–Lindorfer–Panagiotis, Self-avoiding walk is ballistic on graphs with more than one end](https://arxiv.org/abs/2403.13121) covers infinitely many ends of the graph itself. The manuscript's tree-quotient criterion also covers one-ended graphs.
- [Pei, Nonuniqueness of site percolation on nonamenable quasi-transitive graphs, Section 6](https://hexagonmath.org/pdf/2611.00251v1) provides a closely related percolation methodology and attributes its bond-percolation antecedent to OpenAI. The weighted SAW reconstruction requires additional arguments.

## 4. Reproducible Computational Verification
All verification scripts are bundled in `./verify/` and were executed by the host in isolation:

| Script | Command | Exit | Key Output |
|---|---|---:|---|
| `audit_a_check.py` | `python3 verify/audit_a_check.py` | `0` | `Infinite-degree padding: {'bridges': 784, 'infinite-degree tops': 1442, 'order-sensitive lifts': 4545} uniform length bound 7 / Exact weight` |
| `audit_a_regressions.py` | `python3 verify/audit_a_regressions.py` | `0` | `Quotient lower series through degree 5: [1, 10, 82, 646, 5068, 39758] / Operator-norm discard: 2500 ordered pairs at lengths (0, 1, 2, 5, 12` |
| `check_audit_b.py` | `python3 verify/check_audit_b.py` | `0` | `Infinite stationary subgroup, lift coefficients: [1, 8, 52, 320, 1952, 11892, 72428] / m=0 L=2 trials=9 kept=6 both_trimmed=0 repeated_inter` |
| `check_joins.py` | `python3 verify/check_joins.py` | `0` | `Vector-weighted visits: 38 inputs, 22 endpoints passed / weighted=False n<=5 r=1 words=70 connectors=81 trials=396900 survivors=47864 both_t` |
| `check_tree.py` | `python3 verify/check_tree.py` | `0` | `Schur bounds, run and clique sums, spectral inequalities and collisions passed / 1700 bridges, 207332 ordered joins, maximum multiplicity 1` |

## 5. Manuscript Build & Cold Referee Summary
- **LaTeX Build**: `pdflatex + bibtex` passed (`main.pdf`: `393,453` bytes, `0` undefined citations, `0` undefined references, `0` severe overfull boxes).
- **Cold Referee (`gpt-6.2-astra`)**: **`MINOR_REVISION`** — The proofs support the critical-bubble equivalence, the stated polynomial lower bound, and both quotient criteria. The marked-interval count in Theorem A accounts for repeated occurrences of the same word, and the tree argument in Theorem C allows repeated visits to a projection fibre. The effective searches in the appendices use the stated hypotheses. The abstract and introduction describe the contribution accurately and leave the universal ballisticity question open. I found no mathematical blocker.
- **Minor Items Flagged Before Journal Submission**:
  - In Lemma 3.2, specify that Δ⁻ᵈPˡ⁻ᵈ(1,1) is the probability that the selected letters spell γ and the remaining letters have product 1. Retention also constrains the individual gaps. The proof uses the displayed probability only as an upper bound.
  - In Proposition 9.1, specify that unimodularity of a transitive subgroup means equality of the paired stabilizer-orbit sizes. This makes the statement precise for subgroups that need not be closed.
  - I could not independently verify the two 2026 preprints. Before sign-off, check Theorem 3.3 in Grimmett, Propositions 6.8 and 6.12 in Pei, and the title and authorship of Pei’s reference [15]. These citations concern prior work and attribution. The manuscript supplies its own proofs of the results under review.

## 6. 20-Minute Human Expert Reading Map
1. Lemmas 3.1 and 3.2. Fix an output word and one marked interval. Its offset and length determine the surviving prefix and suffix. For fixed random path and retained indices, the two deleted words then determine both inputs. Summing over offsets counts identical inserted words at distinct positions.
2. Lemmas 2.2 and 2.3 and Theorem A. Check that the operator lower bound uses t = 1−2/N while the bubble upper bounds use t′ = 1−1/N. The strict inequality b_* < b absorbs the powers of log N and gives the claimed exponent without a logarithmic loss.
3. Theorem B. At z < s, distinct quotient vertices put the stationary runs in distinct fibres. The resulting lower bound gives sF_Y(s) ≤ 1/μ_{H,w} on taking the limit, which is exactly the estimate needed for the operator-norm series.
4. Lemmas 7.1 and 7.2 and Proposition 7.3. Rebase at the actual start of each remaining bridge before counting deviations. For a fixed row x, reversing and translating a bridge retains the endpoint y⁻¹x, which determines y and justifies the row bound.
5. Lemma 8.1, Proposition 8.2, and Theorem C. In the infinite-degree case, finite edge stabilizers bound the length needed to reach a missing direction. In the subsequent cut, both new walks share a prefix of at most m steps. Removing that prefix recovers the bridge, and at least one new walk carries half the original tree displacement.

---
_AI Assistance Transparency: This manuscript and verification dossier were developed with OpenAI Codex (`gpt-6.3-astra` / `gpt-6.2-astra`) under an isolated dual-model cold-audit pipeline. All artifacts are published openly for independent community inspection._

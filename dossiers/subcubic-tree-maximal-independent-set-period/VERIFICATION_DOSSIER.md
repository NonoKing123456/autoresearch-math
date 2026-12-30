# Verification & Adversarial Audit Dossier
## `subcubic-tree-maximal-independent-set-period`

> **Verification Status**: Automated Dual-Model Cold Audit (`gpt-6.2-astra` + `gpt-6.3-astra`) + Host LaTeX Build + Cold Referee (`ACCEPT`) — **Pending Final Human Mathematician Sign-Off**.
> **Target Calibration**: **L1 (Discrete Applied Mathematics)** · Backup: **L1 (Graphs and Combinatorics)** · Desk-Reject Risk: `MEDIUM`

---

## 1. Main Theorem & Scope Integrity
- **Scope Narrowed from Motivating Problem**: `NO`
- **Proved Theorem**: For every sufficiently large integer k, among subcubic trees on 96k+2302 vertices, L_k(I,I) uniquely maximizes the number of maximal independent sets, and L_{k+3}(I,J) uniquely attains the second-largest value, up to isomorphism.
- **Explicitly Remaining Open**: None for the stated theorem. The smallest valid threshold k remains undetermined.
- **Scope Audit Note**: The final theorem exactly matches the original problem, including the order progression, degree restriction, eventual quantifier, both extremal configurations and uniqueness up to isomorphism. The unknown smallest threshold is outside the requested scope. The supplied proof ends mid-sentence and the local appendix was inaccessible, but independent rational computations verified all 377 required strict transitions and the stated numerical bounds.

## 2. Adversarial Stress-Test Record (What Tried to Break This Proof)
### Caught & Resolved During Pipeline Review
- `2026-12-29T14:39:49Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`

### Independent Cold-Review Clearances
- **[Cold Audit A (gpt-6.2-astra, Adversarial + Code)] Verdict: PASS**: The proof establishes both uniqueness claims for every sufficiently large k. The path substitution forces a strict loss in each block lacking an E-run. The end comparison is uniform over all branches, so h can be fixed before k grows. The strict product bound then excludes every end pair except I,I and I,J up to extension, and the vertex count fixes the path length in each case. Both checkers passed. The new verify/audit_a_check.py independently certified all 377 strict transitions using 51 supporting planes, checked the counting formulas on 398 rooted shapes and 3,200 edge cuts, and bounded the error in (6) by 10^-8 for every h ≥ 64. It also confirmed the exceptional ranking at k = 0.
- **[Cold Audit B (gpt-6.3-astra, Independent Math + Novelty)] Verdict: PASS**: The proof is rigorous and establishes both uniqueness claims. Independent exact-integer recomputation reproduced all 377 domination tests, the stated first-success counts, the spectral-root enclosure, the functional bounds, and the small-order comparison signs. The branch induction, repeated path substitution, uniform convergence, and final exclusion argument are valid. The literature search found related extremal results and methodological precedents, but no existing theorem implying this classification. The strict loss certificate and structural classification constitute a substantial original contribution.

## 3. Novelty Boundary & Prior-Work Comparison
Fresh searches found no prior proof of the stated theorem. The closest precedent is [Oyewumi, Roux and Wagner (2026)](https://doi.org/10.1016/j.disc.2025.114911), which characterizes the two largest counts for binary trees whose internal vertices all have degree three. Allowing degree-two vertices changes the extremal problem substantially. [Rosenfeld](https://arxiv.org/abs/2004.06508) establishes the broader bilinear growth-rate methodology, so the manuscript's distinctive contribution is the strict finite certificate and its conversion into exact eventual uniqueness. Four recent Discrete Applied Mathematics benchmarks support the primary choice. [Gu et al. (2026)](https://doi.org/10.1016/j.dam.2025.12.057) maximize the same statistic across three graph families with prescribed matching number. [Tian and Tu (2025)](https://doi.org/10.1016/j.dam.2025.02.027) establish lower bounds for the same statistic under independence-number constraints. [Zhang and Xu (2026)](https://doi.org/10.1016/j.dam.2026.06.011) characterize extremal trees for maximum dissociation-set counts. [Sui and Li (2025)](https://doi.org/10.1016/j.dam.2025.08.016) characterize extremal trees for average maximal-matching size under order and diameter constraints. In Graphs and Combinatorics, [Murakami (2024)](https://doi.org/10.1007/s00373-024-02812-6) proves a broader conjecture for a degree-restricted tree class. The present proof is technically competitive with these papers, although its restriction to one residue class modulo 96 limits its general significance. L1 is a defensible calibration. The primary editorial risk is insufficient motivation for this particular progression.

### Specific Prior Results Checked Against This Theorem
- Wilf (1986) determines the maximum over unrestricted trees. https://doi.org/10.1137/0607015
- Taletskii and Malyshev (2022) fix the number of leaves and explicitly identify the degree-restricted classification as open at publication. https://doi.org/10.1016/j.dam.2022.03.012
- Oyewumi, Roux and Wagner (2026) classify the first two counts when every internal vertex has degree three. The proposed extremizers here contain degree-two vertices. https://doi.org/10.1016/j.disc.2025.114911
- Oyewumi, Roux and Wagner, [Binary trees with extremal number of maximal independent sets](https://doi.org/10.1016/j.disc.2025.114911), Discrete Mathematics 349 (2026), 114911. Determines both leading configurations under the stricter requirement that every internal vertex have degree three. The proposed extremizers contain degree-two vertices.
- [Trees with the second largest number of maximal independent sets](https://doi.org/10.1016/j.disc.2009.02.007), Discrete Mathematics 309 (2009), 4469–4474. Treats unrestricted trees and forests.
- Rosenfeld, [The growth rate over trees of any family of set defined by a monadic second order formula is semi-computable](https://arxiv.org/abs/2004.06508). Provides methodological precedent for bilinear-system growth bounds, without deriving this structural classification.
- Mohr and Rautenbach, [On the maximum number of maximum independent sets](https://arxiv.org/abs/1805.02519). Studies maximum-cardinality independent sets in subcubic trees, a different counting parameter.

## 4. Reproducible Computational Verification
All verification scripts are bundled in `./verify/` and were executed by the host in isolation:

| Script | Command | Exit | Key Output |
|---|---|---:|---|
| `audit_a_check.py` | `python3 verify/audit_a_check.py` | `0` | `Subset enumeration: 398 rooted shapes, 3200 edge cuts / Strict transitions: [22, 355], using 51 exact supporting planes / Dyadic root bracke` |
| `check_main.py` | `python3 verify/check_main.py` | `0` | `Weights: [2, 3, 6, 7, 8, 12, 16, 17, 18, 26, 32, 36, 48, 80, 96, 128, 192, 208, 288, 576, 608, 864, 1152, 1248, 1344, 960, 1056] / Root brac` |

## 5. Manuscript Build & Cold Referee Summary
- **LaTeX Build**: `pdflatex + bibtex` passed (`main.pdf`: `271,265` bytes, `0` undefined citations, `0` undefined references, `0` severe overfull boxes).
- **Cold Referee (`gpt-6.2-astra`)**: **`ACCEPT`** — The proof establishes both rankings and uniqueness up to isomorphism for all sufficiently large k. I independently verified all 377 inclusions in Lemma 2 with exact integer arithmetic, its functional bounds, and the sign table in Proposition 8. The growth claim in Corollary 7 covers every residue class. The manuscript leaves the exact threshold open, uses appropriate scholarly language, and explicitly discloses AI assistance.
- **Minor Items Flagged Before Journal Submission**:
  - The supplied excerpt ends midway through the appendix. I verified Lemma 2 directly from the branch table and integer enclosures. The remainder of the printed verifier still needs a source-level check at sign-off.
  - The citations appear consistent with their uses in the text. I did not independently verify the DOI metadata against publisher records.

## 6. 20-Minute Human Expert Reading Map
1. Lemma 2. Check the 26 nonempty table tuples and the two additional exceptions. The other 377 outputs lie in K_θ. The largest P-value for indices 0 through 20 occurs at index 19 and is below 0.999973777.
2. Lemmas 3 and 4. In the domination argument, each fixed operand is a branch vector or a nonnegative sum of branch vectors. In the classification, every exceptional tuple involving an index at least 21 pairs it with index 14, exactly the operation R.
3. Lemma 5. After 1152 path steps, each substituted output is larger than I. Its path child is too large to be E, and the undecorated final vertex excludes E as the other child. This gives the factor θ for every generator and makes the loss repeatable.
4. Lemma 6 and Theorem 1. Uniformity over both ends permits h to be fixed before k. The strict inequality P(z(X))P(z(Y)) > θ then forces two extension ends, and β² < θ excludes the J,J pair. Absorbing the extensions into the path forces lengths k and k+3.

---
_AI Assistance Transparency: This manuscript and verification dossier were developed with OpenAI Codex (`gpt-6.3-astra` / `gpt-6.2-astra`) under an isolated dual-model cold-audit pipeline. All artifacts are published openly for independent community inspection._

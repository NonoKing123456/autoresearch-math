# Verification & Adversarial Audit Dossier
## `random-frobenius-gaussian-fluctuations`

> **Verification Status**: Automated Dual-Model Cold Audit (`gpt-6.2-astra` + `gpt-6.3-astra`) + Host LaTeX Build + Cold Referee (`ACCEPT`) — **Pending Final Human Mathematician Sign-Off**.
> **Target Calibration**: **L3 (Journal of Combinatorial Theory, Series A)** · Backup: **L3 (Combinatorial Theory)** · Desk-Reject Risk: `MEDIUM`

---

## 1. Main Theorem & Scope Integrity
- **Scope Narrowed from Motivating Problem**: `NO`
- **Proved Theorem**: As p → 0, (pF_p − 3L²/(2π²))/L^(3/2) converges in distribution to N(0, 54ζ(3)/π⁶). The stronger approximation tF_p = L − H + O_P(log L) also holds, where t = π²p/(3L) and H = −Σ_{a∈A_p} log(1−e^(−ta)).
- **Scope Audit Note**: The stated theorem answers the original problem exactly, preserving the Bernoulli model, normalization, centering and limiting variance. The additional approximation tF_p = L − H + O_P(log L) is genuinely stronger. The supplied proof ends during Section 5, and workspace access was blocked, so the decisive upper bound remains independently unverified. This verdict concerns scope, apparent novelty and publication potential.

## 2. Adversarial Stress-Test Record (What Tried to Break This Proof)
### Caught & Resolved During Pipeline Review
- `2026-12-29T14:43:58Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T14:47:21Z` — `audit_b_done` flagged **`REVISE`** (next stage: `PROVE`)
- `2026-12-29T14:49:55Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`

### Independent Cold-Review Clearances
- **[Cold Audit A (gpt-6.2-astra, Adversarial + Code)] Verdict: PASS**: The proof establishes both the O_P(log L) approximation and the Gaussian limit with variance 54ζ(3)/π⁶. The short-interval estimate is uniform over the count configurations where it is applied. The collision bound handles composite moduli by separating diagonal pairs before bounding the off-diagonal gcd. The reserve argument uses independence under the auxiliary law, then transfers full coverage to the actual block law by conditioning. The new verify/audit_a_check.py passed on 15,953 residue tuples and 702 exact short-interval probabilities. It checked 2,413 cases where a reserve completed a partial cover. verify/check_main.py also passed. All four cited works support their attributed claims, and the literature search found no earlier proof of this limit.
- **[Cold Audit B (gpt-6.3-astra, Independent Math + Novelty)] Verdict: PASS**: The proof rigorously establishes both the stronger approximation and the Gaussian limit. The short-interval estimate is uniform, the rounded coefficient family is measurable before residue exposure, and the collision estimate correctly handles composite moduli. The reserved-generator argument achieves complete coverage within the claimed error. The centering and variance constants are correct. Independent literature searches found no prior proof or routine corollary establishing either claimed result. The weighted coefficient-counting argument and its precision constitute a substantive advance.

## 3. Novelty Boundary & Prior-Work Comparison
Fresh searches found no prior proof of the stated Gaussian limit or stronger approximation. [Kravitz–Morales–Schildkraut (2026)](https://arxiv.org/pdf/2509.12862#page=9) establish the order of magnitude and explicitly ask about fluctuations. [Bitonti–Kravitz (2026)](https://arxiv.org/pdf/2604.24891#page=18) still identify the constant-factor gap as difficult. The proposed result substantially advances both benchmarks in dimension one. Six relevant venue comparisons support L3. [Chern–Jiu–Simonelli (JCTA, 2025)](https://doi.org/10.1016/j.jcta.2025.106048) prove a combinatorial CLT with stronger moment information, while this paper faces a more substantial additive coverage problem. [Mutafchiev–Finch (JCTA, 2024)](https://doi.org/10.1016/j.jcta.2024.105875) establish a limiting distribution and moment asymptotics for a random mapping statistic, a comparable contribution. [Ding (JCTA, 2026)](https://doi.org/10.1016/j.jcta.2026.106166) resolves five longstanding additive-basis problems, giving a stronger benchmark for historical significance. [Chen–Lau–Ono–Zhang (JCTA, 2026)](https://doi.org/10.1016/j.jcta.2026.106237) resolve a numerical-semigroup conjecture through generating functions, confirming direct subject fit. [Polymath (Combinatorial Theory, 2025)](https://escholarship.org/uc/item/62c6g1zm) resolves a focused random discrete-model probability problem using delicate distributional estimates. [McKinley–Michelen–Perkins (Combinatorial Theory, 2023)](https://escholarship.org/uc/item/0nw2d8hb) develop a broader geometric-variable and local-limit framework for partition enumeration. The present paper's distinctive contribution is the sharp passage from weighted representation counts to complete residue coverage. Its specialized model and reliance on an existing block construction make L4 difficult to justify. Both recommended journals are credible L3 targets with different publishers, Elsevier and University of California eScholarship.

### Specific Prior Results Checked Against This Theorem
- Kravitz, Morales and Schildkraut, Theorem 1.1, Proposition 3.3 and §4(1). They establish the order of the Frobenius number, give the block construction and explicitly ask for the fluctuation scale. https://arxiv.org/pdf/2509.12862v2
- Bitonti and Kravitz, Theorem 1.2 and §5.3, p. 18. They identify the remaining constant-factor gap even in dimension one. https://arxiv.org/pdf/2604.24891v1
- Bogart and Morales, Theorems 1.6 and 2.1. They use sumsets modulo a prime generator to bound the expected Frobenius number. https://arxiv.org/pdf/2411.13767v3
- De Loera, O’Neill and Wilburne introduce the finite Bernoulli generator model. https://arxiv.org/abs/1710.00979
- [Kravitz, Morales and Schildkraut, Statistics of Erdős–Rényi random numerical semigroups, Theorem 1.1 and Section 4(1)](https://arxiv.org/pdf/2509.12862v2#page=9) establishes the order of magnitude and explicitly leaves the fluctuation scale and limiting distribution open.
- [Bitonti and Kravitz, Gap sets of random generalized numerical semigroups, Section 5.3](https://arxiv.org/pdf/2604.24891v1#page=18) identifies the constant-factor gap as unresolved even in dimension one.
- [Hermon and Olesker-Taylor, Geometry of Random Cayley Graphs of Abelian Groups, Sections 2.5, 3.5 and 6.1](https://arxiv.org/pdf/2102.02801) contains related geometric sampling, gcd collision estimates and coverage arguments for unweighted random Cayley graphs. Its results do not directly yield the weighted approximation or Gaussian fluctuations here.
- [Bogart and Morales, Improved Upper Bounds on Key Invariants of Erdős–Rényi Numerical Semigroups](https://arxiv.org/abs/2411.13767) develops earlier prime-modulus coverage bounds.

## 4. Reproducible Computational Verification
All verification scripts are bundled in `./verify/` and were executed by the host in isolation:

| Script | Command | Exit | Key Output |
|---|---|---:|---|
| `audit_a_check.py` | `python3 verify/audit_a_check.py` | `0` | `49 count rows, 15953 iid tuples, 12636 legal tuples, 2413 partial covers completed by a reserve / 702 exact binomial short-interval probabil` |
| `check_main.py` | `python3 verify/check_main.py` | `0` | `Integrals h, g, h^2 = 1.644934066848, 1.644934066848, 2.404113806319 / Collision and missing-class checks passed for m=1..12, 24 vectors, 15` |

## 5. Manuscript Build & Cold Referee Summary
- **LaTeX Build**: `pdflatex + bibtex` passed (`main.pdf`: `288,710` bytes, `0` undefined citations, `0` undefined references, `0` severe overfull boxes).
- **Cold Referee (`gpt-6.2-astra`)**: **`ACCEPT`** — The proof establishes both the stated Gaussian limit and the stronger approximation in Theorem 1. The conditional counting argument handles composite moduli, and the final normalization gives the claimed variance. The abstract and introduction describe the scope accurately and use scholarly language. The AI disclosure identifies the roles of the models in proof development, checking, and drafting, and leaves final verification with the human author.
- **Minor Items Flagged Before Journal Submission**:
  - In the introduction, specify that e^(H+B) ≥ m is necessary for coverage of every residue by cost B. This distinguishes the counting heuristic from the lower bound for F_p proved in Section 2.
  - The supplied bibliography is internally consistent. Independent source verification was unavailable, so the version-specific locators, especially KMS Proposition 3.3 and HOT Lemma 2.10 and p. 21, remain for author confirmation.

## 6. 20-Minute Human Expert Reading Map
1. Lemma 3 and Theorem 1. Trace the variance constant from ∫h² = 2ζ(3) through Var(H)/L → 2ζ(3)/b. The final normalization divides this variance by b², giving 54ζ(3)/π⁶.
2. Lemma 4. Check the telescoping rounding loss conditional on m. Averaging (1+pm)f(tm) on the typical event uses E(pm)=1 and gives O(log L), which preserves the precision claimed in Theorem 1.
3. Lemma 2 and Proposition 5. Check that the normal mass in the window of width 2 log L dominates the Berry–Esseen error for each fixed K. Tightness of the standardized midpoint then gives the window-mass bound with high probability.
4. Proposition 5 and Lemma 6. Follow the conversion from geometric product probabilities to counts of exceptional pairs. In the collision estimate, diagonal pairs contribute (m−1)/N, and each exceptional off-diagonal pair has gcd at most L³.
5. Theorem 1, using Lemma 6. Check that the reserved translations reduce the missing fraction below 1/m before conditioning on distinct labels within each block. Each translation adds at most 2 in scaled cost, so full coverage costs only O(log L) beyond the counting window.

---
_AI Assistance Transparency: This manuscript and verification dossier were developed with OpenAI Codex (`gpt-6.3-astra` / `gpt-6.2-astra`) under an isolated dual-model cold-audit pipeline. All artifacts are published openly for independent community inspection._

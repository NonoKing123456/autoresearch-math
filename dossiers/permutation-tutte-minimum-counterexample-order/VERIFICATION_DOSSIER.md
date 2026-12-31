# Verification & Adversarial Audit Dossier
## `permutation-tutte-minimum-counterexample-order`

> **Verification Status**: Automated Dual-Model Cold Audit (`gpt-6.2-astra` + `gpt-6.3-astra`) + Host LaTeX Build + Cold Referee (`ACCEPT`) — **Pending Final Human Mathematician Sign-Off**.
> **Target Calibration**: **L2 (European Journal of Combinatorics)** · Backup: **L2 (Journal of Graph Theory)** · Desk-Reject Risk: `MEDIUM`

---

## 1. Main Theorem & Scope Integrity
- **Scope Narrowed from Motivating Problem**: `NO`
- **Proved Theorem**: For finite simple bipartite graphs with minimum degree at least d, the minimum counterexample order satisfies N(d)=4d⁴(4 log d+log log d+log(8π)+o(1)) as d tends to infinity, with natural logarithms.
- **Explicitly Remaining Open**: None.
- **Scope Audit Note**: The theorem resolves the original problem in full, including the coefficient of log log d, the constant log(8π), and the additive o(d⁴) error. The lower bound covers all admissible bipartite graphs. The special construction is used only for the upper bound. No substantive proof gap was identified.

## 2. Adversarial Stress-Test Record (What Tried to Break This Proof)
### Caught & Resolved During Pipeline Review
- `2026-12-29T14:19:25Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T14:22:25Z` — `audit_b_done` flagged **`REVISE`** (next stage: `PROVE`)
- `2026-12-29T14:24:57Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T14:28:04Z` — `audit_a_done` flagged **`REVISE`** (next stage: `PARKED`)
- `2026-12-31T06:33:16Z` — `prove` R2 returned **`PROVED`** -> `AUDIT`

### Independent Cold-Review Clearances
- **[Cold Audit A (gpt-6.2-astra, Adversarial + Code)] Verdict: PASS**: The proof establishes the claimed asymptotic. In (2), fixing the maximizer removes the peak gains of its neighbors, and the incidence count in (7) bounds the total loss uniformly. The symmetric integration in (8) handles either sign of M−nu* and yields the prefactor πn/2. For every fixed ε>0, the resulting lower bound at L_d−ε tends to e^ε, while the upper bound for Chen’s construction at L_d+ε tends to e^(−ε). These strict margins give the claimed o(1) precision, including integer rounding. The new verify/audit_a_check.py passed exact checks of (1) and (2) for every cutoff on 342 graph cases, exact comparisons with (9) on seven attached cores, and finite Gaussian sign checks. The existing check_main.py also passed.
- **[Cold Audit B (gpt-6.3-astra, Independent Math + Novelty)] Verdict: PASS**: The proof is rigorous and establishes the claimed sharp asymptotic, including the log log d term and the constant log(8π). Both applications of positive association, the conditioning on the maximizer, the incidence estimate, the uniform error bounds, and the Gaussian normalization check out. The matching construction correctly refines Chen's upper bound. Independent literature searches found no earlier proof or routine corollary establishing the stated asymptotic. The principal novel contribution is the universal lower bound recovering the Gaussian prefactor through maximizer conditioning and incidence averaging.

## 3. Novelty Boundary & Prior-Work Comparison
Fresh searches found no existing proof of this asymptotic. [Chen](https://hexagonmath.org/pdf/2610.00433v1) establishes existence at every minimum degree. His equations (8) and (11) already contain much of the upper-bound analysis, so the principal novelty is the universal lower bound recovering the Gaussian prefactor. [Li–Ge–Ma](https://arxiv.org/pdf/2612.43643v1) determine a different universal evaluation threshold. Five published benchmarks support L2 calibration. (1) [Permutation Tutte polynomial](https://www.sciencedirect.com/science/article/pii/S019566982400088X), EJC 2024, introduces a substantially broader framework. (2) [Around the Merino–Welsh conjecture](https://www.sciencedirect.com/science/article/pii/S0195669826000703), EJC 2026, has broader matroid consequences and supplies the underlying cutoff inequality. (3) [Sharp Exponents for Bipartite Erdős–Rado Numbers](https://doi.org/10.1002/jgt.70016), JGT 2026, resolves an asymptotic growth-rate question with comparable focus. (4) [Minimum degree stability of C₂ₖ₊₁-free graphs](https://doi.org/10.1002/jgt.23086), JGT 2024, establishes a sharp structural threshold of comparable extremal character. (5) [MaxCut in Graphs With Sparse Neighborhoods](https://doi.org/10.1002/jgt.70018), JGT 2026, develops more broadly applicable degree-sensitive bounds. The manuscript's unusually precise asymptotic compensates for its narrower audience. Both recommended journals are saturated, but the supplied ladder contains no credible unsaturated specialist alternative. These are explicit exceptions to the avoidance preference, with distinct publishers Elsevier and Wiley.

### Specific Prior Results Checked Against This Theorem
- Beke, Csáji, Csikvári and Pituk, Definition 1.1, gives the permutation normalization used in the proof. https://arxiv.org/pdf/2311.01936
- Csikvári, Theorem 4.1 and Corollary 4.5, give the fixed-cutoff bound. Lemma 6.1 implies the cited Ω(d⁴) obstruction, and Conjecture 7.3 has the stated minimum-degree hypothesis. https://arxiv.org/pdf/2502.19196v2
- Chen, Definition 2.1 and Lemmas 2.2 and 3.1, give the graph family, its order, and the core-maximum integral. The explicit threshold in Theorem 1.1 gives the stated O(d⁶) upper bound. https://hexagonmath.org/pdf/2610.00433v1
- Li, Ge and Ma, Theorem 1.4, determines the universal threshold in x. Section 5 discusses Chen’s prescribed-degree examples. Neither result determines the minimum counterexample order at x=2. https://arxiv.org/pdf/2612.43643v1
- [Beke, Csáji, Csikvári and Pituk, Permutation Tutte polynomial (2024)](https://arxiv.org/pdf/2311.01936) introduces the polynomial and its probabilistic interpretation.
- [Csikvári, Around the Merino–Welsh conjecture (2026)](https://arxiv.org/pdf/2502.19196v2) provides the fixed-cutoff inequality and the Ω(d⁴) order bound through Corollary 4.5 and Lemma 6.1.
- [Chen, Highly connected counterexamples to the permutation Tutte inequality (2026)](https://hexagonmath.org/pdf/2610.00433v1) provides the construction, maximum-label conditioning, and an explicit O(d⁶) sufficient order.
- [Li, Ge and Ma, The exact threshold for the multiplicative permutation Tutte inequality (2026)](https://arxiv.org/pdf/2612.43643v1) determines the universal evaluation threshold and discusses Chen's examples without resolving the minimum-order asymptotic.

## 4. Reproducible Computational Verification
All verification scripts are bundled in `./verify/` and were executed by the host in isolation:

| Script | Command | Exit | Key Output |
|---|---|---:|---|
| `audit_a_check.py` | `python3 verify/audit_a_check.py` | `0` | `Exact all-cutoff and specified-maximum certificates on 342 graphs. / Exact rational comparison with (9) passed for seven attached cores. / F` |
| `check_main.py` | `python3 verify/check_main.py` | `0` | `Exact checks passed for 327 ordered labelled bipartite graphs. / Sampled degree inequalities passed. Largest scaled shortfall 2.124581. / d,` |

## 5. Manuscript Build & Cold Referee Summary
- **LaTeX Build**: `pdflatex + bibtex` passed (`main.pdf`: `279,254` bytes, `0` undefined citations, `0` undefined references, `0` severe overfull boxes).
- **Cold Referee (`gpt-6.2-astra`)**: **`ACCEPT`** — Theorem 1 proves the stated asymptotic, including the additive constant log(8π). Proposition 5 gives the lower bound uniformly over all candidate counterexamples, and Lemma 6 supplies a matching construction. Both estimates retain the Gaussian factor πn/2 needed to determine the constant. The abstract and introduction accurately describe the result and distinguish Chen’s construction from the new estimate of its order.
- **Minor Items Flagged Before Journal Submission**:
  - Bibliographic records corroborate all four cited works. I could not independently verify every pinpoint citation against the source PDFs. The main proof is self-contained.

## 6. 20-Minute Human Expert Reading Map
1. Lemma 2. In the specified-maximum case, removing the maximizer’s neighbours from R ensures that every retained vertex below the cutoff has peak probability 1/(k+1). After reweighting, the membership indicators remain independent, which justifies the second application of positive association.
2. Lemmas 3 and 4. Check the split at degree 4d. Only the M vertices below this threshold incur the error 32/d³ in the linear bound. The estimate M = O(n/d²) makes their total error O((log d)/d) at the orders used in Proposition 5.
3. Proposition 5. The incidence sum charges each retained vertex z at most k_z/(k_z+1), giving the factor |W|−|T| after averaging. Pairing opposite offsets from u* removes the linear term in the Gaussian lower bound. Squaring the integral contributes 2π/n, which combines with the part-size factor to give πn/2.
4. Lemma 6 and Theorem 1. Conditional on the core maximum and its location, disjoint attachment neighbourhoods justify the product bound. With m = 2d²ℓ and y = ℓ/d², the squared bound is (1+o(1))2πd⁴y exp(−y). Substituting y = L_d+ε+O(d⁻²) gives the strict limit exp(−ε)<1, and rounding changes the scaled order by o(1).

---
_AI Assistance Transparency: This manuscript and verification dossier were developed with OpenAI Codex (`gpt-6.3-astra` / `gpt-6.2-astra`) under an isolated dual-model cold-audit pipeline. All artifacts are published openly for independent community inspection._

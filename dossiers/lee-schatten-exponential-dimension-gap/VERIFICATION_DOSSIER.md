# Verification & Adversarial Audit Dossier
## `lee-schatten-exponential-dimension-gap`

> **Verification Status**: Automated Dual-Model Cold Audit (`gpt-6.2-astra` + `gpt-6.3-astra`) + Host LaTeX Build + Cold Referee (`ACCEPT`) — **Pending Final Human Mathematician Sign-Off**.
> **Target Calibration**: **L2 (Linear Algebra and its Applications)** · Backup: **L1 (Linear and Multilinear Algebra)** · Desk-Reject Risk: `MEDIUM`

---

## 1. Main Theorem & Scope Integrity
- **Scope Narrowed from Motivating Problem**: `NO`
- **Proved Theorem**: The proposed limit is correct. As p approaches 2 from below, C_p(3)−C_p(2) = ([r(r+1)]²/[8D(r²+1)(D²r²−r)] + o(1)) x_p^(−2q), with leading coefficient approximately 0.24495321960806.
- **Scope Audit Note**: The theorem resolves the original problem exactly, including the exponential scale, sharp coefficient and complex-matrix supremum. The additional logarithmic asymptotic follows immediately. No broader dimension-independent result is claimed.

## 2. Adversarial Stress-Test Record (What Tried to Break This Proof)
### Caught & Resolved During Pipeline Review
- `2026-12-29T14:51:08Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T14:53:21Z` — `audit_b_done` flagged **`REVISE`** (next stage: `AUDIT`)
- `2026-12-29T14:56:46Z` — `audit_a_done` flagged **`REVISE`** (next stage: `PROVE`)
- `2026-12-29T15:01:05Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T15:04:03Z` — `audit_a_done` flagged **`REVISE`** (next stage: `AUDIT`)
- `2026-12-31T06:53:34Z` — `prove` R2 returned **`PROVED`** -> `AUDIT`

### Independent Cold-Review Clearances
- **[Cold Audit A (gpt-6.2-astra, Adversarial + Code)] Verdict: PASS**: The proof establishes the proposed limit, 0.24495321960806185. The scalar deficit forces y/Y_p(x) → 1 for every sequence of reduced maximizers, which justifies the subsequent t⁴ expansion. The upper bound covers all complex phases and retains the hᵖ cost. The explicit trial attains the same coefficient with error o(t⁴). All three verification scripts passed. The new verify/audit_a_check.py tests simultaneous perturbations of x and y whose losses compete at order t⁴, as well as complex phases and boundary directions. At p = 1.999 the trial gave a scaled gain of 0.244596188953753.
- **[Cold Audit B (gpt-6.3-astra, Independent Math + Novelty)] Verdict: PASS**: The proof is rigorous. The rank reduction, Frobenius equality classification, uniform perturbation estimates, exponential localization, and matching upper and lower bounds all check out. The treatment of vanishing singular values and complex phases is valid. Independent evaluation confirms the coefficient 0.24495321960806174. The literature search found direct precedents for the two-dimensional formula and strict dimension growth, but no proof of the sharp asymptotic. The localization and matching upper bound constitute a genuinely nontrivial contribution.

## 3. Novelty Boundary & Prior-Work Comparison
Fresh searches found no prior proof of the stated asymptotic. The [November Evidence Press report](https://evidencepress.org/releases/schatten-sum-of-moduli-constants/) establishes the two-dimensional benchmark. The [December report](https://evidencepress.org/releases/schatten-strict-dimension-growth/) establishes strict growth. [Schubr, December 2026](https://research.luminaryoddities.org/LO-2026-0378), an omitted precedent that should be cited, independently constructs the rank-two improvement but explicitly leaves endpoint control unresolved. The matching upper bound and exact coefficient appear genuinely new. Five published benchmarks support specialist L2 calibration. [Tang and Zhang, LAA 731 (2026)](https://doi.org/10.1016/j.laa.2025.11.015) establish a broader sharp Frobenius theorem. [Zhang, LAA 725 (2025)](https://doi.org/10.1016/j.laa.2025.07.017) gives an elementary alternative endpoint proof, which this manuscript exceeds in novelty and technical difficulty. [Bourin and Lee, LAA 749 (2026)](https://doi.org/10.1016/j.laa.2026.06.033) develop broader operator and eigenvalue refinements for symmetric moduli. [Kaushik, Kittaneh and Kumar, LAA 740 (2026)](https://doi.org/10.1016/j.laa.2026.03.013) provide general commutator inequalities, whereas this manuscript has narrower scope and stronger asymptotic precision. [Dumitru and Franco, LMA 73 (2025)](https://doi.org/10.1080/03081087.2024.2379397) refine Schatten norm inequalities for matrix means, supporting L1 as a credible fallback. The fixed dimensions and dependence on recent constructions limit the case for L3. Both recommended journals are saturated exceptions because the supplied ladder contains no comparably suitable unsaturated pure matrix-analysis journals. Their publishers are Elsevier and Taylor & Francis respectively.

### Specific Prior Results Checked Against This Theorem
- Bourin and Zhang, Problem 5.9, states the dimension-dependent problem and records the Frobenius constant. https://arxiv.org/pdf/2610.30538#page=17
- T. Zhang, Operator symmetric moduli and sharp triangle inequalities, gives the sharp Frobenius endpoint. https://doi.org/10.1112/jlms.70672
- Aphonic Drift, November 2026, Theorem 2.1 and Lemma 3.1, gives the two-dimensional formula and scalar uniqueness. https://doi.org/10.5281/zenodo.24237738
- Aphonic Drift, December 2026, Theorem 1 and Proposition 4, gives strict dimension growth and the perturbation used for the lower bound. Its increment estimate is one-sided. https://doi.org/10.5281/zenodo.24732498
- Scott Schubr, edition 3, proves strict higher-rank improvement and expressly leaves endpoint gaps outside the theorem. None of the checked sources gives the matching endpoint coefficient. https://doi.org/10.5281/zenodo.25645515
- [Bourin and Zhang, Matrix Triangle Inequalities: Past, Present, and Future, Problem 5.9](https://arxiv.org/pdf/2610.30538#page=17) formulates the dimension-dependent problem and records the Frobenius endpoint.
- [Evidence Press, Sharp constants for sums of matrix moduli when 1<p<2, November 2026](https://evidencepress.org/releases/schatten-sum-of-moduli-constants/) establishes the two-dimensional formula and scalar uniqueness.
- [Evidence Press, Lee's Schatten-norm constant grows strictly with the dimension when 1<p<2, December 2026](https://evidencepress.org/releases/schatten-strict-dimension-growth/) establishes strict growth and a perturbative lower bound. Its first-order increment inequality does not establish the sharp coefficient or the matching upper bound.

## 4. Reproducible Computational Verification
All verification scripts are bundled in `./verify/` and were executed by the host in isolation:

| Script | Command | Exit | Key Output |
|---|---|---:|---|
| `audit_a_check.py` | `python3 verify/audit_a_check.py` | `0` | `p=1.975  trial=0.235870744154542  max scaled model error=0.02308944 / p=1.99  trial=0.241359684016947  max scaled model error=0.009174371 / ` |
| `check_complex.py` | `python3 verify/check_complex.py` | `0` | `Passed 2000 complex test cases including y=0, h=0 and delta=0,1.` |
| `check_main.py` | `python3 verify/check_main.py` | `0` | `p  x_p  trial_gain/t^4  limit  max_sampled_excess_over_limit_model / 1.90 2.62234608920 0.206499548347 0.244953219608 0.0610517531757 / 1.95` |

## 5. Manuscript Build & Cold Referee Summary
- **LaTeX Build**: `pdflatex + bibtex` passed (`main.pdf`: `263,562` bytes, `0` undefined citations, `0` undefined references, `0` severe overfull boxes).
- **Cold Referee (`gpt-6.2-astra`)**: **`ACCEPT`** — Theorem 1.1 proves the proposed limit. The upper bound covers complex maximizing pairs, and the explicit real perturbation attains the same coefficient, which evaluates to 0.24495321960806174. Corollary 1.2 correctly accounts for the motion of the scalar maximizer and gives the additional factor r^(−√2). The abstract and introduction accurately describe the scope and use appropriate scholarly language.
- **Minor Items Flagged Before Journal Submission**:
  - The proof is self-contained. I could check the internal use of the citations, but could not independently verify the external bibliographic records. At sign-off, confirm in particular the theorem and proposition numbers cited from the two versioned Evidence Press reports.

## 6. 20-Minute Human Expert Reading Map
1. Lemmas 2.1 and 3.1. Fixing H makes the numerator convex in the splitting parameter and preserves the denominator. At the Frobenius endpoint, equality forces |A| to have an eigenvalue equal to its Frobenius norm, which makes the deleted singular value vanish in the limit.
2. Lemma 4.1. The identity z*NH⁻¹v = 0 bounds the linear term by C hδy^(p−1). The negative hδ² and h^p terms then give δ = O(y^(p−1)), h = O(y²), and loss plus gain of order at most y^(2p).
3. Lemma 5.1. For k = y/Y ≥ 1, the first deficit bound gives k^(−ε) → 1. This establishes exponential decay of y and improves the bound on g_p(k)/k² to o(ε), which is the step needed to conclude k → 1.
4. Theorem 1.1, Section 6. After division by t⁴, h²y^(p−2) tends to K²r while h^p tends to K²r². Keeping these weights distinct gives the stated quadratic maximum P*. Conversion from the difference of powers to the difference of norms supplies the factor 1/[2D(r²+1)].
5. Lemma 7.1 and the lower bound in Theorem 1.1. Apply the eigenvalue estimate to the active two-dimensional numerator block. Its smaller eigenvalue is comparable to t², so the derivative of s^(p/2) is O(t^(p−2)) = O(1). The O(t⁶) eigenvalue error therefore preserves the t⁴ coefficient.

---
_AI Assistance Transparency: This manuscript and verification dossier were developed with OpenAI Codex (`gpt-6.3-astra` / `gpt-6.2-astra`) under an isolated dual-model cold-audit pipeline. All artifacts are published openly for independent community inspection._

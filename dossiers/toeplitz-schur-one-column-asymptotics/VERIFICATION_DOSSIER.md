# Verification & Adversarial Audit Dossier
## `toeplitz-schur-one-column-asymptotics`

> **Verification Status**: Automated Dual-Model Cold Audit (`gpt-6.2-astra` + `gpt-6.3-astra`) + Host LaTeX Build + Cold Referee (`ACCEPT`) — **Pending Final Human Mathematician Sign-Off**.
> **Target Calibration**: **L2 (Numerical Linear Algebra with Applications)** · Backup: **L3 (Numerische Mathematik)** · Desk-Reject Risk: `HIGH`

---

## 1. Main Theorem & Scope Integrity
- **Scope Narrowed from Motivating Problem**: `NO`
- **Proved Theorem**: Under the stated hypotheses, γ(0)=m and γ(t)−m=Θ_{f,g}(exp(−2m/(At²))) as t↓0. Moreover, γ(t)>m for every t>0. For a single weighted pendant edge on the bi-infinite path, the increase is Θ(exp(−8/t²)).
- **Scope Audit Note**: The theorem resolves the entire original problem under exactly the stated hypotheses, including complex symbols, multiple simple zeros, and the pendant-edge exponent 8. It additionally establishes strict growth for every t>0. The two-sided Θ estimate is honestly distinguished from an asymptotic equivalent. No substantive proof gap was identified.

## 2. Adversarial Stress-Test Record (What Tried to Break This Proof)
### Caught & Resolved During Pipeline Review
- `2026-12-29T14:17:06Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T14:19:47Z` — `audit_a_done` flagged **`REVISE`** (next stage: `PROVE`)
- `2026-12-29T14:22:58Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T14:25:16Z` — `audit_a_done` flagged **`REVISE`** (next stage: `PARKED`)
- `2026-12-31T06:34:59Z` — `prove` R2 returned **`PROVED`** -> `AUDIT`

### Independent Cold-Review Clearances
- **[Cold Audit A (gpt-6.2-astra, Adversarial + Code)] Verdict: PASS**: The two-sided estimate holds. On 1/N ≤ s ≤ 1, the integrated errors from the resolvent cutoff and the logarithm are both O(1/N), so the trace gain retains the coefficient A/2 even when the finite section is singular. Normalization costs at most m/(2Nt²). Choosing N = ⌈K exp(m/(At²))⌉ with fixed, sufficiently large K gives the claimed lower bound, and the Fourier factorization gives the matching upper bound. Equation (9) also proves strict growth for every fixed t > 0. For the pendant edge, m = 4/π and A = 1/π give exponent 8 under either adjacency convention. Both verification scripts passed. The new verify/audit_a_check.py checked 11 Laurent cases, including a zero finite section and cancellation at one circle zero, and independently tested the path lower bound down to t = 0.16.
- **[Cold Audit B (gpt-6.3-astra, Independent Math + Novelty)] Verdict: PASS**: The proof is rigorous and establishes the claimed sharp exponential order, including strict increase for every t>0 and the pendant-edge exponent 8. The local integral coefficients, complex Schur factorization, finite trace-norm test, determinant identity, resolvent comparison, and normalization all check out. Crucially, the integrated localization error is O(1/N) uniformly in N, preserving the logarithmic coefficient required for the exact exponent. Independent literature searches found established results for the unperturbed norm and weighted trace-norm formula, but no prior proof or routine corollary yielding the one-column asymptotics. The matching lower bound appears to be a genuinely nontrivial contribution.

## 3. Novelty Boundary & Prior-Work Comparison
Fresh literature searches found no prior theorem establishing this exponential one-column perturbation law. [Levene (2014)](https://nyjm.albany.edu/j/2014/20-19p.pdf) establishes the unperturbed path norm, and [Levene (2026), Lemma 2.3](https://arxiv.org/pdf/2611.08419) supplies the weighted trace-norm characterization. Neither establishes the claimed small-weight asymptotics. The principal contribution is preserving the exact logarithmic coefficient through finite localization, which yields matching exponential bounds. Six independently retrieved journal benchmarks were considered because the supplied benchmark list was empty. In Numerical Linear Algebra with Applications, [Toeplitz eigenvector asymptotics (2026)](https://doi.org/10.1002/nla.70074) develops explicit approximations with computational validation, [generalized locally Toeplitz operators (2025)](https://doi.org/10.1002/nla.70021) connects operator theory to symbol computation, [banded inverse decay (2025)](https://doi.org/10.1002/nla.70044) establishes computable exponential bounds, and [low-rank square-root updates (2024)](https://doi.org/10.1002/nla.2528) combines perturbation estimates with algorithms. The present theorem has comparable focused analytical originality but substantially weaker computational relevance. In Numerische Mathematik, [double-layer operator spectra](https://doi.org/10.1007/s00211-023-01353-z) establishes convergent finite approximations with explicit error control, and [outlier-free Laplace discretizations](https://doi.org/10.1007/s00211-025-01470-x) derives explicit spectral formulas for a numerical problem. Both offer broader numerical consequences. Editorial assessment is L2 mathematical substance. The unsaturated ladder contains no natural specialist operator-theory venue. Wiley's primary journal is a conditional fit if the finite-section estimates receive numerical development. Springer's backup is a higher-risk stretch requiring substantial additional work. Neither is a convincing submission target for the unchanged manuscript.

### Specific Prior Results Checked Against This Theorem
- G. Bennett, Schur multipliers, Duke Math. J. 44 (1977), 603–639, Theorem 8.1. The bibliographic record and Levene’s explicit restatements confirm the unperturbed Toeplitz norm formula. The original theorem text was checked indirectly. https://doi.org/10.1215/S0012-7094-77-04426-X
- R. H. Levene, Norms of idempotent Schur multipliers, New York J. Math. 20 (2014), 325–352. Theorem 4.2 gives the finite path norms. Corollary 4.6 gives 4/π for the one-sided infinite matrix, and translation of finite sections gives the same value for the bi-infinite path. https://nyjm.albany.edu/j/2014/20-19p.pdf
- R. H. Levene, A half-line of Schur idempotent norms, Lemma 2.3(a). The finite weighted trace-norm formula directly implies (4). None of the three cited results gives the single weighted column asymptotic. https://arxiv.org/abs/2611.08419
- G. Bennett, [Schur multipliers](https://doi.org/10.1215/S0012-7094-77-04426-X), Duke Math. J. 44 (1977), Theorem 8.1. Establishes the unperturbed Toeplitz multiplier norm.
- R. H. Levene, [Norms of idempotent Schur multipliers](https://nyjm.albany.edu/j/2014/20-19p.pdf), New York J. Math. 20 (2014), Theorem 4.2 and Corollary 4.6. Establishes the finite path norms and infinite path value 4/π.
- R. H. Levene, [A half-line of Schur idempotent norms](https://arxiv.org/pdf/2611.08419), Lemma 2.3 (2026). Provides the weighted trace-norm characterization and studies symmetric tree attachments. The single weighted-column asymptotics are outside its established results.

## 4. Reproducible Computational Verification
All verification scripts are bundled in `./verify/` and were executed by the host in isolation:

| Script | Command | Exit | Key Output |
|---|---|---:|---|
| `audit_a_check.py` | `python3 verify/audit_a_check.py` | `0` | `11 Laurent cases passed the resolvent and rank-one checks. / path t=1.00, Dirichlet lower estimate for N^2*(gamma-m): 0.21808424 / path t=0.` |
| `check_main.py` | `python3 verify/check_main.py` | `0` | `SVD method: NumPy /  / path  m=1.2732395  A=0.31830989 /    N   N*(mS-\|\|X\|\|_1)    N*gain-A/2*log(N)    log K threshold /    8       0.498690` |

## 5. Manuscript Build & Cold Referee Summary
- **LaTeX Build**: `pdflatex + bibtex` passed (`main.pdf`: `267,544` bytes, `0` undefined citations, `0` undefined references, `0` severe overfull boxes).
- **Cold Referee (`gpt-6.2-astra`)**: **`ACCEPT`** — The proof establishes the claimed two-sided bound and strict growth for every positive weight. The lower bound preserves the logarithmic coefficient through localization and controls the error uniformly at the section size used in the theorem. For the path, the single circle zero gives A = 1/π and m = 4/π, hence 2m/A = 8. The abstract and introduction accurately describe the results and use appropriate scholarly language.
- **Minor Items Flagged Before Journal Submission**:
  - I could not independently verify the bibliographic records. At sign-off, confirm in particular that arXiv:2611.08419 has the listed title and that its Lemma 2.3(a) gives the cited formula. The manuscript proves the inequality it uses in Lemma 3.1.

## 6. 20-Minute Human Expert Reading Map
1. Lemma 2.1 and Theorem 1.1. Check the normalized measure on both sides of each zero. It gives A as the logarithmic coefficient and πA/2 as the coefficient of 1/s in Q(s). The O(δ²) row-norm cost then gives the factor 2 in the upper-bound exponent.
2. Lemmas 3.1 and 3.2. Check the entrywise conjugation in the singular-value test and the squared-difference identity for the taper. The latter bounds the unnormalized baseline loss by O(1/N), the precision needed for the final balance.
3. Lemmas 4.2 and 4.3. Check the factor 1/π in the determinant integral and the identity ⟨b,Pw⟩ = Q(s). The commutator estimate then gives the comparison factor (1 + L/(Ns))⁻².
4. Proposition 4.1. Check that the proof applies the resolvent lower bound before expanding the logarithm. The resulting error integrates to O(1/N) on [1/N,1], preserving the gain A log(N)/(2N).
5. Theorem 1.1 and Corollary 5.1. In the normalization inequality, a sufficiently large constant K makes the bracket at least one for N = ⌈K exp(m/(At²))⌉. Dividing by the remaining factor of order N gives the required N⁻² excess in the finite section itself.

---
_AI Assistance Transparency: This manuscript and verification dossier were developed with OpenAI Codex (`gpt-6.3-astra` / `gpt-6.2-astra`) under an isolated dual-model cold-audit pipeline. All artifacts are published openly for independent community inspection._

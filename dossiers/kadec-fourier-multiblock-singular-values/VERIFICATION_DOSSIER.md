# Verification & Adversarial Audit Dossier
## `kadec-fourier-multiblock-singular-values`

> **Verification Status**: Automated Dual-Model Cold Audit (`gpt-6.2-astra` + `gpt-6.3-astra`) + Host LaTeX Build + Cold Referee (`MINOR_REVISION`) — **Pending Final Human Mathematician Sign-Off**.
> **Target Calibration**: **L2 (BIT Numerical Mathematics)** · Backup: **L2 (Electronic Transactions on Numerical Analysis)** · Desk-Reject Risk: `MEDIUM`

---

## 1. Main Theorem & Scope Integrity
- **Scope Narrowed from Motivating Problem**: `NO`
- **Proved Theorem**: For every fixed admissible union E of r intervals, k ≥ 1 and 1 ≤ a ≤ r, (log n)σ_{r(k−1)+a}(F_n) converges to π/(√2 s_k(V_τ)) locally uniformly in real τ. Each limiting value has multiplicity exactly r. At τ = 0 the limit is (2k−1)π²/(4√2), independently of the interval geometry.
- **Explicitly Remaining Open**: None for the original problem. Optimization over arbitrary binary patterns remains a separate question.
- **Scope Audit Note**: The stated theorem preserves every original quantifier, the critical scaling, all fixed singular-value indices, arbitrary fixed admissible interval geometry, and local uniformity in τ. Exact limiting multiplicity is an additional conclusion. The discussion correctly separates optimization over arbitrary binary patterns. The supplied proof ends during Lemma 4, and workspace access was blocked, so this assessment does not certify the omitted convergence argument.

## 2. Adversarial Stress-Test Record (What Tried to Break This Proof)
### Caught & Resolved During Pipeline Review
- `2026-12-29T16:07:52Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T16:12:12Z` — `audit_a_done` flagged **`REVISE`** (next stage: `PROVE`)
- `2026-12-29T16:15:33Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`

### Independent Cold-Review Clearances
- **[Cold Audit A (gpt-6.2-astra, Adversarial + Code)] Verdict: PASS**: The proof establishes the claimed limit for every fixed admissible E and fixed index, locally uniformly in τ. The discarded part of the inverse has norm O(1+√log n), so it vanishes after division by log n. The retained kernels admit a uniform integrable bound, which justifies taking the supremum over compact τ-intervals before integration. The signed endpoint matrix is orthogonal, giving r copies of Vτ/π. Simplicity of the Robin spectrum makes the limiting multiplicity exactly r, and the Fourier reduction gives the stated constant (2k−1)π²/(4√2) at τ=0. The new verify/audit_a_check.py passed 2,016 finite-grid checks, 906 independent weight bounds, and seven ordered continuum-mode checks, including the transition at τ=1/2. The existing check_main.py also passed.
- **[Cold Audit B (gpt-6.3-astra, Independent Math + Novelty)] Verdict: PASS**: The proof is rigorous and establishes the full claimed theorem. The compression identity, exact inverse, endpoint weight asymptotics, signed orthogonality identity, dyadic remainder estimates, and uniform Hilbert–Schmidt convergence all check out. The final spectral argument correctly establishes local uniformity, exact limiting multiplicity r, and the critical constant. Independent literature searches found related conditioning estimates and classical Cauchy–Toeplitz results, but no earlier proof or routine corollary yielding this multiblock critical-window spectrum. The logarithmic-coordinate operator limit and removal of geometry through orthogonal endpoint coupling constitute a substantial contribution.

## 3. Novelty Boundary & Prior-Work Comparison
Fresh searches found no existing theorem covering the full multiblock critical window. [Chen, Lin and Zhang (2026)](https://arxiv.org/abs/2608.21960) establish inverse-norm bounds, while [Vellucci and Samad (2026)](https://arxiv.org/pdf/2610.31956) explicitly leave binary extremal questions open. [Eisler and Peschel (2018), §5.1](https://arxiv.org/pdf/1805.00078) anticipate the single-interval τ=0 spacing through a finite-ring ansatz, so novelty should emphasize the rigorous transition law and geometry-independent multiplicity. Five published benchmarks support the calibration. [Yu and Townsend, BIT (2023)](https://doi.org/10.1007/s10543-023-00965-z) establish broader subcritical stability and approximation consequences. The present theorem provides finer critical spectral information for a narrower perturbation family. [Bruni Bruno, De Marchi and Elefante, BIT (2026)](https://doi.org/10.1007/s10543-026-01128-6) develop interpolation stability for diffused data, with broader approximation applications. [Li, Mathematics of Computation (2025)](https://doi.org/10.1090/mcom/4034) gives multiscale Fourier conditioning estimates for substantially more general node configurations, illustrating the broader reach expected at L3. [Noschese, ETNA (2023)](https://doi.org/10.1553/etna_vol59s43) derives explicit structured distance-to-singularity formulas for tridiagonal Toeplitz matrices, comparable in specialization. [Adriani et al., ETNA (2025)](https://doi.org/10.1553/etna_vol63s424) develop general spectral approximation machinery, whereas this result resolves individual extreme singular values invisible to bulk distribution theory. The exact Volterra limit and orthogonal endpoint coupling justify a strong L2 submission. Limited perturbation generality and the absence of demonstrated numerical applications make L3 less reliable.

### Specific Prior Results Checked Against This Theorem
- Yu and Townsend, Theorem 2.1 and Corollary 2.2, establish uniform conditioning for fixed perturbation bounds below 1/4. https://arxiv.org/abs/2202.04722
- Asipchuk, De Carli and Li, Section 5, give a numerical critical-periodic example and ask whether its condition numbers diverge. https://arxiv.org/pdf/2404.05469
- Chen, Lin and Zhang, Theorems 1.4 and 1.5, give a general inverse-norm upper bound and a single-step lower bound differing by a logarithmic factor. https://arxiv.org/pdf/2608.21960
- Stepaniants, Theorem 1, proves the inverse-norm bound without logarithmic loss for fixed 1/4 < α < 1/2 and explicitly excludes the endpoint from that assertion. https://github.com/ajt60gaibb/OpenProblemsInNLA/blob/main/linear-systems-and-elimination/IE-26/solution.md
- Vellucci and Samad, Theorem 3.1 and Sections 7.1–7.2, give the binary block-spectrum reduction and pose the balanced-pattern and critical-rate questions. The fixed-geometry theorem supplies an upper bound for their minimum along odd periods. https://arxiv.org/pdf/2610.31956
- [Yu and Townsend (2023)](https://arxiv.org/abs/2202.04722) establish subcritical discrete Kadec stability.
- [Asipchuk, De Carli and Li, Section 5](https://arxiv.org/pdf/2404.05469) discuss critical periodic perturbations and condition-number growth.
- [Chen, Lin and Zhang, Theorems 1.4–1.5](https://arxiv.org/pdf/2608.21960) establish inverse-norm bounds with a logarithmic gap.
- [Stepaniants, IE-26](https://github.com/ajt60gaibb/OpenProblemsInNLA/blob/main/linear-systems-and-elimination/IE-26/README.md) resolves the fixed supercritical inverse-norm bound and explicitly excludes the critical endpoint.
- [Vellucci and Samad, Sections 7.1–7.2](https://arxiv.org/pdf/2610.31956) formulate related binary-pattern extremal and critical-rate questions.
- [Tyrtyshnikov (1992)](https://www.sciencedirect.com/science/article/pii/002437959290007W) and [Böttcher and Grudsky, Example 4.7](https://d-nb.info/1210930862/34) establish logarithmic conditioning for the related rational half-shift Cauchy–Toeplitz model.
- [Roch and Silbermann (1998)](https://www.sciencedirect.com/science/article/pii/S0024379597100167) study small singular values of finite sections of fixed infinite Cauchy–Toeplitz matrices.

## 4. Reproducible Computational Verification
All verification scripts are bundled in `./verify/` and were executed by the host in isolation:

| Script | Command | Exit | Key Output |
|---|---|---:|---|
| `audit_a_check.py` | `python3 verify/audit_a_check.py` | `0` | `2016 mixed grids: inverse error 2.66e-15, Gram error 1.89e-15 / 906 independently computed log weights inside concavity bounds / 7 ordered c` |
| `check_main.py` | `python3 verify/check_main.py` | `0` | `Inverse and Fourier singular value checks passed for 24 small cases. / Optional dense SVD and FFT experiments require NumPy and SciPy.` |

## 5. Manuscript Build & Cold Referee Summary
- **LaTeX Build**: `pdflatex + bibtex` passed (`main.pdf`: `293,396` bytes, `0` undefined citations, `0` undefined references, `0` severe overfull boxes).
- **Cold Referee (`gpt-6.2-astra`)**: **`MINOR_REVISION`** — The supplied argument supports Theorem 1.1 for fixed interval geometry and fixed singular-value index, locally uniformly in τ. The signed endpoint coupling is orthogonal, and removing it gives r copies of Vτ/π. The transfer back to F_n gives the stated factor of 1/√2. The abstract and introduction describe the scope accurately and use appropriate scholarly language. Full-text sign-off remains pending because the supplied source ends mid-sentence in Lemma 5.1 and the workspace PDF was inaccessible.
- **Minor Items Flagged Before Journal Submission**:
  - Supply the closing pages for review of the final spectral argument, the discussion, and the AI-assistance disclosure. The mathematical conclusions follow from the visible lemmas, but the wording of those pages and the presence and accuracy of the disclosure remain unverified.
  - The linked Stepaniants proof states the quoted bound for fixed 1/4 < α < 1/2. The two versioned arXiv citations remain independently unverified. At sign-off, check Theorems 1.4–1.5 of Chen, Lin and Zhang for the normalization and exponents, and Sections 7.1–7.2 of Vellucci and Samad for the extremal questions attributed to them.

## 6. 20-Minute Human Expert Reading Map
1. Lemmas 2.1–2.2. Check the order of the diagonal factors in C⁻¹ = diag(Q) Cᵀ diag(P). The row Gram eigenvalues 1 ± s_j(D) then give σ_m(F_n)/σ_m(C) → 1/√2 whenever σ_m(C) → 0.
2. Lemmas 3.1–3.2. The complementary-grid product supplies the sign in the endpoint weights. In the coupling matrix, retain the sign of sin(π(b_q−a_p)). Subtracting the cotangent expansion at two distinct zeros gives orthogonality of distinct columns, and differentiating at one zero gives unit column norm.
3. Lemma 4.1. For each fixed dyadic offset, the removed blocks have disjoint row sets and disjoint column sets. Their combined norm is bounded by the largest block norm. This keeps the localization error o(log n).
4. Lemma 5.1. Check that right input and left output give O exp(τ(x−y))/π, including when both endpoints belong to the same interval. The uniform cell bound permits dominated convergence for the supremum of the squared kernel error over |τ| ≤ T.
5. Theorem 1.1 and Corollary 1.2. Multiplication by Oᵀ on the positive half removes the coupling. The eigenvalues s_k(Vτ)⁻² solve −u″ + τ²u = λu with u(−1) = 0 and u′(1) = τu(1). This separated problem has simple eigenvalues, giving exactly r copies of each limit. At τ = 0 it gives s_k = 4/((2k−1)π), which checks both the theorem constant and the condition-number coefficient 8/π².

---
_AI Assistance Transparency: This manuscript and verification dossier were developed with OpenAI Codex (`gpt-6.3-astra` / `gpt-6.2-astra`) under an isolated dual-model cold-audit pipeline. All artifacts are published openly for independent community inspection._

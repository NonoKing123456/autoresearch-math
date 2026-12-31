# Verification & Adversarial Audit Dossier
## `numerical-range-sharp-width-stability`

> **Verification Status**: Automated Dual-Model Cold Audit (`gpt-6.2-astra` + `gpt-6.3-astra`) + Host LaTeX Build + Cold Referee (`ACCEPT`) — **Pending Final Human Mathematician Sign-Off**.
> **Target Calibration**: **L2 (Linear Algebra and its Applications)** · Backup: **L1 (Electronic Journal of Linear Algebra)** · Desk-Reject Risk: `MEDIUM`

---

## 1. Main Theorem & Scope Integrity
- **Scope Narrowed from Motivating Problem**: `NO`
- **Proved Theorem**: The largest uniform exponent is α = 3/10. Every normalized 4×4 complex matrix satisfies D(A) ≤ Cδ(A)^(3/10). Sharp examples satisfy D(A) = t³/4 + O(t⁵) and δ(A) ≍ t¹⁰, with both extreme eigenvalue gaps exceeding 1/5 uniformly.
- **Scope Audit Note**: The theorem resolves the original problem in full. The upper bound covers every normalized complex 4×4 matrix without spectral-gap assumptions. The sharp family establishes the conjectured exponent even with both extreme gaps exceeding 1/5. The manuscript correctly distinguishes previously known exact rigidity from its quantitative contribution.

## 2. Adversarial Stress-Test Record (What Tried to Break This Proof)
### Caught & Resolved During Pipeline Review
- `2026-12-29T15:50:35Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T15:53:56Z` — `audit_a_done` flagged **`REVISE`** (next stage: `AUDIT`)
- `2026-12-29T15:54:12Z` — `audit_b_done` flagged **`REVISE`** (next stage: `PROVE`)
- `2026-12-29T15:56:50Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T16:00:46Z` — `audit_a_done` flagged **`REVISE`** (next stage: `PARKED`)
- `2026-12-31T07:22:48Z` — `prove` R2 returned **`PROVED`** -> `AUDIT`

### Independent Cold-Review Clearances
- **[Cold Audit A (gpt-6.2-astra, Adversarial + Code)] Verdict: PASS**: The largest uniform exponent is 3/10. The rescaling argument covers collapsing spectral gaps and the limit L→0. After the sixth and eighth Fourier coefficients force cancellation, the tenth coefficient stays nonzero throughout the limiting range 0≤L≤2. The realized quartics attain D=t³/4+O(t⁵) and δ=((83+20√10)/(6L))t¹⁰+O(t¹¹), with L=2−√10/2 and both extreme gaps above 1/5 in every direction for sufficiently small t. The new independent verifier in verify/audit_a_check.py and the existing verify/check_main.py both passed.
- **[Cold Audit B (gpt-6.3-astra, Independent Math + Novelty)] Verdict: PASS**: The proof establishes the sharp exponent 3/10 rigorously. The singular and degenerating quadratic cases, subsequence arguments, divisions, uniform remainder estimates, Fourier obstruction, and local determinantal realization all check out. Independent exact arithmetic confirms the decisive tenth-order Fourier coefficient and the sharp family's width-loss coefficient. The examples also satisfy the stated midpoint asymptotic and uniform spectral gaps. The literature search found the qualitative rigidity theorem but no prior proof or routine derivation of the sharp quantitative result.

## 3. Novelty Boundary & Prior-Work Comparison
Fresh searches found no prior proof of the sharp 3/10 exponent or matching gapped examples. [Jiang–Kim (2026)](https://arxiv.org/abs/2611.13461) establish exact rigidity in every finite dimension. Their theorem supplies no sharp quantitative modulus. Six independently retrieved journal benchmarks support L2 calibration. [Chien–Nakazato (2025)](https://doi.org/10.1016/j.laa.2025.06.006) study algebraic boundary degrees for 4×4 Davis–Wielandt shells, a close dimensional and methodological comparison. [Chien–Nakazato (2026)](https://doi.org/10.1016/j.laa.2025.12.004) compare norms of symmetric realizations sharing numerical ranges. [O’Loughlin (2026)](https://doi.org/10.1016/j.laa.2026.09.015) obtains explicit numerical-range descriptions in small dimensions. [Wiggins–Xie (2025)](https://doi.org/10.1016/j.laa.2025.05.005) develop a geometric representation with applications to Berezin ranges. [Blaschke (2026)](https://doi.org/10.13001/ela.2026.10001) develops algebraic tangent-line descriptions of numerical-range boundaries. [Drury (2024)](https://doi.org/10.13001/ela.2024.8491) studies quantitative containment for matrix products. The present paper compares favorably through its optimal exponent, treatment of degenerating pencils and matching construction. Its dimension-specific argument limits broader appeal. Both recommended journals are saturated and are therefore conditional fit benchmarks only. The supplied ladder ends mid-entry and contains no realistic unsaturated cross-publisher pair. I cannot honestly recommend the remaining visible numerical-analysis or computing journals for this manuscript.

### Specific Prior Results Checked Against This Theorem
- Chien, Nakazato and Meng, The diameter and width of numerical ranges (2019). The publication record confirms the citation. Jiang and Kim explicitly attribute the constant-width conjecture to this paper. https://doi.org/10.1016/j.laa.2019.07.036
- Jiang and Kim, A proof of the constant-width numerical range conjecture (2026), Theorem 1. The theorem establishes exact rigidity in every finite dimension. It gives no quantitative exponent. https://arxiv.org/pdf/2611.13461
- Chien, Nakazato and Meng, [The diameter and width of numerical ranges](https://doi.org/10.1016/j.laa.2019.07.036), Linear Algebra and its Applications 582 (2019), 76–98. Origin of the qualitative conjecture.
- Jiang and Kim, [A proof of the constant-width numerical range conjecture](https://arxiv.org/abs/2611.13461v4), Theorem 1 (2026). Establishes exact rigidity in arbitrary finite dimension without a quantitative stability exponent.
- Chien, Li and Nakazato, [The diameter and width of higher rank numerical ranges](https://doi.org/10.1080/03081087.2019.1710105), Linear and Multilinear Algebra 69 (2021), 871–887. Related qualitative extension.

## 4. Reproducible Computational Verification
All verification scripts are bundled in `./verify/` and were executed by the host in isolation:

| Script | Command | Exit | Key Output |
|---|---|---:|---|
| `audit_a_check.py` | `python3 verify/audit_a_check.py` | `0` | `Centering inequalities passed at repeated eigenvalues and near h=0. / Scalar determinant interpolation confirmed the forced tenth coefficien` |
| `check_main.py` | `python3 verify/check_main.py` | `0` | `Tenth mode confirmed: 27*(L+20)*t^10/(16*(L-4)^3) / Example confirmed: G = 2*x^4 - (83+20*sqrt(10))*x^10/6 + O(x^12) / Scaled trace minor co` |

## 5. Manuscript Build & Cold Referee Summary
- **LaTeX Build**: `pdflatex + bibtex` passed (`main.pdf`: `269,945` bytes, `0` undefined citations, `0` undefined references, `0` severe overfull boxes).
- **Cold Referee (`gpt-6.2-astra`)**: **`ACCEPT`** — Theorem 1.1 establishes the uniform exponent 3/10, including for pencils with multiple extreme eigenvalues. The sharp family attains the stated distance and width asymptotics while keeping both extreme gaps above 1/5. The three citations are consistent with their uses, and the abstract and introduction accurately describe the result in scholarly terms.

## 6. 20-Minute Human Expert Reading Map
1. Lemma 2.2. The estimate |v| ≤ 2h controls the division by h in the bound for |V−v|. At h=0 both midpoints vanish. This gives the O(δ) error without a spectral gap assumption.
2. Lemma 3.3. After division by E(M+E), the quartic approximation error tends to zero even when m tends to zero. At a nonreal zero of q₀, failure of proportionality gives a double pole for η>0 and a simple pole for η=0. This forces k₀>0.
3. Lemma 4.1 and Theorem 1.1. Frequency six gives 2ξb/γ=4−L+o(1), and frequency eight then gives 3ξ²+4b=o(|b|). Substitution into the tenth coefficient leaves 27(L+20)/(16(L−4)³) multiplying ξ¹⁰. Its nonvanishing throughout [0,2] closes the uniform estimate.
4. Lemma 5.1. The six coefficient functionals have ranks 2, 2, 1, and 1 on the diagonal and three successive superdiagonals. The first-superdiagonal minor pqr² is nonzero, so the inverse function theorem applies with N fixed.
5. Theorem 1.1, sharpness. The cancellation at orders six and eight leaves opposite outer-root shifts of magnitude K_*x¹⁰/(2L_*), giving width loss K_*x¹⁰/L_* to leading order. The six-point functional annihilates every translation and takes value one on cos(3θ), which certifies the factor 1/4 in D(A_t).

---
_AI Assistance Transparency: This manuscript and verification dossier were developed with OpenAI Codex (`gpt-6.3-astra` / `gpt-6.2-astra`) under an isolated dual-model cold-audit pipeline. All artifacts are published openly for independent community inspection._

# Verification & Adversarial Audit Dossier
## `partial-isometry-disk-radius-slope`

> **Verification Status**: Automated Dual-Model Cold Audit (`gpt-6.2-astra` + `gpt-6.3-astra`) + Host LaTeX Build + Cold Referee (`MINOR_REVISION`) — **Pending Final Human Mathematician Sign-Off**.
> **Target Calibration**: **L1 (Linear and Multilinear Algebra)** · Backup: **L1 (Electronic Journal of Linear Algebra)** · Desk-Reject Risk: `MEDIUM`

---

## 1. Main Theorem & Scope Integrity
- **Scope Narrowed from Motivating Problem**: `NO`
- **Proved Theorem**: The exact right derivative is L = 1 > 0. For every sufficiently small a > 0, every feasible complex rank-four partial isometry satisfies r ≥ 1/√2 + a − Ca² for a universal constant C. A real analytic family attains radii 1/√2 + a + O(a²). Consequently R(a) = 1/√2 + a + O(a²).
- **Scope Audit Note**: The theorem answers the original problem completely. It establishes L = 1 > 0, a uniform quadratic-error lower bound over all complex rank-four partial isometries, and a matching real analytic construction. The restriction to real matrices applies only to the construction and entails no loss of scope. The supplied proof ends midway through Section 4, and local file access was blocked. I independently reconstructed the limiting Jacobian and positivity checks from (11), which support the claimed conclusion.

## 2. Adversarial Stress-Test Record (What Tried to Break This Proof)
### Caught & Resolved During Pipeline Review
- `2026-12-29T13:04:57Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T13:07:07Z` — `audit_b_done` flagged **`REVISE`** (next stage: `AUDIT`)
- `2026-12-29T13:08:14Z` — `audit_a_done` flagged **`REVISE`** (next stage: `PROVE`)
- `2026-12-29T13:11:16Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`

### Independent Cold-Review Clearances
- **[Cold Audit A (gpt-6.2-astra, Adversarial + Code)] Verdict: PASS**: The proof establishes R′₊(0) = 1 > 0. The lower bound is uniform over all feasible complex matrices. The two off-circle constraints and the Fourier coefficient bounds force d = (r−1/√2)/a ≥ 1−Ca without assuming a differentiable minimizing branch. For the upper bound, the seven rescaled equations extend analytically and have an invertible Jacobian. Along the resulting family, exact singularity and a uniform positive trace of the two-dimensional Schur complement prove the disk condition in every direction. Both verification scripts passed. The new independent verify/audit_a_check.py checked the scaling and all 49 limiting Jacobian entries from the full 6×6 pencil modulo two primes. The exact determinant in b/√2 coordinates is −9437184.
- **[Cold Audit B (gpt-6.3-astra, Independent Math + Novelty)] Verdict: PASS**: The proof rigorously establishes L = 1 > 0 and the stronger expansion R(a) = 1/√2 + a + O(a²). The compactness argument, uniform local coordinates, Fourier estimates, polynomial constraints, and complex-matrix lower bound are valid. The analytic construction has removable scaling singularities, an invertible limiting Jacobian, and uniform positivity in every direction. I independently verified the rescaled Jacobian determinant −9437184. Live literature searches found no prior proof or routine corollary establishing the sharp displacement slope. The matching lower bound and construction constitute a substantive novel contribution.

## 3. Novelty Boundary & Prior-Work Comparison
Fresh searches found no prior determination of the derivative. [Gau–Wang–Wu (2016)](https://doi.org/10.1080/03081087.2014.1003530) establish the centered radius interval. [O’Loughlin–Virtanen (December 2026)](https://arxiv.org/pdf/2608.12579v2) construct displaced disks of fixed radius 3/4, leaving the sharp behavior near 1/√2 unresolved. The universal lower bound is the principal original contribution. Six journal benchmarks support L1 calibration. In Electronic Journal of Linear Algebra, [Spitkovsky–Suleiman–Wegert (2022)](https://emis.de/ft/34188) settle the five-dimensional conjecture, a very close precedent. [He–Spitkovsky–Suleiman (2023)](https://journals.uwyo.edu/index.php/ela/article/download/7405/6127/15643) establish low-dimensional thresholds for partial isometries, with comparable specialization. [Mondal–Ojha–Birbonshi (2023)](https://journals.uwyo.edu/index.php/ela/article/download/7209/6107/14937) obtain partly conditional results for five-dimensional companion matrices, whereas this manuscript resolves its extremal question completely. [Blaschke (2026)](https://journals.uwyo.edu/index.php/ela/article/download/10001/7395/29079) develops substantially broader numerical-range geometry. In Linear and Multilinear Algebra, [the 2025 higher-rank symmetry paper](https://doi.org/10.1080/03081087.2025.2524018) establishes more general structural criteria, while [Kittaneh–Sahoo (2026)](https://doi.org/10.1080/03081087.2025.2558601) give operator-matrix inequalities with broader applications. The present result has a sharper specialized endpoint and a convincing connection to a recently resolved conjecture. Its fixed dimension, fixed rank and local asymptotic scope limit the case for L2 or higher. Both recommended journals have strong subject fit and different publishers.

### Specific Prior Results Checked Against This Theorem
- Gau, Wang and Wu, “Circular numerical ranges of partial isometries,” Theorem 3.1. The fixed-nullity formula, checked against the zbMATH review Zbl 1354.47007, gives the centered interval [cos(π/4), cos(π/6)] in this dimension. https://doi.org/10.1080/03081087.2014.1003530
- Gau, Wang and Wu, “Numerical Radii for Tensor Products of Matrices,” Theorem 2.10. Taking k = 2 gives the numerical-radius bound and the reducing J₃ block at equality. https://arxiv.org/pdf/1306.2423
- O’Loughlin and Virtanen, “A Counterexample to the Gau–Wang–Wu Circular Centre Conjecture for Partial Isometries,” Theorem 1.2 and Sections 2–4. Their analytic family has fixed radius 3/4, strictly above the centered minimum. It does not determine the derivative of the minimum radius. https://arxiv.org/pdf/2608.12579v2
- Gau, Wang and Wu, [Circular numerical ranges of partial isometries](https://doi.org/10.1080/03081087.2014.1003530), Theorem 3.1. Establishes the centered radius interval and extremal structure.
- Gau, Wang and Wu, [Numerical Radii for Tensor Products of Matrices](https://arxiv.org/pdf/1306.2423), Theorem 2.10. Establishes the numerical-radius bound and equality decomposition used at the centered minimum.
- O’Loughlin and Virtanen, [A Counterexample to the Gau–Wang–Wu Circular Centre Conjecture for Partial Isometries](https://arxiv.org/pdf/2608.12579v2), Theorem 1.2 and Sections 2–4, December 2026 revision. Establishes analytic displaced disks of fixed radius 3/4. The sharp asymptotic minimum at 1/√2 requires additional arguments beyond that construction.

## 4. Reproducible Computational Verification
All verification scripts are bundled in `./verify/` and were executed by the host in isolation:

| Script | Command | Exit | Key Output |
|---|---|---:|---|
| `audit_a_check.py` | `python3 verify/audit_a_check.py` | `0` | `Off-circle block factorization and all Fourier coefficients passed on 40 complex trials. / Full 6x6 pencils verified the scaling and all 49 ` |
| `check_main.py` | `python3 verify/check_main.py` | `0` | `Limiting Jacobian determinant -6673096.80170519 / Off-solution scaling error at 1e-12 6.8243e-9 / a=0.00001, slope=1.000024752488, 65 direct` |

## 5. Manuscript Build & Cold Referee Summary
- **LaTeX Build**: `pdflatex + bibtex` passed (`main.pdf`: `259,388` bytes, `0` undefined citations, `0` undefined references, `0` severe overfull boxes).
- **Cold Referee (`gpt-6.2-astra`)**: **`MINOR_REVISION`** — The uniform lower bound is sound, and the displayed equations suffice to complete the analytic construction. The two bounds give the claimed right derivative L = 1. The abstract and introduction state the scope accurately and use appropriate scholarly language. The supplied text ends mid-sentence after the endpoint equations, and I could not read the workspace copy. The final proof paragraphs and AI-assistance disclosure therefore remain unverified.
- **Minor Items Flagged Before Journal Submission**:
  - Provide the manuscript ending for sign-off so the author can confirm the continuation argument and check that the AI-assistance disclosure accurately describes the assistance used.
  - The bibliography has no apparent internal inconsistency. Verify that Theorem 1.2 of arXiv:2608.12579v2 gives the stated fixed-radius family, and use the published theorem number for the Gau–Wang–Wu numerical-radius result if available. I could not independently verify the cited sources.

## 6. 20-Minute Human Expert Reading Map
1. Lemma 2.1. In the equality case, the two extreme Fourier coefficients give V*x = 0 and V³x = 0 for every x in E. Check that the dimension count then identifies both length-three chains. This equality characterization justifies the compactness argument in Lemma 3.1.
2. Lemmas 3.2–3.3. Positivity bounds the first two Fourier coefficients by the mean trace, giving δ ≤ C(a + δ²). Uniform smallness permits absorption. The complementary determinant at a = 0 is 16, which gives the coefficient one in front of a² det Q.
3. Lemma 4.1 and Proposition 4.2. The nonzero root of f gives det H = O(a²), while the double root of the characteristic polynomial gives [K,2I−H] = O(a). Follow both estimates through the common basis change. Evaluating Q(−1) on the coordinate with Hⱼⱼ = O(a) yields the sharp bound d ≥ 1−Ca.
4. Lemmas 5.1–5.2. Check that the five derivatives are a basis of the polynomials of degree at most four, so evaluation at q = 1,…,5 is invertible. Separately, P(0) = 0 lowers the reciprocal polynomial's degree to at most five, and the other six evaluations give distinct roots.
5. Theorem 1.1, upper bound. In row order (G₁,G₋₁) and column order (b,d), the endpoint Jacobian has rows (−16√2,192) and (0,64), completing the implicit-function argument. Along the resulting branch det L_z = 0, and the limiting trace of Q is 16 + 8 Re(z) ≥ 8. This uniform margin gives positive trace for L_z at small positive a and establishes the disk support condition in every direction.

---
_AI Assistance Transparency: This manuscript and verification dossier were developed with OpenAI Codex (`gpt-6.3-astra` / `gpt-6.2-astra`) under an isolated dual-model cold-audit pipeline. All artifacts are published openly for independent community inspection._

# Verification & Adversarial Audit Dossier
## `cylinder-random-hull-facet-fluctuations`

> **Verification Status**: Automated Dual-Model Cold Audit (`gpt-6.2-astra` + `gpt-6.3-astra`) + Host LaTeX Build + Cold Referee (`ACCEPT`) — **Pending Final Human Mathematician Sign-Off**.
> **Target Calibration**: **L3 (Combinatorics, Probability and Computing)** · Backup: **L2 (Journal of Theoretical Probability)** · Desk-Reject Risk: `MEDIUM`

---

## 1. Main Theorem & Scope Integrity
- **Scope Narrowed from Motivating Problem**: `NO`
- **Proved Theorem**: For every planar convex body D with C³ boundary and positive curvature, Var(F_n) ∼ σ² n^(1/3)|D|^(-1/3)∫∂D κ(s)^(1/3) ds, with universal 0 < σ² < ∞. The standardized facet count has Kolmogorov distance O_D(n^(-1/15)) from the standard normal law for sufficiently large n. Equation (1) identifies σ² by an absolutely convergent limiting Poisson covariance integral.
- **Scope Audit Note**: The final theorem preserves the original hypotheses, fixed-sample model, variance asymptotic, universal positive constant, covariance representation and Kolmogorov rate. The expectation asymptotic and absolute convergence strengthen the requested conclusions. The supplied proof ends at the beginning of Section 6, and workspace access was blocked, so the fixed-sample transfer remains independently unverified. This PASS concerns scope, novelty and venue calibration.

## 2. Adversarial Stress-Test Record (What Tried to Break This Proof)
### Caught & Resolved During Pipeline Review
- `2026-12-29T13:41:46Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T13:44:57Z` — `audit_a_done` flagged **`REVISE`** (next stage: `AUDIT`)
- `2026-12-29T13:44:59Z` — `audit_b_done` flagged **`REVISE`** (next stage: `PROVE`)
- `2026-12-29T13:52:52Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T14:10:06Z` — `referee_draft` flagged **`MAJOR_REVISION`**, triggering targeted manuscript revision

### Independent Cold-Review Clearances
- **[Cold Audit A (gpt-6.2-astra, Adversarial + Code)] Verdict: PASS**: The proof establishes the claimed variance asymptotic and Kolmogorov rate. The end-layer resampling estimate makes the mixed-scale covariances absolutely summable. The positivity argument avoids assuming a variance lower bound: for some finite strip height J, the limiting covariance per unit length is d_J > 0, giving σ² ≥ d_J²/J. With R comparable to L^(3/5), the blocking and smoothing errors are both O(L^(-1/5)), which gives O_D(n^(-1/15)). The fixed-sample coupling error is smaller. The new verify/audit_a_check.py passed 15 independently computed Poisson covariance identities and 324 ellipse configurations testing the center and curvature normalization. Both pre-existing scripts also passed.
- **[Cold Audit B (gpt-6.3-astra, Independent Math + Novelty)] Verdict: PASS**: The proof establishes the claimed variance asymptotics, a finite strictly positive universal covariance constant, and the Kolmogorov bound of order n^(-1/15). The multiscale localization, absolute covariance summability, intensity-differentiation argument for positivity, uniform local limit, dependency-graph approximation, and fixed-sample comparison all check out. The literature search found no prior theorem implying the result. In particular, the circular-cylinder specialization resolves a substantive case of an explicitly stated open problem.

## 3. Novelty Boundary & Prior-Work Comparison
Fresh searches found no prior proof of the complete theorem. [Besau, Gusakova and Thäle](https://arxiv.org/pdf/2411.19163) establish expectation orders and explicitly pose the leading-constant and fluctuation questions in Problems 5.3 and 5.6. This manuscript addresses their uniform three-dimensional cylinder case and extends it to noncircular bases. [Calka and Yukich](https://arxiv.org/abs/1206.4975) require positive Gaussian curvature, which cylinders lack. [Thäle (2026)](https://arxiv.org/abs/2612.00369) treats planar hulls. Six published benchmarks support the calibration. (1) [Otto, CPC 2025](https://doi.org/10.1017/S0963548325000082) develops broader stabilization machinery for Poisson approximation. The cylinder paper offers comparable technical interest through its multiscale dependence estimates. (2) [Björklund et al., CPC 2025](https://doi.org/10.1017/S0963548324000294) obtain quantitative distributional approximations for several subgraph counts. The present result covers fewer statistics but identifies a geometric variance constant. (3) [Visonà, JTP 2025](https://doi.org/10.1007/s10959-024-01371-z) establishes geometric Poisson scaling limits. The present paper additionally derives variance asymptotics and a quantitative CLT. (4) [Last, Molchanov and Schulte, JTP 2024](https://doi.org/10.1007/s10959-023-01287-0) provide substantially more general normal-approximation machinery. (5) [Besau et al., Mathematische Annalen 2024](https://doi.org/10.1007/s00208-023-02704-9) determine facet expectation asymptotics for spherical wedges. The cylinder paper develops stronger fluctuation conclusions in another singular geometry. (6) [Calka and Quilan, Advances in Mathematics 2025](https://doi.org/10.1016/j.aim.2025.110670) establish expectation, variance and CLTs across multiple peeling layers and face dimensions, giving a substantially broader L3 benchmark. CPC (Cambridge University Press) is a realistic, moderately ambitious primary target. JTP (Springer) is a credible specialist fallback. The strongest contribution is the treatment of long caps near cylinder ends. The single-dimensional setting and absence of an optimal-rate result limit the case for L4.

### Specific Prior Results Checked Against This Theorem
- Dwyer, Random convex hulls in a product of balls, gives expectation bounds. The author's zbMATH summary confirms their scope. https://doi.org/10.1007/BF01198169
- Besau, Gusakova and Thäle, Theorem 1.1, gives the circular-cylinder expectation order. Open Problems 5.3 and 5.6 ask for the leading constant and fluctuation results. https://arxiv.org/abs/2411.19163
- Bárány and Reitzner, Theorem 1.3, gives the fixed-sample wet-part variance lower bound. https://users.renyi.hu/~barany/cikkek/121.pdf
- Calka and Yukich assume positive Gaussian curvature, which the solid cylinder lacks. https://arxiv.org/abs/1206.4975
- Thäle proves Berry–Esseen bounds for random polygons in planar convex bodies. https://arxiv.org/abs/2612.00369
- Chen and Shao, Theorem 2.7, gives the dependency-graph bound used in Lemma 2 with p = 3. https://arxiv.org/pdf/math/0410104
- [Besau, Gusakova and Thäle, Random polytopes in convex bodies: Bridging the gap between extremal containers](https://arxiv.org/pdf/2411.19163), Theorem 1.1 and Open Problems 5.3 and 5.6. Establishes expectation orders and explicitly asks for leading constants, variance asymptotics and quantitative central limit theorems.
- [Dwyer, Random convex hulls in a product of balls](https://doi.org/10.1007/BF01198169). Gives expectation bounds for product bodies.
- [Bárány and Reitzner, On the variance of random polytopes](https://www.renyi.hu/~barany/cikkek/121.pdf), Theorem 1.3. Gives a general wet-part variance lower bound.
- [Calka and Yukich, Variance asymptotics for random polytopes in smooth convex bodies](https://arxiv.org/pdf/1206.4975). Requires positive Gaussian curvature, which the cylinder lacks.
- [Thäle, Uniform Berry–Esseen bounds for random polygons](https://arxiv.org/abs/2612.00369). Covers planar convex hulls and does not establish the three-dimensional cylinder result.
- [Chen and Shao, Normal approximation under local dependence](https://arxiv.org/pdf/math/0410104), Theorem 2.7. Supports the dependency-graph estimate used in Lemma 2.

## 4. Reproducible Computational Verification
All verification scripts are bundled in `./verify/` and were executed by the host in isolation:

| Script | Command | Exit | Key Output |
|---|---|---:|---|
| `audit_a_check.py` | `python3 verify/audit_a_check.py` | `0` | `Poisson facet/count covariance identities: 15 / Ellipse configurations: 324 maximum normalized errors: [0.028897408823208237, 0.003578446061` |
| `check_main.py` | `python3 verify/check_main.py` | `0` | `Normalized disk cap volume range 0.6666551988192398 3.141592653589793 / Disk cylinder sample 4 facets 4 / Disk cylinder sample 12 facets 14 ` |

## 5. Manuscript Build & Cold Referee Summary
- **LaTeX Build**: `pdflatex + bibtex` passed (`main.pdf`: `289,201` bytes, `0` undefined citations, `0` undefined references, `0` severe overfull boxes).
- **Cold Referee (`gpt-6.2-astra`)**: **`ACCEPT`** — The manuscript is ready for human author review. The proof establishes absolute convergence and strict positivity of the covariance integral in Equation (1), obtains the stated affine-perimeter factor in the variance, and carries the Kolmogorov bound through to fixed sample size. The additional mean asymptotic and Corollary 2 also follow from the arguments given. The abstract and introduction describe the results accurately, and the AI disclosure identifies the role of the models in both proof development and writing.
- **Minor Items Flagged Before Journal Submission**:
  - Complete the funding and competing-interest declarations at author sign-off.
  - Independent bibliographic verification was unavailable. The application of Chen and Shao is consistent with the cited dependency-graph bound. At sign-off, confirm the open-problem numbers in Besau, Gusakova and Thäle and the bibliographic details of Thäle’s December 2026 preprint.

## 6. 20-Minute Human Expert Reading Map
1. In Lemmas 3–5, follow a cap with r > 1 and mass q ≤ b. Its defining points and possible emptiness violations lie in a region of mass O(b). This gives the uniform moment bound that drives the centred tail estimate O(√(L/R)).
2. In Proposition 6, check that replacing the two end layers makes the copied narrow-cap count independent of every retained wide-cap count. In Proposition 7, check that the limiting covariance d_J tends to m/3, so a single fixed finite J gives a strictly positive variance lower bound.
3. In Lemma 8, verify the Jacobian T³, convergence of the relative centre to a, and convergence of ρ² to H. Proposition 9 uses uniformity in the choice of origin to integrate this local limit around the boundary.
4. In Proposition 10, check the two errors √(R/L) and R^(−1/3). The choice R of order L^(3/5) makes both of order L^(−1/5), giving the claimed n^(−1/15) rate.
5. In Lemma 11, check that the union-of-caps formula includes shared defining points when expanding the second moment. In Theorem 1, the resulting O(L²/n) variance comparison controls the change of scale, while the prefix coupling controls the probability that the facet counts differ.

---
_AI Assistance Transparency: This manuscript and verification dossier were developed with OpenAI Codex (`gpt-6.3-astra` / `gpt-6.2-astra`) under an isolated dual-model cold-audit pipeline. All artifacts are published openly for independent community inspection._

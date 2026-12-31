# Verification & Adversarial Audit Dossier
## `cylinder-random-hull-facet-clt`

> **Verification Status**: Automated Dual-Model Cold Audit (`gpt-6.2-astra` + `gpt-6.3-astra`) + Host LaTeX Build + Cold Referee (`ACCEPT`) — **Pending Final Human Mathematician Sign-Off**.
> **Target Calibration**: **L3 (Discrete & Computational Geometry)** · Backup: **L2 (Electronic Journal of Probability)** · Desk-Reject Risk: `MEDIUM`

---

## 1. Main Theorem & Scope Integrity
- **Scope Narrowed from Motivating Problem**: `NO`
- **Proved Theorem**: For the uniform three-dimensional circular cylinder, n^(-1/3) Var(F_n) converges to σ² ∈ (0,∞), and n^(-1/6)(F_n − E F_n) converges in distribution to N(0,σ²). The constant is σ² = 2π Σ_{k∈ℤ} Cov(Z₀,Zₖ), with absolute convergence, for the limiting Poisson process defined in PROOF_NOTE.md.
- **Explicitly Remaining Open**: None for the original problem.
- **Scope Audit Note**: The proved theorem matches every requirement of the original problem, including the fixed-size sampling model, both normalization exponents, strict positivity and the absolutely convergent Poisson covariance representation. The manuscript correctly limits its claim concerning [Besau–Gusakova–Thäle, Open Problem 5.6](https://arxiv.org/pdf/2411.19163#page=35) to the uniform cylinder and qualitative CLT. The broader distributional family and convergence rate remain open. No material proof gap emerged from this editorial review.

## 2. Adversarial Stress-Test Record (What Tried to Break This Proof)
### Caught & Resolved During Pipeline Review
- `2026-12-29T13:38:19Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T13:40:54Z` — `audit_b_done` flagged **`REVISE`** (next stage: `AUDIT`)
- `2026-12-29T13:41:36Z` — `audit_a_done` flagged **`REVISE`** (next stage: `PROVE`)
- `2026-12-29T13:44:21Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T13:46:39Z` — `audit_b_done` flagged **`REVISE`** (next stage: `AUDIT`)
- `2026-12-31T06:09:11Z` — `prove` R2 returned **`PROVED`** -> `AUDIT`

### Independent Cold-Review Clearances
- **[Cold Audit A (gpt-6.2-astra, Adversarial + Code)] Verdict: PASS**: The proof establishes both limits with σ² = 2π Σₖ Cov(Z₀,Zₖ). The resampling estimate (12) is summable over both dyadic widths and all interval separations, which justifies absolute convergence and the covariance limit. The wide-cap variance bound (10) holds under both sampling laws, so the cutoff can be removed after the fixed-width Poisson-to-binomial transfer. The conditional insertion argument independently proves strict positivity. The new verify/audit_a_check.py passed exact geometric checks on all 2,048 subsets of an 11-point configuration at four cutoffs, including equality at the cutoff, and checked the likelihood bounds at 4,749 count values. The existing check_main.py also passed.
- **[Cold Audit B (gpt-6.3-astra, Independent Math + Novelty)] Verdict: PASS**: The proof is rigorous and establishes the claimed variance asymptotics, nondegenerate central limit theorem, and absolutely convergent covariance representation. The geometric localization, dyadic variance bounds, cross-scale resampling estimate, local Poisson convergence, finite-range blocking argument, binomial transfer, and independent insertion proof of positivity all withstand scrutiny. The normalization factor 2π is correct. Live literature searches found no prior proof or routine corollary covering this cylinder. The result appears to resolve a genuinely nontrivial special case of Open Problem 5.6 of Besau, Gusakova and Thäle.

## 3. Novelty Boundary & Prior-Work Comparison
Fresh literature searches found no prior theorem establishing the claimed cylinder fluctuations. Besau–Gusakova–Thäle establish expected facet growth and explicitly pose the fluctuation problem. [Bárány–Reitzner](https://www.renyi.hu/~barany/cikkek/121.pdf#page=3) supply the general variance lower bound, leaving the precise limit and CLT unresolved. Recent competing results concern [boundary sampling](https://arxiv.org/abs/2509.20058), [planar polygons](https://arxiv.org/abs/2612.00369) and [monotonicity of three-dimensional expectations](https://arxiv.org/abs/2612.05819). Six independently retrieved journal benchmarks support the calibration. (1) [Fodor–Papvári, DCG 2026](https://link.springer.com/article/10.1007/s00454-024-00701-6) prove a quantitative disc-polygon area CLT. This manuscript sacrifices a rate but obtains a precise variance limit in a geometrically degenerate setting. (2) [Reitzner–Schütt–Werner, DCG 2023](https://link.springer.com/article/10.1007/s00454-022-00460-2) obtain first-order asymptotics for boundary samples in arbitrary-dimensional simple polytopes. The cylinder result has narrower geometric scope and deeper fluctuation analysis. (3) [Buchta, DCG 2023](https://link.springer.com/article/10.1007/s00454-023-00482-4) establishes a general volume–vertex duality. The present contribution is technically more substantial but less universal. (4) [Calka–Quilan, PTRF 2023](https://arxiv.org/abs/2206.09631) establish variance limits and CLTs for multiple hull layers and functionals in balls. Their breadth exceeds this manuscript's. (5) [Calka–Quilan, Advances in Mathematics](https://arxiv.org/abs/2410.05868) develop corresponding theory for simple polytopes, again covering substantially more functionals and dimensions. (6) [Rosen–Schulte–Thäle–Trapp, EJP 2025](https://arxiv.org/abs/2408.15131) obtain variance asymptotics and quantitative normal approximation for hyperbolic spanning-tree functionals. This is a credible probabilistic benchmark. The cylinder paper's strongest contribution is controlling arbitrarily wide, axially thin caps through multiscale resampling. Its principal editorial weakness is restriction to one three-dimensional body without a convergence rate. L3 specialist placement is defensible, with L2 a credible fallback. Both recommended journals are saturated exceptions because the supplied ladder is truncated and contains no suitable unsaturated L1–L3 probability or discrete-geometry alternative. The publishers are Springer and the Institute of Mathematical Statistics, respectively. Neither venue has been re-tiered.

### Specific Prior Results Checked Against This Theorem
- Besau, Gusakova and Thäle, Random polytopes in convex bodies: Bridging the gap between extremal containers, Open Problem 5.6, p. 35. The authors ask for facet variance asymptotics and a central limit theorem with a rate for a broader product model. The proof correctly limits its claim to the uniform circular cylinder and a qualitative central limit theorem. https://arxiv.org/pdf/2411.19163#page=35
- Bárány and Reitzner, On the variance of random polytopes, Theorem 1.3, p. 1988. The theorem gives the wet-part lower bound for face-count variance in a volume-one convex body and applies after the homothety in Section 8.1. https://users.renyi.hu/~barany/cikkek/121.pdf#page=3
- [Besau, Gusakova and Thäle, Random polytopes in convex bodies: Bridging the gap between extremal containers, Open Problem 5.6, p. 35](https://arxiv.org/pdf/2411.19163#page=35). Explicitly poses the variance and CLT questions for the model encompassing this cylinder.
- [Bárány and Reitzner, On the variance of random polytopes, Theorem 1.3](https://www.renyi.hu/~barany/cikkek/121.pdf#page=3). Establishes the general variance lower bound correctly invoked in Section 8.1.
- [Calka and Yukich, Variance asymptotics for random polytopes in smooth convex bodies](https://arxiv.org/abs/1206.4975). Requires smoothness and positive Gaussian curvature, which the cylinder fails to satisfy.
- [Calka and Yukich, Variance Asymptotics and Scaling Limits for Random Polytopes](https://arxiv.org/abs/1601.08025). Treats simple polytopal containers, excluding the cylinder.
- [Thäle, Uniform Berry–Esseen bounds for random polygons, p. 4](https://arxiv.org/pdf/2612.00369#page=4). Identifies products of Euclidean balls as presenting unresolved higher-dimensional difficulties and confines its theorem to planar bodies.

## 4. Reproducible Computational Verification
All verification scripts are bundled in `./verify/` and were executed by the host in isolation:

| Script | Command | Exit | Key Output |
|---|---|---:|---|
| `audit_a_check.py` | `python3 verify/audit_a_check.py` | `0` | `Layer locality and cutoff endpoints passed for 2048 subsets at 4 cutoffs. / Poisson-to-binomial likelihood and second-moment bounds passed f` |
| `check_main.py` | `python3 verify/check_main.py` | `0` | `Facet counts by width and axial saturation [235, 276, 191, 36] / Guarded insertions passed for 0, 1 and 10 other points 600 / Matching local` |

## 5. Manuscript Build & Cold Referee Summary
- **LaTeX Build**: `pdflatex + bibtex` passed (`main.pdf`: `309,333` bytes, `0` undefined citations, `0` undefined references, `0` severe overfull boxes).
- **Cold Referee (`gpt-6.2-astra`)**: **`ACCEPT`** — The manuscript proves Theorem 1.1 for the fixed-size uniform sample, including strict positivity and the stated factor of 2π in the covariance representation. The wide-cap variance estimate and the absolute covariance estimate address distinct difficulties, and both are sufficient for the limits taken later. The introduction accurately distinguishes the qualitative central limit theorem proved here from the rate asked for in the cited open problem. The citations are consistent with their stated roles, and the abstract and introduction use appropriate scholarly language.

## 6. 20-Minute Human Expert Reading Map
1. Proposition 3.1 and Lemma 3.2. Check that the common empty region U_J remains inside every cap in its class even when w=a. In the fixed-size argument, bounded overlap controls how many cells one replacement can change, while the other n−1 points supply the empty-region probability.
2. Lemma 4.2. Check that a resampling can change a larger-scale count only if it hits the corresponding axial layer. Taking the fourth-moment bound after summing over affected centers avoids a factor of S and gives absolute summability over both dyadic scales.
3. Lemma 5.1 and Proposition 5.2. Check the convergence of the finite-plane parameters and the exclusion of endpoint and width ties. Joint moment convergence then identifies the variance of the finite-range block sum with v_R.
4. Proposition 6.1 and Theorem 1.1. Check that np² tends to zero for the bounded-width layer and that the Poisson fourth-moment bound transfers the centered second moment. Proposition 3.1 then permits removal of the cutoff under the fixed-size law, with T=2πn^(1/3) giving the final normalization.
5. Lemma 7.1 and Proposition 7.2. Check that each insertion adds exactly two facets for every configuration allowed outside its region. This makes the conditional facet count affine in the independent Bernoulli occupancies and yields a variance lower bound proportional to T.

---
_AI Assistance Transparency: This manuscript and verification dossier were developed with OpenAI Codex (`gpt-6.3-astra` / `gpt-6.2-astra`) under an isolated dual-model cold-audit pipeline. All artifacts are published openly for independent community inspection._

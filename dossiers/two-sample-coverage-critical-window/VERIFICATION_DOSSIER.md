# Verification & Adversarial Audit Dossier
## `two-sample-coverage-critical-window`

> **Verification Status**: Automated Dual-Model Cold Audit (`gpt-6.2-astra` + `gpt-6.3-astra`) + Host LaTeX Build + Cold Referee (`ACCEPT`) — **Pending Final Human Mathematician Sign-Off**.
> **Target Calibration**: **L2 (Electronic Journal of Probability)** · Backup: **L2 (Journal of Theoretical Probability)** · Desk-Reject Risk: `MEDIUM`

---

## 1. Main Theorem & Scope Integrity
- **Scope Narrowed from Motivating Problem**: `NO`
- **Proved Theorem**: The full joint weak limit is proved. For t≤s its CDF is exp{−e^(−s)−L e^(−s/2)/√π−aλ(s−t)e^(−t)−L bλ(s−t)e^(−t/2)}. Equations (1)–(3) of PROOF_NOTE.md give the explicit Poisson half-plane expectations. Both functions are continuous, vanish at zero, and are strictly positive for every positive argument.
- **Explicitly Remaining Open**: None.
- **Scope Audit Note**: The proof retains every original hypothesis, the critical sampling regime, the exact joint CDF, both explicit Poisson half-plane expectations, and the required positivity and vanishing properties. Continuity, marginal distributions, limiting sampling intensities and the conditional missed-coverage probability are additional results. No substantive proof gap was identified in this review.

## 2. Adversarial Stress-Test Record (What Tried to Break This Proof)
### Caught & Resolved During Pipeline Review
- `2026-12-29T15:07:45Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T15:10:51Z` — `audit_b_done` flagged **`REVISE`** (next stage: `AUDIT`)
- `2026-12-29T15:11:46Z` — `audit_a_done` flagged **`REVISE`** (next stage: `PROVE`)
- `2026-12-29T15:17:56Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T15:28:48Z` — `audit_a_done` flagged **`REVISE`** (next stage: `PARKED`)
- `2026-12-31T07:09:43Z` — `prove` R2 returned **`PROVED`** -> `AUDIT`

### Independent Cold-Review Clearances
- **[Cold Audit A (gpt-6.2-astra, Adversarial + Code)] Verdict: PASS**: The proof establishes the joint CDF in (2) with the coefficients in (3). The inverse-area identities give the constants 1 and 1/√π. The shifted-radius bound in Section 6 controls arbitrarily small vacant regions before passing to complete coverage. Atomlessness of the extinction threshold gives continuity, and the explicit angular events prove strict positivity for every positive gap. The diagonal case and the passage to fixed sample sizes also hold. Both verification scripts passed. In the new independent verify/audit_a_check.py, depth sampling and boundary-endpoint sampling gave 0.13149 and 0.13225 for b₁.₈(2.4). The cited works establish the continuum marginal, related vacant-cell limits, and the regime m/n→τ. I found no prior proof of the stated critical-window joint law.
- **[Cold Audit B (gpt-6.3-astra, Independent Math + Novelty)] Verdict: PASS**: The proof is rigorous and establishes the claimed joint weak limit. The inverse-area normalizations, boundary-depth scaling, conditional localization, Laplace-transform factorization, passage to complete coverage, and de-Poissonization are valid. The extinction argument establishes continuity and strict positivity as claimed. Independent literature searches found established results for the continuum marginal, proportional two-sample regime, and whole-plane vacant-cell limits, but no equivalent critical-window joint theorem. The coupled two-level vacancy analysis and depth-dependent boundary contribution constitute a substantive novel contribution.

## 3. Novelty Boundary & Prior-Work Comparison
Fresh literature searches found no existing theorem establishing this joint critical-window law. [Penrose (2023)](https://doi.org/10.1007/s00440-022-01182-5) establishes the continuum marginal. [Higgs, Penrose and Yang (2025)](https://doi.org/10.1007/s11009-025-10165-7) assumes m/n tends to a finite positive constant, which excludes the present regime. [Penrose and Yang (2026)](https://doi.org/10.1007/s10687-026-00529-8) extends continuum coverage to variable radii. [Molchanov (1996)](https://doi.org/10.1080/17442509608834068) establishes antecedents for the local vacant-cell geometry. The substantive novelty is the coupled two-level vacancy analysis and depth-dependent boundary contribution. Five recent benchmarks from the recommended journals support L2 calibration. [Intersections of Randomly Translated Sets, JTP 2025](https://doi.org/10.1007/s10959-024-01371-z) develops a related Poisson hyperplane limit, while this paper additionally derives global coverage extremes. [Joint Extremes of Inversions and Descents, JTP 2025](https://doi.org/10.1007/s10959-025-01407-y) provides a comparable joint-extremes contribution in another setting. [Poisson-Laguerre Tessellations, EJP 2025](https://doi.org/10.1214/25-EJP1320) develops broader cell-distribution theory. [The Radial Spanning Tree in Hyperbolic Space, EJP 2025](https://doi.org/10.1214/25-EJP1385) offers stronger quantitative estimates for a specialized geometric model. [Central Limit Theorems for Local Functionals of Dynamic Point Processes, EJP 2026](https://doi.org/10.1214/26-EJP1496) treats a broader class of local functionals. The present paper has comparable technical substance and a particularly clean probabilistic interpretation, but limited dimensional and geometric generality. The broader scope and convergence rates of [Penrose and Yang, AAP 2025](https://doi.org/10.1214/25-AAP2210) make L3 an ambitious target. Both recommended journals are marked saturated because every suitable probability journal in the supplied ladder is saturated. Their publishers are distinct, IMS and Springer respectively.

### Specific Prior Results Checked Against This Theorem
- Penrose, Random Euclidean coverage from within (2023). The planar continuum marginal agrees in both constants. https://doi.org/10.1007/s00440-022-01182-5
- Higgs, Penrose and Yang, Covering One Point Process with Another (2025). The two-sample theorem assumes m/n→τ∈(0,∞). https://doi.org/10.1007/s11009-025-10165-7
- Hall, Distribution of size, structure and number of vacant regions in a high-intensity mosaic (1985). https://doi.org/10.1007/BF02451430
- Calka, Michel and Paroux, Refined convergence for the Boolean model (2009). https://doi.org/10.1239/aap/1261669579
- Penrose and Yang, On the rate of convergence in the Hall-Janson coverage theorem (2026). https://doi.org/10.1007/s13226-026-01082-7
- [Penrose (2023), Random Euclidean coverage from within, Theorem 3.1](https://arxiv.org/abs/2101.06306) establishes the continuum marginal.
- [Higgs, Penrose and Yang (2025), Covering One Point Process with Another](https://link.springer.com/article/10.1007/s11009-025-10165-7) treats the proportional regime m/n tending to a finite positive constant.
- [Hall (1985), Distribution of size, structure and number of vacant regions in a high-intensity mosaic](https://link.springer.com/article/10.1007/BF02451430) establishes foundational high-intensity vacancy results.
- [Calka, Michel and Paroux, Refined convergence for the Boolean model](https://arxiv.org/abs/0804.3088) develops the planar conditioned vacant-component limit.
- [Penrose and Yang, On the rate of convergence in the Hall-Janson coverage theorem](https://arxiv.org/abs/2405.16461) concerns whole-space Boolean coverage.

## 4. Reproducible Computational Verification
All verification scripts are bundled in `./verify/` and were executed by the host in isolation:

| Script | Command | Exit | Key Output |
|---|---|---:|---|
| `audit_a_check.py` | `python3 verify/audit_a_check.py` | `0` | `depth=None, max conditional log-void errors: [0.556259, 0.203589, 0.065871, 0.0201] / depth=0.0, max conditional log-void errors: [0.420771,` |
| `check_main.py` | `python3 verify/check_main.py` | `0` | `interior /   inverse area 1.02857, target 1.00000, sample sd/sqrt(n) 0.06573 /   delta=0.0  mean ratio 1.00000, target 1.00000, lambda=1 coe` |

## 5. Manuscript Build & Cold Referee Summary
- **LaTeX Build**: `pdflatex + bibtex` passed (`main.pdf`: `291,107` bytes, `0` undefined citations, `0` undefined references, `1` severe overfull boxes).
- **Cold Referee (`gpt-6.2-astra`)**: **`ACCEPT`** — Theorem 1.1 proves the requested joint weak limit. The coupled half-plane intersections give explicit coefficients, and the extinction argument establishes continuity, vanishing at zero, and strict positivity at every positive gap. The proof also justifies the passage from vacant area to complete coverage, where convergence of Laplace transforms alone would leave a gap. The abstract and introduction describe the proved scope accurately and use appropriate scholarly language.
- **Minor Items Flagged Before Journal Submission**:
  - The host build reports one severe overfull box. Inspect the corresponding PDF line before sign-off and reflow it if it crosses the margin.
  - The five references are consistent with their uses in the text. I did not independently verify the DOI records.

## 6. 20-Minute Human Expert Reading Map
1. In Lemma 2.1, check that atomlessness of the extinction threshold justifies replacing zero area by emptiness at each fixed shift. In Lemma 2.2, follow the horizontal translation that reduces the boundary inverse-area integral to the expected reciprocal base length, giving the constant 1/√π.
2. In Lemmas 3.1 and 3.2, check that conditioning at depth h/q produces both the weight exp(−2ch) and the clipping line z₂ = −h. The angular restriction on the centres and the clipping line on the vacant set serve distinct roles.
3. In Proposition 4.1, check the separation distances in the conditional factorization. The inner areas and the vacancy event use centres within 3r_s/2, the outer areas use centres beyond 2r_s, and Lemma 3.2 controls the discarded middle area.
4. In Lemma 5.1, check the lower bound on the rescaled vacant area at level s−ε whenever coverage fails at level s. This bound justifies taking the limits in the order n→∞, v→∞, then ε↓0. The proof of Theorem 1.1 handles the diagonal separately and keeps the radii fixed in the Poisson-count sandwich.
5. In Lemma 6.1 and Corollary 1.2, trace the survival identity into the conditional failure probability. The resulting exponent is finite by Lemma 2.2 and strictly positive on surviving cells, giving both strict inequalities claimed in the abstract.

---
_AI Assistance Transparency: This manuscript and verification dossier were developed with OpenAI Codex (`gpt-6.3-astra` / `gpt-6.2-astra`) under an isolated dual-model cold-audit pipeline. All artifacts are published openly for independent community inspection._

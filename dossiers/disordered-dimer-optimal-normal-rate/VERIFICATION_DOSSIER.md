# Verification & Adversarial Audit Dossier
## `disordered-dimer-optimal-normal-rate`

> **Verification Status**: Automated Dual-Model Cold Audit (`gpt-6.2-astra` + `gpt-6.3-astra`) + Host LaTeX Build + Cold Referee (`ACCEPT`) — **Pending Final Human Mathematician Sign-Off**.
> **Target Calibration**: **L4 (Journal of Combinatorial Theory, Series B)** · Backup: **L3 (IEEE Transactions on Information Theory)** · Desk-Reject Risk: `HIGH`

---

## 1. Main Theorem & Scope Integrity
- **Scope Narrowed from Motivating Problem**: `NO`
- **Proved Theorem**: For every finite D ≥ 2 and nondegenerate probability law μ on ℝ, there exist constants c,C > 0 depending only on D and μ such that every finite simple graph of maximum degree at most D with m ≥ 1 edges satisfies cm ≤ Var(F_G) ≤ Cm and the standardized F_G has Kolmogorov distance at most C/√m from the standard normal distribution. No moment or graph-growth assumptions are required. For disjoint edges with two-point disorder, the distance is at least 1/(8√m).
- **Scope Audit Note**: The final theorem preserves every original quantifier, including arbitrary bounded-degree graphs, unrestricted nondegenerate edge disorder, linear variance and the optimal Kolmogorov rate. The explicit lower bound strengthens the requested sharpness statement. The claim concerning Lam–Sen's open questions is appropriately restricted to edge disorder alone. No substantive proof gap was identified in the supplied argument.

## 2. Adversarial Stress-Test Record (What Tried to Break This Proof)
### Caught & Resolved During Pipeline Review
- `2026-12-29T13:49:33Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T13:52:16Z` — `audit_b_done` flagged **`REVISE`** (next stage: `AUDIT`)
- `2026-12-29T13:53:53Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T13:56:01Z` — `audit_b_done` flagged **`REVISE`** (next stage: `AUDIT`)
- `2026-12-31T06:07:06Z` — `prove` R2 returned **`PROVED`** -> `AUDIT`

### Independent Cold-Review Clearances
- **[Cold Audit A (gpt-6.2-astra, Adversarial + Code)] Verdict: PASS**: The proof establishes the linear variance bounds and the optimal Kolmogorov rate with constants depending only on D and μ. The two cutoffs can be chosen in the stated order, and Hölder’s inequality controls the mixed-difference sum without assuming independence between path mass and exceptional-edge counts. The variance argument allows negative one-edge responses. The Stein argument handles atoms at the threshold, and the binomial jump gives the claimed lower bound of 1/(8√m). The new independent script in verify/audit_a_check.py passed 25,344 exact conditioning checks and 1,574 exact child-message ratio checks, including 512 nonzero changes at exactly k good internal vertices. The floating-point propagation checks and both companion scripts also passed.
- **[Cold Audit B (gpt-6.3-astra, Independent Math + Novelty)] Verdict: PASS**: The proof is rigorous and establishes the claimed theorem, including the uniform variance bounds, optimal Kolmogorov rate, and explicit sharpness example. The key contribution is the two-cutoff argument establishing the uniform L² bound (10) on sums of absolute mixed differences. Its parameter choices are consistent, and the argument accommodates unbounded activities without moment assumptions or independence between overlapping deletion trees. The variance comparison and product-space normal approximation are valid, including for atomic disorder. Live literature searches found no existing proof or routine corollary covering the full statement. The result resolves the relevant open questions of Lam and Sen for edge disorder alone.

## 3. Novelty Boundary & Prior-Work Comparison
Fresh literature searches found no prior theorem establishing the complete result. [Dey–Krishnan](https://arxiv.org/abs/2109.12716) established the averaged-count CLT on cylinders. [Lam–Sen (2024)](https://onlinelibrary.wiley.com/doi/full/10.1002/rsa.21256) obtained the relevant variance lower bound for Gaussian edge disorder and a CLT under growth restrictions. Their third Section 4 question explicitly identifies both extensions addressed here. The principal novelty is the uniform mixed-difference estimate (10), which simultaneously eliminates graph-growth and disorder-moment restrictions. The normal approximation machinery substantially follows [Lachièze-Rey–Peccati](https://arxiv.org/abs/1505.04640). With the supplied benchmark lists empty, six independently retrieved journal papers inform calibration. In JCTB, [Davies–Jenssen–Perkins (2021)](https://www.sciencedirect.com/science/article/pii/S0095895621000617) resolve major extremal matching conjectures with broader combinatorial consequences. [Lichev–Mitsche–Perarnau (2024)](https://arxiv.org/abs/2202.02274) establish multiple new percolation threshold phenomena. [Molloy–Surya–Warnke (2026)](https://www.sciencedirect.com/science/article/abs/pii/S0095895625000577) develop a transferable switching technique for random graph processes. The present paper has comparable technical ingenuity but narrower demonstrated impact. In IEEE Transactions on Information Theory, [Yu–Polyanskiy (2024)](https://arxiv.org/abs/2211.15242) resolve several cavity-equation conjectures, [Lei Yu (2024)](https://arxiv.org/abs/2205.07596) establishes general sharp concentration exponents, and [Bhattacharya–Mukherjee–Ray (2025)](https://arxiv.org/abs/2110.02949) derive sharp Ising detection thresholds. These have broader information-theoretic applications. The manuscript merits specialist L3 consideration. JCTB is an ambitious submission, and IEEE has substantial topical-fit risk. Every explicitly listed specialist probability journal is saturated, leaving no comfortable unsaturated fallback on the supplied ladder.

### Specific Prior Results Checked Against This Theorem
- Dey and Krishnan, Theorem 1.6, proves the cylinder-graph CLT for the Gibbs mean number of unpaired vertices. https://arxiv.org/pdf/2109.12716#page=5
- Lam and Sen, Proposition 1.5, Corollary 1.6, and Section 4, establish the standard Gaussian variance bound and the subexponential-growth CLT, and explicitly ask about exponential growth and non-Gaussian edge weights. https://arxiv.org/pdf/2208.02151#page=27
- Lachièze-Rey and Peccati, Theorem 4.2, supplies the product-space Kolmogorov framework. Applying it here requires the graph-uniform mixed-difference estimate proved in Section 2. https://arxiv.org/pdf/1505.04640#page=10
- [Lam and Sen, Central Limit Theorem in Disordered Monomer-Dimer Model, Theorem 1.4, Proposition 1.5 and Corollary 1.6](https://arxiv.org/pdf/2208.02151#page=5) establish weaker results with additional distributional and growth hypotheses.
- [Lam and Sen, Section 4](https://arxiv.org/pdf/2208.02151#page=27) explicitly pose the exponential-growth CLT and non-Gaussian variance lower bound as open questions.
- [Dey and Krishnan, Disordered Monomer-Dimer Model on Cylinder Graphs, Theorem 1.6](https://arxiv.org/pdf/2109.12716#page=5) establish the corresponding qualitative CLT on cylinder graphs.
- [Lachièze-Rey and Peccati, New Berry-Esseen bounds for functionals of binomial point processes, Theorem 4.2](https://arxiv.org/pdf/1505.04640) provide the general normal-approximation framework adapted in Section 4.

## 4. Reproducible Computational Verification
All verification scripts are bundled in `./verify/` and were executed by the host in isolation:

| Script | Command | Exit | Key Output |
|---|---|---:|---|
| `audit_a_check.py` | `python3 verify/audit_a_check.py` | `0` | `4095 edge assignments, 25344 matching conditionings, 4698 negative responses (exact). / 1574 exact child ratio checks, 1076 changed, 512 cha` |
| `check_main.py` | `python3 verify/check_main.py` | `0` | `m=1, exact identities passed, negative B cases=0 / m=2, exact identities passed, negative B cases=0 / m=3, exact identities passed, negative` |
| `check_sharpness.py` | `python3 verify/check_sharpness.py` | `0` | `420 exact checks passed, including 11 cases with an atom on the boundary.` |

## 5. Manuscript Build & Cold Referee Summary
- **LaTeX Build**: `pdflatex + bibtex` passed (`main.pdf`: `310,559` bytes, `0` undefined citations, `0` undefined references, `0` severe overfull boxes).
- **Cold Referee (`gpt-6.2-astra`)**: **`ACCEPT`** — The proof establishes the linear variance bounds and the uniform Kolmogorov rate under the stated assumptions. The two activity thresholds control the total path-tree perturbation even on graphs with exponential growth, and the variance argument accommodates edge responses of either sign. The disjoint-edge example proves the stated sharpness constant. The citations are consistent with their uses, the comparison with prior work is appropriately limited to edge disorder, and the abstract and introduction use scholarly language.

## 6. 20-Minute Human Expert Reading Map
1. Lemmas 3.1 and 3.2. Check the order of parameter choices. The first threshold fixes the decay factor ρ, after which the second threshold can give the required r-th moment of the exceptional-edge count without changing ρ.
2. Lemma 3.3 and Proposition 1.2. Follow a nonzero child perturbation to the first node where the replaced edge is outgoing. The last good internal vertex bounds the log change by L_K, and the preceding k−1 good vertices reduce it to ε. This justifies using the original coefficients in the root estimate.
3. Lemmas 4.1 and 4.2. Trace how the thermal variance bound yields a lower bound on the sum of expected absolute edge responses. The separated-weight event then gives I₁ ≥ c₁m, and the Hoeffding decomposition converts this into a variance lower bound using I₂ = O(m).
4. Lemma 5.1. In the conditional variance estimate, fix B before taking the L² norm so that all mixed differences in the sum share one hybrid base vector. In the indicator estimate, check that swapping the two copies of coordinate j gives the factor 2 multiplying E[J(Y)H_*], including when Y has an atom at the test point.
5. Theorem 1.1. For disjoint edges, the quenched mean is an affine function of a binomial variable. Chebyshev’s inequality gives an atom of mass at least 1/(4√m), and continuity of Φ gives the claimed distance of at least 1/(8√m).

---
_AI Assistance Transparency: This manuscript and verification dossier were developed with OpenAI Codex (`gpt-6.3-astra` / `gpt-6.2-astra`) under an isolated dual-model cold-audit pipeline. All artifacts are published openly for independent community inspection._

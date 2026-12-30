# Verification & Adversarial Audit Dossier
## `plane-tree-distinct-fringe-clt`

> **Verification Status**: Automated Dual-Model Cold Audit (`gpt-6.2-astra` + `gpt-6.3-astra`) + Host LaTeX Build + Cold Referee (`ACCEPT`) — **Pending Final Human Mathematician Sign-Off**.
> **Target Calibration**: **L3 (Random Structures & Algorithms)** · Backup: **L2 (Algorithmica)** · Desk-Reject Risk: `MEDIUM`

---

## 1. Main Theorem & Scope Integrity
- **Scope Narrowed from Motivating Problem**: `NO`
- **Proved Theorem**: For uniformly random rooted ordered trees, Var(D_n) ~ (2/π − 1/2)n and (D_n − E[D_n])/√n converges in distribution to N(0, 2/π − 1/2).
- **Scope Audit Note**: Exact match. The model, equivalence relation, centering, normalization, variance constant and both asymptotic conclusions are preserved. No additional hypotheses were introduced. The supplied proof excerpt ends prematurely, but its uniform complex MGF convergence and Proposition 4 suffice to complete both conclusions.

## 2. Adversarial Stress-Test Record (What Tried to Break This Proof)
### Caught & Resolved During Pipeline Review
- `2026-12-29T12:42:15Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`

### Independent Cold-Review Clearances
- **[Cold Audit A (gpt-6.2-astra, Adversarial + Code)] Verdict: PASS**: The proof establishes both claims with v = 2/π − 1/2. The conditional occupancy argument gives Var(D_n − X_n) = O(n/m) without assuming independence across subtree sizes. The moving-root coefficient estimate is uniform on the stated complex disk, which justifies taking the first two derivatives of the limiting transform. The resulting variance and Gaussian limit transfer to D_n through the centered L² bound. Both verification scripts exited successfully. The new independent script, verify/audit_a_check.py, checked exact occupancy bounds and all cutoff moments through n = 11, then tested the variance and complex transform at 12 sizes straddling powers of four through n = 1025.
- **[Cold Audit B (gpt-6.3-astra, Independent Math + Novelty)] Verdict: PASS**: The proof is rigorous and establishes both claimed limits with the correct constant. I verified the factorial moments, conditional occupancy argument, centered L² approximation, uniform complex coefficient estimate, singularity derivatives, and convergence of moments and characteristic functions. The key contribution is Proposition 4 combined with the growing-cutoff analysis in Lemma 5. The literature search found first-order results for precisely this statistic and central limit theorems for related additive functionals, but no existing proof or routine corollary establishing the claimed fluctuations.

## 3. Novelty Boundary & Prior-Work Comparison
Fresh searches found no prior proof of the stated variance asymptotic or CLT. Six published benchmarks support this assessment. (1) [Seelbach Benkner and Wagner, Algorithmica 2022](https://doi.org/10.1007/s00453-022-01013-y) establish first-order asymptotics and concentration for distinct fringe subtrees across broader models. Their conditional independence argument is prior art. The present centered approximation delivers a substantial second-order advance. (2) [Berzunza Ojeda, Holmgren and Janson, RSA 2025](https://doi.org/10.1002/rsa.70001) establish multivariate CLTs for prescribed fringe types with greater model generality. The present statistic introduces global deduplication and a growing cutoff. (3) [Broadcasting-induced colorings of preferential attachment trees, RSA 2023](https://doi.org/10.1002/rsa.21142) develops multiple fluctuation laws including colored fringe counts, exceeding this manuscript in breadth. (4) [Distribution of tree parameters by martingale approach, CPC 2022](https://doi.org/10.1017/S0963548321000523) supplies a more reusable normality framework for labelled trees. (5) [On the peel number and the leaf-height of Galton–Watson trees, CPC 2023](https://doi.org/10.1017/S0963548322000128) treats several natural tree statistics with broader offspring assumptions, while this manuscript obtains sharper distributional information for one statistic. (6) [Fill and Janson, EJP 2022](https://doi.org/10.1214/22-EJP831) analyze a much broader family of additive subtree-size functionals. Their scope and technical depth exceed the present contribution. The [November 2026 growing-fringe preprint](https://arxiv.org/abs/2604.06012) addresses prescribed growing targets, degree statistics and sizes, leaving the distinct-shape aggregate unresolved. RSA is a credible but ambitious primary target. Algorithmica has the strongest direct precedent. The principal editorial weakness is restriction to a single Catalan family. The centered occupancy estimate makes the result sufficiently original and nontrivial to justify submission.

### Specific Prior Results Checked Against This Theorem
- Seelbach Benkner and Wagner, Distinct Fringe Subtrees in Random Trees (2022), establishes first-order growth in expectation and with high probability. https://doi.org/10.1007/s00453-022-01013-y
- Seelbach Benkner’s 2023 dissertation, Chapter 4, explicitly identifies the variance for uniform plane trees as open. https://d-nb.info/1309289670/34#page=90
- Berzunza Ojeda, Holmgren and Janson study occurrence counts for a prescribed growing tree, degree statistic, or size. https://arxiv.org/abs/2604.06012
- Kortchemski and Vetter study Poisson approximation for rare local patterns. https://arxiv.org/abs/2607.22291
- Seelbach Benkner and Wagner, [Distinct Fringe Subtrees in Random Trees](https://arxiv.org/pdf/2105.04231), Algorithmica (2022), Corollary 1. Establishes the expectation and high-probability first-order asymptotic for the same plane-tree statistic. The proof of Lemma 2 also uses conditional independence at a fixed size.
- Janson, [Asymptotic normality of fringe subtrees and additive functionals in conditioned Galton–Watson trees](https://arxiv.org/pdf/1312.1211), Theorems 1.5 and 1.13. Establishes related additive-functional CLTs, without directly supplying the growing-cutoff result or the centered occupancy approximation required here.
- Bousquet-Mélou et al., [XML Compression via DAGs](https://arxiv.org/pdf/1309.5927), Theorem 29. Gives average minimal-DAG node counts for labelled unranked trees, encompassing the corresponding first-order enumeration.

## 4. Reproducible Computational Verification
All verification scripts are bundled in `./verify/` and were executed by the host in isolation:

| Script | Command | Exit | Key Output |
|---|---|---:|---|
| `audit_a_check.py` | `python3 verify/audit_a_check.py` | `0` | `Exact occupancy and all cutoff moments passed for n=1..11. / Checked 12 threshold cases. Maximum \|Var(X)/n-v_m\| 0.00820555, maximum complex ` |
| `check_main.py` | `python3 verify/check_main.py` | `0` | `n  trees  Var(D)/n   Var(X)/n   Var(D-X)/n /  4      5  0.1000000  0.1000000  0.0000000 /  5     14  0.1061224  0.1071429  0.0132653 /  6   ` |

## 5. Manuscript Build & Cold Referee Summary
- **LaTeX Build**: `pdflatex + bibtex` passed (`main.pdf`: `255,362` bytes, `0` undefined citations, `0` undefined references, `0` severe overfull boxes).
- **Cold Referee (`gpt-6.2-astra`)**: **`ACCEPT`** — The manuscript proves both claims. The centered occupancy estimate makes the error in replacing D_n by X_n negligible on the √n scale. The uniform complex coefficient estimate then gives convergence of both the variance and the distribution, with the stated constant 2/π − 1/2. The minimal-DAG interpretation follows from the one-to-one correspondence between nodes and distinct fringe shapes. The abstract and introduction accurately describe the result, and the AI disclosure identifies both mathematical and editorial contributions.
- **Minor Items Flagged Before Journal Submission**:
  - The citation attributions are consistent with their stated roles. I did not independently verify the precise question attributed to Section 4.7 of the 2023 thesis or the bibliographic record for arXiv:2604.06012.

## 6. 20-Minute Human Expert Reading Map
1. Lemmas 2 and 3. Check that the factorial-moment formula gives Var(N_k) ≤ E N_k, including at n = 2k. In the pruning argument, every filling preserves all fringe sizes outside the marked positions, which justifies conditioning only on N_k.
2. Lemma 4 and Proposition 5. Check the two occupancy bounds on opposite sides of the cutoff. Summing standard deviations by the L² triangle inequality gives Var(D_n − X_n) = O(n/m) without requiring independence across sizes.
3. Lemma 7. Check that the unique zero satisfies |ρ−1| = O(m⁻²), leaving room for |ρ|(1+1/(2m)) ≤ 1+1/m. This margin gives the Cauchy bound on the convolution coefficients uniformly for complex s.
4. Proposition 8. Recompute L_m''(0) = (2m+1/2)c_m²−1/2. After substituting s = t/√n, the cubic remainder in the exponent is O(m⁴/√n) for bounded t. Uniform convergence on a complex circle then justifies taking the first two moments.
5. Remark 6 and Theorem 1. Along n = 4^m the mean correction exceeds the √n scale, so separate centering matters. Check that the final L² comparison uses Var(D_n − X_n), which transfers both the variance limit and the centered normal law.

---
_AI Assistance Transparency: This manuscript and verification dossier were developed with OpenAI Codex (`gpt-6.3-astra` / `gpt-6.2-astra`) under an isolated dual-model cold-audit pipeline. All artifacts are published openly for independent community inspection._

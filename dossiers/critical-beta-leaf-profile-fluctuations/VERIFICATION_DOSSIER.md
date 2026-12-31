# Verification & Adversarial Audit Dossier
## `critical-beta-leaf-profile-fluctuations`

> **Verification Status**: Automated Dual-Model Cold Audit (`gpt-6.2-astra` + `gpt-6.3-astra`) + Host LaTeX Build + Cold Referee (`ACCEPT`) — **Pending Final Human Mathematician Sign-Off**.
> **Target Calibration**: **L3 (Annals of Applied Probability)** · Backup: **L2 (Journal of Theoretical Probability)** · Desk-Reject Risk: `MEDIUM`

---

## 1. Main Theorem & Scope Integrity
- **Scope Narrowed from Motivating Problem**: `NO`
- **Proved Theorem**: The full conjecture holds. Under a common fragmentation coupling, (M_n−μ_n)/L converges in L¹ to the nondegenerate entropy martingale limit Z, and the expected supremum of the scaled profile translation error converges to zero. Consequently, the requested joint convergence holds. Both annealed local limit estimates, including the first lattice difference, are also proved.
- **Scope Audit Note**: The stated theorem preserves every original requirement, including the full lattice supremum, exact centering, normalization, joint convergence and specified nondegenerate entropy limit. It strengthens both convergence assertions to L¹ and adds two uniform annealed local limit estimates. The supplied proof excerpt ends during Section 6, and workspace policy prevented reading the remainder. This is a scope and novelty assessment, with final proof verification outstanding.

## 2. Adversarial Stress-Test Record (What Tried to Break This Proof)
### Caught & Resolved During Pipeline Review
- `2026-12-29T13:58:39Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T14:02:14Z` — `audit_b_done` flagged **`REVISE`** (next stage: `AUDIT`)
- `2026-12-29T14:10:27Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T14:31:05Z` — `referee_draft` flagged **`MAJOR_REVISION`**, triggering targeted manuscript revision
- `2026-12-29T14:38:56Z` — `referee_draft` flagged **`MAJOR_REVISION`**, triggering targeted manuscript revision

### Independent Cold-Review Clearances
- **[Cold Audit A (gpt-6.2-astra, Adversarial + Code)] Verdict: PASS**: The proof establishes both L¹ conclusions in (1), their joint convergence, and both uniform lattice estimates in (2). The key conditioning in (17) is valid: after the early large jump sizes are fixed, their times remain independent uniforms, and the later count depends on those sizes only through their sum. The resulting Fourier decay controls the full inversion range, including the first-difference multiplier. At the growing cut, the concentration and bad-line bounds remain negligible after scaling by s²/L. All three verification scripts passed. The new verify/audit_a_check.py independently matched the exact joint law of (D_m,D_n) for all 28 pairs with 1 ≤ m ≤ n ≤ 7, checked the Fourier time factorization in 24 cases, and verified the entropy variance constant numerically.
- **[Cold Audit B (gpt-6.3-astra, Independent Math + Novelty)] Verdict: PASS**: The proof is mathematically sound. The tagged-leaf coupling, compensated Poisson estimates, Fourier decay lemma, uniform lattice inversion, and sampled-cut concentration establish the claimed stronger L¹ conclusions. In particular, the conditioning argument in (17) preserves the independence needed for Fourier cancellation, and the error bounds in (18)–(20) are sufficient uniformly over all depths. The entropy martingale and Sackin limit have prior attribution. The uniform random-translation theorem appears genuinely novel and is not a routine consequence of the existing tagged-depth CLTs or general profile expansions. The original Zenodo manuscripts by He and Shmalo were inaccessible, so their attribution was verified through Schubr's explicit discussion.

## 3. Novelty Boundary & Prior-Work Comparison
Fresh searches found no existing theorem establishing this uniform random translation for critical beta-splitting trees. Five recent published benchmarks support the calibration. (1) [Aldous–Pittel, AAP 2025](https://doi.org/10.1214/24-AAP2112) establish tagged-height CLTs, moments and correlations in exactly this model. The proposed result substantially advances their fluctuation theory. (2) [Bellin et al., AAP 2025](https://doi.org/10.1214/25-AAP2190) develop height asymptotics under freezing, with broader structural analysis but a less directly comparable observable. (3) [Iksanov–Nikitin–Yakymiv, ECP 2026](https://doi.org/10.1214/26-ECP766) establish joint tagged-height CLTs through occupancy methods. Their representation substantially overlaps the preliminary machinery here. (4) [Stufler, JTP 2025](https://doi.org/10.1007/s10959-025-01419-8) obtains geometric scaling and local limits for supertrees, supporting the backup's appetite for substantial model-specific tree asymptotics. (5) [Althaus–Hartung–Steiner, JTP 2026](https://doi.org/10.1007/s10959-026-01519-z) analyze broadcasting across recursive tree families, offering greater model breadth but a different fluctuation problem. The closest conceptual precedent is [Kabluchko–Marynych–Sulzbach, AAP 2017](https://doi.org/10.1214/17-AAP1285), whose Edgeworth expansions already exhibit analogous random profile corrections for one-split branching random walks. Their framework does not directly cover the present critical depth scales. The December 2026 [Schubr preprint](https://research.luminaryoddities.org/LO-2026-0603/v/4) establishes a related martingale limit for within-tree variance, a distinct statistic. The strongest novelty is the uniform Fourier decay and its conversion into a whole-profile entropy-driven fluctuation theorem. L3 is defensible given the exact-model precedent and technical advance. The single-model scope and established conceptual precedents make L4 unrealistic.

### Specific Prior Results Checked Against This Theorem
- Aldous and Pittel prove the tagged edge-depth CLT. https://arxiv.org/abs/2302.05066
- Aldous and Janson develop the homogeneous fragmentation representation and identify its dislocation measure. https://arxiv.org/abs/2412.09655
- Iksanov, Nikitin and Yakymiv use occupied gaps to obtain joint tagged-height CLTs. https://arxiv.org/abs/2510.17343
- Schubr, edition 7, Remark 1.6, explicitly credits Z. He with the entropy martingale identification and records the same limit for the Sackin index. I verified the attribution in the remark. The primary Zenodo record it cites has been removed. https://doi.org/10.5281/zenodo.25646369
- Shmalo independently gives convergence with all moments for the centered Sackin index on the n log n scale. https://doi.org/10.5281/zenodo.24237789
- Schubr reports an L² martingale limit for fluctuations of the within-tree variance. https://doi.org/10.5281/zenodo.25644860
- Kabluchko, Marynych and Sulzbach give profile expansions for other random tree models. I found no uniform random-translation theorem for the critical beta-splitting lattice profile in the sources checked. https://arxiv.org/abs/1606.03920
- [Aldous and Pittel, The Critical Beta-splitting Random Tree: Heights and Related Results](https://arxiv.org/abs/2302.05066) establishes tagged-depth moments and CLTs.
- [Aldous and Janson, The Critical Beta-splitting Random Tree III](https://arxiv.org/abs/2412.09655) develops the exchangeable fragmentation representation.
- [Iksanov, Nikitin and Yakymiv, Some central limit theorems for critical beta-splitting tree](https://arxiv.org/abs/2510.17343) establishes the occupied-gap representation and joint tagged-leaf CLTs.
- [Barbour and Gnedin, Regenerative Compositions in the Case of Slow Variation](https://arxiv.org/abs/math/0505171) provides prior work on Poissonized occupied-gap fluctuations.
- [Schubr, edition 7, Remark 1.6](https://research.luminaryoddities.org/LO-2026-0590/v/7/files/b2_index_limit_law_critical_beta_splitting_ed7_package.pdf) explicitly attributes the entropy-martingale identification and Sackin limit to Z. He and an independent limit law to Y. Shmalo.
- [Schubr, edition 4, Theorem 8.1](https://research.luminaryoddities.org/LO-2026-0603/v/4/files/leaf_height_variance_critical_beta_splitting_ed4.pdf) reports a related within-tree variance fluctuation theorem.
- [Kabluchko, Marynych and Sulzbach, General Edgeworth expansions with applications to profiles of random trees](https://arxiv.org/abs/1606.03920) establishes general profile expansions under analytic convergence and Fourier decay hypotheses that are not automatically available for this model.

## 4. Reproducible Computational Verification
All verification scripts are bundled in `./verify/` and were executed by the host in isolation:

| Script | Command | Exit | Key Output |
|---|---|---:|---|
| `audit_a_check.py` | `python3 verify/audit_a_check.py` | `0` | `Exact joint depth laws from pruned trees and ordered jump occupancies agree for all 28 pairs 1 <= m <= n <= 7. / Direct two-jump quadrature ` |
| `check_entropy.py` | `python3 verify/check_entropy.py` | `0` | `Entropy identity, Jensen bound and sampled log-mass variance passed (80 cases).` |
| `check_main.py` | `python3 verify/check_main.py` | `0` | `Exact split, tagged-depth, and occupancy checks passed through n=32. / Exact tagged block checks passed through n=32.` |

## 5. Manuscript Build & Cold Referee Summary
- **LaTeX Build**: `pdflatex + bibtex` passed (`main.pdf`: `332,138` bytes, `0` undefined citations, `0` undefined references, `0` severe overfull boxes).
- **Cold Referee (`gpt-6.2-astra`)**: **`ACCEPT`** — The manuscript proves the full conjecture. The nested-sample comparison gives the precision needed for a first-order translation, and the fragmentation cut identifies its coefficient with the same entropy martingale limit as the centered mean depth. The Fourier bounds support both annealed local limits, including the sign of the first lattice difference. The expected-supremum bound, joint convergence, and rounded integer translation follow at the stated scales. The abstract and introduction accurately describe the results and distinguish the profile theorem from prior work on the Sackin index.
- **Minor Items Flagged Before Journal Submission**:
  - The citation details are internally consistent. I could not independently verify the external records. At sign-off, check the edition-specific attributions to Schubr’s Remark 1.6 and Theorem 8.1 and to Shmalo’s Theorem 1.2. The proofs are independent of these attributions.

## 6. 20-Minute Human Expert Reading Map
1. Lemmas 3.2 and 3.3. The common occupancy marks give an expected error of O(√L log L) for the nested depth difference. The integrated tagged process used for the central approximation has variance exactly s_n².
2. Lemma 4.1. On the good event, replacing the early large-point tests by their count leaves the later characteristic function dependent only on the total early loss. Conditional on the fractions, the jump times are still independent uniforms. Their average supplies the intermediate-frequency decay.
3. Proposition 5.1 and Theorem 1.2. In the profile comparison, the nested coupling supplies the displacement factor before Gaussian approximation. Under the stated inversion convention, the shift multiplier gives +xφ(x), while the forward lattice difference gives −xφ(x).
4. Lemmas 6.1 and 6.2. The T term from visible depth cancels the leading entropy contribution. The exceptional-line estimate is for the expected fraction of labels on those lines, which is the weight needed even after multiplying profile errors by O(L²).
5. Lemma 6.3 and Theorem 1.1. Summing conditional coordinate variances bounds the squared supremum by the sum of squared sample weights in expectation. At T = 8 log L this permits removal of the conditional means at the claimed scale and gives both convergences on the common coupling.

---
_AI Assistance Transparency: This manuscript and verification dossier were developed with OpenAI Codex (`gpt-6.3-astra` / `gpt-6.2-astra`) under an isolated dual-model cold-audit pipeline. All artifacts are published openly for independent community inspection._

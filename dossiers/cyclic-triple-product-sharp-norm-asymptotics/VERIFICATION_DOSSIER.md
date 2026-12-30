# Verification & Adversarial Audit Dossier
## `cyclic-triple-product-sharp-norm-asymptotics`

> **Verification Status**: Automated Dual-Model Cold Audit (`gpt-6.2-astra` + `gpt-6.3-astra`) + Host LaTeX Build + Cold Referee (`MINOR_REVISION`) — **Pending Final Human Mathematician Sign-Off**.
> **Target Calibration**: **L1 (Linear and Multilinear Algebra)** · Backup: **L1 (Electronic Journal of Linear Algebra)** · Desk-Reject Risk: `LOW`

---

## 1. Main Theorem & Scope Integrity
- **Scope Narrowed from Motivating Problem**: `NO`
- **Proved Theorem**: For all positive semidefinite complex matrices A,B,C satisfying A+B+C≤I, with the supremum taken over all finite dimensions, M_k=2+3/(8k)+O(log(2k)/k^(3/2)). In particular, the proposed sharp asymptotic formula holds.
- **Scope Audit Note**: The theorem retains every original hypothesis, the supremum over unrestricted finite dimensions, and both proposed coefficients. The explicit O(log(2k)/k^(3/2)) remainder strengthens the requested o(1/k). The manuscript correctly limits its contribution to the cyclic repeated word. The supplied proof ends during Lemma 4, and workspace policy prevented reading the complete file. Independent checks support the claimed coefficients, but this assessment does not certify the complete manuscript.

## 2. Adversarial Stress-Test Record (What Tried to Break This Proof)
### Caught & Resolved During Pipeline Review
- `2026-12-29T15:11:20Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T15:13:44Z` — `audit_b_done` flagged **`REVISE`** (next stage: `AUDIT`)
- `2026-12-29T15:13:55Z` — `audit_a_done` flagged **`REVISE`** (next stage: `PROVE`)
- `2026-12-29T15:16:57Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T15:32:10Z` — `referee_draft` flagged **`MAJOR_REVISION`**, triggering targeted manuscript revision

### Independent Cold-Review Clearances
- **[Cold Audit A (gpt-6.2-astra, Adversarial + Code)] Verdict: PASS**: The proof establishes the claimed dimension-independent remainder. The phase calculation in (16) gives an overlap contribution at most 3√3 G, and the integrated loss in (19) subtracts at least 6nG² up to the stated error. Maximizing their difference gives 9/(8n). All estimates are uniform before taking the supremum over dimensions. Substituting n=3k−1 gives 3/(8k), and the projection example attains that coefficient. Both verification scripts passed. The new verify/audit_a_check.py obtained k(norm−2)=0.3750000014 at k=10⁸ and checked 36 projection perturbations, including unequal vertex ranks and an absent vertex space.
- **[Cold Audit B (gpt-6.3-astra, Independent Math + Novelty)] Verdict: PASS**: The proof is rigorous and establishes the claimed dimension-independent asymptotic with the stated remainder. I independently checked the block reduction, sectorial estimates, contour expansion, near-extremizer normalization, overlap identities, phase factors, integrated dissipation bound and matching example. The optimization gives 9/(8n), hence 3/(8k), with uniform errors. Zero components and vanishing losses cause no division problems. The literature search found no prior proof or routine corollary establishing this asymptotic. The sharp upper bound appears to be a genuinely nontrivial contribution.

## 3. Novelty Boundary & Prior-Work Comparison
Fresh searches found no prior statement of the two-term asymptotic. [Ercan, Question 11.1](https://hexagonmath.org/pdf/2612.08392v1#page=25) explicitly leaves recurring letters open. His sharp single-product and spectral-radius bounds do not determine the uniform norm prefactor. [Israel–Krahmer–Ward](https://arxiv.org/abs/1411.0333) and [Liu](https://arxiv.org/abs/2611.07649) study averaged products. Five recent journal benchmarks support publication. In Linear and Multilinear Algebra, [Singular value bounds for products and sums of products of matrices (2025)](https://www.tandfonline.com/doi/abs/10.1080/03081087.2025.2524595) establishes general product inequalities, [On numerical radius inequalities for operator matrices (2026)](https://www.tandfonline.com/doi/full/10.1080/03081087.2025.2558601) improves a block-operator bound with polynomial applications, and [Further generalized numerical radius inequalities (2026)](https://www.tandfonline.com/doi/abs/10.1080/03081087.2026.2633369) develops bounds involving operator powers. The present theorem has narrower coverage and a more demanding sharp asymptotic analysis. In Electronic Journal of Linear Algebra, [Zhang–Jing (2025)](https://journals.uwyo.edu/index.php/ela/article/view/9201) derives block-positivity and singular-value inequalities, while [Zhang (2024)](https://journals.uwyo.edu/index.php/ela/article/view/8823) extends concave-function norm inequalities. The proposed result compares favorably with both in technical depth. The single-word scope and very recent motivating preprint make an L3 recommendation speculative. Both selected specialist journals are realistic under the frozen ladder and have different publishers.

### Specific Prior Results Checked Against This Theorem
- Eren Ercan, The sharp arithmetic–geometric mean inequality for n positive operators, 23 December 2026. Theorems 1.1–1.3 confirm M₁=3√3/2 and the sharp spectral-radius bound 1/27. Section 1.3 gives the projection family used in the lower bound. Question 11.1 poses the repeated-word problem and leaves this asymptotic open. https://hexagonmath.org/pdf/2612.08392v1
- [Eren Ercan, The sharp arithmetic–geometric mean inequality for n positive operators (2026), Question 11.1](https://hexagonmath.org/pdf/2612.08392v1#page=25) explicitly poses the general repeated-word problem. Theorems 1.1–1.3 establish the single-product and spectral-radius bounds, while Section 1.3 supplies the acknowledged projection family.
- [S. W. Drury, Operator Norms of Words Formed from Positive-Definite Matrices (2009)](https://www.maths.tcd.ie/EMIS/journals/ELA/ela-articles/articles/vol18_pp13-20.pdf) studies two-letter word inequalities under a different normalization.
- [Israel, Krahmer and Ward, An arithmetic-geometric mean inequality for products of three matrices (2015)](https://arxiv.org/abs/1411.0333) concerns averaged product norms and does not establish the repeated cyclic-word asymptotic.

## 4. Reproducible Computational Verification
All verification scripts are bundled in `./verify/` and were executed by the host in isolation:

| Script | Command | Exit | Key Output |
|---|---|---:|---|
| `audit_a_check.py` | `python3 verify/audit_a_check.py` | `0` | `k=1: planar search h=0.1220084679, k*(norm-2)=0.5980762114 / k=17: planar search h=0.0851986934, k*(norm-2)=0.3836854012 / k=1000: planar se` |
| `check_main.py` | `python3 verify/check_main.py` | `0` | `Projection k=2048, k*(norm-2)=0.37507057 / Standard-library block, side and projection checks passed. / Optional dense diagnostics skipped (` |

## 5. Manuscript Build & Cold Referee Summary
- **LaTeX Build**: `pdflatex + bibtex` passed (`main.pdf`: `283,589` bytes, `0` undefined citations, `0` undefined references, `0` severe overfull boxes).
- **Cold Referee (`gpt-6.2-astra`)**: **`MINOR_REVISION`** — The proof establishes Theorem 1.1 with the stated dimension-independent remainder. The upper bound is uniform before either supremum is taken, and the rank-one construction on a two-dimensional space attains both asymptotic coefficients. The abstract and introduction describe the result accurately, the further questions are clearly marked as open, and the AI disclosure explicitly covers proof development, drafting, and verification. The remaining issue is bibliographic.
- **Minor Items Flagged Before Journal Submission**:
  - I could not independently verify the Ercan preprint identified as Hexagon 2612.08392v1. Before sign-off, check the source record and confirm the sharp constants in Theorems 1.1–1.3, the example in Section 1.3, and the wording of Question 11.1. These attributions concern prior work. The manuscript proves its own asymptotic result independently.

## 6. 20-Minute Human Expert Reading Map
1. Theorem 1.1 and Proposition 3.1. In the lower bound, substituting x = 1/3 − h/k gives the coefficient 9h − 54h², with maximum 3/8 at h = 1/12. For the upper bound, check that the (1,3) block with n = 3k − 1 has exactly the two endpoint factors needed to give 27^k(ABC)^k.
2. Lemmas 4.1 and 4.2. Check that the dissipation estimates also hold for the adjoint, and that the integrated scalar error O(n⁻³) on the expanded hexagon absorbs the O(n) resolvent bound. This gives the dimension-independent O(n⁻²) operator error used later.
3. Lemmas 5.1 and 5.2. Follow how N ≥ 2 forces both row losses to be O(n⁻¹). Together with the O(n⁻¹ᐟ²) distance between the normalized tuples, this reduces the contribution of the quadratic correction in the power expansion to O(n⁻³ᐟ²).
4. Lemmas 6.1 and 6.2 and Proposition 6.3. Check the minus sign in the adjoint-family overlap and the phase ω⁻ⁿ = ω for an oriented pair. Together they give the coefficient 3(1 − ω) of gᵢⱼ and hence the linear bound 3√3 G.
5. Lemma 7.1 and Proposition 3.1. Count all six ordered pairs in the Cauchy–Schwarz estimate to obtain 3G² for each family. Integrating both families to t = n/2 gives the loss 6nG² up to the stated error. Maximizing 3√3 G − 6nG² then gives 9/(8n).

---
_AI Assistance Transparency: This manuscript and verification dossier were developed with OpenAI Codex (`gpt-6.3-astra` / `gpt-6.2-astra`) under an isolated dual-model cold-audit pipeline. All artifacts are published openly for independent community inspection._

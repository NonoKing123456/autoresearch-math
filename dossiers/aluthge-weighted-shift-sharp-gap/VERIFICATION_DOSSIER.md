# Verification & Adversarial Audit Dossier
## `aluthge-weighted-shift-sharp-gap`

> **Verification Status**: Automated Dual-Model Cold Audit (`gpt-6.2-astra` + `gpt-6.3-astra`) + Host LaTeX Build + Cold Referee (`ACCEPT`) — **Pending Final Human Mathematician Sign-Off**.
> **Target Calibration**: **L2 (Linear Algebra and its Applications)** · Backup: **L1 (Electronic Journal of Linear Algebra)** · Desk-Reject Risk: `MEDIUM`

---

## 1. Main Theorem & Scope Integrity
- **Scope Narrowed from Motivating Problem**: `NO`
- **Proved Theorem**: The normalized strictly increasing half-line extremizer exists and is unique. Its increments satisfy x_i−x_{i−1}=Ar^{i−1}+O(r^{2i}) with A>0. For both parities, lim_{m→∞}(q−q_m)/r^m=(r⁻¹−r)A²/D∈(0,∞).
- **Scope Audit Note**: The theorem resolves the entire original problem, including the exact positive coefficient and parity independence. It additionally establishes attainment, uniqueness up to initial zeros, and a quantitative geometric tail estimate. The restriction to weighted cyclic shifts is stated correctly. No claim is made about optimal amplification over arbitrary matrices. I found no fatal mathematical gap in the supplied proof.

## 2. Adversarial Stress-Test Record (What Tried to Break This Proof)
### Caught & Resolved During Pipeline Review
- `2026-12-29T16:00:48Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T16:03:09Z` — `audit_b_done` flagged **`REVISE`** (next stage: `AUDIT`)
- `2026-12-29T16:04:00Z` — `audit_a_done` flagged **`REVISE`** (next stage: `PROVE`)
- `2026-12-29T16:06:26Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T16:08:42Z` — `audit_a_done` flagged **`REVISE`** (next stage: `PARKED`)
- `2026-12-31T07:22:53Z` — `prove` R2 returned **`PROVED`** -> `AUDIT`

### Independent Cold-Review Clearances
- **[Cold Audit A (gpt-6.2-astra, Adversarial + Code)] Verdict: PASS**: The proof establishes attainment, uniqueness up to initial zeros, a positive tail amplitude, and the common gap coefficient (r⁻¹−r)A²/D. The lower bound covers unequal run lengths and any number of unused edges. Its product-tail estimate justifies taking the path length to infinity before the cutoff K. The new independent verify/audit_a_check.py passed exact finite-grid tests for m=2 through 20 and computed a half-line coefficient of 1.38042704. Unrestricted finite-path searches gave scaled gaps of 1.38042972 at m=16 and 1.38042745 at m=17. The supplied check_main.py also passed. Global optimality follows from the proof’s deficit bounds.
- **[Cold Audit B (gpt-6.3-astra, Independent Math + Novelty)] Verdict: PASS**: The proof is rigorous and establishes the claimed theorem. The Bellman recursion, uniform curvature estimates, telescoping deficit decomposition, positive tail amplitude, and matching finite-length bounds all check out. The lower bound correctly handles asymmetric paths, discarded edges, and both parities without assuming symmetry. The exact coefficient (r⁻¹−r)A²/D follows with the stated normalization. Live literature searches confirmed that Nicolas explicitly leaves attainment and geometric decay open. I found no prior proof of the claimed asymptotic or evidence that it is a routine corollary.

## 3. Novelty Boundary & Prior-Work Comparison
Novelty appears genuine. [Zhang (2026)](https://arxiv.org/abs/2603.04655) establishes counterexamples and quantitative bounds. [Nicolas (2026), Problem 12.3](https://hexagonmath.org/pdf/2612.00219v1#page=22) explicitly leaves attainment and geometric decay open, predicting r through formal linearization. Fresh searches found no subsequent proof of the stated theorem. Five published comparisons support L2 calibration. (1) [Chien et al., LAA 2023](https://doi.org/10.1016/j.laa.2023.08.024) determine extremal cyclic arrangements in small dimensions. The present theorem has greater asymptotic depth. (2) [Gau, LAA 2024](https://doi.org/10.1016/j.laa.2023.11.017) resolves the corresponding maximizing-permutation conjecture in arbitrary dimension, a comparable specialized contribution. (3) [Marionnet, LAA 2026](https://doi.org/10.1016/j.laa.2026.02.007) studies the complementary minimization problem on weighted cyclic matrices, providing a particularly close subject benchmark. (4) [Nobori, LAA 2025](https://doi.org/10.1016/j.laa.2025.07.005) generalizes a Frobenius commutator inequality across a broader matrix class. The present work develops a more detailed extremal analysis within a narrower class. (5) [Liu, Zhai and Geng, ELA 2025](https://journals.uwyo.edu/index.php/ela/article/download/8885/6973/23901) establish sharp spectral extrema for both parities, a comparable example of specialized extremal matrix analysis. The Bellman construction and matching asymptotics justify L2, while limited demonstrated applicability beyond this quotient weakens the L3 case. Both recommended journals are marked saturated. The supplied ladder is truncated and contains no suitable unsaturated pair among its visible entries, so these are explicitly conditional recommendations retaining the frozen tiers and different publishers.

### Specific Prior Results Checked Against This Theorem
- Jérôme Nicolas, The sharp uniform Frobenius bound for self-commutators under Aluthge transforms, Hexagon 2612.00219v1 (2 December 2026). Theorem 7.5 gives the cycle reduction, Proposition 11.1 proves strict growth, and Theorem 11.2 with Corollary 11.3 identifies the half-line supremum. Problem 12.3 leaves attainment open. The discussion derives r by formal linearization and leaves extremal tail behavior open. https://hexagonmath.org/pdf/2612.00219v1#page=22
- Jérôme Nicolas, [The sharp uniform Frobenius bound for self-commutators under Aluthge transforms](https://hexagonmath.org/2612.00219v1), Hexagon 2612.00219v1, 2 December 2026. Theorem 7.5, Proposition 11.1, Theorem 11.2 and Corollary 11.3 establish the preceding reductions and supremum characterization.
- Nicolas, [Problem 12.3 and subsequent discussion, p. 22](https://hexagonmath.org/pdf/2612.00219v1#page=22). Attainment and geometric tail behavior remain explicitly open. The decay factor is predicted by formal linearization, without a sharp finite-length gap theorem.
- Zhang, [On a conjecture of λ-Aluthge transforms and Hilbert–Schmidt self-commutators](https://arxiv.org/abs/2603.04655), arXiv:2603.04655, March 2026. Earlier counterexamples and amplification bounds.

## 4. Reproducible Computational Verification
All verification scripts are bundled in `./verify/` and were executed by the host in isolation:

| Script | Command | Exit | Key Output |
|---|---|---:|---|
| `audit_a_check.py` | `python3 verify/audit_a_check.py` | `0` | `Exact full-grid checks passed for m=2 through 20, including internal zeros and flats. / Half-line q=1.2868739072753, r=0.3585596876325, pred` |
| `check_main.py` | `python3 verify/check_main.py` | `0` | `Exact edge and terminal identities passed. / Reference m=150   q=1.286873907275324997   r=0.358559687632456704 / A=0.459508924130200   D=0.3` |

## 5. Manuscript Build & Cold Referee Summary
- **LaTeX Build**: `pdflatex + bibtex` passed (`main.pdf`: `279,265` bytes, `0` undefined citations, `0` undefined references, `0` severe overfull boxes).
- **Cold Referee (`gpt-6.2-astra`)**: **`ACCEPT`** — The proof establishes uniqueness after removal of initial zeros, positivity of the tail amplitude A, and the stated gap constant for both parities. The lower bound applies to arbitrary finite maximizers and requires no symmetry assumption. The abstract and introduction accurately describe the results and use an appropriate scholarly tone.
- **Minor Items Flagged Before Journal Submission**:
  - I could not independently verify the two 2026 preprints. At sign-off, check the Zhang citation and the statement of Nicolas’s Theorem 7.5, which supplies the identification of the path quotient with the optimum over all weighted cyclic shifts. The manuscript proves the path asymptotic and half-line characterization directly.

## 6. 20-Minute Human Expert Reading Map
1. Lemma 2.1. Check that the curvature bounds give both the uniform residual estimate and T(s) = rs + O(s²) at the selected parameter. These estimates control the finite deficit and the infinite tail, respectively.
2. Lemma 3.1 and Proposition 3.2. The condition V(1) = b cancels the first-edge cost. Equality on the half-line then forces the recursion at every step, and summability of the logarithmic corrections gives A > 0.
3. Proposition 4.1. With m = 2L + g − 1, the optimized trial cost contributes h r^(1+g), which cancels the factor r^(−1−g) from f_L²/r^m for each parity.
4. Lemmas 5.1 and 5.2. The length bound permits at most two large runs, while reaching height one and returning to zero forces one in each direction. The discarded variation and the uniform tail estimate then give D_n → 2D.
5. Lemma 6.1 and Theorem 1.1. Check the completion of squares when the terminal edges meet and the bound when g ≥ 1 edges are discarded. The identity m = (L₁−1) + (L₂−1) + (1+g) yields the sharp lower constant even for unequal run lengths.

---
_AI Assistance Transparency: This manuscript and verification dossier were developed with OpenAI Codex (`gpt-6.3-astra` / `gpt-6.2-astra`) under an isolated dual-model cold-audit pipeline. All artifacts are published openly for independent community inspection._

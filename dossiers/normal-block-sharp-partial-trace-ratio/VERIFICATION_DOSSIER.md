# Verification & Adversarial Audit Dossier
## `normal-block-sharp-partial-trace-ratio`

> **Verification Status**: Automated Dual-Model Cold Audit (`gpt-6.2-astra` + `gpt-6.3-astra`) + Host LaTeX Build + Cold Referee (`MINOR_REVISION`) — **Pending Final Human Mathematician Sign-Off**.
> **Target Calibration**: **L3 (IEEE Transactions on Information Theory)** · Backup: **L2 (Numerical Linear Algebra with Applications)** · Desk-Reject Risk: `HIGH`

---

## 1. Main Theorem & Scope Integrity
- **Scope Narrowed from Motivating Problem**: `YES`
- **Proved Theorem**: For every n≥3, λ_n≤C_n≤L, where λ_n=max_{0≤q≤1} F_n(q) and L=(1+√2)/2. Equality C_n=λ_n holds for n=3 and every n≥28, with C_3=9/8. The maximizing parameter is unique. All extremizers in the proved dimensions are classified. The fixed-radius and equally spaced ray formulas hold in every dimension. With r=√2−1, the sharp asymptotic is L−C_n=L(1−r)r^{n−1}+O(n²r^{2n−4}).
- **Explicitly Remaining Open**: The unrestricted formula remains unresolved for 4≤n≤27.
- **Scope Audit Note**: The original conjecture requires equality for every n≥3. The manuscript proves equality for n=3 and n≥28, leaving exactly 24 dimensions unresolved. It explicitly acknowledges this gap. Both predicted special consequences are established, together with a sharp asymptotic, restricted-spectrum formulas and extremizer classifications in the proved dimensions. This is a substantial partial solution.

## 2. Adversarial Stress-Test Record (What Tried to Break This Proof)
### Caught & Resolved During Pipeline Review
- `2026-12-29T14:12:30Z` — `prove` R1 returned **`NARROWED_PROVED`** -> `AUDIT`
- `2026-12-29T14:16:12Z` — `audit_b_done` flagged **`REVISE`** (next stage: `AUDIT`)
- `2026-12-29T14:16:17Z` — `audit_a_done` flagged **`REVISE`** (next stage: `PROVE`)
- `2026-12-29T14:30:46Z` — `prove` R1 returned **`NARROWED_PROVED`** -> `AUDIT`
- `2026-12-29T14:34:40Z` — `audit_b_done` flagged **`REVISE`** (next stage: `AUDIT`)
- `2026-12-29T14:35:41Z` — `audit_a_done` flagged **`REVISE`** (next stage: `PARKED`)
- `2026-12-31T06:29:35Z` — `prove` R2 returned **`NARROWED_PROVED`** -> `AUDIT`

### Independent Cold-Review Clearances
- **[Cold Audit A (gpt-6.2-astra, Adversarial + Code)] Verdict: PASS**: The claimed partial theorem holds. In dimensions n≥28, the lower bound on every weight makes the final estimate force every radius to equal the unique maximizing parameter. The order-three cubic argument gives C₃=9/8 and its equality classification. The fixed-radius and equally spaced ray formulas, removal of the normalization, and asymptotic estimate also check out. The unrestricted formula remains open here for 4≤n≤27. All four verification scripts passed. The new verify/audit_a_check.py tested 78 order-three completions with exact characteristic polynomials, checked the product functional at repeated and near-boundary points by independent positive quadrature, and tested the asymptotic through n=180.
- **[Cold Audit B (gpt-6.3-astra, Independent Math + Novelty)] Verdict: PASS**: The claimed partial theorem is rigorous and appears genuinely novel. The scalar completion criterion, Blaschke-product remainder, equality classification, order-three argument, large-dimensional localization and stability estimates, and asymptotic expansion withstand independent scrutiny. I independently checked the critical numerical inequalities using rational arithmetic because the local verification script was inaccessible. The unrestricted conjecture remains unresolved for 4≤n≤27, as explicitly acknowledged. The literature search found related additive bounds and the previously known order-three lower-bound family, but no proof or routine derivation of the claimed sharp multiplicative results.

## 3. Novelty Boundary & Prior-Work Comparison
Fresh searches found no prior proof of the central multiplicative theorem. [Sababheh, Proposition 6.1](https://arxiv.org/pdf/2610.04377#page=15) already supplies the entire order-three lower-bound family, including 9/8. [Aouichaoui–Lee](https://arxiv.org/pdf/2609.20094#page=11) establish additive sharpness, while [Lahwate](https://arxiv.org/abs/2612.42388) treats Schatten exponents through three. The new contributions appear to be the multiplicative upper bounds, rigidity and unequal-radius argument. Six independently located journal benchmarks support a specialist L2 assessment. In IEEE Transactions on Information Theory, [Continuity Bounds for Quantum Entropies](https://doi.org/10.1109/TIT.2025.3586478), [Tight Relations and Equivalences Between Smooth Relative Entropies](https://doi.org/10.1109/TIT.2026.3661711) and [Observational Entropy of Quantum Correlations and Entanglement](https://doi.org/10.1109/TIT.2026.3700031) have broader explicit information-theoretic consequences. The manuscript has comparable extremal precision but narrower demonstrated applicability. Its strongest IEEE framing is the sharp maximum increase in marginal min-entropy under partial trace for the specified class of states. In Numerical Linear Algebra with Applications, [Angle-Free Cluster-Robust Ritz Value Bounds](https://doi.org/10.1002/nla.2607), [Quasiseparable LU Decay Bounds](https://doi.org/10.1002/nla.70044) and [Spectral Analysis of Block Diagonally Preconditioned Multiple Saddle-Point Matrices](https://doi.org/10.1002/nla.70110) connect spectral estimates to computational problems. This manuscript offers stronger equality analysis but lacks a comparable numerical application. The closest disciplinary benchmark is [Bourin–Lee, LAA 684 (2024)](https://doi.org/10.1016/j.laa.2023.12.012). That journal is excluded by the saturation constraint. Both selected venues are conditional fits from the visible truncated ladder. Neither is an ideal destination for the current presentation. The supplied benchmark lists were empty, and local access restrictions prevented inspection of the complete ladder or execution of the verification script.

### Specific Prior Results Checked Against This Theorem
- Gumus, Liu, Raouafi and Tam (2018) gave counterexamples to constant one. I verified the publisher record and corroborated the attribution in Lahwate’s paper. The publisher blocked direct access to the full text. https://doi.org/10.1016/j.laa.2018.03.046
- Bourin and Lee established additive spectral bounds. https://arxiv.org/abs/2111.15180
- Aouichaoui and Lee, Theorem 5.1, used a cyclic unitary of order three to prove sharpness of the additive radius coefficient. https://arxiv.org/pdf/2609.20094#page=11
- Sababheh, Proposition 6.1, already gives the entire order-three lower-bound family. Its ratio is 1+1/k−2/k², attaining 9/8 at k=4. The manuscript correctly credits this overlap. https://arxiv.org/pdf/2610.04377#page=15
- Lahwate proved the constant-one Schatten inequality for 1≤p≤3. https://arxiv.org/abs/2612.42388
- [Gumus, Liu, Raouafi and Tam (2018)](https://www.sciencedirect.com/science/article/pii/S0024379518301770) established counterexamples to constant one.
- [Bourin and Lee, Corollary 2.4](https://arxiv.org/pdf/2111.15180#page=5) established additive spectral bounds for normal off-diagonal blocks.
- [Aouichaoui and Lee, Theorem 5.1](https://arxiv.org/pdf/2609.20094#page=11) established sharpness of the additive radius coefficient using an order-three cyclic construction.
- [Sababheh, Proposition 6.1](https://arxiv.org/pdf/2610.04377#page=15) supplies the entire order-three lower-bound family, including 9/8. The proof note correctly acknowledges this overlap.
- [Lahwate (2026)](https://arxiv.org/abs/2612.42388) establishes the Schatten-norm inequality for 1≤p≤3, leaving the sharp operator-norm problem distinct.

## 4. Reproducible Computational Verification
All verification scripts are bundled in `./verify/` and were executed by the host in isolation:

| Script | Command | Exit | Key Output |
|---|---|---:|---|
| `audit_a_check.py` | `python3 verify/audit_a_check.py` | `0` | `Exact characteristic-polynomial tests passed for 78 order-three completions. / Positive quadrature reproduced the product functional, includ` |
| `check_constants.py` | `python3 verify/check_constants.py` | `0` | `Exact cutoff estimates passed for n >= 28. Loss in Section 9 < 4807 millionths.` |
| `check_main.py` | `python3 verify/check_main.py` | `0` | `Cyclic PSD and norm checks, residue identities and remainders passed. / n=3   peak=1.125000000000   best perturbed search=1.124999999624 / n` |
| `check_moments.py` | `python3 verify/check_moments.py` | `0` | `Cubic trace, rigidity, Fourier decomposition and angular estimates passed.` |

## 5. Manuscript Build & Cold Referee Summary
- **LaTeX Build**: `pdflatex + bibtex` passed (`main.pdf`: `349,490` bytes, `0` undefined citations, `0` undefined references, `0` severe overfull boxes).
- **Cold Referee (`gpt-6.2-astra`)**: **`MINOR_REVISION`** — The proofs support Theorems 1 and 2, including the extremizer classification in the claimed dimensions and the leading asymptotic correction. I checked the numerical comparisons at the threshold n = 28, including both localization tables and the final absorption estimate. The manuscript clearly leaves the unrestricted problem open for 4 ≤ n ≤ 27. The abstract and introduction use an appropriate scholarly tone. The remaining revisions concern citation precision and one clarification in the abstract.
- **Minor Items Flagged Before Journal Submission**:
  - Identify the version of Sababheh used for Proposition 6.1 and copy its title and proposition number from that version. The archived v1 record gives “An Extremal Formula for Elliptical Width and the Bourin–Lee Conjecture” and confirms the additive-defect result. I could verify the manuscript’s algebraic conversion to F₃(q), but could not independently confirm the proposition number in the version intended by the author. [Sababheh, arXiv:2610.04377v1](https://arxiv.org/abs/2610.04377v1)
  - In the abstract, specify that the fixed-radius formula Fₙ(q) assumes A+B=I. This distinguishes it from Theorem 2(2), where prescribing the same off-diagonal modulus while allowing the diagonal sum to vary gives λₙ.

## 6. 20-Minute Human Expert Reading Map
1. Proposition 6 and Lemma 7 (4 minutes). Follow the reverse implication of the scalar criterion through the positive normalization constant C₀. In the remainder identity, distinguish the circle mean R₀ from the real part m of the continuation at zero.
2. Theorem 2(1) (4 minutes). At equality, compare pole orders to exclude repeated points, then check how positive residues force the regular polygon. The final Vandermonde argument fixes the diagonal completion once the spectrum and eigenvector phases are fixed.
3. Proposition 8 (3 minutes). At s=5/4, check the argument for every minimizing five-tuple, including one initially containing an opposite-sign pair. The resulting spectrum is what permits the deduction NN*=I/16.
4. Proposition 9 and Lemma 10 (5 minutes). Check the strict disk inclusion at a distant radius and the derivative test at zero. These conditions must exclude a distant index even when its residual weight is zero.
5. Lemmas 11–12 and Proposition 13 (4 minutes). Trace how the lower bound on each weight and the estimate for Z control the weighted first variation. At n=28 the total loss in the coefficient of σ² is below 0.005, so the final inequality forces every radius to equal aₙ.

---
_AI Assistance Transparency: This manuscript and verification dossier were developed with OpenAI Codex (`gpt-6.3-astra` / `gpt-6.2-astra`) under an isolated dual-model cold-audit pipeline. All artifacts are published openly for independent community inspection._

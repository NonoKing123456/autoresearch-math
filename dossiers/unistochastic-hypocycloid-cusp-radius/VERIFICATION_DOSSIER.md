# Verification & Adversarial Audit Dossier
## `unistochastic-hypocycloid-cusp-radius`

> **Verification Status**: Automated Dual-Model Cold Audit (`gpt-6.2-astra` + `gpt-6.3-astra`) + Host LaTeX Build + Cold Referee (`ACCEPT`) — **Pending Final Human Mathematician Sign-Off**.
> **Target Calibration**: **L2 (Electronic Transactions on Numerical Analysis)** · Backup: **L2 (BIT Numerical Mathematics)** · Desk-Reject Risk: `HIGH`

---

## 1. Main Theorem & Scope Integrity
- **Scope Narrowed from Motivating Problem**: `NO`
- **Proved Theorem**: For every n ≥ 64, ρₙ ≥ 10⁻¹²n⁻³. For all sufficiently large n, an orthostochastic matrix has an eigenvalue outside Hₙ at distance (4π² + o(1))n⁻³ from ζₙ. Consequently ρₙ = Θ(n⁻³), with admissible constants c = 10⁻¹² and C = 40.
- **Scope Audit Note**: The theorem resolves the original problem in full. The lower bound covers every unistochastic matrix for n ≥ 64, and the escaping examples belong to the smaller orthostochastic class for every sufficiently large n. The constant 4π² describes the constructed examples. The manuscript correctly refrains from claiming that n³ρₙ converges to 4π².

## 2. Adversarial Stress-Test Record (What Tried to Break This Proof)
### Caught & Resolved During Pipeline Review
- `2026-12-29T13:14:33Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T13:17:18Z` — `audit_b_done` flagged **`REVISE`** (next stage: `AUDIT`)
- `2026-12-29T13:17:51Z` — `audit_a_done` flagged **`REVISE`** (next stage: `PROVE`)
- `2026-12-29T13:30:18Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T13:33:02Z` — `audit_b_done` flagged **`REVISE`** (next stage: `AUDIT`)
- `2026-12-29T13:33:25Z` — `audit_a_done` flagged **`REVISE`** (next stage: `PARKED`)
- `2026-12-31T06:08:10Z` — `prove` R2 returned **`PROVED`** -> `AUDIT`

### Independent Cold-Review Clearances
- **[Cold Audit A (gpt-6.2-astra, Adversarial + Code)] Verdict: PASS**: The proof establishes ρₙ ≥ 10⁻¹²n⁻³ for every n ≥ 64. The trace-error estimate retains the factor d², including at d = 0, and the final error coefficient is below 0.01 < 1/72. For the upper bound, the analytic root exists for every sufficiently large n. At the same real part, its height divided by the cusp height tends to 3/√2 > 1, proving escape at distance (4π² + o(1))n⁻³. Both verification scripts passed. The new verify/audit_a_check.py checked 84 signed trace estimates, 16 local eigenpairs with direct row residuals below 10⁻⁹⁵, and four escape examples through n = 10⁷.
- **[Cold Audit B (gpt-6.3-astra, Independent Math + Novelty)] Verdict: PASS**: The proof is mathematically rigorous. The quantitative trace deficit, eigenvector modulus estimates, reference diagonalization, weighted cancellation, and final constants all check out, including the degenerate cases a=0 and d=0. The orthostochastic construction yields the stated uniform asymptotic expansion and escapes the hypocycloid because the vertical-coordinate ratio tends to 3/√2. The principal novel contribution is the dimension-uniform local containment theorem for arbitrary unistochastic matrices. Live literature searches found established antecedents for the circulant case, interpolation construction, and leading Rudvalis eigenvalue displacement, but no prior proof or routine corollary establishing the claimed escape-radius asymptotics.

## 3. Novelty Boundary & Prior-Work Comparison
Fresh literature searches found no prior proof of the stated Θ(n⁻³) theorem. [Życzkowski et al.](https://arxiv.org/abs/nlin/0112036) supply the interpolation construction, [Rajchel-Mieldzioć et al., Theorem 20](https://arxiv.org/abs/2101.11288) establish containment for doubly circulant unistochastic matrices, and [Jiang, Lemma 5.1](https://arxiv.org/abs/2611.01597) gives the shuffle eigenvalue's leading displacement. The genuinely substantial contribution is uniform containment for arbitrary unistochastic matrices through the quadratic stability and cancellation estimates. The upper bound is a comparatively modest refinement of known work. Five independently retrieved benchmarks support specialist L2 calibration. [Liesen and Ramme, ETNA 2024](https://doi.org/10.1553/etna_vol60s276) derive structural spectral restrictions for nonsymmetric matrices, comparable in depth. [Miodragović et al., ETNA 2024](https://doi.org/10.1553/etna_vol60s364) develop more broadly applicable eigenspace perturbation bounds. [Hadjidimos et al., ETNA 2024](https://doi.org/10.1553/etna_vol60sA1) determine a precise cyclic spectral convergence domain with greater direct computational relevance. [Huhtanen and Nevanlinna, BIT 2025](https://doi.org/10.1007/s10543-025-01064-x) offer a broader eigenvalue framework. [Kressner and Plestenjak, BIT 2024](https://doi.org/10.1007/s10543-024-01033-w) connect perturbation theory to three numerical algorithms. This manuscript has competitive technical depth but narrower applicability. Both selected journals are unsaturated and have different publishers. Their numerical emphasis creates substantial editorial risk because the manuscript currently establishes a purely theoretical spectral result. Neither is an ideal topical fit under the frozen exclusions.

### Specific Prior Results Checked Against This Theorem
- Rajchel-Mieldzioć et al., Theorem 20 and Eq. (73), establish global containment for matrices arising from circulant unitaries. The proof here establishes local containment uniformly over all unitaries. https://arxiv.org/pdf/2101.11288#page=11
- Życzkowski et al., Appendix D, give the orthostochastic interpolation used in the escape construction and describe its extension to adjacent dimensions. https://arxiv.org/pdf/nlin/0112036#page=20
- Jonasson, §4.1.1 with k = 2, gives the characteristic equation and the leading displacement of the single-card root. https://arxiv.org/pdf/math/0607124#page=13
- Jiang, Lemma 5.1, gives the same root with log λₙ = 2πi/n − 4π²/n³ + O(n⁻⁴). The proof here computes the imaginary term needed for the cusp comparison. https://arxiv.org/pdf/2611.01597#page=15
- Wilson, Lemma 3, gives the corresponding leading displacement for the lifted Rudvalis shuffle at p = 1/2. https://emis.de/ft/41557#page=5
- [Rajchel-Mieldzioć et al., Algebraic and geometric structures inside the Birkhoff polytope, Theorem 20 and Eq. (73)](https://arxiv.org/pdf/2101.11288#page=11) establishes hypocycloid containment for doubly circulant unistochastic matrices.
- [Życzkowski et al., Random unistochastic matrices, Appendix D](https://arxiv.org/pdf/nlin/0112036#page=20) gives the orthostochastic interpolation underlying the escape construction.
- [Jonasson, Biased random-to-top shuffling, §4.1.1](https://arxiv.org/pdf/math/0607124#page=13) derives the characteristic equation and leading displacement for k=2.
- [Wilson, Mixing time of the Rudvalis shuffle, Lemma 3](https://emis.de/ft/41557#page=5) establishes the corresponding lifted eigenvalue asymptotics.
- [Jiang, Cutoff and a Gaussian-shift profile for the Rudvalis shuffle, Lemma 5.1](https://arxiv.org/pdf/2611.01597#page=15) gives the same spectral equation and leading displacement.

## 4. Reproducible Computational Verification
All verification scripts are bundled in `./verify/` and were executed by the host in isolation:

| Script | Command | Exit | Key Output |
|---|---|---:|---|
| `audit_a_check.py` | `python3 verify/audit_a_check.py` | `0` | `84 signed trace estimates passed / local n=64, sign=-1, separation=1, factor=0, boundary slack=1.90637e-111 / local n=64, sign=-1, separatio` |
| `check_main.py` | `python3 verify/check_main.py` | `0` | `n=    64  n^3 distance=39.2730844098  y/F=2.1091124182 / n=   100  n^3 distance=39.3917195618  y/F=2.1125287443 / n=   200  n^3 distance=39.` |

## 5. Manuscript Build & Cold Referee Summary
- **LaTeX Build**: `pdflatex + bibtex` passed (`main.pdf`: `301,574` bytes, `0` undefined citations, `0` undefined references, `0` severe overfull boxes).
- **Cold Referee (`gpt-6.2-astra`)**: **`ACCEPT`** — The proof establishes both bounds in Theorem 1.1. For containment, the trace margin and the comparison error both carry the factor d², so the argument remains valid when the eigenangles coalesce, including at d=0. For escape, Proposition 8.1 compares heights at the same real part and obtains a limiting ratio of 3/√2 > 1. The constant 4π² describes the constructed eigenvalue, and the manuscript correctly leaves the optimal constant for ρₙ open. I independently reproduced all four numerical rows of Table 1 to the displayed precision. The abstract and introduction use appropriate scholarly language.
- **Minor Items Flagged Before Journal Submission**:
  - External bibliographic records were unavailable for independent verification. At sign-off, confirm the arXiv identifier and Lemma 5.1 locator for Jiang’s 2026 preprint. The manuscript derives the root equation and its expansion in full.

## 6. 20-Minute Human Expert Reading Map
1. In Lemma 3.1, check the sign of the imaginary trace for d ≤ 1/2. This is what allows the fifth-order remainders to be subtracted while retaining the d² factor.
2. In Lemma 5.1, follow the coupled inequalities for L and R through absorption of the R term. The resulting bound ‖δ‖₂ ≤ 5a²d supplies one factor of d in the trace error.
3. In Lemmas 6.1–6.3, check how cyclic symmetry gives constant row and column sums for C⁰, and how the common row norm of Q⁰, at most a/√n, cancels the √n in the perturbation estimate.
4. In Proposition 7.2 and Theorem 1.1, check the cancellation of C⁰ and the final inequality a² + a + 3000na < 1/72. The proof retains d² throughout and never divides by it.
5. In Proposition 8.1, check the positive sign of the imaginary term 8π³/n⁴ and evaluate F at x(zₙ). Lemma 2.1 then turns the limiting height ratio into strict exclusion from Hₙ.

---
_AI Assistance Transparency: This manuscript and verification dossier were developed with OpenAI Codex (`gpt-6.3-astra` / `gpt-6.2-astra`) under an isolated dual-model cold-audit pipeline. All artifacts are published openly for independent community inspection._

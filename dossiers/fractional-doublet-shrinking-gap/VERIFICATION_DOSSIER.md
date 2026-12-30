# Verification & Adversarial Audit Dossier
## `fractional-doublet-shrinking-gap`

> **Verification Status**: Automated Dual-Model Cold Audit (`gpt-6.2-astra` + `gpt-6.3-astra`) + Host LaTeX Build + Cold Referee (`ACCEPT`) — **Pending Final Human Mathematician Sign-Off**.
> **Target Calibration**: **L1 (Applied Mathematics Letters)** · Backup: **L1 (Numerical Algorithms)** · Desk-Reject Risk: `HIGH`

---

## 1. Main Theorem & Scope Integrity
- **Scope Narrowed from Motivating Problem**: `NO`
- **Proved Theorem**: For every fixed 0<α<2, both proposed equivalents hold uniformly as g→0 and ng→∞, with relative errors O(g^((1+α)/2)+(ng)^(-α/(1+α))). The midpoint displacement is eventually positive and its ratio to the splitting is asymptotic to c_α(μ_n g)^(-α)/(2(1+2α)).
- **Scope Audit Note**: Both original equivalents are established with the prescribed constants for every fixed 0<α<2 and every sequence g→0 with ng→∞. The explicit relative error strengthens the requested conclusion. Eventual positivity and the midpoint-to-splitting ratio follow correctly. No additional growth condition or unrecorded mathematical gap was identified.

## 2. Adversarial Stress-Test Record (What Tried to Break This Proof)
### Caught & Resolved During Pipeline Review
- `2026-12-29T16:42:00Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T16:45:12Z` — `audit_b_done` flagged **`REVISE`** (next stage: `AUDIT`)
- `2026-12-29T16:46:03Z` — `audit_a_done` flagged **`REVISE`** (next stage: `PROVE`)
- `2026-12-29T16:55:50Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`

### Independent Cold-Review Clearances
- **[Cold Audit A (gpt-6.2-astra, Adversarial + Code)] Verdict: PASS**: Both equivalents hold with the claimed relative error for each fixed 0<α<2. Pairing n+j with n−j bounds the resonant contribution by O((ng)^(−1−α)), even when ng grows arbitrarily slowly. Continuity keeps the nth parity eigenvalues inside the isolated spectral window. Averaging then cancels the exact first-order shift, leaving the positive term ‖Kφ_n‖²/λ_n with the stated coefficient. The new independent sine-Galerkin test in verify/audit_a_check.py passed with and without SciPy. At α=1.8, n=96 and g=n^(−0.4), the measured-to-predicted ratios were 0.9931 for the splitting and 0.9877 for the midpoint. The supplied profile and lattice checks also passed. The larger numerical deviations at small α and modest ng are consistent with the slow fixed-α error bound.
- **[Cold Audit B (gpt-6.3-astra, Independent Math + Novelty)] Verdict: PASS**: The proof is rigorous for every fixed 0<α<2. The form reduction, half-line normalization, quasimode bootstrap, Laplace-transform estimates, reduced resolvent bounds, and eigenvalue index tracking all check out. Crucially, pairing n±j removes the otherwise problematic logarithmic loss, giving a uniform resolvent error O(h^(-α-β)) even when h=ng grows arbitrarily slowly. The exact cancellation of the linear perturbation leaves the stated positive midpoint coefficient with the claimed relative error. Live literature searches confirmed the cited ingredients but found no previous proof or routine corollary establishing these two shrinking-gap asymptotics. The uniform second-order result appears genuinely novel.

## 3. Novelty Boundary & Prior-Work Comparison
Fresh searches found no prior theorem establishing both shrinking-gap equivalents. [Kwaśnicki](https://arxiv.org/abs/1012.1133) established single-interval asymptotics. [Zhang (2026)](https://arxiv.org/abs/2608.23457) already proves the crucial eigenfunction approximation in equation (3.10). [Kwaśnicki–Wszoła (2026)](https://arxiv.org/abs/2609.24892) supplies the bracketing framework. [Andrews–Chen](https://arxiv.org/abs/2507.19016) treats degenerate perturbations of separated fractional wells at low energy. The credible novelty lies in the uniform paired resolvent estimate and the explicit second-order midpoint displacement. Six published benchmarks were independently located because both supplied search lists were empty. In Applied Mathematics Letters, [Gissler–Auger–Hansen (2024)](https://doi.org/10.1016/j.aml.2023.108951) studies structured eigenvalue perturbations, with a simpler finite-dimensional setting. [Zhang–Wang–Yang (2024)](https://doi.org/10.1016/j.aml.2023.108853) gives a comparably focused spectral theorem with reconstruction. [Bartolo et al. (2024)](https://doi.org/10.1016/j.aml.2024.109001) extends fractional magnetic existence theory. [Chorfi et al. (2025)](https://doi.org/10.1016/j.aml.2025.109548) characterizes a nonlinear spectral threshold. [Yuan (2026)](https://doi.org/10.1016/j.aml.2026.109871) obtains fractional boundary-value parameter estimates. The present quantitative two-scale result compares favorably in analytical difficulty. In Numerical Algorithms, [Aceto–Mazza (2026)](https://doi.org/10.1007/s11075-026-02359-y) develops fractional-operator preconditioners, illustrating the computational contribution required for that backup. The natural editorial strength is specialist L2, but the appropriate L2 journals are saturated. Applied Mathematics Letters (Elsevier) requires substantial compression to its [six-page limit](https://www.sciencedirect.com/journal/applied-mathematics-letters), achievable by citing the established interval machinery. Numerical Algorithms (Springer) is conditional on adding a genuine numerical method and validation. The visible unsaturated ladder offers no convincing second publisher for the unchanged theoretical manuscript. Workspace access was blocked, so the truncated ladder could not be supplemented.

### Specific Prior Results Checked Against This Theorem
- Kwaśnicki, Theorem 1.1 and Example 6.1, give the half-line transform and fractional phase. https://arxiv.org/abs/1006.0524
- Kwaśnicki, Theorem 1 and the interval quasimode construction, establish the single-interval asymptotic. https://arxiv.org/abs/1012.1133
- Kwaśnicki and Wszoła, Theorems 1.1–1.2, give the bracketing inequalities used to isolate the nth mode. https://arxiv.org/abs/2609.24892
- Zhang, §3, equation (3.10), gives the signed normalized eigenfunction estimate of order n^(−1−α). https://arxiv.org/abs/2608.23457
- Andrews and Chen study low-lying interactions between interval ground states. https://arxiv.org/abs/2507.19016
- Felli, Roychowdhury and Siclari study eigenbranches under vanishing-capacity perforations. Neither this result nor the other checked sources establishes the joint shrinking-gap midpoint law. https://arxiv.org/abs/2611.29580
- [Kwaśnicki, Spectral analysis of subordinate Brownian motions in half-line](https://arxiv.org/abs/1006.0524) establishes the half-line spectral profile.
- [Kwaśnicki, Eigenvalues of the fractional Laplace operator in the interval](https://arxiv.org/abs/1012.1133) establishes the single-interval asymptotics and quasimode construction.
- [Zhang, Eigenvalues and eigenfunctions of the fractional Laplacian on the interval, §3, equation (3.10)](https://arxiv.org/pdf/2608.23457) establishes the strengthened single-interval eigenfunction approximation used here.
- [Kwaśnicki and Wszoła, Dirichlet–Neumann bracketing for nonlocal operators](https://arxiv.org/abs/2609.24892) establishes the relevant spectral bracketing.
- [Felli, Roychowdhury and Siclari, On the splitting of fractional Dirichlet eigenvalues in perforated domains](https://arxiv.org/abs/2611.29580) treats fixed eigenbranches under vanishing-capacity perforations, a different asymptotic regime.
- [Accornero and Enciso, Absence of uniform nodal domain bounds for eigenfunctions of the restricted fractional Laplacian](https://arxiv.org/abs/2612.37920) uses component interactions for low eigenvalues in planar domains and does not establish the claimed high-frequency asymptotics.

## 4. Reproducible Computational Verification
All verification scripts are bundled in `./verify/` and were executed by the host in isolation:

| Script | Command | Exit | Key Output |
|---|---|---:|---|
| `audit_a_check.py` | `python3 verify/audit_a_check.py` | `0` | `alpha   n      ng   split/theory  midpoint/theory  refinement /  0.30  16   2.773       2.680572         5.324163      0.0454 /  0.30  17   ` |
| `check_main.py` | `python3 verify/check_main.py` | `0` | `Parity checks passed. Ratios are measured / predicted. / alpha sites    n    gap        split     midpoint /  0.30    96   15  0.250     2.8` |
| `check_profile.py` | `python3 verify/check_profile.py` | `0` | `alpha   phase err    G(0) err    mass err /  0.05   -1.110e-16   +1.776e-15   -2.776e-17 /  0.10   +0.000e+00   +1.554e-15   +2.776e-17 /  0` |
| `standard_library.py` | `python3 verify/standard_library.py` | `0` | `` |

## 5. Manuscript Build & Cold Referee Summary
- **LaTeX Build**: `pdflatex + bibtex` passed (`main.pdf`: `256,351` bytes, `0` undefined citations, `0` undefined references, `0` severe overfull boxes).
- **Cold Referee (`gpt-6.2-astra`)**: **`ACCEPT`** — The proof establishes both equivalents with the stated uniform relative error, assuming the cited single-interval eigenfunction estimate. The paired resolvent bound controls the remainder at the smaller midpoint scale even when ng grows arbitrarily slowly. The leading coefficients, eventual positivity, and midpoint-to-splitting ratio follow. The abstract and introduction describe the proved regime accurately and use appropriate scholarly language.
- **Minor Items Flagged Before Journal Submission**:
  - I could not independently verify the recent arXiv records or their equation numbers. The priority for source verification is Zhang’s Proposition 3.2 and equations (3.6) and (3.10), which supply the normalized L² estimate used in Lemma 1.
  - If Zhang uses a specific gluing cutoff, one sentence would justify the manuscript’s choice of q. Changing the cutoff on a fixed interior transition region changes U_m by O(m^(−1−α)) in L², by the stated decay of G.

## 6. 20-Minute Human Expert Reading Map
1. Lemma 1. Compare the signed, normalized quasimode estimate with Zhang’s statement. Then check that subtracting the facing-endpoint mass ∫G from cos θ leaves b = √(α/2). This constant enters both leading coefficients.
2. Lemma 2. At M = ⌊n(ng)^(−1/(1+α))⌋, verify that (M/n)^α and (Mg)^(−1) are both of order (ng)^(−β). The tail estimate also covers the omitted nth term of λ_n^(−1)TT*.
3. Lemma 2. In the n+j and n−j pair, the endpoint signs agree. Check that the only harmonic sum carries the factor n^(−κ), so the entire paired contribution is O((ng)^(−1−α)).
4. Theorem 1. The endpoint bound 2a_n = O(n^(α−1)(ng)^(−1−α)) keeps the nth eigenvalue branch inside W_n. In the final average, the exact linear terms cancel and the remainder is O(B_n(ng)^(−α−β)), smaller than the leading midpoint term by O((ng)^(−β)).

---
_AI Assistance Transparency: This manuscript and verification dossier were developed with OpenAI Codex (`gpt-6.3-astra` / `gpt-6.2-astra`) under an isolated dual-model cold-audit pipeline. All artifacts are published openly for independent community inspection._

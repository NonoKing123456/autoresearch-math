# Verification & Adversarial Audit Dossier
## `cyclic-projections-rank-transition`

> **Verification Status**: Automated Dual-Model Cold Audit (`gpt-6.2-astra` + `gpt-6.3-astra`) + Host LaTeX Build + Cold Referee (`ACCEPT`) — **Pending Final Human Mathematician Sign-Off**.
> **Target Calibration**: **L3 (SIAM Journal on Matrix Analysis and Applications)** · Backup: **L2 (BIT Numerical Mathematics)** · Desk-Reject Risk: `MEDIUM`

---

## 1. Main Theorem & Scope Integrity
- **Scope Narrowed from Motivating Problem**: `NO`
- **Proved Theorem**: Uniformly for |τ| ≤ M, −n log F_n(1/2+τ/n²) = A + [B−λτ+2μ min(τ,0)]/n² + O_M(n⁻⁴). Every optimizer has rank two immediately above and at the threshold, and rank three immediately below it. The right-minus-left derivative jump converges to −2μ > 0, approximately 22.899948.
- **Scope Audit Note**: The stated theorem covers the entire original conjecture, improves the uniform remainder from o(n⁻²) to O_M(n⁻⁴), and adds an exact optimizer-rank characterization and a uniform local sensitivity estimate. Independent numerical shooting gives −2μ ≈ 22.899948003. The supplied proof truncates in Section 4, and workspace access was blocked, so the subsequent estimates remain unverified. This is a scope and novelty PASS, conditional on their correctness.

## 2. Adversarial Stress-Test Record (What Tried to Break This Proof)
### Caught & Resolved During Pipeline Review
- `2026-12-29T15:11:11Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T15:14:07Z` — `audit_b_done` flagged **`REVISE`** (next stage: `AUDIT`)
- `2026-12-29T15:14:59Z` — `audit_a_done` flagged **`REVISE`** (next stage: `PROVE`)
- `2026-12-29T15:21:35Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T15:43:52Z` — `referee_draft` flagged **`MAJOR_REVISION`**, triggering targeted manuscript revision

### Independent Cold-Review Clearances
- **[Cold Audit A (gpt-6.2-astra, Adversarial + Code)] Verdict: PASS**: The third Gram dimension produces the claimed slope discontinuity. Below the threshold, the cap forces at least −2d of the trace of G/n beyond the first two modes. The third eigenvalue gives the corresponding energy bound, and the feasible perturbation attains it within O(d²), uniformly in n. This proves the one-sided derivatives at each sufficiently large n before taking their difference to the limit −2μ > 0. The rank lemma applies to every optimizer, including at the threshold. The endpoint quadrature and stationarity estimates give the stated O_M(n⁻⁴) remainder. The new verify/audit_a_check.py passed both standalone and with --sdp. Independent collocation and cosine-basis calculations gave −2μ = 22.8999480016. Direct four-projection optimization and unrestricted Gram solves on both sides agreed with the proof. verify/check_main.py also passed.
- **[Cold Audit B (gpt-6.3-astra, Independent Math + Novelty)] Verdict: PASS**: The proof rigorously establishes the claimed uniform expansion, optimizer ranks, and nonzero derivative jump. The tridiagonal dual certificate, discrete shooting estimates, spectral convergence, and uniformly feasible third-mode perturbation are sound. The threshold quadrature correctly gives the stated B coefficient and O(n⁻⁴) remainder. Independent numerical shooting gives −2μ ≈ 22.8999480017. Live literature searches found no prior proof or routine derivation of the claimed asymptotic theorem.

## 3. Novelty Boundary & Prior-Work Comparison
Fresh searches found no prior theorem matching the claimed expansion. [Feshchenko (2019)](https://arxiv.org/pdf/1908.00531) already establishes the Gram reduction, the three-projection kink and endpoint estimates. [Eriksson (2026)](https://airr.science/papers/ARR-2026-4MFK7TMQ099H9V36/versions/v1/) obtains a dimensional staircase for the spectral radius and first-order one-sweep bounds. The defensible novelty is the large-n one-sweep transition, its Neumann spectral coefficient and fourth-order remainder. Five independently located journal benchmarks support the calibration. In SIMAX, [Shao (2023)](https://doi.org/10.1137/21M1463306) develops geometric convergence analysis for deterministic Kaczmarz, comparable in structural ingenuity. [Southworth and Manteuffel (2024)](https://doi.org/10.1137/23M1586069) characterize compatible multigrid transfers through projection norms, comparable in theoretical specialization. [Dereziński et al. (2025)](https://doi.org/10.1137/25M1727187) achieve broader algorithmic and complexity advances, exceeding this manuscript's practical reach. [Batalha and Nabben (2026)](https://doi.org/10.1137/25M1751438) establish sharp projection-based multigrid estimates within a broader framework. In BIT, [Hansen and Hochstenbach (2026)](https://doi.org/10.1007/s10543-025-01098-1) analyze initial Kaczmarz convergence spectrally, offering a close methodological benchmark. [Wang et al. (2026)](https://doi.org/10.1007/s10543-025-01102-8) establish cyclic and randomized block convergence with applications. The present theorem has greater extremal precision but narrower numerical applicability. SIMAX is a credible ambitious target, with BIT a reasonable backup if the projection-method implications are emphasized.

### Specific Prior Results Checked Against This Theorem
- Badea, Grivaux and Müller, §3, defines the generalized Friedrichs number used in the projection reduction. https://arxiv.org/abs/1006.2047
- Feshchenko, Theorems 2.1–2.2, Lemma 2.1 and Proposition 2.1, gives the Gram reduction, exact three-projection law and supporting inequality. https://arxiv.org/abs/1908.00531
- Miura, §2, identifies the unique elliptic parameter satisfying K(m) = 2E(m). https://arxiv.org/abs/2102.06597
- Eriksson, v1, reports an exact spectral-radius formula, a general one-sweep norm bound and an exact three-subspace law. Its general spectral-radius result concerns a different objective from the one-sweep norm expanded here. https://airr.science/papers/ARR-2026-4MFK7TMQ099H9V36/versions/v1/
- [Feshchenko (2019), On the optimal error bound for the first step in the method of cyclic alternating projections](https://arxiv.org/pdf/1908.00531). Establishes the Gram reduction, supporting inequality, exact three-subspace formula and related bounds.
- [Eriksson (2026), Exact Spectral Radius, Sharp Detectability Lemma Constants, and Pancharatnam-Berry Holonomy Phase Transitions for Products of Orthogonal Projections](https://airr.science/papers/ARR-2026-4MFK7TMQ099H9V36/versions/v1/). Theorem 1.2 establishes analogous spectral-radius transitions. Theorem 1.3 gives a first-order one-sweep bound and exact three-subspace solution. These leave the present large-n one-sweep expansion unresolved.
- [Miura, Li–Yau type inequality for curves in any codimension](https://arxiv.org/pdf/2102.06597). Section 2 establishes the classical elliptic parameter equation underlying the continuum profile.
- [Badea, Grivaux and Müller, The rate of convergence in the method of alternating projections](https://arxiv.org/abs/1006.2047). Provides the generalized Friedrichs-number framework.

## 4. Reproducible Computational Verification
All verification scripts are bundled in `./verify/` and were executed by the host in isolation:

| Script | Command | Exit | Key Output |
|---|---|---:|---|
| `audit_a_check.py` | `python3 verify/audit_a_check.py` | `0` | `n=4 full-block secants, left -34.1437307, right -13.8563505 / Independent audit checks passed.` |
| `check_main.py` | `python3 verify/check_main.py` | `0` | `A=3.5137378044 B=4.1154511194 lambda=10.7745437218 mu=-11.4499740009 /   n    n^2(E0-A)    n^2(L-lam)    n^2(nu-mu)   n^4(E0-A-B/n^2)   max ` |

## 5. Manuscript Build & Cold Referee Summary
- **LaTeX Build**: `pdflatex + bibtex` passed (`main.pdf`: `273,673` bytes, `0` undefined citations, `0` undefined references, `0` severe overfull boxes).
- **Cold Referee (`gpt-6.2-astra`)**: **`ACCEPT`** — Theorem 1.1 establishes the conjectured slope discontinuity. The spectral bound forces a cost for trace outside the leading plane, and the feasible perturbation in Lemma 5.1 attains that cost to first order. This gives both one-sided derivatives at fixed n. The threshold energy calculation then yields the claimed uniform O_M(n⁻⁴) remainder. Proposition 2.1 proves the rank assertion for every optimizer. I independently reproduced A = 3.5137378044, B = 4.1154511194, and −2μ = 22.8999480017, with two interior zeros for the computed third eigenfunction. The abstract and introduction accurately describe the results in scholarly language, and the acknowledgment explicitly discloses the AI contribution and assigns responsibility to the author.
- **Minor Items Flagged Before Journal Submission**:
  - The citation statements are internally consistent. I could not independently verify the external bibliographic records. At sign-off, check the December 2026 Eriksson version and its attribution concerning spectral radius and one-sweep norm bounds. The proof of Theorem 1.1 is self-contained with respect to that source.

## 6. 20-Minute Human Expert Reading Map
1. Proposition 2.1 (3 minutes). Check why the supporting hyperplane has a positive objective coefficient and why simplicity of the tridiagonal spectrum leaves at most one eigenvalue of G strictly between zero and the cap. This proves the claim for every optimizer, including at integral 1/α.
2. Lemmas 3.1–3.3 (3 minutes). Check transversality of the continuous shooting equations along T = 1, then follow how the C¹ grid estimate gives a locally unique discrete root. Reflection of that root gives the exact parity used later.
3. Lemmas 4.1–4.2 (4 minutes). Check the endpoint terms in the discrete potential and the count of shooting zeros on [β,C₀]. Together with the upper spectral bound, this identifies ν_n as the third eigenvalue and gives ν_n = μ + O(n⁻²).
4. Lemma 5.1 and Proposition 5.2 (6 minutes). For d < 0, verify that the corrected columns have squared h-norms α, α, and −2d after scaling the third column. The quadratic-form estimate makes the loss from correcting the columns O(d²), which is what turns the spectral lower bound into the exact left derivative −L_n + 2ν_n.
5. Lemma 6.1 and Theorem 1.1 (4 minutes). Check that the endpoint derivatives of cos²θ vanish, so the sampled constraint contributes only O(h⁴) to the energy variation. Integration by parts gives the negative (θ″)²/24 term in B, and d = τh² makes each remaining error O_M(h⁴).

---
_AI Assistance Transparency: This manuscript and verification dossier were developed with OpenAI Codex (`gpt-6.3-astra` / `gpt-6.2-astra`) under an isolated dual-model cold-audit pipeline. All artifacts are published openly for independent community inspection._

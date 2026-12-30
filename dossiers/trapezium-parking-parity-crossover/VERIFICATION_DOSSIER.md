# Verification & Adversarial Audit Dossier
## `trapezium-parking-parity-crossover`

> **Verification Status**: Automated Dual-Model Cold Audit (`gpt-6.2-astra` + `gpt-6.3-astra`) + Host LaTeX Build + Cold Referee (`ACCEPT`) — **Pending Final Human Mathematician Sign-Off**.
> **Target Calibration**: **L2 (Electronic Journal of Probability)** · Backup: **L2 (Journal of Theoretical Probability)** · Desk-Reject Risk: `MEDIUM`

---

## 1. Main Theorem & Scope Integrity
- **Scope Narrowed from Motivating Problem**: `NO`
- **Proved Theorem**: For every sequence L→∞, b→0 with Lb log(1/b)→τ∈[0,∞], the requested uniform local limit theorem holds with crossover factor 1−(−1)^k exp(−2e^(−2γ)τ). For finite τ, the number of consecutive equal-sign pairs also converges in distribution to Poisson(e^(−2γ)τ).
- **Scope Audit Note**: The stated theorem preserves every requested limiting regime, the uniform supremum over integers, the exact crossover constant and the prescribed normalization. The finite-τ Poisson limit is a substantive additional result. The supplied proof excerpt ends during Lemma 4, and workspace policy prevented reading the remainder. This verdict assesses scope, novelty and publication potential without certifying the complete proof.

## 2. Adversarial Stress-Test Record (What Tried to Break This Proof)
### Caught & Resolved During Pipeline Review
- `2026-12-29T13:01:30Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T13:03:46Z` — `audit_b_done` flagged **`REVISE`** (next stage: `AUDIT`)
- `2026-12-29T13:11:19Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T13:28:06Z` — `referee_draft` flagged **`MAJOR_REVISION`**, triggering targeted manuscript revision

### Independent Cold-Review Clearances
- **[Cold Audit A (gpt-6.2-astra, Adversarial + Code)] Verdict: PASS**: The proof establishes both the uniform local limit and the finite-τ Poisson limit. Counting both child sides gives the birth density e^(−2γ)/(2c) at u=0. Integrating min(1,b/u) against that density gives the claimed coefficient. The conditional variance estimate controls the parity frequency when τ=∞, and the integrable Fourier bound makes inversion uniform over all integers k. The exact b=0 case gives odd support, consistent with τ=0. The new independent script verify/audit_a_check.py passed 21 exact threshold cases and 12 finite-time intensity checks, with a maximum discrepancy of 1.02 Monte Carlo standard errors. Both companion scripts also passed.
- **[Cold Audit B (gpt-6.3-astra, Independent Math + Novelty)] Verdict: PASS**: The proof is rigorous and establishes both claimed limits, including the endpoint regimes τ=0 and τ=∞. The stopped-gap decomposition, uniform stabilization, birth-intensity calculation, concentration of the conditional Bernoulli intensity, and two-frequency Fourier inversion are sound. The coefficient e^(−2γ) and parity sign are correct. Independent literature searches found no existing proof or routine corollary of the crossover theorem. The principal novel contribution is the identification and control of the rare equal-sign pairs responsible for the changing lattice structure.

## 3. Novelty Boundary & Prior-Work Comparison
Fresh searches found no prior theorem establishing this crossover. [Kramer-Bang and Šebek (2026)](https://arxiv.org/abs/2609.02491) establish fixed-geometry moment asymptotics and leave normality open. [Penrose and Peres (2011)](https://arxiv.org/abs/1006.3523) address finite-input adsorption. The logarithmic defect intensity and its contribution to the local Gaussian law appear genuinely new. Five recent benchmarks support L2 placement. (1) [Liu and Privault, EJP 2025](https://doi.org/10.1214/25-EJP1434) establish a normal-to-Poisson transition for geometric subgraph counts, the closest conceptual comparison, with broader quantitative machinery. (2) [Hirsch, Otto and Svane, EJP 2025](https://doi.org/10.1214/25-EJP1351) develop substantially more general stabilization and quantitative normal approximation results. (3) [Gracar, Lüchtrath and Mönch, EJP 2025](https://doi.org/10.1214/25-EJP1399) establish a one-dimensional spatial phase-transition criterion across a broader model class. (4) [Leppänen, JTP 2026](https://doi.org/10.1007/s10959-025-01478-x) proves a model-specific central and non-Gaussian local limit theorem of comparable editorial scope. (5) [Mei and Liu, JTP 2025](https://doi.org/10.1007/s10959-025-01434-9) establish joint stable and local limits with an exact convergence rate. The present paper offers an unusually explicit crossover and compelling probabilistic mechanism, although its narrow geometry and absence of quantitative error rates weaken the L3 case. EJP is a credible ambitious target, with JTP a natural independent-publisher backup.

### Specific Prior Results Checked Against This Theorem
- Šebek, Parking triangles on a continuous ladder (2025), computes the triangular jamming density. https://doi.org/10.1016/j.amc.2025.129431
- Kramer-Bang and Šebek, Generalised Random Parking for Trapeziums on a Strip (2026), Theorem 1.8 gives fixed-geometry variance asymptotics. Page 4 and §1.4 explicitly leave the unequal-base CLT open. https://arxiv.org/abs/2609.02491
- Penrose and Peres, Local central limit theorems in stochastic geometry (2011), treats finite-input random sequential adsorption. Its stated result does not cover the shrinking-base jamming crossover. https://arxiv.org/abs/1006.3523
- [Kramer-Bang and Šebek (2026), Generalised Random Parking for Trapeziums on a Strip](https://arxiv.org/pdf/2609.02491) establishes fixed-geometry moment asymptotics and explicitly leaves asymptotic normality open on page 4.
- [Šebek (2025), Parking triangles on a continuous ladder](https://doi.org/10.1016/j.amc.2025.129431) establishes the triangular parking constant.
- [Baule (2017), Shape Universality Classes in the Random Sequential Adsorption of Nonspherical Particles](https://arxiv.org/pdf/1611.03034) develops related orientation-dependent gap equations and exponential large-gap solutions in equations (2)–(10).
- [Schreiber, Penrose and Yukich (2007), Gaussian limits for multidimensional random sequential packing at saturation](https://arxiv.org/abs/math/0610680) provides general stabilization and Gaussian-limit precedents.
- [Penrose and Peres (2011), Local Central Limit Theorems in Stochastic Geometry](https://arxiv.org/pdf/1006.3523) treats finite-input adsorption in Theorem 6.3.
- [Dolgopyat and Hafouta (2022), Edgeworth expansions for independent bounded integer valued random variables](https://arxiv.org/abs/2011.14852) provides related theory for arithmetic corrections in independent sums.

## 4. Reproducible Computational Verification
All verification scripts are bundled in `./verify/` and were executed by the host in isolation:

| Script | Command | Exit | Key Output |
|---|---|---:|---|
| `audit_a_check.py` | `python3 verify/audit_a_check.py` | `0` | `Exact first-split defect probabilities passed for 21 threshold cases. / b=0: six finite-time intensity checks, max deviation 0.77 Monte Carl` |
| `check_main.py` | `python3 verify/check_main.py` | `0` | `b=0 mean N=529.320 D=0.0000 marked=0.0000 W=0.0000 sum p^2=0.0000 normalized W=0.0000 / b=0.0001 mean N=528.763 D=0.1400 marked=0.1200 W=0.1` |
| `check_parity.py` | `python3 verify/check_parity.py` | `0` | `Conditional parity, damping and two-half-period inversion passed.` |

## 5. Manuscript Build & Cold Referee Summary
- **LaTeX Build**: `pdflatex + bibtex` passed (`main.pdf`: `277,358` bytes, `0` undefined citations, `0` undefined references, `0` severe overfull boxes).
- **Cold Referee (`gpt-6.2-astra`)**: **`ACCEPT`** — The proof establishes the uniform local limit theorem for every stated regime, including τ = 0 and τ = ∞, and the Poisson limit for finite τ. The birth density yields the coefficient e^(−2γ), and the conditional Fourier argument carries the parity bias to individual lattice probabilities uniformly in k. The abstract and introduction match the proved scope, use scholarly language, and the AI-assistance disclosure identifies concrete contributions.
- **Minor Items Flagged Before Journal Submission**:
  - The bibliography shows no internal inconsistency. I could not independently verify the source texts. At sign-off, check that Theorems 1.5 and 1.8 and the question on page 4 of Kramer-Bang and Šebek support the precise introductory attribution.

## 6. 20-Minute Human Expert Reading Map
1. Lemma 2.1 (3 minutes). In a selected gap, follow the equal-sign child of length 1+v. The event v≤b produces one terminal equal-sign pair and one fewer insertion, giving p(u)=min(1,b/u) and making N+D measurable from the stopped history.
2. Lemma 4.2 and Proposition 4.1 (6 minutes). Check the two sign assignments in the half-line factorization and the two child positions in the birth rate. At child length m+u both parent integrals use the large-gap density, giving g_b(0)=F_b(∞)=e^(−2γ)/(2c).
3. Lemmas 3.1 and 5.1 (4 minutes). Check that the summed boundary error is o(1), as finite τ requires. Capping p at 1/log(1/b) then gives variance O(Lb) while removing only o(T_L) expected weight.
4. Lemma 6.1 (3 minutes). Check that the isolated gap admits jammed fillings of both one and three insertions throughout the stated b-range. Their difference of two gives the sin²(t) Fourier bound, and the same construction supplies the variance lower bound used in the block CLT.
5. Theorem 1.1 (4 minutes). Follow the minus sign from (−1)^N=−(−1)^D into the Fourier peak at π. For finite τ its limiting multiplier is −exp(−2e^(−2γ)τ), while for infinite τ the divergence of W−V suppresses the peak. The final L¹ inversion bound is independent of k.

---
_AI Assistance Transparency: This manuscript and verification dossier were developed with OpenAI Codex (`gpt-6.3-astra` / `gpt-6.2-astra`) under an isolated dual-model cold-audit pipeline. All artifacts are published openly for independent community inspection._

# Verification & Adversarial Audit Dossier
## `fock-ky-fan-quadratic-stability`

> **Verification Status**: Automated Dual-Model Cold Audit (`gpt-6.2-astra` + `gpt-6.3-astra`) + Host LaTeX Build + Cold Referee (`MINOR_REVISION`) — **Pending Final Human Mathematician Sign-Off**.
> **Target Calibration**: **L4 (Duke Mathematical Journal)** · Backup: **L2 (Journal of Spectral Theory)** · Desk-Reject Risk: `HIGH`

---

## 1. Main Theorem & Scope Integrity
- **Scope Narrowed from Motivating Problem**: `NO`
- **Proved Theorem**: For every integer N ≥ 2 and s > 0, there exists c(N,s) > 0 such that every measurable set Ω of area s satisfies K_N(D_s) − K_N(Ω) ≥ c(N,s) α_s(Ω)². Equality in disk maximality holds precisely for translated disks modulo null sets. The quadratic exponent is optimal.
- **Explicitly Remaining Open**: None.
- **Scope Audit Note**: The final theorem matches every original quantifier, including arbitrary measurable sets, every fixed N≥2 and s>0, quadratic Fraenkel asymmetry, uniqueness modulo translations and null sets, and optimality of the exponent. No additional regularity or symmetry assumption enters the conclusion. The proof appears mathematically sound. The introduction should acknowledge that [Nicola–Riccardi–Tilli](https://arxiv.org/pdf/2607.20965) already established compactness of maximizing systems modulo translations. The novel contribution is identifying the limiting projection and establishing quadratic coercivity.

## 2. Adversarial Stress-Test Record (What Tried to Break This Proof)
### Caught & Resolved During Pipeline Review
- `2026-12-29T14:50:27Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T14:53:16Z` — `audit_b_done` flagged **`REVISE`** (next stage: `AUDIT`)
- `2026-12-29T14:53:48Z` — `audit_a_done` flagged **`REVISE`** (next stage: `PROVE`)
- `2026-12-29T14:58:26Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T15:02:10Z` — `audit_a_done` flagged **`REVISE`** (next stage: `PARKED`)
- `2026-12-31T06:49:35Z` — `prove` R2 returned **`PROVED`** -> `AUDIT`

### Independent Cold-Review Clearances
- **[Cold Audit A (gpt-6.2-astra, Adversarial + Code)] Verdict: PASS**: The proof establishes the inequality for every fixed N ≥ 2 and s > 0. The compactness argument takes the sequence limit at fixed gain and uses (10) uniformly before sending the gain to infinity. The peak-area estimate then forces one translated limit to contain all N monomial modes. Locally, centering removes the translation mode exactly, (23) gives a uniform gap over every remaining frequency, and (21) controls arbitrary measurable sets. For sharpness, every translated disk misses at least half the outer annulus, so the example remains sharp after minimizing over translations. The new verify/audit_a_check.py passed 84 finite-gain deficit checks, 112 spectral-to-density checks, and 12 annular spectrum and translation checks. The existing verification scripts also passed.
- **[Cold Audit B (gpt-6.3-astra, Independent Math + Novelty)] Verdict: PASS**: The proof is mathematically sound and establishes the claimed theorem, including uniqueness and optimality of the quadratic exponent. The fixed-gain spectral comparison, uniform passage to Husimi densities, compactness through peak multiplicities, and strict angular-frequency coercivity all check out. The local estimates are uniform over nearby projections and accommodate arbitrary measurable sets. The literature search found no previous proof or routine implication of the higher-rank quantitative result. A December 2026 revision of Ramos's paper explicitly identifies even the characterization of maximizing sets as open.

## 3. Novelty Boundary & Prior-Work Comparison
Fresh literature searches found no prior proof of the stated theorem. [Abreu, Theorem 1 and Remark 1](https://arxiv.org/pdf/2607.28376) proves disk maximality and explicitly leaves uniqueness open. [Zhang, Theorem 1.3](https://arxiv.org/pdf/2611.33401) handles only a perturbatively weighted two-eigenvalue problem. [Ramos, Section 8.3](https://arxiv.org/pdf/2607.21590) likewise identifies characterization of maximizers as open. The closest published predecessor, [Gómez–Guerra–Ramos–Tilli, Inventiones 2024](https://doi.org/10.1007/s00222-024-01248-2), establishes rank-one stability with explicit constants and higher-dimensional extensions. The present higher-rank rigidity mechanism is substantial, although its constants are nonconstructive. Five additional published benchmarks support calibration. [Deng–Sun–Wei, Duke 2025](https://doi.org/10.1215/00127094-2024-0026) obtains sharp stability for multibubble decomposition with considerably greater analytical complexity. [Karpukhin–Stern, Duke 2024](https://doi.org/10.1215/00127094-2023-0041) connects sharp spectral optimization to minimal-surface convergence, with broader geometric consequences. [Eskenazis–Nayar–Tkocz, Duke 2024](https://doi.org/10.1215/00127094-2024-0004) is a closer precedent for extending a classical extremal theorem through rigidity and stability. [Chen–Mao, JST 2025](https://ems.press/journals/jst/articles/14298914) establishes spectral isoperimetric inequalities for the Witten Laplacian. [Le, JST 2026](https://ems.press/journals/jst/articles/14300149) resolves an open equality characterization for the Monge–Ampère eigenvalue. This manuscript adds an optimal quantitative remainder to comparable rigidity work. Duke is an ambitious but defensible submission, with substantial desk-rejection risk. The natural calibration is L3, but every suitable L3 general-analysis journal on the supplied ladder is saturated. The L2 backup is an explicitly disclosed saturation exception because the supplied ladder contains no second unsaturated journal with credible subject fit.

### Specific Prior Results Checked Against This Theorem
- Abreu proves unrestricted disk maximality for the Ky Fan sum. https://arxiv.org/abs/2607.28376
- Gómez, Guerra, Ramos and Tilli prove sharp rank-one stability. https://arxiv.org/abs/2307.09304
- De Palma, Trevisan and Giovannetti prove passive-state output majorization for one-mode Gaussian channels. https://arxiv.org/abs/1511.00293
- De Palma proves Husimi majorization via the infinite-gain amplifier limit. https://arxiv.org/abs/1703.02552
- Zhang proves disk uniqueness for a weighted two-eigenvalue problem when the second weight is sufficiently small. https://arxiv.org/abs/2611.33401
- [Abreu, The isoperimetric inequality for the Ky Fan norm (2026)](https://arxiv.org/abs/2607.28376) proves unrestricted disk maximality without the claimed quantitative stability.
- [Ramos, Eigenfunctions, free boundaries, and time-frequency localization, §8.3, December 2026 revision](https://arxiv.org/pdf/2607.21590#page=66) explicitly identifies the characterization of Ky Fan maximizers as open.
- [Nicola, Riccardi and Tilli, The Faber-Krahn inequality for partial sums of eigenvalues of Toeplitz operators](https://arxiv.org/abs/2503.07069) establishes uniqueness under circular symmetry.
- [Nicola, Riccardi and Tilli, On the existence of extremizers for the sum of eigenvalues of Toeplitz operators (2026)](https://arxiv.org/abs/2607.20965) establishes existence of maximizers.
- [Gómez, Guerra, Ramos and Tilli, Stability of the Faber-Krahn inequality for the Short-time Fourier Transform](https://arxiv.org/abs/2307.09304) establishes rank-one quantitative stability.
- [De Palma, Trevisan and Giovannetti, Passive states optimize the output of bosonic Gaussian quantum channels](https://arxiv.org/abs/1511.00293) provides the amplifier majorization foundation.
- [De Palma, The Wehrl entropy has Gaussian optimizers](https://arxiv.org/abs/1703.02552) provides the Husimi majorization foundation.

## 4. Reproducible Computational Verification
All verification scripts are bundled in `./verify/` and were executed by the host in isolation:

| Script | Command | Exit | Key Output |
|---|---|---:|---|
| `audit_a_check.py` | `python3 verify/audit_a_check.py` | `0` | `Finite-gain deficit chains: 84. Spectral versus density hinge tests: 112. / Annular spectra and translation minima: 12. Largest relative coe` |
| `check_main.py` | `python3 verify/check_main.py` | `0` | `Exact rational frequency checks: 258 / Amplifier spectrum, kernel and second moment checks: 24 / N=2, s=1.3, j=1, k=1: predicted 0.000000000` |

## 5. Manuscript Build & Cold Referee Summary
- **LaTeX Build**: `pdflatex + bibtex` passed (`main.pdf`: `292,928` bytes, `0` undefined citations, `0` undefined references, `1` severe overfull boxes).
- **Cold Referee (`gpt-6.2-astra`)**: **`MINOR_REVISION`** — The proof establishes the quadratic deficit for every fixed N ≥ 2 and s > 0, including the stronger common-center estimate for the set and projection. The compactness argument handles loss of mass under translation, and the local second variation is uniformly positive after centering. The annular example proves sharpness even after optimizing over all disk centers. The abstract and introduction accurately describe the results and use an appropriate scholarly tone. The manuscript is mathematically ready for human sign-off.
- **Minor Items Flagged Before Journal Submission**:
  - Inspect the single severe overfull box reported by the host build and reflow the affected line if it enters the margin.
  - I could not independently verify the 2026 bibliography records against publisher or arXiv copies. At sign-off, check those records and the precise priority claims, particularly Abreu’s Remark 1, Ramos’s Section 8.3, and Zhang’s Theorem 1.3. The proof of the main estimate is self-contained.

## 6. 20-Minute Human Expert Reading Map
1. Lemma 3.1 and Proposition 3.3. In the finite compression, UU* − D = −I gives the coefficient −m in the partial-sum differential inequality. At fixed gain, every Poisson weight is positive, so vanishing deficit forces convergence of each partial sum. Conservation of trace then gives ℓ¹ convergence.
2. Lemma 4.1 and Proposition 4.2. The variance bound is uniform in the projection, allowing the sequence limit at fixed gain before sending the gain to infinity. In the finite cover, contact orders at most N−1 give area O(ε^{1/(N−1)}), too small for the disk’s lower bound of order ε^{1/N}. A contact of order 2N exhausts the trace and identifies the translated projection.
3. Lemmas 5.1 and 6.1. Centering sets the complex entry x_{N,N−1} to zero, removing both real translation directions. The mean-zero boundary displacement then gives the gain (2d)⁻¹ times the angular mean of f², with a uniform cubic remainder.
4. Lemma 7.1 and Theorem 1.2. Strict log-concavity gives H_k < d for each k ≥ 2, and H_k → 0 makes the gap uniform. Every crossing sum D_{j,k} contains q_N(s), so the gap controls the full squared Hilbert–Schmidt perturbation.
5. Theorem 1.1. For the sharpness example, the half of the outer annulus opposite any proposed center lies outside its disk. Equal areas therefore give symmetric difference at least h uniformly over translations, while testing with P₀ gives deficit O(h²).

---
_AI Assistance Transparency: This manuscript and verification dossier were developed with OpenAI Codex (`gpt-6.3-astra` / `gpt-6.2-astra`) under an isolated dual-model cold-audit pipeline. All artifacts are published openly for independent community inspection._

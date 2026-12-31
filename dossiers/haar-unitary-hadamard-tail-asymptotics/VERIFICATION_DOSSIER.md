# Verification & Adversarial Audit Dossier
## `haar-unitary-hadamard-tail-asymptotics`

> **Verification Status**: Automated Dual-Model Cold Audit (`gpt-6.2-astra` + `gpt-6.3-astra`) + Host LaTeX Build + Cold Referee (`MINOR_REVISION`) — **Pending Final Human Mathematician Sign-Off**.
> **Target Calibration**: **L2 (Linear Algebra and its Applications)** · Backup: **L1 (Electronic Journal of Linear Algebra)** · Desk-Reject Risk: `MEDIUM`

---

## 1. Main Theorem & Scope Integrity
- **Scope Narrowed from Motivating Problem**: `NO`
- **Proved Theorem**: For Haar-distributed U in U(4), P(D(U)≤ε) = 9Γ(1/4)³ ε^{15/4}/(4Γ(19/4)) − 135Γ(3/4)³ ε^{17/4}/(4Γ(21/4)) + O(ε^{19/4}). Thus B = −135Γ(3/4)³/(4Γ(21/4)) ≈ −1.7637590605. The ε⁴ coefficient vanishes, and there are no logarithmic terms through the requested order.
- **Scope Audit Note**: The theorem answers the original problem completely, confirms the predicted leading coefficient, computes B explicitly, and excludes the order-four and logarithmic terms. The O(ε^{19/4}) remainder strengthens the requested o(ε^{17/4}) estimate. No substantive proof gap was identified.

## 2. Adversarial Stress-Test Record (What Tried to Break This Proof)
### Caught & Resolved During Pipeline Review
- `2026-12-29T15:37:18Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T15:40:12Z` — `audit_b_done` flagged **`REVISE`** (next stage: `AUDIT`)
- `2026-12-29T15:41:25Z` — `audit_a_done` flagged **`REVISE`** (next stage: `PROVE`)
- `2026-12-29T15:45:39Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T15:49:10Z` — `audit_a_done` flagged **`REVISE`** (next stage: `AUDIT`)
- `2026-12-29T15:49:18Z` — `audit_b_done` flagged **`REVISE`** (next stage: `PARKED`)
- `2026-12-31T07:24:14Z` — `prove` R2 returned **`PROVED`** -> `AUDIT`

### Independent Cold-Review Clearances
- **[Cold Audit A (gpt-6.2-astra, Adversarial + Code)] Verdict: PASS**: The expansion holds with leading coefficient 9Γ(1/4)³/(4Γ(19/4)) and B = −135Γ(3/4)³/(4Γ(21/4)) ≈ −1.7637590605. The ε⁴ terms from the 36 vertex ends and 18 truncated arcs cancel exactly for every sufficiently small fixed cutoff because V₆(π/4) = V₈. The integrated vertex remainder is O(ε^{19/4}), including along the unbounded rescaled axes, which excludes logarithmic terms through the requested order. The new verify/audit_a_check.py independently checked the transverse arc density and endpoint ranks using the full modulus differential. Direct cube quadrature recovered B = −1.7637590605 after extrapolation. Both verification scripts passed.
- **[Cold Audit B (gpt-6.3-astra, Independent Math + Novelty)] Verdict: PASS**: The proof is rigorous. I independently verified the Haar normalization, six vertices and 18 arcs, transverse determinants, quartic moment evaluations, uniform remainder estimates, and exact cancellation of the order-four term. The coefficient B = −135Γ(3/4)³/(4Γ(21/4)) ≈ −1.763759060479056 and the O(ε^{19/4}) remainder are correct. The closest prior work establishes the leading exponent for a related product integral. The explicit coefficients, cutoff cancellation, and second-order expansion constitute a nontrivial advance. No prior proof of the full statement was found.

## 3. Novelty Boundary & Prior-Work Comparison
Fresh searches found no prior publication establishing the full expansion. [Hexagon Theorem 7.7](https://hexagonmath.org/pdf/2612.00763v1#page=21) establishes the transferable leading exponent and absence of a leading logarithm for a related product integral. The explicit constants, order-four cancellation and second-order asymptotics appear genuinely new. Five published benchmarks were independently located. In Linear Algebra and its Applications, [Nechita–Ouyang–Szczepanek (2025)](https://doi.org/10.1016/j.laa.2024.05.019) develops substantially broader Haar-induced unistochastic geometry, [Kim et al. (2026)](https://doi.org/10.1016/j.laa.2025.09.010) develops a more transferable Hadamard-related framework, and [Clark et al. (2024)](https://doi.org/10.1016/j.laa.2024.06.001) connects equal-modulus matrices to several structural problems. The present paper has narrower scope but substantial asymptotic depth. In Electronic Journal of Linear Algebra, [Hopkins–Nicoara (2026)](https://doi.org/10.13001/ela.2026.9703) proves a focused complex Hadamard finiteness theorem and [Sin (2025)](https://doi.org/10.13001/ela.2025.9615) computes Smith normal forms for a particular Hadamard construction. The present contribution compares favorably in technical complexity with these specialist papers. L2 is defensible and L1 realistic. Both recommendations are conditional saturation exceptions because the supplied ladder is truncated and every visible suitable matrix or probability journal is flagged as saturated. They retain their frozen levels and have different publishers. No credible unsaturated pair could be identified from the supplied entries.

### Specific Prior Results Checked Against This Theorem
- Tadej and Życzkowski, A concise guide to complex Hadamard matrices, §5.4, p. 18. Establishes the order-four classification. https://arxiv.org/pdf/quant-ph/0512154#page=18
- Bengtsson et al., Birkhoff’s polytope and unistochastic matrices, N = 3 and N = 4, equation (31) and ensuing differential analysis. https://arxiv.org/pdf/math/0402325#page=17
- Unitary group integrals via Gaussian conditioning, Theorem 7.7, pp. 21–22. Establishes the exponent 15/4 without a leading logarithm for the normalized product integral. It leaves the leading constant unspecified and gives no second coefficient. https://hexagonmath.org/pdf/2612.00763v1#page=21
- [Unitary group integrals via Gaussian conditioning, Theorem 7.7, pp. 21–22 (2026)](https://hexagonmath.org/pdf/2612.00763v1#page=21) establishes the related quartic model and leading exponent 15/4 without a leading logarithm, leaving the constant and subsequent terms undetermined.
- [Tadej and Życzkowski, A concise guide to complex Hadamard matrices, §5.4](https://arxiv.org/pdf/quant-ph/0512154#page=18) supplies the classical order-four classification.
- [Bengtsson et al., Birkhoff's polytope and unistochastic matrices, N=3 and N=4, equation (31) and subsequent analysis](https://arxiv.org/pdf/math/0402325#page=17) describes the flat family and differential degeneracy.

## 4. Reproducible Computational Verification
All verification scripts are bundled in `./verify/` and were executed by the host in isolation:

| Script | Command | Exit | Key Output |
|---|---|---:|---|
| `audit_a_check.py` | `python3 verify/audit_a_check.py` | `0` | `Intrinsic arc volume and endpoint ranks passed in all three blocks. / L= 8 to 16: B=-1.7647729146 / L=16 to 32: B=-1.7638857936 / L=32 to 64` |
| `check_main.py` | `python3 verify/check_main.py` | `0` | `Six vertices, 18 arcs and 36 oriented ends passed. / Exact moduli and signed permutation symmetries passed. / Exact axis Jacobians and trans` |

## 5. Manuscript Build & Cold Referee Summary
- **LaTeX Build**: `pdflatex + bibtex` passed (`main.pdf`: `316,978` bytes, `0` undefined citations, `0` undefined references, `0` severe overfull boxes).
- **Cold Referee (`gpt-6.2-astra`)**: **`MINOR_REVISION`** — The proof establishes Theorem 1.1 with the stated remainder. The vertex and arc contributions cancel exactly at order ε⁴ for each sufficiently small fixed cutoff. The finite-part calculation gives B = −135Γ(3/4)³/(4Γ(21/4)) ≈ −1.7637590605. The uniform estimates exclude logarithmic terms through the requested order. The abstract and introduction accurately describe the result and use appropriate scholarly language.
- **Minor Items Flagged Before Journal Submission**:
  - Confirm the author and contributor credits for the Gaussian-conditioning preprint and the precise statement of its Theorem 7.7 against the version of record. A secondary listing corroborates the title and Hexagon identifier, but I could not independently verify the theorem text or byline. Both Theorem 1.1 and Corollary 7.1 have self-contained proofs. [Hexagon version record](https://hexagonmath.org/abs/2612.00763v1)

## 6. 20-Minute Human Expert Reading Map
1. In Lemmas 3.1 and 3.2, trace the coefficient −3T to the cubic moment and check that four of the six orthonormal modulus derivatives acquire a factor of cos t. Together with J = cos²t, this gives the axis density W(s) = (1−s²)^(−3/2).
2. In Lemma 5.1, check the factor of two from the two signs of u₁ in the finite part. The beta integral then gives I₂ = −12I_T, which determines the sign of B.
3. In Lemma 5.2, check that the Taylor expansion of W is applied to the integral containing A₀(t)−C₀. Its O(t⁻⁴) decay makes the integrated error O(λ⁴), while the unsubtracted C₀ term retains the full cutoff dependence.
4. In Proposition 6.1 and Theorem 1.1, match the 36 vertex ends from Lemma 2.1 to the 18 truncated arcs in Proposition 4.3. The identity V₆C₀ = V₈ cancels their λ¹⁶ terms, and the O(λ⁴) error inside the scaled vertex integral becomes O(ε¹⁹⁄⁴).

---
_AI Assistance Transparency: This manuscript and verification dossier were developed with OpenAI Codex (`gpt-6.3-astra` / `gpt-6.2-astra`) under an isolated dual-model cold-audit pipeline. All artifacts are published openly for independent community inspection._

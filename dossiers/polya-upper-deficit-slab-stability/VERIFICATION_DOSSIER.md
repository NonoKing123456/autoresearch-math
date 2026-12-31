# Verification & Adversarial Audit Dossier
## `polya-upper-deficit-slab-stability`

> **Verification Status**: Automated Dual-Model Cold Audit (`gpt-6.2-astra` + `gpt-6.3-astra`) + Host LaTeX Build + Cold Referee (`MINOR_REVISION`) — **Pending Final Human Mathematician Sign-Off**.
> **Target Calibration**: **L4 (Journal of the European Mathematical Society)** · Backup: **L4 (Duke Mathematical Journal)** · Desk-Reject Risk: `HIGH`

---

## 1. Main Theorem & Scope Integrity
- **Scope Narrowed from Motivating Problem**: `NO`
- **Proved Theorem**: For every bounded nonempty open convex Ω ⊂ ℝⁿ, n ≥ 2, there exists cₙ > 0 such that cₙβ ≤ π²/12 − λ₁T/|Ω| ≤ (π²/6)β, where β = PR/|Ω| − 1. Consequently, maximizing sequences are exactly those with β → 0, and the linear exponent is optimal. The eigenvalue correction Oₙ(β^(4/3)) is also sharp.
- **Explicitly Remaining Open**: None. The original problem is completely proved. The lower constant cₙ is obtained nonconstructively.
- **Scope Audit Note**: The theorem covers the entire original domain class and every dimension n ≥ 2. It supplies the explicit upper constant π²/6, establishes the requested maximizing-sequence characterization and linear optimality, and adds sharpness of the eigenvalue correction. The nonconstructive lower constant satisfies the original requirement. No substantive proof gap was identified.

## 2. Adversarial Stress-Test Record (What Tried to Break This Proof)
### Caught & Resolved During Pipeline Review
- `2026-12-29T13:13:36Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T13:16:30Z` — `audit_b_done` flagged **`REVISE`** (next stage: `AUDIT`)
- `2026-12-29T13:17:38Z` — `audit_a_done` flagged **`REVISE`** (next stage: `PROVE`)
- `2026-12-29T13:23:26Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T13:26:31Z` — `audit_a_done` flagged **`REVISE`** (next stage: `AUDIT`)
- `2026-12-31T06:10:30Z` — `prove` R2 returned **`PROVED`** -> `AUDIT`
- `2026-12-31T06:17:03Z` — `audit_b_done` flagged **`REVISE`** (next stage: `PROVE`)
- `2026-12-31T06:19:59Z` — `prove` R2 returned **`PROVED`** -> `AUDIT`

### Independent Cold-Review Clearances
- **[Cold Audit A (gpt-6.2-astra, Adversarial + Code)] Verdict: PASS**: The two-sided linear estimate, the characterization of maximizing sequences, and sharpness of the 4/3 eigenvalue exponent all hold. The decisive step is Lemma 4. With one bounded direction, the eigenvalue converges to the interval value and the torsion retains a positive deficit. With at least two bounded directions, every section of the fixed limit body has a strictly positive measurable deficit, so its integral is positive. This covers unequal rates of axis divergence. I reran the supplied checks and wrote a new independent verify/audit_a_check.py. It passed 44 triangle superlevel checks and 144 sheared-ellipsoid spectral and torsion checks.
- **[Cold Audit B (gpt-6.3-astra, Independent Math + Novelty)] Verdict: PASS**: The proof is mathematically sound. The torsion comparison, eigenvalue correction, strict upper bound, anisotropic compactness argument, and sharpness examples all withstand scrutiny. In particular, Lemma 4 correctly handles arbitrary relative divergence rates of the principal axes. The section torsions are measurable, and integrating the pointwise strict inequalities on the fixed limit body gives the required positive gap without assuming uniform strictness across sections. The small-deficit comparison follows from existing results, but the global stability estimate and characterization of maximizing sequences require a substantive additional argument. The tapered-strip construction also establishes sharpness of the 4/3 eigenvalue exponent. Live literature searches found no prior proof of the complete claimed theorem.

## 3. Novelty Boundary & Prior-Work Comparison
Fresh literature searches found no existing global two-sided theorem. [Amato–Gavitone–Sannipoli, Theorem 1.4](https://arxiv.org/pdf/2410.06858) and [Saracco, Proposition 5.1](https://arxiv.org/pdf/2612.26272) already imply the local comparison. [Zhang–Zhou](https://arxiv.org/pdf/2612.37164) establish strict endpoint bounds, while [Amato et al.](https://arxiv.org/pdf/2612.39408) quantify the opposite endpoint. The substantive advances are the global compactness argument and the sharp 4/3 example. Five independently retrieved journal benchmarks establish a demanding comparison. [König, JEMS 2025](https://ems.press/journals/jems/articles/14298462) similarly excludes loss of compactness but establishes attainment of an optimal stability constant. [Van Hintum–Spink–Tiba, JEMS 2024](https://ems.press/journals/jems/articles/12963515) obtain sharp geometric stability in a substantially broader setting. [Frank–Nicola–Tilli, JEMS 2025](https://ems.press/journals/jems/articles/14298930) obtain optimal exponents, explicit constants and further applications. [Felli et al., JEMS 2025](https://ems.press/journals/jems/articles/14298681) derive more detailed spectral asymptotics. [Deng–Sun–Wei, Duke 2025](https://doi.org/10.1215/00127094-2024-0026) resolve a substantially more technically demanding sharp stability problem. This manuscript merits specialist publication, realistically around L2–L3. The supplied ladder ends mid-entry and excludes the suitable visible L2–L3 journals through saturation. Both selected journals are consequently high-risk reaches from different publishers. Duke is a second option without a meaningful reduction in selectivity.

### Specific Prior Results Checked Against This Theorem
- Amato, Gavitone and Sannipoli, Theorem 1.4 and Corollary 1.6, give the two-sided torsion comparison and a linear eigenvalue correction. https://arxiv.org/abs/2410.06858
- Saracco, Proposition 5.1, already implies the 4/3 eigenvalue upper bound. Combined with the torsion comparison, it gives linear stability for small β. Theorem 4.11 concerns ratios of eigenvalues. https://arxiv.org/abs/2612.26272
- Colbrook proves the sharp upper constant in every dimension. https://github.com/MColbrook/AIM/blob/b2ec0fac559f532fc0ed04fce81deea0ce07c68b/research/solutions/1028-eigenvalue-torsion-upper-constant/aim1028.tex
- Zhang and Zhou, Theorem 1.1, prove the strict upper endpoint used on bounded sections. https://arxiv.org/abs/2612.37164
- Amato, Della Pietra, Gavitone and Sannipoli, Theorem 1.2, establish quantitative stability at the lower endpoint. https://arxiv.org/abs/2612.39408
- Van den Berg, Ferone, Nitsch and Trombetti use a projected-domain cylinder and interval torsion slicing in the proof of Theorem 1.5. https://arxiv.org/abs/1602.04618
- [Amato, Gavitone and Sannipoli, On the optimal sets in Pólya and Makai type inequalities, Theorem 1.4 and Corollary 1.6](https://arxiv.org/pdf/2410.06858) establishes the two-sided linear torsion comparison and a linear eigenvalue correction.
- [Saracco, A complete characterization of maximizing sequences for reverse Cheeger-type inequalities, Theorem 4.11 and Proposition 5.1](https://arxiv.org/pdf/2612.26272) establishes a stronger eigenvalue correction and a related compactness argument for eigenvalue ratios. Its combination with the torsion comparison yields the local stability statement.
- [Colbrook, The sharp upper constant for the eigenvalue–torsion product on convex domains](https://github.com/MColbrook/AIM/blob/b2ec0fac559f532fc0ed04fce81deea0ce07c68b/research/solutions/1028-eigenvalue-torsion-upper-constant/aim1028.tex) establishes the sharp upper constant in every dimension.
- [Zhang and Zhou, Sharp bounds for the Pólya functional on convex domains, Theorem 1.1](https://arxiv.org/pdf/2612.37164) establishes strictness of the upper bound and supplies the level-set method used in Lemma 3.
- [Amato, Della Pietra, Gavitone and Sannipoli, Quantitative inequalities for the mean-to-max ratio of the torsion function and for the Pólya functional, Theorem 1.2](https://arxiv.org/pdf/2612.39408) establishes quantitative stability at the lower endpoint.

## 4. Reproducible Computational Verification
All verification scripts are bundled in `./verify/` and were executed by the host in isolation:

| Script | Command | Exit | Key Output |
|---|---|---:|---|
| `audit_a_check.py` | `python3 verify/audit_a_check.py` | `0` | `44 triangle superlevels passed strict coarea and monotonicity checks / 144 sheared ellipsoid spectral brackets and torsion slicing checks pa` |
| `check_main.py` | `python3 verify/check_main.py` | `0` | `rectangle L=        1  D/beta=0.128747271 / rectangle L=     1.01  D/beta=0.130032331 / rectangle L=        2  D/beta=0.234310513 / rectangl` |

## 5. Manuscript Build & Cold Referee Summary
- **LaTeX Build**: `pdflatex + bibtex` passed (`main.pdf`: `321,804` bytes, `0` undefined citations, `0` undefined references, `0` severe overfull boxes).
- **Cold Referee (`gpt-6.2-astra`)**: **`MINOR_REVISION`** — The manuscript proves the stated two-sided linear estimate in every fixed dimension. The section limit supplies the uniform gap needed to pass from small β to the full convex class. The boxes establish sharpness of the linear power, and the tapered strips establish sharpness of the eigenvalue exponent 4/3 after inradius normalization. The abstract and introduction accurately describe the results and use scholarly language. The revisions concern attribution.
- **Minor Items Flagged Before Journal Submission**:
  - Cite the 29 December 2026 manuscript by Stone Mathematical Research alongside Proposition 2.2. Its equation (9) gives the same section formula at arbitrary expansion rates, and its Theorem 2 characterizes upper-endpoint maximizing sequences in John coordinates. A sentence in the introduction can identify the additional conclusion here: the deficit is comparable to the single scalar β. [Manuscript](https://github.com/blakestone-x/math/blob/31e8e317db3fcee3aa6d6f7804bae64dd91135be/Analysis/Kelvin-Polya-Torsion-Law-John-Extremizers-20261229/manuscript.tex)
  - Credit Deng’s planar result in the historical paragraph. Colbrook explicitly credits Deng’s argument and states the strict upper inequality in every dimension. Zhang and Zhou can then be credited for the level-set proof used in Appendix A. [Colbrook manuscript](https://github.com/MColbrook/AIM/blob/b2ec0fac559f532fc0ed04fce81deea0ce07c68b/research/solutions/1028-eigenvalue-torsion-upper-constant/aim1028.tex)
  - I found records matching the three December 2026 arXiv citations. Saracco’s precise equation numbering remains unverified in this review. Section 4 independently proves the eigenvalue estimate used in Theorem 1.1.

## 6. 20-Minute Human Expert Reading Map
1. Propositions 2.1 and 2.2. Check the torsion lower limit by concavity of the sectional variational functional under the partition of unity. For transverse dimension at least two, the pointwise strict deficit is measurable and positive throughout the open base, so its integral is positive.
2. Proposition 2.3. Follow the recovery of scale in the equality case. The unit inball gives d_* ≥ 2, while Lemma 3.1 and eigenvalue convergence give π²/d_*² ≥ π²/4. Thus d_* = 2, and the torsion deficit contradicts β ≥ η.
3. Lemma 3.1 and Theorem 1.1. Check the passage from T ≤ ∫Ω d² to the lower torsion deficit using the symmetrized perimeter-loss integral. Its linear term dominates the eigenvalue correction for small β, and Proposition 2.3 covers the remaining range.
4. Lemma 4.1. Check that the two projection estimates yield bounds in opposite directions on the products of the first n−1 and n−2 semiaxes. Their quotient gives the required disk radius of order β⁻¹, including when n = 2.
5. Theorem 1.3. In the tapered-strip example, the change x = L^(2/3)s gives an energy correction of order L^(−4/3). Multiplication by R_L² = (1+L⁻⁴)⁻¹ preserves that lower bound in order, and β_L ∼ (n−1/2)/L converts it to β_L^(4/3).

---
_AI Assistance Transparency: This manuscript and verification dossier were developed with OpenAI Codex (`gpt-6.3-astra` / `gpt-6.2-astra`) under an isolated dual-model cold-audit pipeline. All artifacts are published openly for independent community inspection._

# Verification & Adversarial Audit Dossier
## `paper-sodin-monochromatic-nodal-boundednes-bc9e8285e156`

> **Verification Status**: Automated Dual-Model Cold Audit (`gpt-6.2-astra` + `gpt-6.3-astra`) + Host LaTeX Build + Cold Referee (`MINOR_REVISION`) — **Pending Final Human Mathematician Sign-Off**.
> **Target Calibration**: **L4 (Communications on Pure and Applied Mathematics)** · Backup: **L4 (Geometric and Functional Analysis)** · Desk-Reject Risk: `HIGH`

---

## 1. Main Theorem & Scope Integrity
- **Scope Narrowed from Motivating Problem**: `NO`
- **Proved Theorem**: For every finite κ>0, there exist constants cκ,Cκ>0 such that, uniformly over w≥1, q≥2 and deterministic Euclidean rigid motions, each axial crossing probability in the specified closed truncated cone for {F≥0}, {F≤0} or Z is at most Cκ q^(−cκ).
- **Explicitly Remaining Open**: No mathematical gap remains in the registered theorem. The frozen parent proof’s external publication status remains unverified. No independent novelty or priority is claimed.
- **Scope Audit Note**: Exact match. The proof retains every finite κ>0, real w≥1 and q≥2, uniformity over deterministic rigid motions, both weak signs, zero paths, closed boundaries and the axial ratio. No unrestricted planar boundedness claim is made. The internal parent attribution is explicit, although its publication status remains unresolved.

## 2. Adversarial Stress-Test Record (What Tried to Break This Proof)
### Caught & Resolved During Pipeline Review
- `2026-12-29T11:49:09Z` — `audit_b_done` flagged **`REVISE`** (next stage: `AUDIT`)
- `2026-12-29T12:24:57Z` — `audit_a_done` flagged **`REVISE`** (next stage: `PROVE`)
- `2026-12-29T12:31:16Z` — `prove` R3 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T12:35:55Z` — `audit_b_done` flagged **`REVISE`** (next stage: `PARKED`)
- `2026-12-31T06:11:55Z` — `prove` R2 returned **`PROVED`** -> `AUDIT`

### Independent Cold-Review Clearances
- **[Cold Audit A (gpt-6.2-astra, Adversarial + Code)] Verdict: PASS**: The proof establishes the stated bound for every fixed finite κ>0, uniformly over real w≥1, q≥2 and deterministic rigid motions. The face deformation justifies the score tests on the closed trapezoid. A strict negative barrier bounds every axial path minimum by the same negative number, including for paths that hit corners. Recentering uses stationarity inside the field expectation. The square-average estimate is uniform in Gaussian degree because each kernel has angular degree at most N in its first variable. Its approximation errors are summable, and the scale cutoff includes equality. Negation and path inclusion give the other two events. All four scripts passed. The new verify/audit_a_check.py checked 192 exact recentering identities, 648 axial path intersections and 63 rational multiplier trace enclosures, the largest below 0.026.
- **[Cold Audit B (gpt-6.3-astra, Independent Math + Novelty)] Verdict: PASS**: The proof is rigorous and establishes the registered theorem uniformly in w, q and deterministic rigid motions. The score deformation, boundary measurability, finite-placement barrier, recentering identity, spectral approximation and second-moment iteration all check out. In particular, Appendix C correctly obtains contraction uniformly over Gaussian chaos degrees by bounding the Fourier degree in one angular variable. The live literature search found no published proof or routine corollary giving this cone estimate. The contribution appears genuinely nontrivial, subject to the disclosed uncertainty concerning the internal parent manuscript.

## 3. Novelty Boundary & Prior-Work Comparison
Fresh searches found no public proof of this precise estimate. [Muirhead–Rivera–Vanneuville (2023), Corollary 4.11](https://arxiv.org/pdf/2010.11770) establishes qualitative half-plane nonpercolation for boundary-touching components without the required uniform polynomial rate. [Beffara–Gayet](https://arxiv.org/pdf/1605.08605) obtain polynomial arm decay for Bargmann–Fock, whose hypotheses exclude the oscillatory monochromatic covariance. Five independently retrieved journal benchmarks inform calibration. CPAM's [Ding–Fan–Huang (2025)](https://doi.org/10.1002/cpa.22243) proves a comparable polynomial bound for critical long-range resistance. [Černý (2023)](https://doi.org/10.1002/cpa.22112) establishes a broader supercritical Gaussian connectivity theorem. [Camia (2024)](https://doi.org/10.1002/cpa.22171) obtains substantially stronger conformal scaling conclusions in another model. GAFA's [Dembin–Elboim–Peled (2024)](https://doi.org/10.1007/s00039-024-00672-z) resolves a quantitative midpoint problem through polynomial decay, providing the closest methodological benchmark. [Easo (2025)](https://doi.org/10.1007/s00039-025-00726-w) establishes significantly broader sharpness and locality results. The uniform Gaussian-chaos contraction gives this manuscript genuine methodological interest. Both eligible L4 venues are ambitious. The saturation exclusions remove the natural specialist probability journals. Independent publication remains contingent on resolving overlap with the frozen parent.

### Specific Prior Results Checked Against This Theorem
- The proof note attributes this estimate to Theorem 2, first assertion, of the internal parent proof dated 2026-12-27. Its external publication status remains unverified.
- Muirhead, Rivera and Vanneuville, The phase transition for planar Gaussian percolation models without FKG, Proposition 4.8 and Corollary 4.11. These give qualitative half-plane results for components meeting the boundary. https://arxiv.org/pdf/2010.11770#page=28
- Rivera and Vanneuville, Quasi-independence for nodal lines, Proposition 4.5. Its polynomial arm bound requires covariance decay with exponent greater than four, a hypothesis that J₀ fails. https://arxiv.org/pdf/1711.05009v3#page=24
- Muirhead, Rivera and Vanneuville, [The phase transition for planar Gaussian percolation models without FKG](https://arxiv.org/abs/2010.11770), Corollary 4.11. Establishes qualitative half-plane nonpercolation for components meeting the boundary, without the required uniform polynomial rate.
- Muirhead and Vanneuville, [The sharp phase transition for level set percolation of smooth planar Gaussian fields](https://arxiv.org/abs/1806.11545), Theorem 1.11. Establishes polynomial one-arm decay under positivity and spectral assumptions violated by the random plane wave.
- Qian, [Physics Commons submission #4069](https://github.com/OpenRSI-Foundation/physics-commons/issues/4069), December 2026. Its critical hard-rectangle estimate becomes ineffective for widths proportional to length, and its stretched-exponential one-arm estimate concerns subcritical levels.
- Beliaev, [Gaussian fields and percolation](https://arxiv.org/abs/2207.13448), Sections 5–6. Surveys the limitations of existing methods for random-plane-wave critical percolation.

## 4. Reproducible Computational Verification
All verification scripts are bundled in `./verify/` and were executed by the host in isolation:

| Script | Command | Exit | Key Output |
|---|---|---:|---|
| `audit_a_check.py` | `python3 verify/audit_a_check.py` | `0` | `Finite stationary recentering identities: 192 / Closed axial paths intersecting selected barriers: 648 / Rational multiplier trace enclosure` |
| `check_bounds.py` | `python3 verify/check_bounds.py` | `0` | `SUPPORT GEOMETRY 16 box vertices checked exactly / SCALE AND LOCALIZATION inequalities checked exactly / FACE NET exponential coefficients [` |
| `check_planar.py` | `python3 verify/check_planar.py` | `0` | `2 x 2 vertices, 32 sign cases, 2 intersection cases / 3 x 3 vertices, 8192 sign cases, 384 intersection cases` |
| `check_square_average.py` | `python3 verify/check_square_average.py` | `0` | `Multiplier bound 31/140, 60 radius and scale checks / Gaussian degree identity verified in 845 cases` |

## 5. Manuscript Build & Cold Referee Summary
- **LaTeX Build**: `pdflatex + bibtex` passed (`main.pdf`: `318,718` bytes, `0` undefined citations, `0` undefined references, `1` severe overfull boxes).
- **Cold Referee (`gpt-6.2-astra`)**: **`MINOR_REVISION`** — Theorem 1 proves the registered bound for both weak signs and the zero set, uniformly in w, q, and the deterministic rigid motion. The transverse barrier accounts for corner contacts, and the spatial averaging estimate gives a contraction uniform in the Gaussian chaos order. I found no mathematical gap or scope overclaim. The cited works are consistent with the discussion, and the abstract and introduction use appropriate scholarly language.
- **Minor Items Flagged Before Journal Submission**:
  - The build reports one severe overfull box. Locate it in the TeX log and check the corresponding PDF line for clipped or protruding text.
  - The provenance paragraph attributes the theorem and parts of its proof to earlier manuscripts identified only by date or description. Add author and title where available so readers can identify those sources, while retaining the qualification about publication status.

## 6. 20-Minute Human Expert Reading Map
1. Lemma 3.1 and Lemma 2.1. Check that the flow preserves each designated edge. This both forces the crossing score to be a face-critical value and allows the retraction near level zero to preserve the endpoints of a nodal crossing.
2. Lemmas 4.1–4.2 and Proposition 2.2. Trace the strictly negative square crossing through the rounded placement. The whole path stays strictly between the axial ends, and its two support points lie beyond opposite sloping sides. Its negative maximum therefore bounds the score of every axial path, including paths through corners.
3. Lemma 5.1. Check that one angular truncation approximates each fixed product of crossing tests with squared error at most Ck exp(−r). Integration over the placements requires only this fixed-product bound.
4. Lemma 5.2 and Proposition 2.3. After fixing all but one frequency, the chaos kernel has angular degree at most N in the remaining variable for every chaos order. Orthogonality at different shifts is what permits the resulting squared bounds to be summed.
5. Theorem 1. Check the two uses of the shifts. Subtracting the common shift inside the field expectation makes each displaced test fit over its own axial interval. The expansion before recentering places the entire product in the disk required by Proposition 2.3. These bounds give a second-moment decay rate independent of w.

---
_AI Assistance Transparency: This manuscript and verification dossier were developed with OpenAI Codex (`gpt-6.3-astra` / `gpt-6.2-astra`) under an isolated dual-model cold-audit pipeline. All artifacts are published openly for independent community inspection._

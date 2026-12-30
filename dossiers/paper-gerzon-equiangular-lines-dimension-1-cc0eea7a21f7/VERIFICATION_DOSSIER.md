# Verification & Adversarial Audit Dossier
## `paper-gerzon-equiangular-lines-dimension-1-cc0eea7a21f7`

> **Verification Status**: Automated Dual-Model Cold Audit (`gpt-6.2-astra` + `gpt-6.3-astra`) + Host LaTeX Build + Cold Referee (`MINOR_REVISION`) — **Pending Final Human Mathematician Sign-Off**.
> **Target Calibration**: **L1 (Discrete Mathematics)** · Backup: **L1 (Graphs and Combinatorics)** · Desk-Reject Risk: `HIGH`

---

## 1. Main Theorem & Scope Integrity
- **Scope Narrowed from Motivating Problem**: `NO`
- **Proved Theorem**: For any 7140 real unit vectors in dimension 119 with common absolute inner product 1/11, at least 781,692,912 distinct 100-element index sets admit an orientation with a 15-regular negative graph and exactly 4140 balanced outside rows. Any two distinct such sets intersect in at most 50 indices.
- **Explicitly Remaining Open**: None for the registered conditional theorem. Existence of the ambient equiangular frame remains undecided and outside the registered claim.
- **Scope Audit Note**: The final theorem preserves every registered hypothesis, numerical bound, orientation requirement and universal intersection assertion. The ambient existence question is explicitly excluded. The supplied proof excerpt ends during Step 4, and workspace access was blocked. I independently reconstructed the remaining counting and intersection arguments and found no mathematical obstruction.

## 2. Adversarial Stress-Test Record (What Tried to Break This Proof)
### Caught & Resolved During Pipeline Review
- `2026-12-29T12:27:33Z` — `prove` R2 returned **`PROVED`** -> `AUDIT`

### Independent Cold-Review Clearances
- **[Cold Audit A (gpt-6.2-astra, Adversarial + Code)] Verdict: PASS**: The proof establishes both registered claims. Step 6 recovers a vector in B from every successful orientation, so the intersection bound applies to all qualifying sets. Step 7 excludes overlaps from 51 through 100 for distinct antipodal pairs. Each support therefore has exactly two representing vectors, giving at least 1,563,385,824 / 2 = 781,692,912 distinct sets. Both verify/check_main.py and the new verify/audit_a_check.py passed. The independent script reproduced the theta relation using a weight-62 cusp-form basis and checked the overlap boundary. Only overlap 50 with absolute inner product 5 survives the tested inequalities, without implying attainment.
- **[Cold Audit B (gpt-6.3-astra, Independent Math + Novelty)] Verdict: PASS**: The conditional theorem is rigorously proved. I independently verified the lattice discriminant argument, Gaussian transformations, contour cancellation, theta coefficients, marked-projection counts, recognition converse and intersection inequalities. The arithmetic reproduces |B| ≥ 1,563,385,824 + 50a + 498c, yielding at least 781,692,912 distinct supports. The intersection argument applies to every qualifying set. Live literature searches found established precedents for the lattice machinery but no prior proof or routine corollary giving the claimed incidence count and intersection bound. The contribution appears nontrivial and novel relative to the external literature reviewed. Priority relative to the acknowledged parent manuscript remains outside this assessment.

## 3. Novelty Boundary & Prior-Work Comparison
Fresh searches found no prior statement of the quantitative subset theorem. [Nebe–Venkov, Lemma 4.5](https://arxiv.org/pdf/1201.1830) already supplies the relevant determinant-two lattice structure, so that component should receive explicit attribution. [Suda–Xu–Yu](https://arxiv.org/abs/2508.18685) exclude minimal-type designs in dimension 119, while [Xu](https://arxiv.org/abs/2609.36725) establishes arithmetic exclusions for even m, leaving m=5 outside those results. Five independently retrieved journal benchmarks support L1 calibration. [Yoshino, Discrete Mathematics 2025](https://doi.org/10.1016/j.disc.2025.114647) gives a broader lattice-based enumeration of equiangular lines. [Bannai–Kurihara–Nozaki, Discrete Mathematics 2026](https://doi.org/10.1016/j.disc.2025.114731) obtain substantially broader existence classifications for spherical configurations. [Misawa–Munemasa–Sawa, Discrete Mathematics 2026](https://doi.org/10.1016/j.disc.2026.114978) establish a sharp general antipodality threshold. [Petro–Phillips, Discrete Mathematics 2026](https://doi.org/10.1016/j.disc.2025.114862) provide the closest precedent through structural restrictions on hypothetical strongly regular graphs, alongside general spectral classifications. [Abiad–De Boeck–Zeijlemaker, Graphs and Combinatorics 2024](https://doi.org/10.1007/s00373-024-02779-4) resolve several individual graph parameter cases. The present theorem has credible technical novelty in its weighted-theta counting and support-intersection arguments, but its single hypothetical configuration, unresolved ambient existence and absence of a demonstrated exclusion or classification make editorial significance the principal weakness. Both selected journals are realistic, ambitious L1 targets from different publishers.

### Specific Prior Results Checked Against This Theorem
- The supplied parent proof dated 2026-12-27, Theorem 2 and Appendix C, explicitly states and proves both claims. The note credits that source. The LOW rating concerns independent external prior work.
- Bannai and Bannai, §2.4, p. 1402, identifies the dimension-119 parameter. https://doi.org/10.1016/j.ejc.2008.11.007
- Bannai, Munemasa and Venkov, §3.4, Lemma 3.22 and the subsequent theta calculation, treats the dimension-47 lattice extension. https://doi.org/10.1090/S1061-0022-05-00868-X
- Nebe and Venkov, Lemma 4.5, gives the determinant-two conclusion at m = 5. Theorem 4.6 assumes even m. https://arxiv.org/pdf/1201.1830v1
- Yu, Theorem 1.1, gives the ambient upper bound 7,140 at a = 11 and n = 119. https://arxiv.org/pdf/1609.01036v1
- [Bannai and Bannai, A survey on spherical designs and algebraic combinatorics on spheres (2009), §2.4](https://doi.org/10.1016/j.ejc.2008.11.007) identifies the dimension-119 parameter.
- [Bannai, Munemasa and Venkov, The nonexistence of certain tight spherical designs (2005), §§3.2–3.4](https://doi.org/10.1090/S1061-0022-05-00868-X) develops the related short-vector and unimodular-extension method in dimension 47.
- [Nebe and Venkov, On tight spherical designs, Lemma 4.5](https://arxiv.org/pdf/1201.1830v1) establishes the applicable determinant-two result.
- [Yu, New Bounds for Equiangular Lines and Spherical Two-Distance Sets, Theorem 1.1](https://arxiv.org/pdf/1609.01036v1) establishes the relevant cardinality upper bound.
- [Suda, Xu and Yu, Existence and nonexistence of spherical 5-designs of minimal type, Theorem 3.2 and Table 1](https://arxiv.org/pdf/2508.18685) excludes minimal type in dimension 119, a distinct condition.
- [Xu, Arithmetic Nonexistence Conditions for Tight Spherical 5-Designs, Theorems 1.1–1.2](https://arxiv.org/pdf/2609.36725) requires even m, excluding applicability at m=5.

## 4. Reproducible Computational Verification
All verification scripts are bundled in `./verify/` and were executed by the host in isolation:

| Script | Command | Exit | Key Output |
|---|---|---:|---|
| `audit_a_check.py` | `python3 verify/audit_a_check.py` | `0` | `Independent weight-62 relation, shell histograms, and support count verified. / For 50 <= overlap <= 100 only (overlap, inner product) = (50` |
| `check_main.py` | `python3 verify/check_main.py` | `0` | `Theta relation verified {0: 2373357420, 11: 399050, 15: 6240, 16: -250, 19: 50, 20: -5} / Projection and support counts verified / All overl` |

## 5. Manuscript Build & Cold Referee Summary
- **LaTeX Build**: `pdflatex + bibtex` passed (`main.pdf`: `252,842` bytes, `0` undefined citations, `0` undefined references, `1` severe overfull boxes).
- **Cold Referee (`gpt-6.2-astra`)**: **`MINOR_REVISION`** — The proof establishes both claims of Theorem 1 for the full family of qualifying index sets. The shell identity, exceptional-vector count, and division by two give the stated lower bound of 781,692,912. The intersection argument also proves uniqueness of the qualifying orientation up to reversal. The abstract and introduction maintain the conditional scope and use appropriate scholarly language. I found no mathematical blocker.
- **Minor Items Flagged Before Journal Submission**:
  - The supplied excerpt ends mid-sentence after the final numerical bound, and local file access was blocked. I could not verify the AI-assistance disclosure. Check the end matter in the compiled PDF and ensure the disclosure accurately describes the assistance used.
  - The bibliography is internally consistent, but I could not independently verify the cited records. Before sign-off, check the two recent arXiv identifiers, especially that Suda–Xu–Yu’s Theorem 3.2 and Table 1 support the dimension-119 statement and that Xu’s Theorems 1.1 and 1.2 have the stated parity hypothesis.
  - The host reports one severe overfull box. Locate it in the build log and check the corresponding PDF line for text extending into the margin.

## 6. 20-Minute Human Expert Reading Map
1. Lemma 2 and Proposition 3. After removing the 100 selected indices, the second and fourth moment sums both equal 2900. Equality in the balanced-row bound forces every nonzero outside projection to have magnitude 1. In the converse direction, the vector identity recovers the signs and degree 15.
2. Proposition 4 and Lemma 5. Check that a discriminant class with Q = 0 pairs integrally with the entire dual lattice. The determinant congruence then excludes determinant 3. In the shortest coset shell, equality of the sum of squares with the square of the sum identifies every vector as a signed generator.
3. Proposition 6. With at least 51 common indices, the projection estimate leaves at least 35 sign agreements. A disagreement would require at least 35 negative edges across two degrees totaling 30. Once the common terms cancel, the three possible squared norms of the difference are each excluded.
4. Proposition 7. Check the vanishing constant term of F/Δ⁵ and the signed layer multiplicities through degree 5. Substitution gives b = 1,614,358,284 − 50a + 1248c + 10d.
5. Lemmas 8–9 and the proof of Theorem 1. The transfer retains the index, and each vector with a magnitude-5 projection has exactly two such indices. Its contribution is therefore 50,972,460 vectors. Subtraction cancels the 10d term and leaves at least 1,563,385,824 oriented vectors before division by two.

---
_AI Assistance Transparency: This manuscript and verification dossier were developed with OpenAI Codex (`gpt-6.3-astra` / `gpt-6.2-astra`) under an isolated dual-model cold-audit pipeline. All artifacts are published openly for independent community inspection._

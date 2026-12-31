# Verification & Adversarial Audit Dossier
## `quadratic-numerical-range-three-holes`

> **Verification Status**: Automated Dual-Model Cold Audit (`gpt-6.2-astra` + `gpt-6.3-astra`) + Host LaTeX Build + Cold Referee (`ACCEPT`) — **Pending Final Human Mathematician Sign-Off**.
> **Target Calibration**: **L3 (Numerische Mathematik)** · Backup: **L2 (Numerical Linear Algebra with Applications)** · Desk-Reject Risk: `HIGH`

---

## 1. Main Theorem & Scope Integrity
- **Scope Narrowed from Motivating Problem**: `NO`
- **Proved Theorem**: The maximum of h(T) over all complex 3×3 matrices is exactly 3. The proposed matrix T₀ attains this maximum. Moreover, h(T)=3 whenever max_{i,j}|(T−T₀)_{ij}|≤1/256, establishing equality on a nonempty open subset of M₃(C).
- **Scope Audit Note**: All original objectives are fulfilled. The universal upper bound, sharpness at the prescribed matrix, and persistence under unrestricted complex perturbations are established. The explicit closed perturbation ball of radius 1/256 strengthens the requested openness result. The general discriminant formula and matrix-polynomial corollary provide additional substantive contributions. No material proof gap was identified in this editorial review.

## 2. Adversarial Stress-Test Record (What Tried to Break This Proof)
### Caught & Resolved During Pipeline Review
- `2026-12-29T14:44:23Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T14:47:54Z` — `audit_b_done` flagged **`REVISE`** (next stage: `AUDIT`)
- `2026-12-29T14:47:58Z` — `audit_a_done` flagged **`REVISE`** (next stage: `PROVE`)
- `2026-12-29T14:54:17Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T15:00:23Z` — `audit_a_done` flagged **`REVISE`** (next stage: `PARKED`)
- `2026-12-31T06:47:41Z` — `prove` R2 returned **`PROVED`** -> `AUDIT`

### Independent Cold-Review Clearances
- **[Cold Audit A (gpt-6.2-astra, Adversarial + Code)] Verdict: PASS**: The maximum is exactly three. The discriminant-component formula holds, including for an empty discriminant, and the algebraic bound counts isolated tangencies as well as intervals. At T₀ the discriminant consists of four disjoint chords. Throughout the closed entrywise ball of radius 1/256, the strict estimates keep a zero inside each of four disjoint cylinders and exclude zeros on their walls. The new verify/audit_a_check.py passed exact tests of boundary perturbations, tangencies, and the homology maps. verify/check_main.py also passed.
- **[Cold Audit B (gpt-6.3-astra, Independent Math + Novelty)] Verdict: PASS**: The proof is rigorous and establishes all three claims, including the explicit closed perturbation radius of 1/256. The discriminant formula survives scrutiny of the triangulations, relative chain maps, neighborhood limits, square-root branches, and degenerate cases. The four-component bound is valid in every rank case. The candidate has exactly four discriminant components, and the perturbation estimates preserve their separation and existence. The independent sector argument also confirms the lower bound. Live literature searches found no prior proof or routine corollary establishing the sharp maximum. The discriminant formula and its application constitute a substantive mathematical contribution.

## 3. Novelty Boundary & Prior-Work Comparison
Novelty appears genuine. [Liechti and Tretter (2026), Proposition 2.5](https://arxiv.org/pdf/2612.32526#page=10) establish one-hole examples for the same decomposition. Their growing counts involve additional blocks. [Nakazato and Psarrakos (2001), Theorem 17](https://www.sciencedirect.com/science/article/pii/S0024379501003743/pdf#page=18) establish algebraic degree bounds without the sharp complementary-component count. Fresh searches found no equivalent extremal theorem or general discriminant formula. Six independently retrieved benchmarks support calibration. (1) [Computing the quadratic numerical range (2025)](https://doi.org/10.1016/j.cam.2024.116049) addresses computational approximation of the same object. The present theorem offers substantially deeper topological information. (2) [Taylor approximation of the field of values (2025)](https://doi.org/10.1002/nla.70046) provides scalable boundary computation, whereas this manuscript establishes exact geometry. (3) [Rational-Chebyshev projection for nonlinear eigenvalue problems (2024)](https://doi.org/10.1002/nla.2563) develops a broadly applicable computational method. The manuscript's general quadratic-polynomial corollary offers comparable potential breadth but lacks numerical validation. (4) [Approximation of the pseudospectral abscissa (2026)](https://doi.org/10.1002/nla.70076) develops perturbation approximations and algorithms. The present uniform stability certificate is mathematically attractive but considerably more specialized. (5) [Estimation of spectral gaps for sparse symmetric matrices (2026)](https://doi.org/10.1007/s00211-026-01532-8) combines spectral theory with scalable algorithms and experiments. (6) [Galerkin error reduction and eigenvalue localisation (2026)](https://doi.org/10.1007/s00211-026-01577-9) establishes certified spectral bounds with computational applications. Both L3 benchmarks have substantially stronger numerical-analysis relevance. Overall mathematical merit is strong specialist L2, with possible L3 potential through the general discriminant theorem. The frozen exclusions leave no genuinely well-matched unsaturated specialist journal. Both selections are conditional. The primary would benefit from a certified hole-counting algorithm consistent with its [scope](https://link.springer.com/journal/211/aims-and-scope). The backup explicitly requires substantial large-scale computational applications under its [author guidelines](https://onlinelibrary.wiley.com/page/journal/10991506/homepage/forauthors.html), which the current manuscript lacks. Neither is a safe submission as written.

### Specific Prior Results Checked Against This Theorem
- Liechti and Tretter, Proposition 2.5, gives one-hole examples for the same 2+1 decomposition. Their growing hole counts use more blocks. https://arxiv.org/abs/2612.32526
- Nakazato and Psarrakos, Theorem 17, gives the stated algebraic curve degree bounds for 2×2 matrix polynomials. http://www.math.ntua.gr/~ppsarr/nakpsfin.pdf#page=18
- Hatcher, Algebraic Topology, Theorems 2.10 and 2.27, supplies the cited homotopy invariance and simplicial-to-singular homology isomorphism. https://pi.math.cornell.edu/~hatcher/AT/ATch2.pdf
- [Liechti and Tretter, Holes in the quadratic numerical range (QNR), Proposition 2.5 (2026)](https://arxiv.org/pdf/2612.32526#page=10). Establishes one-hole examples for the same decomposition. The constructions producing larger counts use additional blocks.
- [Nakazato and Psarrakos, On the shape of numerical range of matrix polynomials, Theorem 17 (2001)](https://www.sciencedirect.com/science/article/pii/S0024379501003743/pdf#page=18). Establishes algebraic degree bounds that do not directly yield the claimed sharp hole count.
- [Hatcher, Algebraic Topology, Theorems 2.10 and 2.27](https://pi.math.cornell.edu/~hatcher/AT/AT.pdf). Supports the standard homological tools used in the proof.

## 4. Reproducible Computational Verification
All verification scripts are bundled in `./verify/` and were executed by the host in isolation:

| Script | Command | Exit | Key Output |
|---|---|---:|---|
| `audit_a_check.py` | `python3 verify/audit_a_check.py` | `0` | `Sturm counts give four disjoint discriminant intervals at all four perturbations. / Rank-one tangency has two singleton fibers, with the exp` |
| `check_main.py` | `python3 verify/check_main.py` | `0` | `Exact conic checks passed for k = 0 and k = +/-1/1000 / 1/24 grid, bounded sample sizes, 4-neighbor [12, 10, 10, 2, 2], 8-neighbor [12, 12, ` |

## 5. Manuscript Build & Cold Referee Summary
- **LaTeX Build**: `pdflatex + bibtex` passed (`main.pdf`: `293,544` bytes, `0` undefined citations, `0` undefined references, `0` severe overfull boxes).
- **Cold Referee (`gpt-6.2-astra`)**: **`ACCEPT`** — The proof establishes all three claims. The discriminant formula converts the hole count into a component count, and Proposition 3.1 bounds that count by four. The four discriminant chords for T₀ attain the bound. The perturbation estimates keep four components separated throughout the stated closed ball of radius 1/256, including its boundary. The eight-simple-root example and the three explicit hole witnesses also check out. The abstract and introduction accurately describe the results and use an appropriate scholarly tone.
- **Minor Items Flagged Before Journal Submission**:
  - The bibliography is internally consistent, but I could not independently verify the external sources. The specific attribution to confirm at sign-off is Liechti and Tretter, Proposition 2.5, for the unit-circle example with the stated block sizes.

## 6. 20-Minute Human Expert Reading Map
1. Lemmas 5.1 and 5.2. For fixed i, paths joining finitely many complement representatives eventually miss K_m. On the parameter side, nested compact connected sets separate any finite selection of distinct components of D at a sufficiently fine stage. These arguments cover the infinite-count case.
2. Lemma 5.3. Fullness of the subdivided subcomplex makes the intersection of each simplex with N a face. In the sum of the two lifts, collapsed faces cancel over F₂. The resulting map on reduced H₀ is surjective because every component of N_j meets D and therefore contains a component of N_ℓ.
3. Lemmas 5.4 and 5.5 and Theorem 1.2. Check the order of choices in the lower rank bound. Once j and i are fixed, the factorization through K_m works for every m ≥ i. This justifies taking the infimum over m.
4. Proposition 3.1. In the nonsingular hyperbola case, X ranges over both branches. The octic has positive constant term κ⁴, so clearing denominators introduces no feasible point at zero. In the two-axis case, the shared component is counted twice exactly when the origin is feasible.
5. Theorem 1.1. At η = 1/256 the perturbation bound is strictly below 1/40, while each cylinder wall has |F₀| ≥ 7/256. The slice contraction has constant 9/20 and supplies a zero inside each wall. Proposition 3.1 then forces exactly four components.

---
_AI Assistance Transparency: This manuscript and verification dossier were developed with OpenAI Codex (`gpt-6.3-astra` / `gpt-6.2-astra`) under an isolated dual-model cold-audit pipeline. All artifacts are published openly for independent community inspection._

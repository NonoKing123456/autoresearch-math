# Verification & Adversarial Audit Dossier
## `high-girth-hadamard-critical-exponent`

> **Verification Status**: Automated Dual-Model Cold Audit (`gpt-6.2-astra` + `gpt-6.3-astra`) + Host LaTeX Build + Cold Referee (`ACCEPT`) — **Pending Final Human Mathematician Sign-Off**.
> **Target Calibration**: **L3 (Theory of Computing)** · Backup: **L3 (SIAM Journal on Numerical Analysis)** · Desk-Reject Risk: `HIGH`

---

## 1. Main Theorem & Scope Integrity
- **Scope Narrowed from Motivating Problem**: `NO`
- **Proved Theorem**: For every sequence of finite thresholds D,g with D→∞ and g/√(log D)→∞, writing L=log D and c=log 16, one has 2−M(D,g)=c/L+c(log L+1−log c)/L²+o(L⁻²).
- **Scope Audit Note**: The proved theorem matches the original problem exactly, including both asymptotic coefficients, the little-o remainder, and the full regime g/√(log D)→∞. Finite thresholds impose no substantive restriction. No unresolved gap was apparent in the supplied proof. Fresh searches found no prior occurrence of this expansion.

## 2. Adversarial Stress-Test Record (What Tried to Break This Proof)
### Caught & Resolved During Pipeline Review
- `2026-12-29T16:18:38Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T16:21:28Z` — `audit_b_done` flagged **`REVISE`** (next stage: `AUDIT`)
- `2026-12-29T16:25:16Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T16:28:03Z` — `audit_b_done` flagged **`REVISE`** (next stage: `AUDIT`)
- `2026-12-29T16:29:37Z` — `audit_a_done` flagged **`REVISE`** (next stage: `PARKED`)
- `2026-12-31T07:30:14Z` — `prove` R2 returned **`PROVED`** -> `AUDIT`

### Independent Cold-Review Clearances
- **[Cold Audit A (gpt-6.2-astra, Adversarial + Code)] Verdict: PASS**: The two bounds give the claimed expansion for every sequence of finite thresholds. In the upper bound, the row estimate is uniform as r approaches one, including when the resolvent diagonal diverges. Near equality, the diagonal-dominance margin is at least (h−2)²+2η/L+o(1/L). In the lower bound, successive covers preserve positive semidefiniteness and reach every prescribed finite girth. The powered layer eigenvalue is then −η/(2L)+o(1/L). The new verify/audit_a_check.py passed exact signing checks, row-mixture optimization on finite grids, and tests of five layer-degree allocations. The existing check_main.py also passed.
- **[Cold Audit B (gpt-6.3-astra, Independent Math + Novelty)] Verdict: PASS**: The proof is rigorous and establishes the claimed two-term asymptotic. The covering-tree localization, resolvent scaling, uniform row estimates, prescribed-cycle signing argument, and finite-cover construction all check out. Both asymptotic expansions yield the stated constants with sufficient error control. The literature search found the qualitative triangle-free supremum and relevant methodological precedents, but no existing proof or routine corollary giving the claimed degree-and-girth asymptotic. The contribution appears genuinely nontrivial and novel.

## 3. Novelty Boundary & Prior-Work Comparison
The closest predecessor, [Bouthat–Guillot (2026)](https://arxiv.org/abs/2612.09089), establishes the triangle-free supremum 2 without the joint degree–girth asymptotic. The present uniform upper bound and matching second-order construction constitute substantial additional mathematics. The lifting argument deserves comparison with [Bordenave–Collins](https://arxiv.org/abs/1801.00876) and [Greenhill–Janson–Ruciński, Lemma 5.1](https://arxiv.org/abs/0907.0958), whose random-lift results suggest an alternative existence argument. Five independently retrieved journal benchmarks were considered. Theory of Computing's [On Linear-Algebraic Notions of Expansion (2025)](https://theoryofcomputing.org/articles/v021a001/) establishes broader structural separations, while [Small-Set Expansion in the Johnson Graph (2025)](https://theoryofcomputing.org/articles/v021a002/) provides a comparable sharp graph-theoretic investigation with stronger complexity connections. [A New Framework for Matrix Discrepancy (2026)](https://theoryofcomputing.org/articles/v022a013/) has substantially greater methodological breadth and algorithmic consequences. SINUM's [Localized Estimation of Condition Numbers for MILU Preconditioners on a Graph (2026)](https://epubs.siam.org/doi/10.1137/24M1722134) shares the local spectral-estimation theme, and [Transient Dynamics under Structured Perturbations (2025)](https://epubs.siam.org/doi/10.1137/24M1630876) shares structured spectral analysis. Both establish concrete numerical-method consequences absent here. My intrinsic assessment is strong L2 with plausible specialist L3 potential. The two named venues are constrained choices from different publishers. The saturation exclusions remove every fully specified natural L1–L3 matrix-analysis and combinatorics outlet. Neither remaining choice is a convincing submission target in the present form, particularly SINUM. If saturation were relaxed, SIAM Journal on Matrix Analysis and Applications (L3) and Linear Algebra and its Applications (L2) would be my realistic primary and backup.

### Specific Prior Results Checked Against This Theorem
- Guillot, Khare and Rajaratnam introduced the graph critical exponent. https://arxiv.org/abs/1504.04069
- Bouthat and Guillot established the unrestricted triangle-free supremum in Theorem 4.1. Proposition 4.3 gives the layer test, and Lemma 4.4 gives preservation for powers at least two. The bounded-degree, high-girth expansion goes beyond these results. https://arxiv.org/abs/2612.09089
- Marcus, Spielman and Srivastava developed the signing and real-rootedness method in Sections 5–6. The proof note supplies its own argument for weighted multigraphs with prescribed cycle signs. https://arxiv.org/abs/1304.4132
- [Guillot, Khare and Rajaratnam, Critical exponents of graphs (2016)](https://arxiv.org/abs/1504.04069) introduces the invariant and establishes results for several graph families.
- [Bouthat and Guillot, Nonintegral critical exponents of graphs (2026), Theorem 4.1, Proposition 4.3 and Lemma 4.4](https://arxiv.org/pdf/2612.09089) establishes the qualitative triangle-free supremum, the layer-difference construction and the local squared-weight bound. The paper does not establish the proposed degree-and-girth asymptotic.
- [Marcus, Spielman and Srivastava, Interlacing Families I, Sections 5–6](https://arxiv.org/pdf/1304.4132) provides the real-rootedness and signing methodology underlying the covering argument. The submitted proof independently establishes the additional prescribed-cycle estimates it needs.

## 4. Reproducible Computational Verification
All verification scripts are bundled in `./verify/` and were executed by the host in isolation:

| Script | Command | Exit | Key Output |
|---|---|---:|---|
| `audit_a_check.py` | `python3 verify/audit_a_check.py` | `0` | `Both prescribed cycle products, biased mixtures and completions passed exact checks. / L=120, least scaled row margin over the grid: 2.95706` |
| `check_main.py` | `python3 verify/check_main.py` | `0` | `Signed determinant and concentrated edge checks passed. / eta=0.5, target scaled margins = 1.0, 0.25 / log2 D=  600   row=1.439641  layer=0.` |

## 5. Manuscript Build & Cold Referee Summary
- **LaTeX Build**: `pdflatex + bibtex` passed (`main.pdf`: `296,446` bytes, `0` undefined citations, `0` undefined references, `0` severe overfull boxes).
- **Cold Referee (`gpt-6.2-astra`)**: **`ACCEPT`** — Theorem 1.1 proves the stated asymptotic along every sequence in the original problem. The upper bound covers every real power above the claimed threshold, and the lower construction meets every finite girth requirement. The two bounds give the same second-order coefficient. I found no mathematical gap or scope overclaim. The abstract and introduction use an appropriate scholarly tone.
- **Minor Items Flagged Before Journal Submission**:
  - At sign-off, verify the bibliographic details and the references to Theorem 4.1, Lemma 4.4, and Proposition 4.3 of Bouthat–Guillot against arXiv:2612.09089. Local source lookup was blocked, so I could not independently confirm those attributions. The manuscript supplies the arguments needed for its own theorem.

## 6. 20-Minute Human Expert Reading Map
1. Lemmas 2.1–2.2. After contracting the heavy matching, an R-level component has original diameter at most 4R−3, which ensures its projection is induced. The two-vertex Schur complement then gives the exact identity b²hᵢhⱼ = zᵢⱼ(1+zᵢⱼ).
2. Lemma 3.1, unbounded diagonals. Check that the factor (4/5)^{2δ} absorbs the light-edge inflation and that the O(1) and O(√(h/L)) errors are both o(h^{q−1}). This is where uniformity as r approaches one matters.
3. Lemma 3.1, bounded diagonals. A violating sequence forces h → 2 and aL → c. At u = 8, combining the expansion of b₈ with the completed-square estimate leaves a positive margin of (h−2)² + 2η/L + o(1/L).
4. Lemmas 4.1–4.2. Check the factor of two for a prescribed cycle formed by parallel edges. In the cover construction, all length-ℓ lifts of one base cycle are vertex-disjoint, so their signs can be prescribed together and later covers cannot restore an eliminated lift.
5. Proposition 5.1 and Theorem 1.1. In the simple cover the layer-difference eigenvalue is exactly 1 + dyᵖ − kxᵖ. The term 2θ cancels c/(2L), leaving eigenvalue −η/(2L) + o(1/L). Taking arbitrary fixed η > 0 in the resulting sandwich gives the claimed remainder.

---
_AI Assistance Transparency: This manuscript and verification dossier were developed with OpenAI Codex (`gpt-6.3-astra` / `gpt-6.2-astra`) under an isolated dual-model cold-audit pipeline. All artifacts are published openly for independent community inspection._

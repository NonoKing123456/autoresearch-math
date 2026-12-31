# Verification & Adversarial Audit Dossier
## `matrix-spread-sharp-stability-envelope`

> **Verification Status**: Automated Dual-Model Cold Audit (`gpt-6.2-astra` + `gpt-6.3-astra`) + Host LaTeX Build + Cold Referee (`ACCEPT`) — **Pending Final Human Mathematician Sign-Off**.
> **Target Calibration**: **L2 (SIAM Journal on Discrete Mathematics)** · Backup: **L2 (Linear Algebra and its Applications)** · Desk-Reject Risk: `MEDIUM`

---

## 1. Main Theorem & Scope Integrity
- **Scope Narrowed from Motivating Problem**: `NO`
- **Proved Theorem**: For every sufficiently small r>0, F(r)=min{2/√3−s(DPD): x,y,z≥0, x+y+z=1, y≥1/3, y²+2xz+z²−1/9=r}. In particular, F(r)=(135√3/176)r²+O(r³).
- **Scope Audit Note**: The proved theorem matches the original problem exactly, including unrestricted diagonals, all dimensions divisible by three, the distance constraint, the exact local envelope and the sharp quadratic coefficient. The uniform finite-dimensional bounds and cubic expansion strengthen the requested result. No material overclaim was identified. Independent exact-integer verification reproduced both appendix certificate totals and zero-face tests, and separate polynomial checks confirmed the cubic expansion and branch comparison. Workspace restrictions prevented execution of the supplied Python scripts themselves.

## 2. Adversarial Stress-Test Record (What Tried to Break This Proof)
### Caught & Resolved During Pipeline Review
- `2026-12-29T16:39:00Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T16:41:43Z` — `audit_b_done` flagged **`REVISE`** (next stage: `AUDIT`)
- `2026-12-29T16:43:49Z` — `audit_a_done` flagged **`REVISE`** (next stage: `PROVE`)
- `2026-12-29T16:52:41Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T16:57:03Z` — `audit_a_done` flagged **`REVISE`** (next stage: `PARKED`)
- `2026-12-31T07:30:46Z` — `prove` R2 returned **`PROVED`** -> `AUDIT`

### Independent Cold-Review Clearances
- **[Cold Audit A (gpt-6.2-astra, Adversarial + Code)] Verdict: PASS**: The proof establishes the exact envelope for every sufficiently small positive r. The row-replacement estimate is uniform in the row index and requires no relation between r and n. The penalized lower bound applies in every admissible dimension, and upward rounding preserves feasibility for the matching upper bound. All three verifiers passed, including all 93 leaves of the global certificate. A new exact check in verify/audit_a_check.py independently recovered the optimal ratio |y−1/3|:z = 5:3, the coefficient 135√3/176, and the strict cubic advantage of the positive branch.
- **[Cold Audit B (gpt-6.3-astra, Independent Math + Novelty)] Verdict: PASS**: The proof is rigorous and establishes a genuinely nontrivial sharp stability result. The dimension-uniform penalization argument, moment-preserving localization, exact distance calculation, cubic branch comparison, and rounding argument all withstand scrutiny. An independent exact-integer implementation reproduced all 14 certificate trees, including every reported coefficient and zero-face count. The supplied Python verifiers were inaccessible under the workspace policy. Live literature searches identified closely related structural results, but no existing proof or routine corollary establishing this distance-constrained envelope or its sharp coefficient.

## 3. Novelty Boundary & Prior-Work Comparison
Fresh searches found no prior proof of the prescribed-distance envelope. [Breen et al.](https://arxiv.org/abs/2109.03129) established the global extremum and already used the three-part pattern. [Hou and Lu (2026)](https://arxiv.org/abs/2612.09339) established the weighted spectral boundary and looped-path regime. Neither determines the optimal deficit at prescribed edit distance. The genuinely new contribution is the dimension-uniform penalized reduction and exact local stability profile. Five published benchmarks support L2 calibration. [Liu, SIDMA (2024)](https://doi.org/10.1137/22M1508807) resolves two spectral extremal conjectures and has broader established motivation. [Lu and Urschel, LAA (2026)](https://doi.org/10.1016/j.laa.2025.11.012) extends the global spread bound to nonsymmetric matrices, whereas this manuscript obtains sharper local information. [Brooks, Linz and Lu, LAA (2026)](https://doi.org/10.1016/j.laa.2025.10.024) treats a broader family of eigenvalue gaps. [Wang and Wang, LAA (2026)](https://doi.org/10.1016/j.laa.2025.09.019) determines exact extremizers under forbidden-path constraints, with comparable structural complexity. [A Spectral Erdős–Faudree–Rousseau Theorem, JGT (2025)](https://doi.org/10.1002/jgt.23280) provides a comparable sharp spectral stability application. The manuscript merits specialist publication, but its dependence on existing structural ideas and narrowly specified distance weaken the L3 case. Both recommended journals are marked saturated. These are explicit exceptions to the avoidance preference because the supplied ladder is truncated and its remaining unsaturated L1–L4 journals lack a realistic subject fit. The publishers are distinct, SIAM and Elsevier.

### Specific Prior Results Checked Against This Theorem
- Breen, Riasanovsky, Tait and Urschel, Maximum spread of graphs and bipartite graphs, Theorem 5.1. This establishes the unconstrained graphon maximum and its unique split extremizer. https://arxiv.org/abs/2109.03129
- Hou and Lu, Phase Transitions in Maximum Weighted Spectral Spread, Theorems 3.5 and 4.2. These give the positive-index bound and the two five-part templates for weighted spread. The distance-constrained envelope requires the additional localization and branch comparison proved here. https://arxiv.org/abs/2612.09339
- Breen, Riasanovsky, Tait and Urschel, [Maximum spread of graphs and bipartite graphs](https://arxiv.org/abs/2109.03129), Theorem 5.1 and Lemmas 2.4 and 6.2. Establishes the global extremizer and related three-part structure for unconstrained maximizers.
- Hou and Lu, [Phase Transitions in Maximum Weighted Spectral Spread](https://arxiv.org/abs/2612.09339), Theorems 1.1–1.2 and Sections 3–4. Establishes the looped-path pattern and joint spectral feasible region. The edit-distance constraint requires additional arguments.
- Lu and Urschel, [On the maximum spread of non-negative matrices](https://doi.org/10.1016/j.laa.2025.11.012). Establishes the unrestricted maximum and equality characterization.
- Lu, [Finite-step realizations of extremal graphon eigenvalues](https://arxiv.org/abs/2612.22504). Provides finite-step realizations for spectral objectives without establishing the prescribed-distance envelope.

## 4. Reproducible Computational Verification
All verification scripts are bundled in `./verify/` and were executed by the host in isolation:

| Script | Command | Exit | Key Output |
|---|---|---:|---|
| `audit_a_check.py` | `python3 verify/audit_a_check.py` | `0` | `Exact squared-gap expansion and integer distance optimization recover the minimizing direction, sharp coefficient, and signed cubic differen` |
| `check_global.py` | `python3 verify/check_global.py` | `0` | `1 1 (9, 95548, 16) / 1 2 (3, 31850, 6) / 1 3 (13, 138038, 19) / 1 4 (8, 84944, 13) / 1 5 (3, 31701, 11) / 1 6 (3, 31687, 11) / 1 7 (3, 31783` |
| `check_local.py` | `python3 verify/check_local.py` | `0` | `Split scores, row energy and exact row-replacement remainder passed. / Full characteristic polynomials agree with padded quotients for 93 tr` |

## 5. Manuscript Build & Cold Referee Summary
- **LaTeX Build**: `pdflatex + bibtex` passed (`main.pdf`: `316,009` bytes, `0` undefined citations, `0` undefined references, `0` severe overfull boxes).
- **Cold Referee (`gpt-6.2-astra`)**: **`ACCEPT`** — The proof establishes the exact profile for all sufficiently small positive r and the coefficient 135√3/176. The lower bound holds in every admissible dimension, and the rounding estimate gives the matching infimum over dimensions. I independently reproduced the integer certificate from the printed subdivision data, including all 93 leaves, every zero-face test, and every count in the table. The abstract and introduction state the scope accurately and use appropriate scholarly language.
- **Minor Items Flagged Before Journal Submission**:
  - The citation roles are consistent with the argument. External bibliographic records were unavailable for independent verification, so the 2026 citation metadata and the Hou–Lu theorem numbers remain for author sign-off. The manuscript supplies its own proof of the weighted spread bound.

## 6. 20-Minute Human Expert Reading Map
1. In Lemma 2.2, check that the mass reduction preserves the mean of ρ and the sign-fixing mean of g. These are what transfer the equality characterization in Lemma 2.1 back to the original eigenvectors.
2. In Proposition 3.1, check the sign of the bottom Rayleigh-quotient change under row replacement. After subtraction, the uniform gain bound gives J(a_i) ≥ K − o(1) even for a single exceptional row.
3. In Lemma 4.1, check the case y < 1/3 where the best comparison set exhausts Y and takes as much of Z as possible. The resulting term 2(a−z)₊² enters the cubic branch comparison.
4. In Lemma 4.2 and Proposition 5.1, follow the substitution from the middle eigenvalue expansion to the deficit at distance r. At the common quadratic minimizer, the cubic coefficients inside the brackets are −2448/ℓ³ and 612/ℓ³, which selects y > 1/3.
5. In Theorem 1.1, check that rounding both y and z upward preserves d ≥ r because both partial derivatives of the zero fraction are positive on the rounding rectangle. The vanishing gradient of the deficit at the split point then gives the stated O(r/n + 1/n²) error.

---
_AI Assistance Transparency: This manuscript and verification dossier were developed with OpenAI Codex (`gpt-6.3-astra` / `gpt-6.2-astra`) under an isolated dual-model cold-audit pipeline. All artifacts are published openly for independent community inspection._

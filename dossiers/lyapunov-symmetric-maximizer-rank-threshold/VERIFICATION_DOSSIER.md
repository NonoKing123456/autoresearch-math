# Verification & Adversarial Audit Dossier
## `lyapunov-symmetric-maximizer-rank-threshold`

> **Verification Status**: Automated Dual-Model Cold Audit (`gpt-6.2-astra` + `gpt-6.3-astra`) + Host LaTeX Build + Cold Referee (`MINOR_REVISION`) — **Pending Final Human Mathematician Sign-Off**.
> **Target Calibration**: **L2 (Linear Algebra and its Applications)** · Backup: **L1 (Electronic Journal of Linear Algebra)** · Desk-Reject Risk: `MEDIUM`

---

## 1. Main Theorem & Scope Integrity
- **Scope Narrowed from Motivating Problem**: `YES`
- **Proved Theorem**: For every real A and skew X of rank at most four, there exists symmetric S with SSᵀ=XXᵀ and ‖L_{A+tI}(S)‖_F≥‖L_{A+tI}(X)‖_F for every real t. The minimum rank of a violating skew input is exactly six. The generalized comparison also holds for every B when A is a scaled partial isometry of rank at most four, with sharp failure at rank five.
- **Explicitly Remaining Open**: The ordinary comparison for arbitrary coefficient matrices A of rank four remains unresolved. The input-rank theorem and generalized rank-five certificate do not determine the minimum counterexample rank of A.
- **Scope Audit Note**: The original rank-four coefficient problem remains unresolved. The paper instead establishes a sharp rank-six threshold for violating skew inputs, a sharp rank-five threshold for scaled partial isometries in the generalized problem, and substantial sufficient conditions for the ordinary comparison. The proof explicitly distinguishes these results and correctly identifies the remaining gap. This is publishable partial progress.

## 2. Adversarial Stress-Test Record (What Tried to Break This Proof)
### Caught & Resolved During Pipeline Review
- `2026-12-29T15:36:05Z` — `prove` R1 returned **`NARROWED_PROVED`** -> `AUDIT`
- `2026-12-29T15:39:10Z` — `audit_b_done` flagged **`REVISE`** (next stage: `AUDIT`)
- `2026-12-29T15:39:20Z` — `audit_a_done` flagged **`REVISE`** (next stage: `PROVE`)
- `2026-12-29T15:52:25Z` — `prove` R1 returned **`NARROWED_PROVED`** -> `AUDIT`
- `2026-12-29T15:56:34Z` — `audit_a_done` flagged **`REVISE`** (next stage: `AUDIT`)
- `2026-12-29T15:57:08Z` — `audit_b_done` flagged **`REVISE`** (next stage: `PARKED`)
- `2026-12-31T07:31:49Z` — `prove` R2 returned **`NARROWED_PROVED`** -> `AUDIT`
- `2026-12-31T07:36:07Z` — `audit_b_done` flagged **`REVISE`** (next stage: `AUDIT`)
- `2026-12-31T07:45:09Z` — `audit_a_done` flagged **`REVISE`** (next stage: `PROVE`)
- `2026-12-31T07:54:24Z` — `prove` R2 returned **`NARROWED_PROVED`** -> `AUDIT`
- `2026-12-31T08:04:50Z` — `audit_a_done` flagged **`REVISE`** (next stage: `PROVE`)
- `2026-12-31T08:14:40Z` — `prove` R2 returned **`NARROWED_PROVED`** -> `AUDIT`

### Independent Cold-Review Clearances
- **[Cold Audit A (gpt-6.2-astra, Adversarial + Code)] Verdict: PASS**: The claimed partial theorem is sound. In Theorem 3, diagonalizing the block between the two active planes cancels the mixed trace terms. The remaining gain is a sum of squares independent of t, so the same symmetric S works for every shift. The ordinary certificate has rank(A)=5, rank(X)=6 and exact margin 208, proving that six is the minimum violating input rank. For Theorem 2, the common involution preserves the bilinear objective for every B, and the rank-five projection example has exact margin 46 at the squared-norm separator 153/4. The original question for arbitrary rank-four A remains open. I added 1,890 exact coefficient checks of the all-shift identity and four exact tests covering every B for the selected frame pairs in verify/audit_a_check.py. All ten verification scripts passed.
- **[Cold Audit B (gpt-6.3-astra, Independent Math + Novelty)] Verdict: PASS**: The claimed partial theorem is mathematically sound and contains a genuinely nontrivial contribution. I independently verified both exact certificates, including all determinant blocks, all 28 pivot floors, the matrix ranks, and the strict margins of 46 and 208. The simultaneous Gram-preserving comparison and the generalized partial-isometry threshold follow from the supplied arguments. I found no fatal gap in the auxiliary results. The original unrestricted coefficient-rank-four problem remains unresolved, as the manuscript correctly acknowledges.

## 3. Novelty Boundary & Prior-Work Comparison
Fresh searches found no exact prior statement of the combined results. [Chen and Tian (2015)](https://doi.org/10.1137/140974031) established the ordinary comparison through order five. Their full proof was inaccessible, so the originality of the two-plane argument requires confirmation. [Chen and Tian (2016)](https://files.ele-math.com/articles/oam-10-35.pdf) treated the generalized problem through order three. [Kressner and Vandereycken (2026)](https://arxiv.org/abs/2608.20875) supplied the ordinary counterexample, and [Jin (2026)](https://aixiv.online/pdf/2611.02471) established the dimension threshold. The strongest independent contribution here is the generalized partial-isometry threshold. Five recent journal benchmarks support L2 calibration. [Fang and Cheng (2025)](https://doi.org/10.1016/j.laa.2025.03.015) proved rank-one cases of weighted commutator conjectures, a close precedent for partial resolution. [Nobori (2025)](https://doi.org/10.1016/j.laa.2025.07.005) generalized a Frobenius commutator inequality to three rectangular matrices. [Teng Zhang (2025)](https://doi.org/10.1016/j.laa.2025.07.017) supplied a shorter proof of an established sharp inequality. The present paper offers comparable or greater structural content but needs tighter organization. [Zhang and Jing (2025)](https://doi.org/10.13001/ela.2025.9201) developed block positivity and singular-value inequalities, while [Feng Zhang (2024)](https://doi.org/10.13001/ela.2024.8823) extended concave-function norm inequalities. The sharp thresholds compare favorably with both L1 papers. All suitable matrix-analysis journals on the supplied ladder are marked saturated, so both recommendations are explicit saturation exceptions with different publishers. The unresolved coefficient threshold and potential overlap with Chen and Tian make L3 premature.

### Specific Prior Results Checked Against This Theorem
- Kressner and Vandereycken, Theorem 2 and matrix (4), supply the ordinary rank-five example and separator 1196. The note credits both. https://arxiv.org/abs/2608.20875
- Chen and Tian (2015) establish the ordinary comparison through order five. I verified the stated scope from the publisher-deposited abstract. https://doi.org/10.1137/140974031
- Chen and Tian (2016), Theorems 2.3 and 2.5 and Example 2.7, support the generalized background. Their order-four example uses the discrete form and transfers to the continuous form by the paper’s change of factors. https://files.ele-math.com/articles/oam-10-35.pdf
- Kalantarova and Tunçel, Theorem 4, requires both factors to be symmetric or both skew-symmetric, with one of rank at most two. https://arxiv.org/abs/1805.09737v3
- Jin, Theorem 1 and §4 equation (2), states the order-six comparison and zero-padding formulas. The note correctly makes its reduction of the open range conditional on that preprint. https://aixiv.online/pdf/2611.02471
- Feng, Lam, Yang and Li (2015). I verified the bibliographic record and corroborated the three stated matrix classes from Kressner and Vandereycken’s account. https://doi.org/10.1016/j.laa.2014.09.019
- [Chen and Tian (2015)](https://doi.org/10.1137/140974031) establish the ordinary comparison through order five. Their accessible preview includes the pointwise symmetric-replacement criterion. The full proof was unavailable for comparison, leaving some uncertainty about methodological overlap with Theorem 3.
- [Chen and Tian (2016), Theorems 2.3 and 2.5](https://files.ele-math.com/articles/oam-10-35.pdf) establish related generalized comparisons and use an analogous rank-two skew-input construction. Their stated results do not establish the arbitrary-order rank-four partial-isometry threshold.
- [Kalantarova and Tunçel, Theorem 4](https://arxiv.org/pdf/1805.09737v3) establish related interlacing results under different rank and transpose-symmetry hypotheses.
- [Kressner and Vandereycken, Theorem 2](https://arxiv.org/pdf/2608.20875) already supply the ordinary rank-five coefficient example and a rank-six violating skew witness. I independently verified that their witness has leading six-dimensional Pfaffian −217058. The new input-rank contribution is the universal lower bound.
- [Jin, Theorem 1](https://aixiv.online/pdf/2611.02471) reports the ordinary comparison through order six. This dimension-based result does not imply the claimed arbitrary-dimensional input-rank comparison.

## 4. Reproducible Computational Verification
All verification scripts are bundled in `./verify/` and were executed by the host in isolation:

| Script | Command | Exit | Key Output |
|---|---|---:|---|
| `audit_a_check.py` | `python3 verify/audit_a_check.py` | `0` | `All 1890 polarized coefficient checks for the all-shift identity passed. / Both bilinear objectives agree for all B in four exact dense-fram` |
| `check_generalized.py` | `python3 verify/check_generalized.py` | `0` | `1 [89, 12282, 2972244, 152402888, 20593226192, 3500848452640, 250238332784160, 40538609911033920, 2523011715690883200, 69660225108973497600,` |
| `check_input_rank.py` | `python3 verify/check_input_rank.py` | `0` | `Ordinary certificate passed. Rank(A) = 5, rank(X) = 6, margin 208. / Identity (8) passed on 162 plane and shift tests. / Block rank formula ` |
| `check_overlap.py` | `python3 verify/check_overlap.py` | `0` | `Both families passed for all 54 block permutations. / All 1296 ordered pairs of surjective support assignments passed. / Dense Gram, Cauchy ` |
| `check_reduction.py` | `python3 verify/check_reduction.py` | `0` | `Exact rational column minima and completions passed for both signs. / All Schur, Cauchy, and restricted norm checks passed.` |
| `check_two_values.py` | `python3 verify/check_two_values.py` | `0` | `Exact inverse pencil and kernel checks passed, including 1 vs i, repeats and b=0. / Complex two-by-two group replacements passed for all thr` |
| `curvature.py` | `python3 verify/curvature.py` | `0` | `31 1 [-1.18616696e-12 -5.59297744e-13 -1.53167027e-13 -4.80067933e-14 /   4.41116021e-15  1.55471263e-13  5.47365094e-13  1.91662640e-12 /  ` |
| `find_example.py` | `python3 verify/find_example.py` | `0` | `7 -1.1071926677264088e-05 / best 0 -0.0597084210813017 / 3.100000000000002 27.709098010482776 27.733827147573066 [[ 0  0  0  0  0  0  0] /  ` |
| `search.py` | `python3 verify/search.py` | `0` | `Both squared-norm gradients checked in orders seven and eight. / relative gaps 1.2178009343166707e-06 1.403207439132359e-09 0.19734926780409` |
| `smooth.py` | `python3 verify/smooth.py` | `0` | `0 -4.4408920444946386e-16 [0.63702735 0.52598933 0.52330983 0.20899328] / 1 -5.551114255310691e-16 [0.62155383 0.52507634 0.49572534 0.30368` |

## 5. Manuscript Build & Cold Referee Summary
- **LaTeX Build**: `pdflatex + bibtex` passed (`main.pdf`: `343,377` bytes, `0` undefined citations, `0` undefined references, `1` severe overfull boxes).
- **Cold Referee (`gpt-6.2-astra`)**: **`MINOR_REVISION`** — The proofs support both sharp thresholds. Six is the minimum rank of a violating skew input for the ordinary operator, and five is the first rank at which a scaled partial-isometry factor can fail for the generalized operator. I independently reproduced both witnesses’ squared norms, all 28 pivot floors in Theorem 1, and every block determinant and off-block zero in Theorem 2. The manuscript correctly leaves the ordinary rank-four coefficient question open. I found no mathematical blocker or internal audit language in the abstract or introduction.
- **Minor Items Flagged Before Journal Submission**:
  - Add one sentence to the introduction stating that the ordinary comparison for an arbitrary rank-four coefficient remains open. The discussion states this clearly, but readers encounter two different rank-four results before reaching it.
  - Before sign-off, verify the Kressner–Vandereycken attribution against Theorem 2 and matrix (4) of the cited preprint, and the order-six assertion against Theorem 1 of Jin. I could verify the sharpness calculation from the manuscript but could not independently authenticate those source records. The discussion appropriately makes its use of Jin conditional.
  - Inspect the single severe overfull box reported by the host build and reflow it if it crosses the margin. Its location was unavailable in the supplied build summary.

## 6. 20-Minute Human Expert Reading Map
1. Theorem 1. After diagonalizing the block A₁₂, check that M₁₂ anticommutes with diag(1,−1). This cancels both mixed traces and leaves the same symmetric replacement valid for every shift.
2. Lemma 5 and Theorem 2. Trace how the common involution makes both column compressions symmetric. Lemma 4 then gives completions of no greater norm, while D = dI preserves the bilinear objective for every B.
3. Proposition 6. Check the constrained column minimum and the zero-compression case. Uniqueness of the zero minimizer there is what preserves the strict positive-definiteness test used in later theorems.
4. Theorem 16. In the case a < b, verify the positive index r², the r-dimensional totally isotropic lift, and the dimension r²−r of ker F. Equality in the dimension bound justifies the projection that preserves the exceptional image without increasing cost.

---
_AI Assistance Transparency: This manuscript and verification dossier were developed with OpenAI Codex (`gpt-6.3-astra` / `gpt-6.2-astra`) under an isolated dual-model cold-audit pipeline. All artifacts are published openly for independent community inspection._

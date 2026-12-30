# Verification & Adversarial Audit Dossier
## `zhang-four-matrix-sharp-rigidity`

> **Verification Status**: Automated Dual-Model Cold Audit (`gpt-6.2-astra` + `gpt-6.3-astra`) + Host LaTeX Build + Cold Referee (`ACCEPT`) — **Pending Final Human Mathematician Sign-Off**.
> **Target Calibration**: **L1 (Electronic Journal of Linear Algebra)** · Backup: **L1 (Linear and Multilinear Algebra)** · Desk-Reject Risk: `MEDIUM`

---

## 1. Main Theorem & Scope Integrity
- **Scope Narrowed from Motivating Problem**: `NO`
- **Proved Theorem**: For every feasible quadruple, ‖F‖op ≤ c = 0.055247064403830…. If ‖F‖op ≥ c−ε with 0 ≤ ε ≤ 10⁻⁸, there exists an isometry W satisfying max_T ‖TW−WT₀‖op ≤ 4200√ε, independently of dimension. Equality holds exactly for simultaneous unitary conjugates of direct sums containing the prescribed model. The exponent 1/2 is optimal even in dimension three.
- **Explicitly Remaining Open**: None. The sharp inequality and extremizing model were previously established by [Eriksson, Theorem 1](https://airr.science/papers/ARR-2026-0JEZEW1E9Q914RDM/versions/v1/). The revised manuscript explicitly distinguishes these results from the quantitative rigidity and equality classification proved here.
- **Scope Audit Note**: The final theorem covers every original requirement, with explicit dimension-independent constants, complete equality classification and optimality of the exponent. The manuscript correctly credits [Eriksson, Theorem 1](https://airr.science/papers/ARR-2026-0JEZEW1E9Q914RDM/versions/v1/) for the sharp bound and extremizing model. Fresh searches found no prior proof of the stated quantitative rigidity theorem. [Zhao's two-factor rigidity theorem](https://arxiv.org/abs/2610.00155) is an important methodological precedent that should be cited, but concerns a different polynomial and does not establish this result. Novelty confidence is moderate because Eriksson's preprint appeared only nine days before this assessment.

## 2. Adversarial Stress-Test Record (What Tried to Break This Proof)
### Caught & Resolved During Pipeline Review
- `2026-12-29T14:30:30Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T14:33:03Z` — `audit_b_done` flagged **`REVISE`** (next stage: `AUDIT`)
- `2026-12-29T14:33:58Z` — `audit_a_done` flagged **`REVISE`** (next stage: `PROVE`)
- `2026-12-29T14:37:36Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`

### Independent Cold-Review Clearances
- **[Cold Audit A (gpt-6.2-astra, Adversarial + Code)] Verdict: PASS**: The proof establishes the sharp bound, the equality classification, and dimension-independent rigidity for every 0 ≤ ε ≤ 10⁻⁸. The spectral gap forces near equality to occur at the negative endpoint. The deficit identity preserves matrix factor order, and the Gram estimate gives ‖G−I‖ ≤ 0.2, proving n ≥ 3 before constructing the isometry. The final estimate is 4144√ε, within the claimed 4200√ε. In dimension three, the perturbation changes ‖A+D‖ by √ε, forcing error at least √ε/2 for every isometry. The new verify/audit_a_check.py passed exact coefficient checks for (5) and (9), signed bounds on 150 complex compressions, and all twelve column estimates on 15 frames, including both ε endpoints. The existing check_main.py also passed with NumPy enabled.
- **[Cold Audit B (gpt-6.3-astra, Independent Math + Novelty)] Verdict: PASS**: The proof is mathematically rigorous. All polynomial identities, noncommutative operator inequalities, deficit estimates, Gram matrix bounds and normalization constants check out. The argument actually yields 4144√ε, validating the stated 4200√ε bound. Equality classification and optimality of the exponent follow correctly. Eriksson previously established the sharp coefficient and extremizing family, as acknowledged. The explicit remainder inequalities and dimension-independent recovery of the complete model constitute a substantive additional contribution. Live literature searches found no prior proof of this rigidity theorem.

## 3. Novelty Boundary & Prior-Work Comparison
The supplied benchmark list was empty, so six recent journal papers were independently located. In ELA, [Zhang and Jing (2025)](https://doi.org/10.13001/ela.2025.9201) develop block positivity and singular-value inequalities, while [Tian and Xu (2026)](https://doi.org/10.13001/ela.2026.10510) resolve a related characterization question. Both are close methodological benchmarks. [Niezgoda (2025)](https://doi.org/10.13001/ela.2025.8941) refines existing determinant inequalities. The present paper offers a comparably focused contribution with stronger quantitative structural conclusions. In Linear and Multilinear Algebra, [Singular value bounds for products and sums of products of matrices (2025)](https://doi.org/10.1080/03081087.2025.2524595) and [On numerical radius inequalities for operator matrices (2026)](https://doi.org/10.1080/03081087.2025.2558601) have broader applications. [Counterexamples to a multivariable matrix Young conjecture (2026)](https://doi.org/10.1080/03081087.2026.2765527) provides a close benchmark for a focused extremal matrix problem. The manuscript is competitive at L1. Its principal limitation is reliance on a recently established sharp inequality for one specialized polynomial. The explicit recovery of a common approximate reducing block is substantive, although the equality classification and optimal exponent follow relatively economically once the stability estimates are available. An L3 recommendation would overstate the breadth and methodological novelty.

### Specific Prior Results Checked Against This Theorem
- Teng Zhang, A Note on the Matrix Arithmetic-Geometric Mean Inequality (2018), Conjecture 1, p. 287. The stated conjecture and coefficient 1/64 match the journal text. https://doi.org/10.13001/1081-3810.3555
- Jinze Zhao, A Rank-One Counterexample to a Four-Matrix Operator-Norm Conjecture (2026), §§2–3 and 6. These sections verify the counterexample, four-ray optimum, and question beyond that family. https://arxiv.org/html/2612.13728
- Lluis Eriksson, Exact Global Supremum of the Four-Matrix Zhang-Zhao Operator-Norm Inequality in All Dimensions, v1, deposited 20 December 2026. Theorem 1 and §2.3 establish the signed bound and extremizer family. The quantitative intertwining estimate and necessity of the model summand go beyond that result. https://airr.science/papers/ARR-2026-0JEZEW1E9Q914RDM/versions/v1/
- [Zhang (2018), Conjecture 1, p. 287](https://journals.uwyo.edu/index.php/ela/article/download/1879/1879/1879) proposed the original inequality.
- [Zhao (2026), arXiv:2612.13728](https://arxiv.org/abs/2612.13728) disproved the original coefficient and established optimality within a restricted family.
- [Eriksson (2026), Theorem 1 and §§2.1–2.3](https://airr.science/papers/ARR-2026-0JEZEW1E9Q914RDM/versions/v1/ARR-2026-0JEZEW1E9Q914RDM-v1.pdf) established the sharp spectral bound and extremizing family. The paper does not establish quantitative rigidity or classify all equality cases.

## 4. Reproducible Computational Verification
All verification scripts are bundled in `./verify/` and were executed by the host in isolation:

| Script | Command | Exit | Key Output |
|---|---|---:|---|
| `audit_a_check.py` | `python3 verify/audit_a_check.py` | `0` | `Exact ordered-word identities (5), (9), spectral gap and rate bounds passed. / NumPy unavailable. Complex numerical tests skipped.` |
| `check_main.py` | `python3 verify/check_main.py` | `0` | `a = 0.806886743713187, c = 0.055247064403830 / Model, signed bounds, scalar deficit and perturbations passed (standard library). / NumPy una` |

## 5. Manuscript Build & Cold Referee Summary
- **LaTeX Build**: `pdflatex + bibtex` passed (`main.pdf`: `219,281` bytes, `0` undefined citations, `0` undefined references, `0` severe overfull boxes).
- **Cold Referee (`gpt-6.2-astra`)**: **`ACCEPT`** — The manuscript is mathematically sound and ready for human author review. The positive deficit identity yields the stated dimension-independent bound, including the constant 4200 and the endpoint ε = 0. The equality classification follows from self-adjointness, and the three-dimensional perturbation establishes optimality of the exponent against every choice of isometry. The abstract and introduction distinguish Eriksson’s sharp bound from the rigidity result. The AI disclosure explicitly covers proof development, verification scripts, and drafting.
- **Minor Items Flagged Before Journal Submission**:
  - The bibliography is internally consistent, but I could not independently inspect the cited originals. At sign-off, confirm the attribution to Zhang’s Conjecture 1 on p. 287, Zhao’s question in Section 6, and Eriksson’s Theorem 1 and model in equation (7) against the linked versions.

## 6. 20-Minute Human Expert Reading Map
1. Theorem 1.1 and Lemmas 2.1–2.2. In the block inequality, take Q = I + 3U and track the order of factors in (I + 3U)S(I + 3U). This gives the positive slack term even when S and U do not commute.
2. Theorem 1.1. Expand the identity for MI + 4F in Section 2.3 and check the gap M − (1/16 + h) ≥ 41/6912. It exceeds 4ε throughout the claimed range, so a near-extremizer supplies a least-eigenvalue vector.
3. Theorem 1.2. Check the return estimates for y = Ye and v = Ve. The bounds D_Y² ≤ hD_Y and N² ≤ N give control in vector norm, yielding ‖Yy − p²e‖ ≤ 14η and ‖Vv − q²e‖ ≤ 12η.
4. Theorem 1.2 and Corollary 1.3. The gaps among a, 1/3, and 0 give ‖Z*Z − I₃‖ ≤ 1000η ≤ 1/5. This proves n ≥ 3 and permits the polar correction, whose final error is at most 4144√ε. At ε = 0 the resulting common invariant range reduces all four Hermitian matrices.
5. Proposition 1.4. For t = a + √ε, the factorization of M − f(t) bounds the norm deficit by ε. The change in ‖A(t) + D(t)‖ is exactly √ε and survives every unitary conjugation, giving 2d(W) ≥ √ε.

---
_AI Assistance Transparency: This manuscript and verification dossier were developed with OpenAI Codex (`gpt-6.3-astra` / `gpt-6.2-astra`) under an isolated dual-model cold-audit pipeline. All artifacts are published openly for independent community inspection._

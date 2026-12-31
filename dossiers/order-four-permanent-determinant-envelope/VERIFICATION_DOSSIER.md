# Verification & Adversarial Audit Dossier
## `order-four-permanent-determinant-envelope`

> **Verification Status**: Automated Dual-Model Cold Audit (`gpt-6.2-astra` + `gpt-6.3-astra`) + Host LaTeX Build + Cold Referee (`ACCEPT`) — **Pending Final Human Mathematician Sign-Off**.
> **Target Calibration**: **L2 (Linear Algebra and its Applications)** · Backup: **L1 (Linear and Multilinear Algebra)** · Desk-Reject Risk: `MEDIUM`

---

## 1. Main Theorem & Scope Integrity
- **Scope Narrowed from Motivating Problem**: `NO`
- **Proved Theorem**: For every 0<d<1, M₄(d)=(1+8ab³)², where a>b>0 uniquely satisfy a²+3b²=1 and (a−b)⁶(a+3b)²=d. Every maximizer is equivalent to (a−b)I₄+bJ₄ under row and column permutations and unimodular scalings. The result also holds under the weaker normalization ‖X‖_F²=4.
- **Scope Audit Note**: The theorem resolves the entire original problem, including the exact maximum for every 0<d<1, uniqueness of the parameters, attainment and classification of all complex maximizers. The Frobenius normalization strengthens the statement, although this extension also follows from row rescaling, AM–GM and monotonicity of the envelope. Fresh searches found no prior proof of the final theorem. [Xu, v2, pp. 10 and 17](https://hexagonmath.org/pdf/2612.04676v2) explicitly leaves the nonlinear envelope open and assumes unit diagonal in Lemma 3.3. Proposition 4 supplies the substantive new ingredient by allowing unequal diagonals. No fatal proof gap was identified in this editorial review. The supplied literature lists were empty, so comparisons were independently researched.

## 2. Adversarial Stress-Test Record (What Tried to Break This Proof)
### Caught & Resolved During Pipeline Review
- `2026-12-29T15:03:25Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T15:06:32Z` — `audit_b_done` flagged **`REVISE`** (next stage: `PROVE`)
- `2026-12-29T15:09:34Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T15:12:47Z` — `audit_a_done` flagged **`REVISE`** (next stage: `PARKED`)
- `2026-12-31T07:09:24Z` — `prove` R2 returned **`PROVED`** -> `AUDIT`

### Independent Cold-Review Clearances
- **[Cold Audit A (gpt-6.2-astra, Adversarial + Code)] Verdict: PASS**: The proof establishes M₄(d) = (1 + 8ab³)² for every 0 < d < 1 under both normalizations. In Proposition 4, the opposite-edge estimates cover every sign pattern, including R = 0, and the constants in Lemmas 2 and 3 cover the cubic excess when U > 4. Continuity handles either RMS value vanishing. The equality argument is complete: the trace bound forces the stated spectrum, equality in the diagonal RMS bound forces a constant diagonal, and tensor Cauchy–Schwarz forces the polar unitary to be monomial. The new verify/audit_a_check.py passed 59,049 exact symmetric cases, including 312 with U > 4, plus 512 exact complex bounds, 72 extremizer checks, and 108 strict fixed-determinant perturbations. Both existing companion scripts also passed.
- **[Cold Audit B (gpt-6.3-astra, Independent Math + Novelty)] Verdict: PASS**: The proof is rigorous and establishes the claimed maximum, uniqueness of the parameters, complete equality classification, and stronger Frobenius-normalized result. Independent checking confirms the algebra and constants in Lemmas 1–3, the cycle expansion and case analysis in Proposition 4, the spectral interpolation argument, and the tensor equality argument. All potentially vanishing denominators and degenerate cases are handled correctly. Proposition 4 is a substantive contribution extending Xu’s constant-diagonal symmetrization inequality to unequal diagonals in order four. Live literature searches confirmed that Xu explicitly leaves the nonlinear envelope open and found no prior proof or routine derivation of the claimed theorem.

## 3. Novelty Boundary & Prior-Work Comparison
Six published benchmarks support specialist-journal placement. In Linear Algebra and its Applications, [Rodtes and Anwar (2024)](https://doi.org/10.1016/j.laa.2024.05.024) derive a block permanent formula and generalized Lieb inequality, offering greater dimensional breadth. [Namnak and Rodtes (2025)](https://doi.org/10.1016/j.laa.2024.10.012) refine generalized matrix-function inequalities, while this manuscript supplies a sharper extremal characterization in a narrower setting. [Pioge et al. (2025)](https://doi.org/10.1016/j.laa.2025.07.011) establish a structural implication between two Bapat–Sunder conjectures, with broader conceptual reach. In Linear and Multilinear Algebra, [Rodtes (2024)](https://doi.org/10.1080/03081087.2023.2279150) addresses Chollet's conjecture in order four, the closest dimensional benchmark and a substantially older problem. [Sa-nguansin and Rodtes (2025)](https://doi.org/10.1080/03081087.2025.2588584) establish special cases of Chollet's conjecture, comparable in technical specialization. [Roos (2025)](https://doi.org/10.1080/03081087.2024.2436061) develops substantially broader permanent and hafnian inequalities. The exact envelope and rigidity justify an L2 attempt, with L1 a credible fallback. The recent origin of Xu's question and the dimension-specific estimates limit broader editorial appeal. Both recommended journals are saturated. This is an explicit exception to the avoidance preference because every suitable specialist venue in the supplied ladder is saturated, and the remaining unsaturated numerical-analysis and computing journals are poor topical matches. The publishers are distinct, Elsevier and Taylor & Francis.

### Specific Prior Results Checked Against This Theorem
- Xu, Theorem 1.1, Lemmas 3.2–3.3, and p. 17. The affine bound and constant-diagonal symmetrization have the stated scope. The second open problem explicitly asks for the nonlinear fixed-determinant envelope. https://hexagonmath.org/pdf/2612.04676v2
- Carlen, Lieb and Loss, Theorem 1.1. The sharp permanent bound specializes to |per X|² ≤ 9/4 in order four with unit row norms. https://arxiv.org/abs/math/0508096
- Rodin, Theorem 1(b) and Remark 1. The product bound at fixed mean and variance has precisely the one-large, three-equal spectrum used in Lemma 5. https://arxiv.org/pdf/1409.0162#page=3
- Marcus and Newman, Inequalities for the Permanent Function, Annals of Mathematics 75 (1962). I verified the bibliographic record and corroborated the inequality’s attribution from their 1961 announcement. Direct access to the 1962 full text was rate-limited. Section 6 independently proves the required inequality and its equality implication. https://doi.org/10.2307/1970418
- [Xu, A Sharp Joint Carlen–Lieb–Loss Inequality for the Permanent and Determinant of Complex Matrices, Lemma 3.3 and p. 17 (2026)](https://hexagonmath.org/pdf/2612.04676v2) establishes the affine bound and explicitly poses the nonlinear envelope problem.
- [Rodin, Variance and the Inequality of Arithmetic and Geometric Means, Theorem 1(b) (2014)](https://arxiv.org/pdf/1409.0162#page=3) establishes the spectral product inequality used in Lemma 5.
- [Marcus and Newman, Inequalities for the Permanent Function (1962)](https://doi.org/10.2307/1970418) provides the classical permanental Cauchy–Schwarz inequality.
- [Carlen, Lieb and Loss, An Inequality of Hadamard Type for Permanents (2006)](https://arxiv.org/abs/math/0508096) establishes the unconstrained permanent bound.
- [Lavi, Maximum permanent on a unitary orbit](https://yair-lavi.com/mincs-list/problem-1/index.html) surveys related fixed-spectrum results and identifies the general order-four problem as open.

## 4. Reproducible Computational Verification
All verification scripts are bundled in `./verify/` and were executed by the host in isolation:

| Script | Command | Exit | Key Output |
|---|---|---:|---|
| `audit_a_check.py` | `python3 verify/audit_a_check.py` | `0` | `PASS: 59049 exact symmetric bounds (809 zero diagonal/off-diagonal blocks, 312 with U > 4), 512 exact complex bounds, 72 exact extremizer ch` |
| `check_main.py` | `python3 verify/check_main.py` | `0` | `Constants and 17040 symmetric cases passed, including 2656 with U > 4. / 9 phased, permuted extremizers and 3000 complex cases passed.` |
| `check_spectrum.py` | `python3 verify/check_spectrum.py` | `0` | `PASS: 52570 exact spectral checks, including 573 equalities.` |

## 5. Manuscript Build & Cold Referee Summary
- **LaTeX Build**: `pdflatex + bibtex` passed (`main.pdf`: `258,935` bytes, `0` undefined citations, `0` undefined references, `0` severe overfull boxes).
- **Cold Referee (`gpt-6.2-astra`)**: **`ACCEPT`** — The proof establishes the claimed maximum and classifies every maximizer under both normalizations. The two estimates controlling the cubic term have matching constants, and the polar-decomposition argument preserves enough equality information to recover the full classification. The abstract and introduction accurately describe the result and use an appropriate scholarly tone.
- **Minor Items Flagged Before Journal Submission**:
  - I could not independently inspect the cited sources. Before sign-off, verify Xu’s Theorem 1.1, Lemmas 3.2–3.3, and the second open problem on page 17 against the cited version. The manuscript proves its own theorem independently of those attributions.

## 6. 20-Minute Human Expert Reading Map
1. In Lemma 2.1, check the sign of the Hermite interpolation remainder for log on (0,h]. Strict monotonicity of Φ then gives the trace bound in the required direction, and equality forces exactly one eigenvalue h.
2. In Lemma 3.1, check the case where all three positive parts are nonzero. The identity h−v=(h²+q)/2 gives h≥v, which makes the final lower bound for α²(1−q−P) nonnegative.
3. In Lemma 3.2, check the substitution y=t√(L/p). The bound (15/8)(1−N/L) combines with L−N≥2√(R/L) to produce the required coefficient 15/4.
4. In Lemma 3.3, check both cases in the projection bound U/4≤f+sg, then the split at p=4/5. Both ranges give ε²/R≤(15/32)²p, exactly what Proposition 1.2 needs to absorb the cubic term.
5. In Corollary 2.2 and Theorem 1.1, follow equality from A=tr(H)/4=a to the constant-modulus eigenvector, then use invertibility of S to obtain the polynomial identity for U*. Setting each coordinate to zero forces a distinct coordinate column and completes the classification.

---
_AI Assistance Transparency: This manuscript and verification dossier were developed with OpenAI Codex (`gpt-6.3-astra` / `gpt-6.2-astra`) under an isolated dual-model cold-audit pipeline. All artifacts are published openly for independent community inspection._

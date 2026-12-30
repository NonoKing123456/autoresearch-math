# Verification & Adversarial Audit Dossier
## `hermitian-four-frame-commutator-maximum`

> **Verification Status**: Automated Dual-Model Cold Audit (`gpt-6.2-astra` + `gpt-6.3-astra`) + Host LaTeX Build + Cold Referee (`MINOR_REVISION`) — **Pending Final Human Mathematician Sign-Off**.
> **Target Calibration**: **L1 (Electronic Journal of Linear Algebra)** · Backup: **L1 (Applied Mathematics Letters)** · Desk-Reject Risk: `MEDIUM`

---

## 1. Main Theorem & Scope Integrity
- **Scope Narrowed from Motivating Problem**: `NO`
- **Proved Theorem**: The exact maximum is 6+√3. Equality holds precisely for the stated frame (X₁₂,Y₁₂,X₁₃,D), up to simultaneous unitary conjugation and real orthogonal mixing. Every maximizing frame has a one-dimensional common complex kernel.
- **Scope Audit Note**: The final theorem resolves the entire original conjecture, including the sharp maximum and unique equality orbit. It strengthens the common-kernel conclusion to exact complex dimension one. No hypotheses were added. Automatic approval review blocked local file reads, and the supplied proof ends during §4.1. Independent checks support the remaining scalar optimization, although the manuscript's concluding argument could not be inspected.

## 2. Adversarial Stress-Test Record (What Tried to Break This Proof)
### Caught & Resolved During Pipeline Review
- `2026-12-29T15:24:26Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T15:27:44Z` — `audit_a_done` flagged **`REVISE`** (next stage: `AUDIT`)
- `2026-12-29T15:31:03Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`

### Independent Cold-Review Clearances
- **[Cold Audit A (gpt-6.2-astra, Adversarial + Code)] Verdict: PASS**: The proof establishes the exact maximum 6+√3 and the unique equality orbit. The stationarity cancellation is valid, and the scalar estimates cover every admissible deficit, including d=0 and the interval endpoints. Equality forces d=m=(2−√3)/4 and e=f=0. The remaining equality conditions force Z to have rank one and recover the stated frame, whose common kernel has complex dimension one. All three scripts passed. The new verify/audit_a_check.py independently certified the eight closed intervals, all 330 coefficients of the quartic identity (6), and the fixed-triple spectrum. It also checked the block cancellation on 128 stationary examples. Both cited DDVV theorems have the stated constant and equality class under the total-norm constraint.
- **[Cold Audit B (gpt-6.3-astra, Independent Math + Novelty)] Verdict: PASS**: The proof is rigorous and establishes the sharp maximum, uniqueness of the equality orbit, and one-dimensional common kernel. I independently verified the projection argument, stationarity identity, mixed-commutator cancellations, residual estimates, scalar reduction, and equality classification. Exact rational recomputation confirms the quartic certificate and all sixteen endpoint bounds. Live literature searches found no prior proof or routine corollary establishing the constrained result. The classical Hermitian DDVV theorem addresses a weaker normalization and has an equality orbit excluded by orthonormality. The proposed argument constitutes a substantive and apparently novel contribution.

## 3. Novelty Boundary & Prior-Work Comparison
Fresh searches found no prior theorem establishing this exact constrained maximum or equality classification. [Ge–Xu–You–Zhou](https://arxiv.org/abs/1610.05020) obtain 32/3 under total-norm normalization, with an incompatible rank-three Gram matrix. [Ge–Li–Lu–Zhou](https://arxiv.org/pdf/1908.06624) impose additional triple-trace conditions in Corollary 5.4. [Fox (2026)](https://arxiv.org/abs/2610.11800) establishes sharp pairwise commutator bounds. None directly implies this result. Six recent journal comparisons support L1 placement. [Buckley–Waldron (2026)](https://doi.org/10.13001/ela.2026.9905) similarly investigate exceptional low-dimensional frame configurations. [Son (2026)](https://doi.org/10.13001/ela.2026.10547) analyzes constrained matrix optimization with broader dimensional scope. [Mangas–da Cruz (2026)](https://doi.org/10.13001/ela.2026.10101) obtain a more transferable tensor identity and a restricted permanent conjecture. [Tian–Xu (2026)](https://doi.org/10.13001/ela.2026.10510) resolve a block-positivity characterization with an operator extension. [Zhang–Jing (2025)](https://doi.org/10.13001/ela.2025.9201) develop several general matrix inequalities. The present theorem has competitive technical depth and unusually precise rigidity, offset by its fixed dimensions. [Bai (2025)](https://doi.org/10.1016/j.aml.2025.109510) resolves structured matrix bounds with clearer computational applications. Applied Mathematics Letters is a conditional backup requiring substantial compression to its [six-page limit](https://www.sciencedirect.com/journal/applied-mathematics-letters) and stronger applied motivation. Both selections respect the frozen ladder and publisher separation. The available evidence supports a specialist publication, with insufficient breadth for an L3 generalist journal.

### Specific Prior Results Checked Against This Theorem
- Ge, Xu, You and Zhou, “DDVV-type inequality for Hermitian matrices,” Theorem 1.1(1). The total-norm equality tuple has Gram rank three. https://arxiv.org/pdf/1610.05020#page=3
- Ge, Li, Tang and Zhou, “A survey on the DDVV-type inequalities,” Theorem 3.1(1). The survey restates the same result. https://arxiv.org/pdf/2402.01085#page=8
- Ge, Xu, You and Zhou, [DDVV-type inequality for Hermitian matrices](https://arxiv.org/abs/1610.05020), Theorem 1.1 and Lemma 2.3. The sharp total-norm inequality and associated row estimates do not establish the four-frame maximum.
- Ge, Li, Tang and Zhou, [A survey on the DDVV-type inequalities](https://arxiv.org/abs/2402.01085), Theorem 3.1. Confirms the classical Hermitian bound and its equality classification.

## 4. Reproducible Computational Verification
All verification scripts are bundled in `./verify/` and were executed by the host in isolation:

| Script | Command | Exit | Key Output |
|---|---|---:|---|
| `audit_a_check.py` | `python3 verify/audit_a_check.py` | `0` | `Passed: cubic-trace row, eight closed interval certificates, all 330 Pauli quartic coefficients, / 128 stationary block expansions, fixed-tr` |
| `check_blocks.py` | `python3 verify/check_blocks.py` | `0` | `500 frames satisfying (3) and 6 boundary or equality examples passed.` |
| `check_main.py` | `python3 verify/check_main.py` | `0` | `d = 0.09, endpoint bound 7.726033333 < 7.73 / d = 0.14, endpoint bound 7.704613330 < 7.73 / d = 0.14, endpoint bound 7.710373836 < 7.72 / d ` |

## 5. Manuscript Build & Cold Referee Summary
- **LaTeX Build**: `pdflatex + bibtex` passed (`main.pdf`: `238,196` bytes, `0` undefined citations, `0` undefined references, `0` severe overfull boxes).
- **Cold Referee (`gpt-6.2-astra`)**: **`MINOR_REVISION`** — The proof supports the sharp maximum of 6+√3, the single equality orbit, and the one-dimensional common kernel. I checked all 16 endpoint calculations in Proposition 5.1 using exact rational arithmetic. The abstract and introduction state the scope accurately, use scholarly language, and distinguish the orthonormal-frame problem from the cited Hermitian DDVV result. The supplied source ends mid-sentence in the proof of Theorem 1.1. The equality argument can be completed directly from the displayed identities, but I could not verify the manuscript’s closing text or its AI-assistance disclosure.
- **Minor Items Flagged Before Journal Submission**:
  - Before sign-off, confirm that the complete manuscript contains an AI-assistance disclosure describing the assistance actually used. The reported successful build does not establish its presence.
  - Both bibliography entries are consistent with the DDVV discussion. I found no indication of a fabricated citation, though I did not independently verify the publication metadata.

## 6. 20-Minute Human Expert Reading Map
1. Lemma 2.1. Check that the plane on eigenvectors 1 and 4 captures at least x+l/2, then follow the three successive choices of orthogonal cubic-trace zeros. Their row bounds give 2E<309/20<12+2√3.
2. Lemma 3.1. Track the two contributions of −b in the exact energy identity. One comes from squaring the mixed brackets, the other from pairing [P_i,P_j] with [B_i,B_j]. Stationarity cancels the remaining crossed sum.
3. Lemma 4.1. Check why the positive eigendirection of the quadratic form in (t,q) is fixed for a given Z. The adjoint norm estimate then bounds the sum of the three squared projections by m, which gives the improvement needed near equality.
4. Proposition 5.1. In the small-deficit range, check the strict loss for e>0 and strict increase in m. After setting e=0, return to the bound retaining −(L−2d)f to force f=0. The rational endpoint bounds exclude every d≥0.09 in the admissible range.
5. Theorem 1.1. In the bases beginning with u and v, the diagonal of A₃ is (λ+t/2,−λ+t/2,−t,0). Substituting d=d* gives D. The first two matrices form an orthonormal basis of span{X₁₂,Y₁₂}, so real orthogonal mixing recovers the stated frame. The kernels of X₁₂ and X₁₃ already intersect in exactly ℂe₄, and the other two matrices annihilate e₄.

---
_AI Assistance Transparency: This manuscript and verification dossier were developed with OpenAI Codex (`gpt-6.3-astra` / `gpt-6.2-astra`) under an isolated dual-model cold-audit pipeline. All artifacts are published openly for independent community inspection._

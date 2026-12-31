# Verification & Adversarial Audit Dossier
## `inexact-gradient-two-cycle-rigidity`

> **Verification Status**: Automated Dual-Model Cold Audit (`gpt-6.2-astra` + `gpt-6.3-astra`) + Host LaTeX Build + Cold Referee (`ACCEPT`) — **Pending Final Human Mathematician Sign-Off**.
> **Target Calibration**: **L3 (Numerische Mathematik)** · Backup: **L3 (SIAM Journal on Numerical Analysis)** · Desk-Reject Risk: `HIGH`

---

## 1. Main Theorem & Scope Integrity
- **Scope Narrowed from Motivating Problem**: `NO`
- **Proved Theorem**: For every admissible fixed pair (h, δ), there exist dimension-independent constants m and C such that (N−m)D ≤ M_N ≤ ND+1/2 for every N ≥ 1. Every normalized trajectory with initial gap at most ND+K satisfies Σ||g_{k+2}−g_k||² ≤ C(1+K). Both conclusions hold throughout the admissible stepsize range, including the oscillatory regime.
- **Explicitly Remaining Open**: None. Both assertions of the original problem are proved.
- **Scope Audit Note**: The final theorem preserves every original hypothesis and strengthens rigidity to the entire admissible stepsize range. The proof correctly handles the unnormalized initial gradient and dimension-independent constants. No substantive proof gap was detected. The rigidity estimate controls cumulative squared two-step differences, without establishing uniform proximity to a single fixed two-cycle. The manuscript appropriately distinguishes its fixed-step result from the remaining moving-threshold conjectures.

## 2. Adversarial Stress-Test Record (What Tried to Break This Proof)
### Caught & Resolved During Pipeline Review
- `2026-12-29T14:25:03Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T14:27:14Z` — `audit_a_done` flagged **`REVISE`** (next stage: `AUDIT`)
- `2026-12-29T14:28:15Z` — `audit_b_done` flagged **`REVISE`** (next stage: `PROVE`)
- `2026-12-29T14:33:12Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T14:37:08Z` — `audit_a_done` flagged **`REVISE`** (next stage: `PARKED`)
- `2026-12-31T06:33:36Z` — `prove` R2 returned **`PROVED`** -> `AUDIT`
- `2026-12-31T06:44:13Z` — `audit_a_done` flagged **`REVISE`** (next stage: `AUDIT`)
- `2026-12-31T07:08:43Z` — `prove` R2 returned **`PROVED`** -> `AUDIT`

### Independent Cold-Review Clearances
- **[Cold Audit A (gpt-6.2-astra, Adversarial + Code)] Verdict: PASS**: The proof establishes both bounds for every fixed admissible pair. The prefix minimum absorbs the negative endpoint term even when the initial gradient norm is below one. Three-point interpolation controls the two-step variation when β vanishes, including at the regime boundary. All constants are independent of dimension and horizon. The new verify/audit_a_check.py passed exact checks on 19 parameter pairs, 132 trajectories, and 2,010 endpoint tests. The existing trajectory checks and all 35 previously skipped interpolation SDPs also passed.
- **[Cold Audit B (gpt-6.3-astra, Independent Math + Novelty)] Verdict: PASS**: The proof is mathematically sound. The scalar minimization, attaining construction, interpolation inequalities, one-step identity, initial-gradient absorption, and two-step telescoping estimate all check out. The argument handles N=1, N<m, the regime boundary β=0, and the absence of normalization at g₀. All denominators are positive under the stated strict hypotheses, and the constants depend only on h and δ. The unrestricted fixed-step asymptotic resolves the corresponding part of Evidence Press Conjecture 7. The quantitative rigidity estimate for every near-extremal trajectory is a distinct, nontrivial contribution. Live literature searches found no prior proof of the complete result.

## 3. Novelty Boundary & Prior-Work Comparison
Fresh searches found no prior proof of the complete theorem. [Vernimmen–Glineur](https://arxiv.org/abs/2506.17145) establish the small-step exact rate, and [Zhao](https://arxiv.org/abs/2610.00156) resolves the intermediate one-step problem. The [Evidence Press manuscript](https://evidencepress.org/releases/relatively-inexact-gradient-descent-exact-worst-case/) already contains the alternating construction, finite-horizon characterization and conditional asymptotics. The present proof removes its parameter restrictions and establishes the fixed-step portion of Conjecture 7. [Fakhry, Appendix B.1](https://hexagonmath.org/pdf/2612.07570v1#page=12) anticipates the certificate at two selected error levels. Universal near-extremizer rigidity is the strongest independent contribution. Five published venue benchmarks were independently retrieved. In Numerische Mathematik, [Boţ–Nguyen–Zong (2026)](https://doi.org/10.1007/s00211-026-01564-0) develop a broader accelerated splitting theory, [Alimisis et al. (2026)](https://doi.org/10.1007/s00211-026-01525-7) obtain a comparable geometric convergence improvement for inverse iteration, and [Shao–Chen (2025)](https://doi.org/10.1007/s00211-025-01451-0) provide a substantially broader preconditioning framework with sharp acceleration. In SIAM Journal on Numerical Analysis, [Garner–Lerman–Zhang (2026)](https://doi.org/10.1137/24M1643591) establish convergence-factor improvements for Anderson acceleration with nonlinear extensions, while [Ding–Guerra–Li–Tadmor (2024)](https://doi.org/10.1137/24M1657808) introduce an optimizer with mean-field analysis and computational validation. The present paper is comparatively narrow but unusually concise and analytically sharp. Its natural strength is L2, potentially borderline L3. Both recommended L3 journals are ambitious because every suitable lower-tier optimization or numerical-analysis venue on the supplied ladder is saturated. Neither is a safe fallback.

### Specific Prior Results Checked Against This Theorem
- The Evidence Press manuscript gives the same alternating construction in Proposition 3 and the bounded additive error under parameter restrictions in Theorem 5. Conjecture 7 explicitly leaves the full oscillatory fixed-step limit open. The audited proof resolves that part and proves quantitative rigidity. https://doi.org/10.5281/zenodo.25459820
- Vernimmen and Glineur, Theorems 3.1–3.2, give the exact small-step value through matching bounds and a Huber trajectory. https://arxiv.org/pdf/2506.17145#page=31
- Zhao gives the quadratic-plus-Huber extremizer and square certificate for the intermediate one-step problem. https://arxiv.org/abs/2610.00156
- Fakhry, Appendix B.1, gives matching one-step weights at the two selected parameter pairs identified in the proof note. https://hexagonmath.org/pdf/2612.07570#page=12
- [Vernimmen and Glineur, Theorems 3.1–3.2](https://arxiv.org/abs/2506.17145) establish the exact short-step case and multistep bounds.
- [Zhao, A Two-Dimensional Extremizer for Relatively Inexact Gradient Descent](https://arxiv.org/abs/2610.00156) establishes the intermediate one-step extremizer and a square certificate.
- [Evidence Press, Relatively inexact gradient descent, Proposition 3, Theorem 5 and Conjecture 7](https://evidencepress.org/releases/relatively-inexact-gradient-descent-exact-worst-case/) gives the alternating construction and conditional asymptotics, explicitly leaving the unrestricted fixed-step limit conjectural.
- [Fakhry, Appendix B.1](https://hexagonmath.org/pdf/2612.07570#page=12) gives closely related one-step weights and alternating examples at two selected error levels and stepsizes.

## 4. Reproducible Computational Verification
All verification scripts are bundled in `./verify/` and were executed by the host in isolation:

| Script | Command | Exit | Key Output |
|---|---|---:|---|
| `audit_a_check.py` | `python3 verify/audit_a_check.py` | `0` | `Exact scalar and attaining-path checks passed for 19 parameter pairs. / Exact triangle trajectories passed: 132 (2 stationary hits, 3 subuni` |
| `check_main.py` | `python3 verify/check_main.py` | `0` | `Exact one-step coefficients passed for 5 parameter triples / Trajectory checks passed: 484 total, 393 with N < m and 91 with N >= m` |

## 5. Manuscript Build & Cold Referee Summary
- **LaTeX Build**: `pdflatex + bibtex` passed (`main.pdf`: `262,947` bytes, `0` undefined citations, `0` undefined references, `0` severe overfull boxes).
- **Cold Referee (`gpt-6.2-astra`)**: **`ACCEPT`** — Theorem 1.1 proves both requested conclusions. The prefix estimate handles the unnormalized initial gradient, and the three-iterate interpolation argument proves the rigidity bound even where the one-step difference penalty vanishes. The constants are independent of dimension and horizon. Corollary 5.2 also justifies the claimed limiting cosine. The abstract and introduction describe the local nature of the rigidity accurately and use appropriate scholarly language.
- **Minor Items Flagged Before Journal Submission**:
  - The bibliography and prior-work comparisons are internally consistent. I could not independently verify the external records for the Evidence Press, Fakhry, and Zhao manuscripts. Before sign-off, confirm their identifiers and check the wording of Evidence Press Conjecture 7, since the abstract’s conjecture claim depends on its fixed-step assertion.

## 6. 20-Minute Human Expert Reading Map
1. Lemma 2.1 and Proposition 2.2. Check that the scalar square vanishes at the unique feasible u_* and that βu_*=0, including at the transition. The constructed trajectory then has unit gradient norms, cost D per step, and terminal gap 1/2.
2. Lemma 3.2. Track the endpoint sign when passing from F to f using 4⟨z_k,w_k⟩=n_k−n_{k+1}. The coefficient is −A on this difference, and every term in R_k remains nonnegative when β=0.
3. Lemmas 4.1 and 4.2. Choosing the smallest n_j among the first m terms gives A n_j≤(ρ/2)∑_{k<m}n_k. This controls n_0 without assuming n_0≥1 and allows the remainder budget to include step zero.
4. Lemma 5.1 and Theorem 1.1. Check the direction of interpolation across the two endpoints. It yields 0≤2c_k+⟨g_k−g_{k+2},d_{k+1}⟩. The resulting difference of squared gradient averages telescopes with the sign needed to discard the final term.
5. Corollary 5.2. For the normalized gradients, verify b_k²−δ²=(r²−t²)(1−2u_*−⟨p_k,p_{k+1}⟩)/2. The bound b_k≤r converts control of b_k−δ into the stated squared cosine bound.

---
_AI Assistance Transparency: This manuscript and verification dossier were developed with OpenAI Codex (`gpt-6.3-astra` / `gpt-6.2-astra`) under an isolated dual-model cold-audit pipeline. All artifacts are published openly for independent community inspection._

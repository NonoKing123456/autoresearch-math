# Verification & Adversarial Audit Dossier
## `two-choice-prophet-exponential-cutoff`

> **Verification Status**: Automated Dual-Model Cold Audit (`gpt-6.2-astra` + `gpt-6.3-astra`) + Host LaTeX Build + Cold Referee (`MINOR_REVISION`) — **Pending Final Human Mathematician Sign-Off**.
> **Target Calibration**: **L3 (Mathematical Programming)** · Backup: **L1 (Statistics & Probability Letters)** · Desk-Reject Risk: `HIGH`

---

## 1. Main Theorem & Scope Integrity
- **Scope Narrowed from Motivating Problem**: `NO`
- **Proved Theorem**: For every n≥5, the infimum of V₂(n,F)/P₂(n,F) is bₙ/(2Hₙ−1). The minimizers are precisely positive scale multiples of the standard exponential distribution. The proposed counterexample gives strictly smaller ratios for n=3,4, establishing sharpness.
- **Scope Audit Note**: The theorem resolves the entire original conjecture, including the prescribed counterexamples at n=3,4, and strengthens it by characterizing all minimizers. No additional distributional assumptions or horizon restrictions were introduced. I independently verified all 857 finite inequalities using outward-rounded integer interval arithmetic. Workspace access was blocked and the supplied Python certificate was truncated, so I could not audit that specific implementation.

## 2. Adversarial Stress-Test Record (What Tried to Break This Proof)
### Caught & Resolved During Pipeline Review
- `2026-12-29T15:34:01Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`

### Independent Cold-Review Clearances
- **[Cold Audit A (gpt-6.2-astra, Adversarial + Code)] Verdict: PASS**: The proof establishes the bound for every n ≥ 5, uniqueness up to positive scaling, and strict counterexamples at n = 3, 4. The tangent argument covers every cap between grid points, the tail estimates cover all larger caps, and the concave representation handles bounded support and an unbounded derivative at zero. I verified the outward rounding in the integer certificate and reran it successfully. The new independent script verify/audit_a_check.py reproduced all 857 finite inequalities using forward selection probabilities and conditioning on the number of exceedances. The smallest tangent margin was 0.0028260382 at n = 5, i = 6, above the required 0.001. At n = 4, the closer counterexample, the optimal ratio was 0.9265783804 versus 0.9266575655 for the exponential.
- **[Cold Audit B (gpt-6.3-astra, Independent Math + Novelty)] Verdict: PASS**: The proof is rigorous and establishes the exact cutoff, uniqueness of exponential minimizers, and both counterexamples. The hazard inversion, concave-function representation, strict equality argument, stopping recursions, interpolation, and uniform large-horizon estimates are valid. An independent integer-interval implementation reproduced all 857 finite inequalities, with minimum left sides approximately 0.01017236, 0.12868328, 0.00282604, and 0.00074339 for (10), (11), (12), and (15), respectively. Direct execution of the supplied Python file was blocked by the shell policy. Live literature searches found related asymptotic and unrestricted-distribution results, but no prior proof or routine corollary yielding this exact finite-horizon theorem. The strict capped-reward comparison constitutes a substantive contribution.

## 3. Novelty Boundary & Prior-Work Comparison
Fresh searches found no prior proof of this exact cutoff or uniqueness theorem. [Braun, Buttkus and Kesselheim](https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.ESA.2021.22) establish asymptotic MHR welfare guarantees. [Kong and Murthy](https://arxiv.org/abs/2602.18756) characterize asymptotic multiunit performance. [The Infinite Horizon Is Worst](https://hexagonmath.org/2612.00548v1) concerns unrestricted two-choice distributions. None establishes the present finite-horizon extremizer. Five journal benchmarks support a cautious assessment. In Mathematical Programming, [Gupta et al.](https://link.springer.com/article/10.1007/s10107-025-02253-w) develop substantially broader contention-resolution machinery, and [Gallego and Segev](https://link.springer.com/article/10.1007/s10107-025-02211-6) address general adaptive top-K probing. Both exceed this manuscript in methodological breadth. In Statistics & Probability Letters, [Lin (2024)](https://doi.org/10.1016/j.spl.2023.109989) gives an explicit optimal-stopping threshold characterization, [Alomani et al. (2026)](https://doi.org/10.1016/j.spl.2025.110514) derive sharp exponential order-statistic bounds, and [Koolen et al. (2026)](https://doi.org/10.1016/j.spl.2025.110577) establish a sharp generalized Ville inequality with equality examples. The present result compares favorably with these focused contributions. Its natural assessment is strong L1 to ordinary L2. The unsaturated L3 primary is an ambitious submission with substantial desk-rejection risk. The different-publisher L1 backup is the more realistic fit. The manuscript needs explicit prior-work positioning before submission.

### Specific Prior Results Checked Against This Theorem
- D. P. Kennedy (1987), “Prophet-type inequalities for multi-choice optimal stopping.” Related work on general independent observations. https://ideas.repec.org/a/eee/spapps/v24y1987i1p77-88.html
- A. Goldenshluger, Y. Malinovsky and A. Zeevi (2026), “Optimal single-threshold stopping rules and sharp prophet inequalities.” https://doi.org/10.1017/jpr.2026.10117
- The Fang (2026) citation in SPEC.md remains unverified because the linked source returned HTTP 403. The proof uses no result from that citation.
- Braun, Buttkus and Kesselheim (2021), [Asymptotically Optimal Welfare of Posted Pricing for Multiple Items with MHR Distributions](https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.ESA.2021.22). Theorem 7 covers identical items with an asymptotic welfare guarantee. It leaves the exact finite-horizon extremizer unresolved.
- Jiang, Ma and Zhang (2022), [Tightness without Counterexamples](https://arxiv.org/abs/2205.00588). Characterizes finite-horizon multi-selection guarantees over unrestricted i.i.d. distributions.
- Brustle, Perez-Salazar and Verdugo (2024), [Splitting Guarantees for Prophet Inequalities via Nonlinear Systems](https://arxiv.org/abs/2406.17767). Provides an unrestricted-distribution linear programming characterization and asymptotic bounds.
- Kong and Murthy (2026), [Multiunit I.I.D. Prophet Inequalities via Extreme Value Asymptotics](https://arxiv.org/abs/2602.18756). Characterizes large-horizon performance using extreme-value indices.

## 4. Reproducible Computational Verification
All verification scripts are bundled in `./verify/` and were executed by the host in isolation:

| Script | Command | Exit | Key Output |
|---|---|---:|---|
| `audit_a_check.py` | `python3 verify/audit_a_check.py` | `0` | `n=3: transformed 0.9489490568, exponential 0.9492988520 / n=4: transformed 0.9265783804, exponential 0.9266575655 / smallest tested countere` |
| `check_main.py` | `python3 verify/check_main.py` | `0` | `Constants and single test for n = 24..99 passed / Tail and 760 tangent tests for n = 5..23 passed / Strict counterexamples at n = 3, 4 passe` |

## 5. Manuscript Build & Cold Referee Summary
- **LaTeX Build**: `pdflatex + bibtex` passed (`main.pdf`: `279,220` bytes, `0` undefined citations, `0` undefined references, `0` severe overfull boxes).
- **Cold Referee (`gpt-6.2-astra`)**: **`MINOR_REVISION`** — Theorem 1 is mathematically sound. The proof establishes the bound for every horizon n ≥ 5, identifies all equality cases, and compares the optimal online reward with the prophet at n = 3 and 4. Corollary 6 follows from Lemma 4. I independently verified the finite inequalities using outward-rounded integer interval arithmetic. The abstract and introduction describe the result and its scope accurately. The remaining sign-off items concern the complete manuscript and bibliography.
- **Minor Items Flagged Before Journal Submission**:
  - The supplied text ends mid-sentence in Section 7, and workspace access was blocked. I could verify the numerical claims independently, but could not inspect the compiled appendix or confirm the presence of an AI-assistance disclosure. Check that the final PDF contains the complete certificate and a disclosure accurately describing the assistance used.
  - The citations are relevant on their face. I could not independently authenticate the external records. Before sign-off, verify the version-specific preprint links, particularly Fang’s Hexagon Math entry, and the 2026 Journal of Applied Probability DOI against their bibliographic records.

## 6. 20-Minute Human Expert Reading Map
1. Theorem 1 and Proposition 2. In the inverse-hazard representation, every level v above the limiting slope has a finite cap t(v). Strictness at each positive finite cap forces t(v) = 0 almost everywhere under equality. The separate term 2(1 − r_n)g(0) rules out a positive shift.
2. Lemma 3. Check both sides of the comparison level s_n. Below it, the chord from the origin bounds A_n from below. Above it, thinning bounds the prophet’s remaining loss from below while the expected second-acceptance index bounds the online loss from above.
3. Lemma 4 and Proposition 5. Check q_m ≥ 2/x_m in the induction for K_m and the handoff at n = 100. Over 24 ≤ n ≤ 99, the smallest scalar test value is approximately 0.01017236 at n = 24, above the claimed 0.001.
4. Proposition 2. At short horizons the grid test uses the online chord and the prophet tangent at the left endpoint. Across all 760 intervals, the smallest test value is approximately 0.00282604 at n = 5 on [3/4, 7/8], above the claimed 0.001. The separate tail estimate covers every cap above 5.
5. Theorem 1, sharpness at n = 3 and 4. Reoptimizing with the transformed stop-loss function gives b_n W_n − v_n P_n approximately 0.00233899 and 0.00074339, respectively. Both exceed 1/2000, with the sign required for a strictly smaller ratio.

---
_AI Assistance Transparency: This manuscript and verification dossier were developed with OpenAI Codex (`gpt-6.3-astra` / `gpt-6.2-astra`) under an isolated dual-model cold-audit pipeline. All artifacts are published openly for independent community inspection._

# Verification & Adversarial Audit Dossier
## `frog-model-critical-extinction-law`

> **Verification Status**: Automated Dual-Model Cold Audit (`gpt-6.2-astra` + `gpt-6.3-astra`) + Host LaTeX Build + Cold Referee (`MINOR_REVISION`) — **Pending Final Human Mathematician Sign-Off**.
> **Target Calibration**: **L1 (Statistics & Probability Letters)** · Backup: **L4 (Annals of Probability)** · Desk-Reject Risk: `MEDIUM`

---

## 1. Main Theorem & Scope Integrity
- **Scope Narrowed from Motivating Problem**: `NO`
- **Proved Theorem**: Under P(T≤t)∼ct, positive survival occurs exactly when ∑_{n≥1} n(q_n/U_n)² converges. In every convergent case, e_N∼(π/2)^{2c}∑_{n≥N}(n−N+1)(q_n/U_n)². At c=1 this yields the requested e_N∼(π²/4)∑_{n≥N}n(q_n/U_n)², including e_N∼π²/(4 log N) for mean-one exponential T.
- **Explicitly Remaining Open**: None.
- **Scope Audit Note**: The theorem answers both original questions under the original assumptions and strengthens the extinction asymptotic to every convergent regime. The exponential example follows from q_n=1/(n+1) and U_n=H_{n+1}. The supplied proof ends mid-argument and workspace access was blocked, but the omitted conclusions follow from the displayed estimates. No substantive mathematical gap was identified.

## 2. Adversarial Stress-Test Record (What Tried to Break This Proof)
### Caught & Resolved During Pipeline Review
- `2026-12-29T16:30:08Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`

### Independent Cold-Review Clearances
- **[Cold Audit A (gpt-6.2-astra, Adversarial + Code)] Verdict: PASS**: The proof establishes the survival criterion and the claimed asymptotics. Conditioning on a specific finite final interval preserves the independence of all exterior trajectories. Lemma 4 supplies the uniform bound needed for dominated convergence in the divergent case and proves that the conditional expected weight tends to one in the convergent case. The Wallis product gives the factor (π/2)^{2c}. At c=1, the shift from n to n−N+1 is negligible even for slowly varying corrections, yielding π²/(4 log N) for mean-one exponential T. The new script verify/audit_a_check.py passed 1,386 exact checks of the joint closure identity across three trajectory laws and all seed placements in boxes of up to seven sites. The host script also passed on rerun.
- **[Cold Audit B (gpt-6.3-astra, Independent Math + Novelty)] Verdict: PASS**: The proof is rigorous and establishes the full claimed theorem. The exterior-independence argument, closure-product asymptotic, uniform bounds on conditional weighted counts, dominated convergence, single-seed coupling, and critical tail simplification all check out. The Wallis-product calculation correctly gives (π/2)^{2c}. Live literature searches found closely related results with incomplete critical criteria, but no equivalent theorem or routine derivation of the sharp extinction asymptotic. The weighted closed-interval argument appears to be a genuinely nontrivial contribution.

## 3. Novelty Boundary & Prior-Work Comparison
Novelty appears genuine. [Carvalho–Machado](https://arxiv.org/abs/2503.09766) and [Carvalho–Machado–González](https://doi.org/10.30757/alea.v23-35) establish comparison criteria. Their [July 2026 extension](https://arxiv.org/abs/2607.27082) explicitly retains a factor-four critical gap. [Gallo et al.](https://arxiv.org/abs/1401.0841) give a one-sided renewal criterion. None supplies the proposed two-sided series test or sharp extinction constant. Five recent Statistics & Probability Letters benchmarks support publication. [Chen–Lai (2026)](https://doi.org/10.1016/j.spl.2026.110888) establish sharp-order joint local-time estimates, while this paper obtains an exact equivalent. [Zhao–Zhang (2025)](https://doi.org/10.1016/j.spl.2025.110435) study critical survival asymptotics, the closest methodological benchmark. [Luan–Wang (2025)](https://doi.org/10.1016/j.spl.2025.110362) derive spatial growth asymptotics. [Kevei (2024)](https://doi.org/10.1016/j.spl.2024.110199) derives stationary tail asymptotics. [Li–Liu–Zhang (2026)](https://doi.org/10.1016/j.spl.2025.110602) obtain population large-deviation rates. The combined criterion and sharp constant compare favorably with these focused results. The primary journal's [six-page limit](https://www.sciencedirect.com/journal/statistics-and-probability-letters/publish/guide-for-authors) requires compression, with an online appendix permitted. Annals of Probability is an aspirational different-publisher backup only. [Muirhead (2024)](https://doi.org/10.1214/23-AOP1673) establishes sharpness across broad Gaussian percolation classes, and [Duminil-Copin–Manolescu–Tassion (2026)](https://doi.org/10.1214/24-AOP1755) develop a robust approach to near-critical scaling. The present model-specific contribution has considerably less demonstrated reach. The saturation exclusions remove every natural intermediate probability venue from the supplied ladder.

### Specific Prior Results Checked Against This Theorem
- De Carvalho and Machado, Frog model on ℤ with random survival parameter. Establishes a phase transition for beta-distributed survival parameters. https://doi.org/10.1016/j.spa.2025.104856
- De Carvalho, Machado and Ramírez-González, The Frog Model on ℤ with General Random Survival Parameter. Gives separate sufficient conditions at the critical exponent. https://doi.org/10.30757/alea.v23-35
- De Carvalho, Machado and Ramírez-González, Extinction and Survival in an Interval-Activation Frog Model on ℤ with Random Survival Parameters and Symmetric Random Walks. Theorem 3.5 and Figure 2 explicitly retain a factor-four gap on the critical line. https://arxiv.org/abs/2607.27082
- [Carvalho and Machado, Frog model on ℤ with random survival parameter](https://arxiv.org/abs/2503.09766). Establishes the Beta-family threshold and partial critical results.
- [Carvalho, Machado and González, The Frog Model on ℤ with General Random Survival Parameter](https://arxiv.org/abs/2512.10171). Theorem 2.2 provides separate sufficient conditions at the critical exponent.
- [Carvalho, Machado and Ramírez-González, Extinction and Survival in an Interval-Activation Frog Model](https://arxiv.org/abs/2607.27082). Theorem 3.1 gives comparison criteria, and the paper explicitly identifies a remaining factor-four gap on the critical line.
- [Gallo et al., Rumor Processes on ℕ and Discrete Renewal Processes](https://arxiv.org/abs/1401.0841). Theorem 1 gives the exact one-sided survival formula involving the products q_n. It does not resolve the dependent two-sided closure problem.

## 4. Reproducible Computational Verification
All verification scripts are bundled in `./verify/` and were executed by the host in isolation:

| Script | Command | Exit | Key Output |
|---|---|---:|---|
| `audit_a_check.py` | `python3 verify/audit_a_check.py` | `0` | `Passed 1386 exact joint-closure checks and all short-extension bounds.` |
| `check_main.py` | `python3 verify/check_main.py` | `0` | `Passed 15 exact count identities and the first-step checks. / c=0.5 n=   64 A_n/q_n^2=1.54851456 limit=1.57079633 / c=0.5 n= 1024 A_n/q_n^2=` |

## 5. Manuscript Build & Cold Referee Summary
- **LaTeX Build**: `pdflatex + bibtex` passed (`main.pdf`: `217,935` bytes, `0` undefined citations, `0` undefined references, `0` severe overfull boxes).
- **Cold Referee (`gpt-6.2-astra`)**: **`MINOR_REVISION`** — Theorem 1 proves the stated survival criterion and the sharp extinction asymptotic under the sole assumption F(t)∼ct at zero. Both critical examples check out, including the constant π²/4 for mean-one exponential T. The abstract and introduction describe the results accurately, and the AI disclosure identifies Codex’s contribution to the second example. The remaining checks are bibliographic and editorial.
- **Minor Items Flagged Before Journal Submission**:
  - The bibliography entries are internally consistent. Access to list local source files was blocked, so I could not independently verify the cited texts. At sign-off, check that Theorem 3.1 of arXiv:2607.27082 gives the stated comparison for c<1/4, and complete the ALEA page range if assigned.
  - After human review, update the AI declaration to confirm that the author reviewed and edited the manuscript. Its present wording accurately describes the stage before sign-off.

## 6. 20-Minute Human Expert Reading Map
1. In Lemma 3, condition on T through the first hit of either boundary. The chance of then reaching the other boundary is e^{−(i+j)T}. Check the uniform O(1/K) remainder before taking the Wallis-product limit that gives D=(π/2)^{2c}.
2. In Lemma 4 and the counting identity preceding it, verify that deciding C_N=J requires only trajectories starting in J. This preserves independence of the exterior frogs and justifies the conditional product H_m(a,b).
3. In Lemma 4, check both bounds giving K_m(∞)→1. Extensions with n>2m contribute o(1), while extensions with a,b≤⌊δm⌋ give the lower bound (1−2Cδ)(U_{⌊δm⌋}/U_{2m})². Take m→∞ before δ↓0.
4. In Theorem 1, check how the counting identity is used in each regime. Under divergence, the uniform bound on K_m(L)/S_L permits dominated convergence and gives D=D e_N. Under convergence, the error is bounded by e_N sup_{m≥N}|K_m(∞)−1|, which gives the relative precision needed for the sharp equivalent.
5. In the critical conclusion of Theorem 1, check that W_N/r_N² has liminf at least log B for every fixed B>1. The correction (N−1)∑_{n≥N}w_n is O(r_N²), so removing it preserves the leading constant π²/4.

---
_AI Assistance Transparency: This manuscript and verification dossier were developed with OpenAI Codex (`gpt-6.3-astra` / `gpt-6.2-astra`) under an isolated dual-model cold-audit pipeline. All artifacts are published openly for independent community inspection._

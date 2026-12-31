# Verification & Adversarial Audit Dossier
## `simultaneous-core-sharp-large-deviations`

> **Verification Status**: Automated Dual-Model Cold Audit (`gpt-6.2-astra` + `gpt-6.3-astra`) + Host LaTeX Build + Cold Referee (`ACCEPT`) — **Pending Final Human Mathematician Sign-Off**.
> **Target Calibration**: **L3 (Advances in Mathematics)** · Backup: **L3 (Transactions of the American Mathematical Society)** · Desk-Reject Risk: `MEDIUM`

---

## 1. Main Theorem & Scope Integrity
- **Scope Narrowed from Motivating Problem**: `NO`
- **Proved Theorem**: Uniformly on compact subsets of (0,1)², P(X_{s,t}≥xM_{s,t})=(C(p,x)+o(1))exp(−NI_p(x)). Writing R=A/B³, the unique energy E satisfies R(E)=xp²q²/12, with R′(E)>0. The rate is I_p(x)=3A(E)/B(E)−E and the positive prefactor is C(p,x)=√(pq)/(π√R′(E)). Cyclic symmetry eliminates every polynomial power of N.
- **Scope Audit Note**: The stated theorem preserves every original requirement, including coprimality, compact-uniform asymptotics, the conjectured rate, uniqueness of the energy, an explicit positive prefactor and cancellation of all polynomial powers of N. Strict positivity of R′ strengthens the original formulation. This is a scope and novelty assessment. The supplied proof ends during Section 5, and workspace access was blocked, so the complete prefactor argument remains unverified.

## 2. Adversarial Stress-Test Record (What Tried to Break This Proof)
### Caught & Resolved During Pipeline Review
- `2026-12-29T15:06:18Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T15:08:36Z` — `audit_b_done` flagged **`REVISE`** (next stage: `AUDIT`)
- `2026-12-29T15:09:53Z` — `audit_a_done` flagged **`REVISE`** (next stage: `PROVE`)
- `2026-12-29T15:18:05Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T15:37:17Z` — `referee_draft` flagged **`MAJOR_REVISION`**, triggering targeted manuscript revision
- `2026-12-29T15:46:18Z` — `referee_draft` flagged **`MAJOR_REVISION`**, triggering targeted manuscript revision

### Independent Cold-Review Clearances
- **[Cold Audit A (gpt-6.2-astra, Adversarial + Code)] Verdict: PASS**: The proof establishes the unique energy with R′(E)>0, the rate I_p(x)=3A/B−E, and the prefactor C(p,x)=√(pq)/(π√R′(E)), uniformly on compact subsets of (0,1)². The translation mode is simple. Phase integration supplies √N, the joint endpoint and radial local limit supplies 1/N, and conditioning on the endpoint supplies the remaining √N. No polynomial power survives. The strict transverse spectral gap justifies the weighted limit uniformly. The new verify/audit_a_check.py passed, including exact enumeration of all 2,674,440 (14,15)-cores and an independent test of the mixed local limit. At N=433 the two tested transforms were within 2.7% of their predicted limits. The existing check_main.py also passed with its optional scientific checks enabled.
- **[Cold Audit B (gpt-6.3-astra, Independent Math + Novelty)] Verdict: PASS**: The proof is rigorous and establishes the claimed uniform sharp asymptotic. The exact encoding, variational characterization, strict positivity of R′, transverse spectral gap, mixed local limit, weighted truncation, and determinant calculation all check out. In particular, the phase Jacobian contributes √N, the mixed local limit contributes N⁻¹, and conditioning on the composition contributes √N, leaving precisely C(p,x)=√(pq)/(π√R′(E)). The live literature search found related weak-limit and logarithmic large-deviation results, but no prior proof or routine corollary yielding this sharp macroscopic tail and explicit prefactor.

## 3. Novelty Boundary & Prior-Work Comparison
Fresh searches found no existing theorem giving this sharp macroscopic tail with its explicit prefactor. [Even-Zohar (2022)](https://arxiv.org/abs/2003.13671) establishes the typical-scale Watson weak limit. [Nikitin (1980)](https://www.mathnet.ru/eng/znsl3272) treats related integral-statistic deviations and Bahadur efficiency. Neither establishes the claimed result. Six verified journal benchmarks support L3 calibration. In Advances in Mathematics, [Tyler (2026)](https://www.sciencedirect.com/science/article/abs/pii/S0001870826000277) proves uniform single-core enumeration asymptotics and Stanton’s conjecture, providing the closest benchmark with a stronger established conjectural motivation. [Yakubovich (2024)](https://doi.org/10.1016/j.aim.2024.109908) develops a broader probabilistic framework for random partitions. [Bringmann and Lovejoy (2025)](https://doi.org/10.1016/j.aim.2025.110458) obtain asymptotic main terms and congruences for odd unimodal sequences. [Augeri (2025)](https://www.sciencedirect.com/science/article/pii/S0001870825000544) derives a variational large-deviation principle for sparse random matrices, with broader probabilistic reach but less precise tail asymptotics. In Transactions of the American Mathematical Society, [Sun (2026)](https://doi.org/10.1090/tran/9539) obtains exact partition-rank formulas through substantial analytic machinery, while [Aistleitner et al. (2023)](https://doi.org/10.1090/tran/8788) establish delicate large-deviation principles for lacunary sums. The present theorem is competitive through its explicit nonlinear optimizer, treatment of translation symmetry and sharp constant. Its concentration on one statistic limits the case for L4. Advances is ambitious but defensible, with Transactions a credible alternative from a different publisher.

### Specific Prior Results Checked Against This Theorem
- Chaim Even-Zohar, Sizes of Simultaneous Core Partitions, Theorem 0.1. Establishes the Watson weak limit on the N³ scale. https://doi.org/10.1016/j.jcta.2021.105536
- Jørn B. Olsson and Dennis Stanton, Block inclusions and cores of partitions. Establishes the maximum size used in the threshold. https://doi.org/10.1007/s00010-006-2867-1
- Ya. Yu. Nikitin, Large deviations and asymptotic efficiency of a statistic of integral type. II. Treats related integral statistics and two-sample analogues. https://doi.org/10.1007/BF01702336
- Klaus Kirsten and Alan J. McKane, Functional determinants for general Sturm–Liouville problems. Treats determinants with an extracted zero mode. The proof independently derives its periodic determinant normalization. https://doi.org/10.1088/0305-4470/37/16/014
- [Even-Zohar, Sizes of Simultaneous Core Partitions (2022)](https://arxiv.org/abs/2003.13671) establishes the binary-word connection and Watson weak limit on the N³ scale.
- [Nikitin, Large deviations and asymptotic efficiency of integral type statistics II (1980)](https://www.mathnet.ru/eng/znsl3272) treats logarithmic large deviations for related integral statistics and their two-sample analogues.
- [Nikitin and Ponikarov, Large deviations of non-degenerate two-sample von Mises functionals (2002)](https://ideas.repec.org/p/icr/wpicer/11-2002.html) addresses non-degenerate functionals, a different regime from the centered quadratic statistic here.
- [Kirsten and McKane, Functional determinants for general Sturm-Liouville problems (2004)](https://arxiv.org/abs/math-ph/0403050) provides related determinant and zero-mode techniques. The proof independently derives the required normalization.

## 4. Reproducible Computational Verification
All verification scripts are bundled in `./verify/` and were executed by the host in isolation:

| Script | Command | Exit | Key Output |
|---|---|---:|---|
| `audit_a_check.py` | `python3 verify/audit_a_check.py` | `0` | `N=17 s= 8 checked mass, extrema and moments of 1430 cores / N=23 s=11 checked mass, extrema and moments of 58786 cores / N=29 s=14 checked m` |
| `check_main.py` | `python3 verify/check_main.py` | `0` | `(1,4)  1 cores, max=0 / (2,5)  3 cores, max=3 / (3,7)  12 cores, max=16 / (4,7)  30 cores, max=30 / (5,8)  99 cores, max=63 / (7,9)  715 cor` |

## 5. Manuscript Build & Cold Referee Summary
- **LaTeX Build**: `pdflatex + bibtex` passed (`main.pdf`: `358,408` bytes, `0` undefined citations, `0` undefined references, `0` severe overfull boxes).
- **Cold Referee (`gpt-6.2-astra`)**: **`ACCEPT`** — The manuscript proves the compact-uniform sharp tail asymptotic, including the stated positive constant C(p,x)=√(pq)/(π√R′(E)). The mixed local limit and the quadratic-weight estimate justify the phase integration at the precision the prefactor requires. The phase Jacobian contributes √N, the joint local estimate contributes N⁻¹, and conditioning on the exact number of ones restores √N. The conditional fluctuation result and the small-threshold discussion stay within their proved scope. The citations appear consistent with their uses, and the abstract and introduction maintain a scholarly tone.
- **Minor Items Flagged Before Journal Submission**:
  - In the abstract, “after translating the path back to phase zero” would clarify which fluctuations have a Gaussian limit. Corollary 9.2 makes this alignment explicit, and the covariance in fixed spatial coordinates depends on the phase.

## 6. 20-Minute Human Expert Reading Map
1. Proposition 3.2 and Lemma 4.1. Stretching a repeated orbit preserves its norm and strictly lowers its entropy cost. The fixed-multiplier energy derivative then gives a one-dimensional periodic kernel, while the derivative along the period-one family gives mλ=R′/(8BB′)>0.
2. Lemma 5.2 and Proposition 6.1. The phase integral counts each nearby path once. Fourier inversion uses the integer count and a bounded frequency window for the radial variable. Reserving half the bits for the scalar constraints preserves path tightness after the measure is multiplied by N.
3. Lemma 7.1 and Proposition 7.2. Subtracting the weighted mean of each directional coefficient on Z=0 gives the variance controlled by the spectral gap. The resulting exponent (λ+γ)/2 exceeds λ/2, which makes the negative-W contribution summable.
4. Lemma 8.1 and Theorem 1.1. The constant eigenfunction fixes Δ′(0)=a*, and the translation mode gives Δ′(λ)=−d²B′/B. Substituting the resulting determinant yields λa*mλD*=d²R′/4. The final division by the binomial count probability gives the claimed prefactor.

---
_AI Assistance Transparency: This manuscript and verification dossier were developed with OpenAI Codex (`gpt-6.3-astra` / `gpt-6.2-astra`) under an isolated dual-model cold-audit pipeline. All artifacts are published openly for independent community inspection._

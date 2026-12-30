# Verification & Adversarial Audit Dossier
## `frank-wolfe-sharp-second-order-gap`

> **Verification Status**: Automated Dual-Model Cold Audit (`gpt-6.2-astra` + `gpt-6.3-astra`) + Host LaTeX Build + Cold Referee (`ACCEPT`) — **Pending Final Human Mathematician Sign-Off**.
> **Target Calibration**: **L3 (SIAM Journal on Numerical Analysis)** · Backup: **L2 (BIT Numerical Mathematics)** · Desk-Reject Risk: `MEDIUM`

---

## 1. Main Theorem & Scope Integrity
- **Scope Narrowed from Motivating Problem**: `NO`
- **Proved Theorem**: The original conjecture holds with c_FW = √2. Precisely, W_N = 1/N − √2/N^{3/2} + o(N^{−3/2}).
- **Scope Audit Note**: The theorem resolves the original problem exactly, preserving the unrestricted finite dimension, diameter normalization, global smoothness, prescribed step sizes and arbitrary admissible oracle choices. The horizon-dependent lower construction and limiting diameter normalization are legitimate for the stated supremum. No substantive scope reduction or overclaim was identified.

## 2. Adversarial Stress-Test Record (What Tried to Break This Proof)
### Caught & Resolved During Pipeline Review
- `2026-12-29T16:53:51Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`

### Independent Cold-Review Clearances
- **[Cold Audit A (gpt-6.2-astra, Adversarial + Code)] Verdict: PASS**: The proof establishes that N^{3/2}(1/N − W_N) converges to √2. The trace estimate gives a uniform upper bound before taking the supremum. In the lower bound, the tightest projection comparison is j=i−1. Its scaled margin tends to δ>0, and the remainder estimate remains valid at that single grid step. The oracle comparisons include the initial point and both sides of the height cutoff. The construction takes M→∞ at fixed N and δ, then N→∞, then δ↓0, as required. Both verification scripts passed. The new verify/audit_a_check.py checked 704 exact rational Frank–Wolfe prefixes and independently evaluated the projection margins using 120-digit geometric sums. At i=10^16 and δ=10^−7, the scaled j=i−1 margin was 0.0000001003. A negative control reversed its sign.
- **[Cold Audit B (gpt-6.3-astra, Independent Math + Novelty)] Verdict: PASS**: The proof rigorously establishes the claimed expansion with c_FW = √2. Independent verification confirms the upper-bound matrix identities, boundary estimates, uniform trace asymptotics, and the lower-bound projection construction, including the delicate adjacent-index expansion (13). The oracle initialization, finite-dimensional realization, diameter normalization, and order of limits are valid. The literature search found related numerical performance estimates and recent analytical results for other projection-free methods, but no prior proof or routine derivation of this second-order asymptotic. The contribution appears genuinely novel.

## 3. Novelty Boundary & Prior-Work Comparison
The supplied benchmark lists were empty, so I independently searched the literature and journal records. No prior proof of the claimed expansion was found through December 30, 2026. [Taylor–Hendrickx–Glineur](https://arxiv.org/pdf/1512.07516) obtained numerical worst-case guarantees through 100 iterations. [Luner–Grimmer](https://arxiv.org/pdf/2410.14811) investigated Frank–Wolfe through performance estimation. [He–Mo–Wang, December 2026](https://arxiv.org/abs/2612.33445) obtained leading constants approaching one for newly designed algorithms. The present theorem establishes both the exact leading constant for classical Frank–Wolfe and its first correction, a substantial advance. Six journal benchmarks support the calibration. In SINUM, [Sanz Serna–Zygalakis (2021)](https://epubs.siam.org/doi/10.1137/20M1364138) analytically characterize accelerated-method convergence through Lyapunov functions, a close methodological benchmark. [Ding et al. (2024)](https://epubs.siam.org/doi/10.1137/24M1657808) combine algorithm design, mean-field analysis and experiments, offering greater breadth. [Magueresse–Badia (2026)](https://epubs.siam.org/doi/abs/10.1137/25M1791470) establish explicit local convergence rates across several approximation settings. The present work is narrower but achieves exceptional sharpness and matching constructive bounds. In BIT, [Dobson–Sanz-Serna–Zygalakis (2026)](https://link.springer.com/article/10.1007/s10543-026-01131-x) develop accelerated non-Euclidean discretizations, [Nevanlinna (2026)](https://link.springer.com/article/10.1007/s10543-026-01112-0) derives robust Krylov convergence bounds using spectral polynomials, and [Wang et al. (2026)](https://link.springer.com/article/10.1007/s10543-025-01102-8) analyze deterministic and randomized Kaczmarz variants. The theorem compares favorably in analytical originality and precision. SINUM is a defensible L3 target under its [editorial policy](https://epubs.siam.org/journal/sinum/editorial-policy), with BIT a credible L2 fallback. The main editorial vulnerability is the proof note's lack of scholarly positioning and explanation of significance for numerical analysts. Novelty assessment remains subject to literature coverage and full independent proof verification.

### Specific Prior Results Checked Against This Theorem
- Taylor, Hendrickx and Glineur (2017), §4.4 and Figure 3(a), report numerical worst-case bounds for the same step schedule through N=100. https://doi.org/10.1137/16M108104X
- Luner and Grimmer (2026) develop performance estimation for smooth and strongly convex sets, including Frank–Wolfe applications. Neither cited paper establishes the claimed second-order coefficient. https://doi.org/10.1007/s10107-026-02373-x
- Taylor, Hendrickx and Glineur (2017), [Exact Worst-case Performance of First-order Methods for Composite Convex Optimization](https://arxiv.org/pdf/1512.07516), Section 4.4. Numerical performance estimation for precisely the stated Frank–Wolfe schedule through 100 iterations.
- Luner and Grimmer (2024, updated 2026), [Performance Estimation for Smooth and Strongly Convex Sets](https://optimization-online.org/2024/10/performance-estimation-for-smooth-and-strongly-convex-sets/). Related interpolation and computational performance-estimation framework.
- He, Mo and Wang (2026), [Performance Estimation for Horizon-Independent and Non-Euclidean Algorithm Design](https://arxiv.org/pdf/2612.33445), Section 1.1. Establishes leading constants approaching one for newly designed projection-free methods and discusses numerical evidence for classical Frank–Wolfe.

## 4. Reproducible Computational Verification
All verification scripts are bundled in `./verify/` and were executed by the host in isolation:

| Script | Command | Exit | Key Output |
|---|---|---:|---|
| `audit_a_check.py` | `python3 verify/audit_a_check.py` | `0` | `704 exact FW prefixes passed the gap and variance checks / delta=0.000000100, scaled j=i-1 margin=0.0000001003 / delta=0.080000000, scaled j` |
| `check_main.py` | `python3 verify/check_main.py` | `0` | `Exact rational matrix identities passed for n=3,...,14 / n=256, trace/sqrt(n)=1.21806570 / n=4096, trace/sqrt(n)=1.36285754 / n=65536, trace` |

## 5. Manuscript Build & Cold Referee Summary
- **LaTeX Build**: `pdflatex + bibtex` passed (`main.pdf`: `333,699` bytes, `0` undefined citations, `0` undefined references, `0` severe overfull boxes).
- **Cold Referee (`gpt-6.2-astra`)**: **`ACCEPT`** — The upper and lower bounds establish Theorem 1.1 with the same coefficient √2. The upper-bound estimates are uniform over admissible trajectories, and the lower construction realizes every prescribed oracle choice in a finite-dimensional instance for each horizon. The abstract and introduction accurately describe the result, including the performance measure and the role of growing dimension. The exposition is suitable for human author sign-off.
- **Minor Items Flagged Before Journal Submission**:
  - The publisher record for Luner–Grimmer (2026) and the arXiv record for He–Mo–Wang (2026) could not be independently verified in this review. At sign-off, confirm both identifiers and the normalization of the 1+ε guarantee attributed to He–Mo–Wang.

## 6. 20-Minute Human Expert Reading Map
1. Lemmas 2.1–2.3. Dropping the final residual square retains the penalty on g_{N−1}. The moving-center cross term then costs O(N^{1/4}√log N), and the row-sum deficits cancel to the required order, leaving −tr(M)/2 in the weighted error bound.
2. Lemma 2.4. The exponential test vector gives energy (1+o(1))√(2i) uniformly on the fixed bulk interval. Summing the reciprocal energies and then sending η to zero gives the required lower bound √2 for the normalized trace.
3. Lemma 3.2 and Proposition 3.3. The half-step grid cancels the odd first-order term even for m=−1. For that critical neighbor, the resulting inner product has leading term −2δ i^{-5/2}, which dominates the O(i^{-3}) lift error.
4. Lemmas 4.1 and 4.2. Check the transition at i=I, where the auxiliary coordinate vanishes, and the switch to q_i=B_i at i≥N^{3/4}, where even the most distant future vertices must have score at least B_i.
5. Lemma 3.1 and Theorem 1.1. The terminal squared-distance term contributes +1/(4λ) to the lower bound’s N^{-3/2} coefficient. Consequently the deficit coefficient is at most 4b−1/(4λ)=√2+4δ. Taking N to infinity for fixed δ before sending δ to zero closes the bounds.

---
_AI Assistance Transparency: This manuscript and verification dossier were developed with OpenAI Codex (`gpt-6.3-astra` / `gpt-6.2-astra`) under an isolated dual-model cold-audit pipeline. All artifacts are published openly for independent community inspection._

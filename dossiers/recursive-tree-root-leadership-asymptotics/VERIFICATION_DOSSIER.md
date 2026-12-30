# Verification & Adversarial Audit Dossier
## `recursive-tree-root-leadership-asymptotics`

> **Verification Status**: Automated Dual-Model Cold Audit (`gpt-6.2-astra` + `gpt-6.3-astra`) + Host LaTeX Build + Cold Referee (`MINOR_REVISION`) — **Pending Final Human Mathematician Sign-Off**.
> **Target Calibration**: **L3 (Annals of Applied Probability)** · Backup: **L2 (Potential Analysis)** · Desk-Reject Risk: `MEDIUM`

---

## 1. Main Theorem & Scope Integrity
- **Scope Narrowed from Motivating Problem**: `NO`
- **Proved Theorem**: The original conjecture holds. As p↓0, exp(Γ(1+1/p)^p)ρ(p) → C = E[K(B₀)^(−1/e)] ∈ (0,1), with K as defined in the question. Consequently, ρ(p) ∼ C(p/(2π))^(1/(2e)) exp(−1/(ep)).
- **Scope Audit Note**: The stated theorem resolves the entire original conjecture, preserving the infinite-time leadership event, permitted ties, exact Gamma normalization, Brownian constant and equivalent asymptotic. No scope reduction is apparent. The supplied proof ends during Lemma 5, and workspace policy prevented inspection of the complete file. This is an editorial PASS, conditional on verification of the remaining proof.

## 2. Adversarial Stress-Test Record (What Tried to Break This Proof)
### Caught & Resolved During Pipeline Review
- `2026-12-29T14:56:03Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T14:58:58Z` — `audit_b_done` flagged **`REVISE`** (next stage: `AUDIT`)
- `2026-12-29T14:59:58Z` — `audit_a_done` flagged **`REVISE`** (next stage: `PROVE`)
- `2026-12-29T15:06:10Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T15:24:35Z` — `referee_draft` flagged **`MAJOR_REVISION`**, triggering targeted manuscript revision

### Independent Cold-Review Clearances
- **[Cold Audit A (gpt-6.2-astra, Adversarial + Code)] Verdict: PASS**: The proof establishes the claimed asymptotic with C = E[K(B₀)^(−1/e)] ∈ (0,1). The Poisson sandwich preserves the dependence between rivals through the shared root path. The continuous terminal-level density justifies the strict-crossing limit with ties allowed. The early-loss and truncation estimates hold in the order the proof takes its limits, and Lemma 6 supplies an integrable bound over the full negative root tail. Both verification scripts passed. The new verify/audit_a_check.py independently checks the conditional population law, joint fluctuations of two rivals against one root, and the early-window exceedance intensity.
- **[Cold Audit B (gpt-6.3-astra, Independent Math + Novelty)] Verdict: PASS**: The proof is rigorous and establishes the claimed asymptotic and Brownian constant. The conditional Yule representation, population approximation, uniform early-loss estimates, functional convergence, rival truncation, and Poisson comparison are valid. The proof correctly handles dependence through the shared root trajectory and justifies the final dominated convergence. The literature search found no previous proof or routine corollary yielding this all-time asymptotic. The identification of the Brownian correction constitutes a substantive novel contribution.

## 3. Novelty Boundary & Prior-Work Comparison
Fresh searches found no prior proof of the exact asymptotic. [Zheng (2026)](https://arxiv.org/abs/2606.01881) establishes positivity, monotonicity, continuity and qualitative vanishing. [Baur–Bertoin (2017)](https://arxiv.org/abs/1603.06564) obtain single-observation extreme-value asymptotics. The proposed path-dependent prefactor is a substantial additional result. Six published benchmarks support calibration. In Annals of Applied Probability, [Banerjee–Bhamidi (2022)](https://doi.org/10.1214/21-AAP1731) prove persistence across broader growing-tree models, [Bansaye–Gu–Yuan (2023)](https://doi.org/10.1214/23-AAP1947) develop recursive-tree fragmentation theory, [Lodewijks–Ortgiese (2024)](https://doi.org/10.1214/23-AAP2041) classify weighted recursive-graph extremes, and [Bezborodov–Gantert (2025)](https://doi.org/10.1214/25-AAP2222) establish precise branching-random-walk displacement asymptotics. This manuscript has comparable probabilistic ingredients and an unusually sharp persistence result, although its model coverage is narrower. In Potential Analysis, [Hou–Ren–Song (2025)](https://doi.org/10.1007/s11118-025-10223-2) establish branching extinction and displacement tails, while [Franceschi (2025)](https://doi.org/10.1007/s11118-024-10180-2) studies Brownian survival and moving boundaries. These support the backup through the manuscript's branching and boundary-crossing arguments, although its potential-theoretic content is lighter. L3 is ambitious but defensible. L4 is insufficiently justified by the present single-model result. The selected publishers are IMS and Springer, respectively.

### Specific Prior Results Checked Against This Theorem
- Yushu Zheng, Theorems 1.1–1.2. Theorem 1.2 proves that permanent leadership probability tends to zero as p decreases to zero. It leaves the decay rate open. https://arxiv.org/pdf/2606.01881
- Erich Baur and Jean Bertoin, Theorem 4 (2017). Part (a) identifies the extreme-cluster scale at one observation size, and part (b) gives a Poisson exceedance limit under an additional growth condition. https://doi.org/10.1017/apr.2017.25
- [Zheng (2026), Theorems 1.1–1.2](https://arxiv.org/pdf/2606.01881) establishes positivity, monotonicity, continuity and vanishing at zero, without the sharp asymptotic.
- [Baur and Bertoin (2017), Theorem 4](https://arxiv.org/pdf/1603.06564) establishes high-mutation extreme-size and Poisson exceedance results at a single observation size. These results do not resolve permanent leadership or its Brownian correction.

## 4. Reproducible Computational Verification
All verification scripts are bundled in `./verify/` and were executed by the host in isolation:

| Script | Command | Exit | Key Output |
|---|---|---:|---|
| `audit_a_check.py` | `python3 verify/audit_a_check.py` | `0` | `Conditional population, largest total variation bound per p: [0.012756230160291638, 0.0009731327152245541, 7.220238537126498e-05, 5.22711588` |
| `check_main.py` | `python3 verify/check_main.py` | `0` | `Strict gap and small-q coefficients passed / Geometric bound (16) passed / p=0.02, b=19.4832542, mass in band=0.25415894 / p=0.002, b=185.42` |

## 5. Manuscript Build & Cold Referee Summary
- **LaTeX Build**: `pdflatex + bibtex` passed (`main.pdf`: `272,073` bytes, `0` undefined citations, `0` undefined references, `1` severe overfull boxes).
- **Cold Referee (`gpt-6.2-astra`)**: **`MINOR_REVISION`** — The proof establishes Theorem 1.1, including the Brownian formula for C and the stated asymptotic equivalent. Proposition 5.1 retains the shared root fluctuations when counting rival leads, and Lemma 6.1 justifies integrating its pointwise limit over the root weight. Corollary 1.2 supports the abstract’s interpretation of C. I found no mathematical or scope issue requiring revision. The abstract and introduction use scholarly language, and the AI disclosure explicitly acknowledges assistance with proof development.
- **Minor Items Flagged Before Journal Submission**:
  - Locate and correct the single severe overfull box reported by the host build.
  - In the martingale paragraph of Lemma 2.1, specify that the compensator uses the filtration revealing clone paths only to their current ages. Section 2 also uses a larger filtration that reveals whole marks at arrival, so this short reminder would help readers verify the quadratic variation.
  - The bibliography is internally consistent. Local source inspection was blocked, so the exact theorem attributions in Baur–Bertoin and Zheng remain for the author to verify against the cited versions.

## 6. 20-Minute Human Expert Reading Map
1. Lemma 3.1. In the small-q blocks, check that (1−1.2a)(1+av/2) ≥ 1+γa for z ≥ 0.95. This gain makes the rival-hit bounds summable over blocks starting at a=pU.
2. Lemmas 4.1 and 4.2. Verify that time inversion gives covariance min(u,u′)/e and that the dyadic bound extends convergence to u=0. At a rival’s first hit, the posterior variance e^(−pτ)X ≤ pUX yields the truncation bound for low terminal weights.
3. Lemma 2.1 and Proposition 5.1. Check that the two Poisson thresholds bracket the accepted rivals pathwise. The proof conditions on the root path and the history through T, then charges the exceptional event separately. In the moment calculation, all sampled rivals must face the same root Brownian motion.
4. Lemmas 5.2 and 6.1 and Theorem 1.1. Check that e/2<d<e−1 gives conditional finiteness of K and that the bound 12e^(2x) supplies an integrable majorant after multiplication by e^(−x). The remaining beta integral gives exactly K^(−1/e).
5. Corollary 1.2. Check that only finitely many rivals ever cross normalized size w/2 and that terminal equality with the root has probability zero. Together these facts justify eventual stabilization of the leadership indicator despite ties at finite times.

---
_AI Assistance Transparency: This manuscript and verification dossier were developed with OpenAI Codex (`gpt-6.3-astra` / `gpt-6.2-astra`) under an isolated dual-model cold-audit pipeline. All artifacts are published openly for independent community inspection._

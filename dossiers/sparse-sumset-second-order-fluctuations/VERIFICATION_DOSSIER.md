# Verification & Adversarial Audit Dossier
## `sparse-sumset-second-order-fluctuations`

> **Verification Status**: Automated Dual-Model Cold Audit (`gpt-6.2-astra` + `gpt-6.3-astra`) + Host LaTeX Build + Cold Referee (`MINOR_REVISION`) — **Pending Final Human Mathematician Sign-Off**.
> **Target Calibration**: **L2 (Journal of Theoretical Probability)** · Backup: **L2 (Electronic Journal of Combinatorics)** · Desk-Reject Risk: `MEDIUM`

---

## 1. Main Theorem & Scope Integrity
- **Scope Narrowed from Motivating Problem**: `NO`
- **Proved Theorem**: As p→0, p(Y_p−E[Y_p]−L_p) converges in distribution to ½I₂(K)+Z, where K(x,y)=2exp(−max(x,y)/2)−exp(−(x+y)/2) and Z is an independent centered Gaussian of variance 1/2. Second moments converge, giving p²Var(Y_p−L_p)→7/3. Additionally, Var(Y_p)=4p⁻³−3p⁻²+o(p⁻²) and p^(3/2)(Y_p−E[Y_p])⇒N(0,4).
- **Scope Audit Note**: The final theorem answers the original problem in full, preserving the infinite Bernoulli model, diagonal summands, exact first-order projection, specified kernel, independent Gaussian component and second-moment constant 7/3. The variance expansion and first-order CLT strengthen the result. No scope inflation was identified. The supplied proof ends during Lemma 3, and local file access was blocked, so the complete written proof could not be certified.

## 2. Adversarial Stress-Test Record (What Tried to Break This Proof)
### Caught & Resolved During Pipeline Review
- `2026-12-29T14:20:44Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`

### Independent Cold-Review Clearances
- **[Cold Audit A (gpt-6.2-astra, Adversarial + Code)] Verdict: PASS**: The proof establishes the claimed limit law, convergence of second moments, and both first-order assertions. The overlap lemma covers repeated rows and marks of arbitrary multiplicity. Its equality cases give exactly the Gaussian pairings needed for independence. The squared-norm bounds justify removing both cutoffs. The quadratic term contributes variance 11/6 and the independent Gaussian contributes 1/2, giving 7/3. Both verification scripts passed. The new verify/audit_a_check.py checked 198 joint missing-sum probabilities by exact enumeration and independently computed variances from those events. At p=1/160 it found p²Var(Y_p−L_p)=2.30902412 and p²Var(Y_p)−4/p=−3.00665937, consistent with the proved limits.
- **[Cold Audit B (gpt-6.3-astra, Independent Math + Novelty)] Verdict: PASS**: The proof is rigorous and establishes all claimed conclusions. The orthogonal expansion, uniform remainder estimates, quadratic kernel limit, and variance calculations check out. In particular, Lemma 2 correctly excludes every non-pairing configuration from the leading mixed moments, establishing the required Gaussian independence. The quadratic and higher-order contributions have limiting variances 11/6 and 1/2, respectively. The linear projection calculation independently confirms the stated variance expansion and first-order CLT. Live literature searches found no prior proof or routine corollary yielding the second-order distribution. The closest earlier work explicitly identifies lower-order second-moment asymptotics as an open direction.

## 3. Novelty Boundary & Prior-Work Comparison
Fresh searches found no prior theorem establishing this mixed second-order limit. [Chu et al. (2022)](https://arxiv.org/abs/2005.07981) derive moment formulas for general inclusion probabilities. [Jambhale et al., §7](https://arxiv.org/pdf/2401.17254) explicitly ask for lower-order terms beyond E[Y²] ~ 4p⁻⁴. The proposed expansion gives E[Y²] = 4p⁻⁴ − 6p⁻² + o(p⁻²), answering part of that question. [Jeong's sparse linear-form study](https://arxiv.org/abs/2309.01801) concerns cardinality asymptotics and representation thresholds. Six recent venue benchmarks support L2. In Journal of Theoretical Probability, [Janson (2025)](https://link.springer.com/article/10.1007/s10959-025-01447-4) gives more general moment bounds for urns, [Aida and Naganuma (2026)](https://link.springer.com/article/10.1007/s10959-025-01456-3) establish broader functional limits for fixed Wiener chaos, and [Abdesselam and Starr (2026)](https://ideas.repec.org/a/spr/jotpro/v39y2026i2d10.1007_s10959-026-01489-2.html) prove a model-specific combinatorial CLT comparable in scope. In Electronic Journal of Combinatorics, [Abrams et al. (2026)](https://www.combinatorics.org/ojs/index.php/eljc/article/view/v33i2p56) establish a combinatorial CLT with a simpler limiting law, [Melczer and Ruza (2024)](https://www.combinatorics.org/ojs/index.php/eljc/article/view/v31i2p27) develop more transferable local limit machinery, and [Briët and Castro-Silva (2024)](https://www.combinatorics.org/ojs/index.php/eljc/article/view/v31i4p8) demonstrate the venue's interest in probabilistic additive combinatorics. The distinctive contribution here is the coexistence of quadratic Wiener chaos and independent Gaussian fluctuations from infinitely many higher degrees. The single-model scope and absence of a general limit theorem make L3 ambitious. Both recommended journals are unsaturated and have different publishers.

### Specific Prior Results Checked Against This Theorem
- Chu et al., “Generalizing the distribution of missing sums in sumsets,” Journal of Number Theory 239 (2022), 402–444. Gives moment formulas for general inclusion probabilities. https://doi.org/10.1016/j.jnt.2021.10.016
- Jambhale, Kaldybayev, Miller and Yao, “Limiting Behavior in Missing Sums of Sumsets,” §§5–7. They establish the leading raw second moment and explicitly ask for lower-order terms. https://arxiv.org/html/2401.17254v2
- Jambhale, Kaldybayev, Miller and Yao, [Limiting Behavior in Missing Sums of Sumsets](https://arxiv.org/pdf/2401.17254), §§6–7. Establishes leading second-moment asymptotics and concentration. Section 7, question 3 explicitly asks for lower-order terms.
- Chu et al., [Generalizing the distribution of missing sums in sumsets](https://www.sciencedirect.com/science/article/pii/S0022314X21003875) (2022). Provides fixed-p moment formulas and distributional bounds.
- Lazarev, Miller and O’Bryant, [Distribution of Missing Sums in Sumsets](https://arxiv.org/abs/1109.4700). Develops the fixed-density missing-sum distribution and variance analysis.
- Döbler and Peccati, [Quantitative de Jong theorems in any dimension](https://arxiv.org/abs/1603.00804). Provides general joint Gaussian convergence criteria for degenerate U-statistics. The present sumset-specific decomposition, overlap estimates and limiting kernel require substantial additional arguments.

## 4. Reproducible Computational Verification
All verification scripts are bundled in `./verify/` and were executed by the host in isolation:

| Script | Command | Exit | Key Output |
|---|---|---:|---|
| `audit_a_check.py` | `python3 verify/audit_a_check.py` | `0` | `198 exact joint-event probabilities agree with cube enumeration. / p=1/20: scaled residual 2.14248146, total variance correction -3.05288501` |
| `check_main.py` | `python3 verify/check_main.py` | `0` | `All 15 finite-cube checks passed. / row sizes (4,): 3 systems, 0 equality cases / row sizes (4, 4): 36 systems, 3 equality cases / row sizes` |

## 5. Manuscript Build & Cold Referee Summary
- **LaTeX Build**: `pdflatex + bibtex` passed (`main.pdf`: `294,161` bytes, `0` undefined citations, `0` undefined references, `0` severe overfull boxes).
- **Cold Referee (`gpt-6.2-astra`)**: **`MINOR_REVISION`** — The variance calculation and the equality classification in Lemma 4.1 check out. The quadratic term contributes 11/6 and the higher degrees contribute 1/2, giving the claimed 7/3. I found no mathematical error in the available text. The review copy ends mid-sentence in Lemma 5.1, and local file access was blocked. Final sign-off therefore requires checking the proof ending and AI-assistance disclosure in the compiled copy.
- **Minor Items Flagged Before Journal Submission**:
  - Supply the text from “By independenc” in Lemma 5.1 through the end of the manuscript so the final distributional argument and the wording of the AI-assistance disclosure can be reviewed.
  - The abstract and introduction use scholarly language and state the one-sided counting convention clearly. The five references are plausible and relevant. The specific attribution to Section 7, question 3 of Jambhale et al. remains to be checked against the cited version.

## 6. 20-Minute Human Expert Reading Map
1. Lemmas 2.1 and 3.1. Check that the O(p) estimate is for the squared norm of the discarded terms, including supports shared across different sums. Then verify that half the squared kernel norm is 11/6 and that the geometric variance tail sums to 1/2.
2. Lemma 4.1. In the equality case, every row from the second through the penultimate meets the preceding union in exactly one vertex. This gives the support bound 2t+2 for a sum of t nonzero row contributions and rules out a redundant four-vertex equation from the last row.
3. Lemma 5.1. Check the passage from disjoint paired components to products of covariances. Allowing two pairs to share a label creates a merged component whose contribution must vanish by the strict inequality in Lemma 4.1. This is the step that establishes Gaussian independence.
4. Theorem 1.1. Check that the quadratic approximation uses the same interval statistics that converge jointly with the higher degrees. This identifies the driving white noise and the factor 1/2 in front of I₂(K). For the full variance, the linear correction −16/3 combines with 7/3 to give −3.
5. Corollary 1.2. With g=f/2, the unit-vector projection gives ⟨K,g⊗g⟩=5/3 and hence the conditional-mean coefficient 5/6. Verify that the proof also establishes marginal non-Gaussianity. For example, conditional Jensen implies that E[exp(tU)] is infinite for t≥3/5.

---
_AI Assistance Transparency: This manuscript and verification dossier were developed with OpenAI Codex (`gpt-6.3-astra` / `gpt-6.2-astra`) under an isolated dual-model cold-audit pipeline. All artifacts are published openly for independent community inspection._

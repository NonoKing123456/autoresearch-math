# Verification & Adversarial Audit Dossier
## `random-walk-hull-joint-logarithmic-clt`

> **Verification Status**: Automated Dual-Model Cold Audit (`gpt-6.2-astra` + `gpt-6.3-astra`) + Host LaTeX Build + Cold Referee (`ACCEPT`) — **Pending Final Human Mathematician Sign-Off**.
> **Target Calibration**: **L3 (Mathematische Annalen)** · Backup: **L1 (Statistics & Probability Letters)** · Desk-Reject Risk: `HIGH`

---

## 1. Main Theorem & Scope Integrity
- **Scope Narrowed from Motivating Problem**: `NO`
- **Proved Theorem**: For centered i.i.d. increments with finite positive variance, the normalized upper and lower hull lengths converge jointly to N₂(0,K), with diagonal entries 3/4 and the stated off-diagonal constant κ. Under a finite third absolute moment, their covariance matrices converge to K and Var(Pₙ) ∼ (3/2+2κ)σ⁴ log n, where 3/2+2κ = 0.609649435511… .
- **Scope Audit Note**: The final theorem matches the original problem exactly, including the truncated-variance centering, finite-variance joint CLT, explicit covariance, and third-moment covariance convergence. The qualification concerning McRedmond–Wade is honest because their original conjecture assumes only finite variance. The supplied proof excerpt ends at (15), and workspace access was blocked, so this is an editorial assessment rather than full proof certification.

## 2. Adversarial Stress-Test Record (What Tried to Break This Proof)
### Caught & Resolved During Pipeline Review
- `2026-12-29T15:59:28Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T16:03:13Z` — `audit_b_done` flagged **`REVISE`** (next stage: `AUDIT`)
- `2026-12-29T16:03:30Z` — `audit_a_done` flagged **`REVISE`** (next stage: `PROVE`)
- `2026-12-29T16:08:36Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T16:28:31Z` — `referee_draft` flagged **`MAJOR_REVISION`**, triggering targeted manuscript revision

### Independent Cold-Review Clearances
- **[Cold Audit A (gpt-6.2-astra, Adversarial + Code)] Verdict: PASS**: The finite-variance joint CLT holds with the stated centering and covariance matrix. The two independent ends each contribute half the limiting covariance. The localization estimate justifies both the blocking CLT and the absolutely convergent Brownian lag integral. Under the finite third absolute moment, uniform integrability of the marginal squares justifies convergence of the mixed moment. Both verification scripts passed. The new verify/audit_a_check.py checked both marginal transforms on 3,279 weighted paths, tested localization on 89 paths, compared six wedge probabilities with direct lattice-bridge counts, and independently recovered the perimeter coefficient 0.609649435511235.
- **[Cold Audit B (gpt-6.3-astra, Independent Math + Novelty)] Verdict: PASS**: The proof is rigorous and establishes the claimed theorem. The endpoint decomposition, truncation estimates, logarithmic-scale localization, independent-block CLT, marginal centering identification, and uniform integrability arguments are valid under the stated moment assumptions. The Brownian wedge calculation correctly handles the cancellation of individually divergent terms and yields the claimed cross-covariance. Independent numerical evaluation gives κ ≈ −0.4451752822443825 and perimeter coefficient 0.609649435511235. The literature search confirms that the marginal results were known and the joint convergence question was explicitly open. I found no subsequent proof or routine corollary establishing the claimed joint theorem. The contribution appears genuinely novel.

## 3. Novelty Boundary & Prior-Work Comparison
Fresh literature searches found no prior proof of the stated joint theorem. [Alsmeyer et al. (2020)](https://arxiv.org/abs/1909.12322) explicitly leave joint convergence open in Remark 1.4. [McRedmond–Wade (2018)](https://arxiv.org/abs/1803.08293) conjecture logarithmic perimeter variance. The subsequent [multiple-walk study](https://arxiv.org/abs/2509.17590) does not establish this joint limit. Five published benchmarks support calibration. In Mathematische Annalen, [Besau et al.](https://doi.org/10.1007/s00208-023-02704-9) establish logarithmic expected facet asymptotics for spherical wedges, [Prochno et al.](https://doi.org/10.1007/s00208-025-03186-7) derive sharp random approximation asymptotics, and [Brazitikos et al.](https://doi.org/10.1007/s00208-023-02600-2) develop a broader threshold theory for random polytopes. The present paper offers stronger fluctuation information than the first two but less geometric breadth than the third. In Statistics & Probability Letters, [Panzo (2025)](https://doi.org/10.1016/j.spl.2024.110349) solves a distribution-free random-walk convex-position problem, and [Tokumitsu (2026)](https://doi.org/10.1016/j.spl.2026.110767) establishes functional CLTs for a dependent walk. The present contribution is substantial relative to both. Its natural strength is L2 probability, but every suitable L2 probability journal on the supplied ladder is saturated. Mathematische Annalen is an ambitious L3 submission. The different-publisher L1 backup requires substantial compression under its [six-page limit](https://www.sciencedirect.com/journal/statistics-and-probability-letters/publish/guide-for-authors).

### Specific Prior Results Checked Against This Theorem
- Alsmeyer, Kabluchko, Marynych and Vysotsky establish the marginal CLT and marginal variance asymptotic in Theorems 1.1 and 1.5. Remark 1.4 explicitly leaves finite-variance joint convergence open. https://arxiv.org/pdf/1909.12322#page=3
- McRedmond and Wade pose the logarithmic perimeter-variance asymptotic under finite variance in Conjecture 1.13. The audited proof establishes it for the stated walk under a finite third absolute moment. https://arxiv.org/pdf/1803.08293#page=4
- Ycart and Drouilhet record Doob’s wedge formula in Section 2, equation (3). Its boundary parameters and signs agree with the bridge calculation. https://arxiv.org/pdf/1612.05764#page=3
- Cygan et al., Section 1.2, refer the degenerate single-walk perimeter regime to the earlier marginal work. I found no prior proof of the joint logarithmic CLT or its cross-covariance in the literature checked. https://arxiv.org/pdf/2509.17590#page=4
- [Alsmeyer, Kabluchko, Marynych and Vysotsky (2020), How long is the convex minorant of a one-dimensional random walk?](https://arxiv.org/pdf/1909.12322) Theorems 1.1 and 1.5 establish marginal results. Remark 1.4 explicitly identifies joint convergence as unresolved.
- [McRedmond and Wade (2018), The convex hull of a planar random walk: perimeter, diameter, and shape](https://arxiv.org/pdf/1803.08293) Conjecture 1.13 proposes positive logarithmic perimeter variance asymptotics. The submitted proof establishes this under the additional third moment assumption.
- [Akopyan and Vysotsky (2021), Large deviations of convex hulls of planar random walks and Brownian motions](https://ahl.centre-mersenne.org/item/10.5802/ahl.100.pdf) The introduction confirms the unresolved perimeter CLT and correlation question in the degenerate case.
- [Ycart and Drouilhet, Computing wedge probabilities](https://arxiv.org/pdf/1612.05764) Section 2, equation (3), records the classical Brownian wedge formula used in the covariance calculation.
- [Cygan et al., Fluctuations for diameter and perimeter of convex hulls of multiple random walks](https://arxiv.org/pdf/2509.17590) The related recent results concern different fluctuation regimes and do not establish this logarithmic joint limit.

## 4. Reproducible Computational Verification
All verification scripts are bundled in `./verify/` and were executed by the host in isolation:

| Script | Command | Exit | Key Output |
|---|---|---:|---|
| `audit_a_check.py` | `python3 verify/audit_a_check.py` | `0` | `Marginal Laplace transforms agree on 3279 weighted paths, both signs. / Truncation and both localization inequalities agree on 89 paths. / S` |
| `check_main.py` | `python3 verify/check_main.py` | `0` | `Both support identities passed for 1092 paths. / Cycle and hull length multisets agree for both signs. / Bridge exponents, cancellation and ` |

## 5. Manuscript Build & Cold Referee Summary
- **LaTeX Build**: `pdflatex + bibtex` passed (`main.pdf`: `275,375` bytes, `0` undefined citations, `0` undefined references, `0` severe overfull boxes).
- **Cold Referee (`gpt-6.2-astra`)**: **`ACCEPT`** — Theorem 1.1 establishes the joint finite-variance CLT with the stated centring and covariance matrix. The endpoint decomposition preserves the dependence between the two lengths, and the Brownian wedge calculation gives the claimed negative covariance and perimeter coefficient. The finite-third-moment argument justifies convergence of second moments. Proposition 5.1 shows why that conclusion needs care under finite variance alone. The citations are consistent with their stated uses, the abstract and introduction have a scholarly tone, and the AI-assistance disclosure identifies the contributions and assigns responsibility to the author.
- **Minor Items Flagged Before Journal Submission**:
  - At sign-off, the author should confirm the AI-assistance statement and complete the funding and competing-interest declarations flagged in the source.

## 6. 20-Minute Human Expert Reading Map
1. Lemma 2.1 and Theorem 1.1. Trace the coordinate swap when the path is read backwards. The two retained half-paths are independent, and each contributes a log-slope interval of length asymptotic to ½ log n. This accounts for the normalization of the final covariance.
2. Lemma 2.2 and Proposition 3.1. Check that the dyadic tail estimate and deletion of the first d increments each give an L⁴ error of order e^(−r). The rounded index intervals on opposite sides of a block gap are disjoint, which gives the independence used in the CLT.
3. Theorem 1.1. Check the centring transfer against AKMV Theorem 1.1. Tightness bounds the deterministic shift, and equality of the two subsequential Gaussian laws forces the shift to vanish and identifies the diagonal variance as 3/4.
4. Proposition 4.1. Check the wedge parameters against the displayed exponents. The exceptional k = 1 terms must be combined before integration in the slope variable to give −(log 2)/2. The integrated terms for k ≥ 2 are absolutely summable.
5. Lemma 3.2 and Theorem 1.1. Verify the finite-third-moment hypothesis in AKMV Theorem 1.5(9). Marginal variance convergence and the marginal CLT give uniform integrability of the squared coordinates, which in turn controls the mixed product needed for the perimeter variance.

---
_AI Assistance Transparency: This manuscript and verification dossier were developed with OpenAI Codex (`gpt-6.3-astra` / `gpt-6.2-astra`) under an isolated dual-model cold-audit pipeline. All artifacts are published openly for independent community inspection._

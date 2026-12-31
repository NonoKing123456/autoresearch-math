# Verification & Adversarial Audit Dossier
## `grimmer-shu-wang-exact-gd-schedules`

> **Verification Status**: Automated Dual-Model Cold Audit (`gpt-6.2-astra` + `gpt-6.3-astra`) + Host LaTeX Build + Cold Referee (`MINOR_REVISION`) — **Pending Final Human Mathematician Sign-Off**.
> **Target Calibration**: **L1 (Numerical Algorithms)** · Backup: **L2 (Numerical Linear Algebra with Applications)** · Desk-Reject Risk: `MEDIUM`

---

## 1. Main Theorem & Scope Integrity
- **Scope Narrowed from Motivating Problem**: `YES`
- **Proved Theorem**: For every horizon 0 ≤ n ≤ 3, the minimax-optimal predetermined gradient descent schedule is unique over all real schedules and is basic and f-composable. Writing d = √2 and v = (√(9+8d)−1)/4, the optimizers are [], (3/2), (d,1+v), and (d,1+d,3/2), respectively. Their worst errors divided by LD²/2 are 1, 1/4, 1/(3+2d+2v), and 1/(6+4d). At three steps the same optimum and uniqueness hold with a planar adversary, while the scalar minimax value is strictly smaller.
- **Explicitly Remaining Open**: Conjecture 1 remains open for general horizons. The supplementary balanced-cut results do not establish that every unrestricted minimizer admits the necessary recursive decomposition.
- **Scope Audit Note**: The original conjecture covers every finite horizon. The manuscript proves only n = 0, 1, 2, 3, while retaining unrestricted real schedules and uniqueness at those horizons. It additionally establishes three-step planar sufficiency and strict scalar minimax separation. The balanced-cut results remain conditional, and the dyadic permutation theorem fixes the outer bridge and suffix. The manuscript explicitly acknowledges both limitations. The original L3 ambition and proposed unrestricted permutation fallback remain unmet.

## 2. Adversarial Stress-Test Record (What Tried to Break This Proof)
### Caught & Resolved During Pipeline Review
- `2026-12-29T12:33:14Z` — `prove` R2 returned **`NARROWED_PROVED`** -> `AUDIT`
- `2026-12-29T12:39:06Z` — `audit_b_done` flagged **`REVISE`** (next stage: `AUDIT`)
- `2026-12-29T12:46:12Z` — `audit_a_done` flagged **`REVISE`** (next stage: `PROVE`)
- `2026-12-29T12:54:55Z` — `prove` R2 returned **`NARROWED_PROVED`** -> `AUDIT`
- `2026-12-29T12:59:38Z` — `audit_b_done` flagged **`REVISE`** (next stage: `AUDIT`)
- `2026-12-31T06:12:04Z` — `prove` R2 returned **`NARROWED_PROVED`** -> `AUDIT`

### Independent Cold-Review Clearances
- **[Cold Audit A (gpt-6.2-astra, Adversarial + Code)] Verdict: PASS**: The narrowed theorem holds for every real schedule at horizons 0 through 3. At three steps, the scalar tests and the planar bound together exclude every competitor, including nonpositive steps and the equality cases in §9.3. The balanced schedule attains 1/(6+4√2) in the plane, while the scalar schedule (9/5,249/100,123/100) has exact value 25/301, strictly below it. All four verification scripts passed. The new checks in verify/audit_a_check.py independently reproduced the adjacent-step bound on 240 full trajectories by exact triangle projection and verified strict local increase in every nonzero direction at the optimizer. The all-horizons conjecture remains open.
- **[Cold Audit B (gpt-6.3-astra, Independent Math + Novelty)] Verdict: PASS**: The narrowed theorem is rigorous and appears genuinely novel. The planar interpolation construction in §8 is valid, and the exhaustive inequalities in §9 establish global optimality and uniqueness over all real triples. I independently verified the polynomial factorizations and all 16 scalar table entries using exact arithmetic. The scalar–planar minimax separation follows. The supplementary arguments also withstand review. The result remains a finite-horizon contribution, leaving the original all-horizons conjecture open.

## 3. Novelty Boundary & Prior-Work Comparison
Fresh searches found no accessible prior work establishing the complete three-step theorem. [Grimmer–Shu–Wang](https://arxiv.org/pdf/2410.16249v2#page=12) supply the candidates and upper guarantees. [Das Gupta–Van Parys–Ryu](https://arxiv.org/pdf/2203.07305#page=35) provide numerical global optimization certificates. [Evidence Press](https://evidencepress.org/releases/short-gradient-descent-schedules/) establishes the restricted two-step result, and [Bell](https://github.com/epicycloids/gradient-descent-dimension-gaps/blob/13939ee2b15bc0c969d97612a24c15e5d2e96111/notes/three-step-dimension-gaps/three-step-dimension-gaps.tex) establishes fixed-schedule dimension gaps. The credible novelty is exact global uniqueness over real triples via planar interpolation, yielding separation after schedule optimization. The cited Pullagurla Zenodo records were inaccessible, so priority remains provisional. Five recent journal benchmarks support the calibration. [Ferrandi–Hochstenbach (2025)](https://doi.org/10.1007/s11075-024-01895-9) develop several gradient methods with numerical validation. [Neumaier–Kimiaei–Azmi (2024)](https://doi.org/10.1007/s11075-024-01764-5) establish global convergence and complexity guarantees. [Exact-line-search convergence analysis (2025)](https://doi.org/10.1007/s11075-025-02244-0) provides the closest precedent for specialized theoretical gradient-descent analysis. [Adaptive proximal Barzilai–Borwein methods (2026)](https://doi.org/10.1007/s11075-026-02367-y) offers broader algorithmic applicability and experimentation. [Sabi'u et al. (2026)](https://doi.org/10.1002/nla.70051) combines parameter optimization, convergence theory and applications. The present paper offers unusually sharp finite-horizon theory but substantially narrower applicability. Numerical Algorithms is realistic. The Wiley backup is a weaker topical fit given its [application emphasis](https://onlinelibrary.wiley.com/page/journal/10991506/homepage/productinformation.html), with elevated rejection risk. Neither the scope nor demonstrated impact currently supports L3.

### Specific Prior Results Checked Against This Theorem
- Grimmer, Shu and Wang give the schedules, upper bounds and conjecture. RePEc confirms the journal volume, pages and DOI. I could not independently confirm the stated online-first date. https://arxiv.org/pdf/2410.16249v2#page=12 · https://ideas.repec.org/a/inm/ormoor/v51y2026i4p2838-2873.html
- Das Gupta, Van Parys and Ryu report numerical global optimization in Tables 11–12. Pullagurla’s Theorem 2 proves exact strict local optimality at three steps within radius 1/256 in dimensions at least four. Neither establishes global planar uniqueness. https://arxiv.org/pdf/2203.07305#page=35 · https://doi.org/10.5281/zenodo.24586801
- Short gradient-descent schedules, Proposition 4, gives the two-step optimum on [0,2]². Bell gives the first scalar example and its undoubled value 25/602. https://evidencepress.org/releases/short-gradient-descent-schedules/ · https://github.com/epicycloids/gradient-descent-dimension-gaps/tree/13939ee2b15bc0c969d97612a24c15e5d2e96111/notes/three-step-dimension-gaps
- Taylor, Hendrickx and Glineur’s Theorem 4 supports the interpolation criterion. Tsai et al.’s Lemma 3.1, equation (10), gives the single-cut lower bound with the stated normalization after doubling. https://arxiv.org/pdf/1502.05666#page=10 · https://arxiv.org/pdf/2607.02053#page=15
- [Grimmer, Shu and Wang, Composing Optimized Stepsize Schedules for Gradient Descent](https://arxiv.org/pdf/2410.16249) establishes the candidate schedules and upper guarantees and states Conjecture 1.
- [Das Gupta, Van Parys and Ryu, Tables 11–12](https://arxiv.org/pdf/2203.07305#page=35) reports numerical global optimization results for the same three-step schedule. These do not establish exact uniqueness or planar optimality.
- [Short gradient-descent schedules](https://evidencepress.org/releases/short-gradient-descent-schedules/) proves the restricted two-step optimum and several three-step dimension phenomena.
- [Bell, Three-step dimension gaps for gradient descent](https://raw.githubusercontent.com/epicycloids/gradient-descent-dimension-gaps/13939ee2b15bc0c969d97612a24c15e5d2e96111/notes/three-step-dimension-gaps/three-step-dimension-gaps.tex) establishes the first scalar example and fixed-schedule planar gaps.
- [Liu et al., Optimal Recursive Composition and Dyadic Phase Laws](https://arxiv.org/abs/2609.11788) treats optimization within recursive schedule families.
- [Jeong and Hong, Silver rate is sharp for gradient descent](https://arxiv.org/abs/2611.30100) proves asymptotic lower bounds for real schedules.
- The cited Pullagurla Zenodo records, including [the reported local optimality preprint](https://doi.org/10.5281/zenodo.24586801), were inaccessible during independent verification. This leaves residual priority uncertainty. No accessible source located establishes the full narrowed theorem.

## 4. Reproducible Computational Verification
All verification scripts are bundled in `./verify/` and were executed by the host in isolation:

| Script | Command | Exit | Key Output |
|---|---|---:|---|
| `audit_a_check.py` | `python3 verify/audit_a_check.py` | `0` | `All 120 scalar orderings: exact value 25/301; planar witness 22201/133159. / All 120 scalar orderings: exact value 50/583; planar witness 10` |
| `check_cuts.py` | `python3 verify/check_cuts.py` | `0` | `C.2 16 lifts passed, 16 needed repair / C.3 48 lifts passed, 24 needed repair / D left 15 lifts passed, 7 needed repair / D right 15 lifts p` |
| `check_main.py` | `python3 verify/check_main.py` | `0` | `Three-step identities and strict comparisons passed. / 390 two-coordinate witnesses passed including all ordered pairs. / 672 balanced energ` |
| `check_revision.py` | `python3 verify/check_revision.py` | `0` | `Scalar and planar comparisons passed 25/301 22201/133159 / Scalar and planar comparisons passed 50/583 10082/99725 / 48 weighted lifts passe` |

## 5. Manuscript Build & Cold Referee Summary
- **LaTeX Build**: `pdflatex + bibtex` passed (`main.pdf`: `325,055` bytes, `0` undefined citations, `0` undefined references, `0` severe overfull boxes).
- **Cold Referee (`gpt-6.2-astra`)**: **`MINOR_REVISION`** — The proofs support the stated unique minimizers over all real schedules through three steps. The planar lower bound excludes every competing triple, and the scalar example proves a strict gap after minimization. The appendix converses account for empty blocks and zero steps. The manuscript states the finite-horizon scope accurately, leaves the general conjecture open, and uses an appropriate scholarly tone. The remaining revisions concern the bibliography.
- **Minor Items Flagged Before Journal Submission**:
  - Update the Grimmer–Shu–Wang entry to cite Mathematics of Operations Research 51(4), 2838–2873 (2026), DOI 10.1287/moor.2024.0764. Retain the arXiv v2 link and identify that version wherever its definition or conjecture numbering is used.
  - I could not independently authenticate the recent preprints, the anonymous Evidence Press note, or the pinned Bell revision. At sign-off, check the linked records against the specific priority claims, particularly Proposition 4 of Short and Theorem 2 of Local. The manuscript supplies its own proofs of the two-step optimum and Bell’s scalar value.

## 6. 20-Minute Human Expert Reading Map
1. In Lemma 3.3, the added coordinate starts at B and has doubled terminal value B. It therefore contributes exactly B² to each side of the comparison inequality. This cancellation justifies the suffix estimate used in Proposition 3.4.
2. In Theorem 4.1, check the direction of the failed residuals. Their first index lies in the suffix and their second in the prefix. The identity M(1+y/B)y/B=(1−c)c cancels every deficit with the same nonnegative weight.
3. For Theorem 1.1, trace the equality cases in Section 5. When x≤u, equality forces x=u and z=1/2. When x>u and z≥ℓ(X), strict concavity leaves only X=2u with V at an endpoint. One endpoint has a scalar witness, and the planar polynomial excludes the other.
4. For the dimension gap in Theorem 1.1, check the −++ row of Proposition 6.1. The condition xy≤1+z forces the returning iterate x₂≤1, which permits the Lipschitz comparison with the initial gradient. At the first schedule, the cap attains 25/301 and all seven other rows are strictly smaller.
5. In Theorems A.1 and B.1, inspect the cross residuals on which the auxiliary trajectory has zero slack. The prescribed inner-product equations handle those pairs before the orthogonal repair. In A.1, the B=1 case uses the separate convex-combination identity.

---
_AI Assistance Transparency: This manuscript and verification dossier were developed with OpenAI Codex (`gpt-6.3-astra` / `gpt-6.2-astra`) under an isolated dual-model cold-audit pipeline. All artifacts are published openly for independent community inspection._

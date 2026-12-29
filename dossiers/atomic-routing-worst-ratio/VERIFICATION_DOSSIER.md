# Verification & Adversarial Audit Dossier
## Worst cost ratio and sharp price of anarchy for atomic splittable routing on parallel links with two cost types and common shifted-power latency (1+x) to the power m

- **Preprint DOI**: https://doi.org/10.5281/zenodo.24596145
- **Calibrated Venue**: `L2` — Operations Research Letters (Preprint)
- **Audit Coverage**: Independent Code Verification (`PASS`) · **1** Isolated Cold Red-Team(s) · **1** Classical Reduction(s) Explicitly Checked

---

## 1. Strongest Adversarial Objections Tested & Clearances
### Independent Cold Red-Team #1 — Verdict: `PASS` · Confidence: `HIGH`
The routing model and the extremal demand and topology reductions are already in Brun and Doncel, and the curvature argument uses a published log-log difference rule. The contribution is narrow. It resolves their explicit outer optimization question by proving strict unimodality and identifying the unique maximizing ratio through a certified root characterization.

## 2. Classical Reductions & Prior-Art Overlaps Explicitly Ruled Out
- **[CHECKED] The theorem admits this short reduction from Brun and Doncel and standard log-log convexity rules.
1. Corollaries 2–3 reduce the problem to one cheap link at the equal-demand equilibrium threshold. Equation (13) gives c₂/c₁ = (1+x)^m[1+ax/(1+x)].
2. With q=1/(1+x) and r=h/(1+x), direct substitution gives the normalized saving S=U−V. Strict convexity of z(1+z)^m and the opposite signs of the endpoint derivatives give a unique interior r(q) with positive saving.
3. In log coordinates, the elasticity of A is m/Σⱼ(1−r)^(-j), summed over j=0,…,m−1. Its strict decrease gives strict concavity in log r. The one-minus rule gives concavity of log(1−r/(1−q)), strict when log r is fixed and log q varies. Thus log U is strictly concave.
4. The binomial expansion expresses V as a positive sum of log-log convex terms. The standard difference rule gives log-log concavity of U−V on its positive domain. In log coordinates, log S=log U+log(1−exp(log V−log U)), so log U supplies strictness.
5. Interpolating the attained maximizing pairs gives strict concavity of log maxᵣ S(eᵘ,r) in u. The implicit function theorem and the envelope identity give its derivative G(eᵘ).
6. The bounds S≤mr and ar^(m+1)/(Bq)^m<1 force the profile to vanish at both endpoints. Hence G has exactly one zero, and the increasing q-to-γ map transfers the strict unimodality.
7. Proposition 7 excludes every larger cheap-link count. Substitution into the cost ratio and threshold demand gives the stated value and attaining instance. [Brun and Doncel](https://link.springer.com/article/10.1007/s10479-025-06648-y) [Agrawal, Diamond, and Boyd, §2.3](https://web.stanford.edu/~boyd/papers/pdf/dgp.pdf)** (Cold Red-Team #1)

## 3. Independent Computational & Symbolic Verification
Derived the worst-demand threshold directly from the routing marginal conditions and proved the stationary-point and sharpness claims uniformly for all allowed parameters. The derivation is in verify/DERIVATION.md. Exact symbolic arithmetic checked its algebraic identities. Rational interval bisection independently bracketed all 32 finite cases using derivatives in both coordinate systems.

Runnable standalone scripts bundled in [`./verify/`](./verify/):
- `python3 verify/verify_exact.py`

### Claims Independently Checked
- **`PASS`** Equal demands at the equilibrium threshold attain the worst ratio for each link configuration. At fixed cost ratio, the worst ratio is strictly largest with one cheap link.
- **`PASS`** For every allowed K, N and m, the inner root is unique with positive saving, G is strictly decreasing with exactly one zero, and the stated cost ratio and equal demands attain the sharp price of anarchy.
- **`PASS`** All 32 stated parameter cases have exactly one feasible stationary pair, with opposite exact derivative signs at the bracket endpoints. For m=2, K=5 and N=10, the minimized cost ratio has negative derivative at x=2 and positive derivative at x=3.

## 4. Independent Referee, Scope & Transparency Notes
- **Venue Calibration Note**: 预计 L2（Operations Research Letters）/ 备选 L1（Annals of Operations Research）. A theorem-led note that answers Brun and Doncel’s explicit §5 question for every integer m, K, N ≥ 2 in their two-type, common shifted-power parallel-link model. It proves strict unimodality, identifies the unique maximizing cost ratio, and gives an attained sharp price of anarchy by a certified root characterization. The new mathematical step is recognizing and proving strict log-log concavity of the normalized saving profile after the published demand and topology reductions. [Brun and Doncel, §5](https://link.springer.com/article/10.1007/s10479-025-06648-y), [Agrawal, Diamond, and Boyd, §2.3](https://web.stanford.edu/~boyd/papers/pdf/dgp.pdf)

Annals is a medium-risk fallback. Its eight-paper Crossref benchmark gives an exact audience match in Brun and Doncel. The recent bandit and risk-sensitive equilibrium papers cover broader game models. The bilevel equilibrium and park-and-loop papers add reusable algorithms, with an extensive computational comparison in the park-and-loop paper. The case for an Annals submission rests on completing the source paper’s extremal characterization. Its main desk-screen risk is whether that completion has enough standalone weight. [Brun and Doncel](https://doi.org/10.1007/s10479-025-06648-y), [Multi-armed bandit games](https://doi.org/10.1007/s10479-024-06336-3), [Risk-sensitive Markov-perfect equilibrium](https://doi.org/10.1007/s10479-025-06686-6), [Forward–backward–forward dynamics for bilevel equilibrium problem](https://doi.org/10.1007/s10479-024-06345-2), [A branch-cut-and-price algorithm for the park-and-loop routing problem](https://doi.org/10.1007/s10479-026-07297-5)
- **Caveat [MINOR] (`Proof Note §3, Step 1`)**: The equal-demand reduction is stated in Brun and Doncel §3.1, equations (8)–(9). Corollary 2 locates the worst total demand after that reduction. Both results apply here. [Brun and Doncel](https://link.springer.com/article/10.1007/s10479-025-06648-y)
- **Caveat [MINOR] (`prove_work/check.py`)**: The checker can print PASS under Python optimization even though optimization removes most certification assertions. With assertions enabled, all 32 cases passed under SymPy 1.14.0. The denominator clearing is valid on x > 0, the feasible-root filter enforces 0 < h < x exactly, and the transformed derivative checks use rational arithmetic.

---
_Published openly for peer scrutiny under AutoResearch 2.0 (Yiheng Fang, New York University). All code and audit records are archived alongside the Zenodo preprint._

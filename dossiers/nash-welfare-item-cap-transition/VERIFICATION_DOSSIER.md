# Verification & Adversarial Audit Dossier
## `nash-welfare-item-cap-transition`

> **Verification Status**: Automated Dual-Model Cold Audit (`gpt-6.2-astra` + `gpt-6.3-astra`) + Host LaTeX Build + Cold Referee (`MINOR_REVISION`) — **Pending Final Human Mathematician Sign-Off**.
> **Target Calibration**: **L3 (Games and Economic Behavior)** · Backup: **L2 (Social Choice and Welfare)** · Desk-Reject Risk: `HIGH`

---

## 1. Main Theorem & Scope Integrity
- **Scope Narrowed from Motivating Problem**: `NO`
- **Proved Theorem**: For every fixed c > 0, lim_{n→∞} P_n(c)/√n = max_{b≥1, b∈ℤ} bc/[1+b(b−1)c²], with transitions exactly at c = 1/√(b(b+1)). The theorem holds for arbitrary finite numbers of goods.
- **Scope Audit Note**: The theorem resolves the original conjecture in full, preserving every fixed c>0, arbitrary finite goods, positive attainable Nash product, and worst-case tie-breaking among Nash maximizers. The transition points are correct. The supplied proof ends mid-sentence, but its construction immediately gives W≥bpd and bpd/√n→bc, completing the lower bound. No substantive mathematical gap was identified.

## 2. Adversarial Stress-Test Record (What Tried to Break This Proof)
### Caught & Resolved During Pipeline Review
- `2026-12-29T15:19:48Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`

### Independent Cold-Review Clearances
- **[Cold Audit A (gpt-6.2-astra, Adversarial + Code)] Verdict: PASS**: The sharp limit and the stated transition points follow. At a transition, the scalar bound remains valid when its derivative vanishes, and exactly the two adjacent integer indices maximize the formula. In Lemma 2, starting the exchange at the last path vertex in D leaves every donor outside the suffix. Their combined product factor is at least 1/2, which suffices for the contradiction. The upper bound is uniform over all finite goods sets and all Nash maximizers. The lower bound needs only the exhibited allocation to be a maximizer, so welfare ties cause no gap. Both scripts passed. The new verify/audit_a_check.py checked 546 scalar cases, 135 exact four-agent Nash maximizers, and 48 construction rounding cases.
- **[Cold Audit B (gpt-6.3-astra, Independent Math + Novelty)] Verdict: PASS**: The proof is rigorous and establishes the claimed sharp asymptotic formula, including every transition point. The scalar optimization in Lemma 1, the discounted bundle-exchange argument in Lemma 2, the uniform error estimates, and the matching constructions all check out. Positivity, endpoint cases, finite termination, Nash-product ties, and arbitrary finite numbers of goods are handled correctly. Live literature searches identified related foundational results but no previous proof or routine corollary yielding this formula. The discounted exchange argument and discrete extremal-share optimization constitute a genuinely nontrivial contribution.

## 3. Novelty Boundary & Prior-Work Comparison
Fresh searches found no prior proof of the capped asymptotic formula. The closest predecessor, [Bei et al. (2021)](https://arxiv.org/abs/1905.04910), establishes Θ(n) for unrestricted MNW and its strong price. The present theorem obtains a genuinely sharper parameter-dependent result with infinitely many transitions. Five recent journal benchmarks support the calibration. In Games and Economic Behavior, [Igarashi and Meunier (2026)](https://doi.org/10.1016/j.geb.2026.06.013) establish constrained fair-allocation existence and algorithms using a new KKM argument, [Garg, Tao and Végh (2026)](https://doi.org/10.1016/j.geb.2026.03.004) derive tight equilibrium–Nash welfare guarantees for broad utility classes, and [Goko et al. (2024)](https://doi.org/10.1016/j.geb.2023.12.006) combine truthfulness, efficiency and bounded subsidies. These papers have broader economic or algorithmic implications, although the present sharp transition theorem is competitive in extremal precision. In Social Choice and Welfare, [Montanari et al. (2025)](https://doi.org/10.1007/s00355-025-01599-6) develop weighted fairness guarantees for submodular valuations, while [Brandl, Suksompong and Teh (2026)](https://doi.org/10.1007/s00355-026-01685-3) characterize Nash welfare rules on binary domains. The present contribution is competitive with these specialist benchmarks. L3 is an ambitious submission because the economic motivation for the critical cap requires development. L2 is the strongest natural fit. The novelty search provides reasonable evidence of originality without establishing absolute priority.

### Specific Prior Results Checked Against This Theorem
- Bei, Lu, Manurangsi and Suksompong, The Price of Fairness for Indivisible Goods. Lemma 5.1 proves the welfare floor of one, and Theorem 5.2 gives linear-order prices for unrestricted indivisible goods. https://arxiv.org/abs/1905.04910
- Bertsimas, Farias and Trichakis, The Price of Fairness. Their proportional-fairness result concerns convex utility sets. Neither cited result establishes the singleton-cap transition. https://doi.org/10.1287/opre.1100.0865
- Bei, Lu, Manurangsi and Suksompong, [The Price of Fairness for Indivisible Goods](https://arxiv.org/pdf/1905.04910), Lemma 5.1 and Theorem 5.2. Establishes the welfare floor S≥1 and the uncapped Θ(n) strong price of MNW.
- Caragiannis et al., [The Unreasonable Fairness of Maximum Nash Welfare](https://www.cs.toronto.edu/~nisarg/teaching/2556s19/papers/mnw.pdf), Theorem 3.2 and Section 4. Provides precedent for single-good Nash-product comparisons.
- Caragiannis, Gravin and Huang, [Envy-Freeness Up to Any Item with High Nash Welfare](https://arxiv.org/abs/1902.04319), Definitions 1–2 and Section 6. Studies small-item assumptions and Nash-welfare guarantees for EFX under a different scaling and objective.
- [Tight Bounds for the Price of Fairness](https://arxiv.org/abs/2311.18339). Studies proportional fairness over convex utility sets, whose assumptions do not generally hold for indivisible allocations.

## 4. Reproducible Computational Verification
All verification scripts are bundled in `./verify/` and were executed by the host in isolation:

| Script | Command | Exit | Key Output |
|---|---|---:|---|
| `audit_a_check.py` | `python3 verify/audit_a_check.py` | `0` | `Scalar ratio checks: 546 / Exact four-agent market checks: {'winners': 135, 'discounts': 14, 'tied_credits': 6, 'tied_welfares': 24} / Const` |
| `check_main.py` | `python3 verify/check_main.py` | `0` | `Scalar partition optima checked on 72 grids, including 12 transitions. / Checked 118784 personal-good assignments for b=1,...,5. / Checked 1` |

## 5. Manuscript Build & Cold Referee Summary
- **LaTeX Build**: `pdflatex + bibtex` passed (`main.pdf`: `303,626` bytes, `0` undefined citations, `0` undefined references, `0` severe overfull boxes).
- **Cold Referee (`gpt-6.2-astra`)**: **`MINOR_REVISION`** — Theorem 1 proves the stated coefficient and all transition points for arbitrary finite sets of goods. The upper bound applies to every Nash maximizer, and the matching instances give every maximizer the same utility vector, which establishes the tie-breaking claim. The abstract and introduction use appropriate scholarly language, and the five references appear consistent with the results attributed to them. The supplied text ends mid-sentence in Proposition 1, and workspace access was blocked, so the end of that proof and the AI-assistance disclosure remain unverified.
- **Minor Items Flagged Before Journal Submission**:
  - Include the complete ending in the sign-off copy so the author can check both regimes of Proposition 1 and confirm that the disclosure accurately describes how AI assisted the work.
  - In the introduction, change “the worst examples successively use” to “our matching examples successively use.” Theorem 1 identifies the maximizing integer and exhibits examples attaining the limit. A characterization of all asymptotically extremal instances would be a stronger claim.

## 6. 20-Minute Human Expert Reading Map
1. Lemma 1. Check the endpoint argument for H(s). When 2ak < 1, the inequality (k+1)ρ < 1 makes s = ρ feasible, so concavity applies to all k+1 shares. When 2ak = 1, H is constant and s = 0 suffices.
2. Lemma 2. Trace the exchange from the last vertex of D on the path. Removing its bundle from C puts every donor of B outside the path. Their combined product factor is at least 1 − Σ_{g∈B} r_g ≥ 1/2, even if several goods come from one donor.
3. Theorem 1, upper bound. Verify that the contribution from highest valuers in D leaves the term Fτ²W. Moving it to the left gives an eventually positive coefficient independent of the number of goods, which permits taking the supremum before the limit superior.
4. Theorem 1, lower bound and transitions. For b ≥ 2, the strict inequality e > (b−1)d makes every transfer with t > 0 reduce the product. For b = 1, positivity forces each personal good to stay with its owner. The sign of 1−b(b+1)c² then gives exactly the stated adjacent ties.
5. Proposition 1. In the complete proof, check that L divisible by n permits each specialist to attain k/n and each remaining agent 1/n simultaneously, with the equality condition fixing those utilities at every maximizer. For the large-cap regime, check that the estimates also cover δ_n bounded away from zero, including δ_n = 1.

---
_AI Assistance Transparency: This manuscript and verification dossier were developed with OpenAI Codex (`gpt-6.3-astra` / `gpt-6.2-astra`) under an isolated dual-model cold-audit pipeline. All artifacts are published openly for independent community inspection._

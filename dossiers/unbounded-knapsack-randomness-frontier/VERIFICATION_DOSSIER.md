# Verification & Adversarial Audit Dossier
## `unbounded-knapsack-randomness-frontier`

> **Verification Status**: Automated Dual-Model Cold Audit (`gpt-6.2-astra` + `gpt-6.3-astra`) + Host LaTeX Build + Cold Referee (`ACCEPT`) — **Pending Final Human Mathematician Sign-Off**.
> **Target Calibration**: **L3 (ACM Transactions on Algorithms)** · Backup: **L3 (SIAM Journal on Computing)** · Desk-Reject Risk: `HIGH`

---

## 1. Main Theorem & Scope Integrity
- **Scope Narrowed from Motivating Problem**: `NO`
- **Proved Theorem**: The optimal unrestricted randomized competitive ratio is c = 1 + ln 2. As ε ↓ 0, B(ε) = K + q(⌊z⌋ + 2(1 − 2^{−{z}})) + o(1), with q, z and K as conjectured. The exact hard-budget ratio is also proved for every integer b ≥ 0.
- **Explicitly Remaining Open**: None. Both the original conjecture and the hard-budget theorem are proved under the stated model.
- **Scope Audit Note**: The proof establishes the original conjecture in full, including the additive constant, periodic correction, adaptive fair-bit model, unknown horizon and oblivious adversary. It additionally establishes the exact hard-budget ratio for every integer b ≥ 0. No material proof gap or hidden restriction was identified. The literature search found no prior proof of the complete expected-bit asymptotic. [Böckenhauer et al. (2025)](https://link.springer.com/article/10.1007/s00224-025-10215-0) left the unrestricted ratio unresolved. The manuscript appropriately acknowledges that [Tan et al.](https://arxiv.org/pdf/2310.06166) and [Sun et al.](https://rboutaba.cs.uwaterloo.ca/Papers/Conferences/2023/sun-wine24.pdf) already supply the corresponding selection thresholds and finite-supply equation. The principal novelty is the sharp adaptive randomness lower bound and matching dyadic construction, together with the extension to arbitrary knapsack inputs.

## 2. Adversarial Stress-Test Record (What Tried to Break This Proof)
### Caught & Resolved During Pipeline Review
- `2026-12-29T13:52:46Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T13:55:00Z` — `audit_b_done` flagged **`REVISE`** (next stage: `AUDIT`)
- `2026-12-29T13:58:48Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T14:02:06Z` — `audit_b_done` flagged **`REVISE`** (next stage: `AUDIT`)
- `2026-12-31T06:19:58Z` — `prove` R2 returned **`PROVED`** -> `AUDIT`

### Independent Cold-Review Clearances
- **[Cold Audit A (gpt-6.2-astra, Adversarial + Code)] Verdict: PASS**: Both theorems hold in the stated model. The ascending-input argument constrains individual terminal strings even when bit reads are delayed, and its error bound is uniform over algorithms before taking the infimum. The matching construction recovers K and the periodic correction on both sides of every integer transition. The first-small-item argument covers arbitrary prior arrivals, including size exactly 1/2. The hard-budget proof handles zero bits and tied maximizing indices. Both verification scripts passed. New exact checks in verify/audit_a_check.py covered 637 threshold-law vertex and breakpoint pairs, seven finite stopping games with matching primal and dual certificates, and 120 stopping histograms with adaptive bit reads.
- **[Cold Audit B (gpt-6.3-astra, Independent Math + Novelty)] Verdict: PASS**: The proof is rigorous under the stated model. The ascending-input argument correctly constrains individual terminal strings even for adaptive randomness. Lemma 2 validly extends the selection strategies to arbitrary knapsack inputs. The expected-depth lower bound and matching dyadic construction establish the claimed additive o(1) asymptotic uniformly across integer transitions. The hard-budget characterization also holds, including the boundary and tie cases. Live literature searches confirmed substantial acknowledged precedents for the threshold strategies and sampling trees, but found no prior proof of the full knapsack result or its sharp expected-randomness asymptotic. The latter is a genuinely nontrivial contribution.

## 3. Novelty Boundary & Prior-Work Comparison
The supplied benchmark list was empty, so I independently located five recent journal comparisons. (1) [Multi-Option Ski Rental, TALG 2026](https://doi.org/10.1145/3763239) is the closest benchmark, establishing optimal randomized competitiveness alongside learning-augmented guarantees. This manuscript offers finer randomness accounting but narrower applicability. (2) [Stochastic Online Bin Packing, TALG 2025](https://doi.org/10.1145/3728642) provides a broadly applicable approximation transfer and resolves multiple packing questions, exceeding this manuscript in methodological breadth. (3) [Online Coalition Formation, TALG 2026](https://doi.org/10.1145/3758324) analyzes multiple online models with asymptotically sharp guarantees. The present result is more precise quantitatively but covers fewer models. (4) [Order-Competitive Ratio, SICOMP 2026](https://epubs.siam.org/doi/abs/10.1137/24M1708917) introduces a performance measure and establishes tight results across several algorithm classes, demonstrating greater conceptual breadth. (5) [Online Matching with Stochastic Rewards, SICOMP 2024](https://epubs.siam.org/doi/full/10.1137/21M1454705) develops a configuration-LP technique with broader transfer potential. Overall, TALG is defensible but ambitious. SICOMP is an even more demanding alternative. The natural L1–L2 algorithm journals are excluded by the saturation constraint. The paper merits PASS on mathematical substance, although its venue prospects depend heavily on presenting adaptive randomness complexity as the central contribution.

### Specific Prior Results Checked Against This Theorem
- Böckenhauer et al., Online Unbounded Knapsack (2025), Theorems 1–4, Corollary 2, and Section 6. The paper proves the stated earlier bounds and explicitly leaves the unrestricted optimum open. https://doi.org/10.1007/s00224-025-10215-0
- Tan et al., Threshold Policies with Tight Guarantees for Online Selection with Convex Costs, Section 4.4, equations (24)–(26) and Corollary 3. The zero-cost specialization gives the hard-budget equation and geometric prices for finite-supply selection. https://arxiv.org/html/2310.06166#S4.SS4
- Sun et al., Static Pricing for Online Selection Problem and its Variants, Lemma 1 and Theorem 1. Equations (3) and (4) give the cited finite-supply thresholds and unrestricted price law. The knapsack extension and adaptive expected-bit asymptotic require the additional arguments in this proof. https://rboutaba.cs.uwaterloo.ca/Papers/Conferences/2023/sun-wine24.pdf
- Knuth and Yao, The Complexity of Nonuniform Random Number Generation (1976), pp. 357–428. Saad et al., Theorem 2.9, confirms the binary-digit characterization used for the first-acceptance mass. https://arxiv.org/html/2001.04555
- [Böckenhauer et al., Online Unbounded Knapsack (2025)](https://publications.rwth-aachen.de/record/1010281/files/1010281.pdf?version=1), Theorems 1–4, Corollary 2 and Section 6. Establishes the unrestricted lower bound and earlier upper bounds, explicitly leaving the exact ratio open.
- [Tan et al., Threshold Policies with Tight Guarantees for Online Selection with Convex Costs](https://arxiv.org/pdf/2310.06166), Section 4.4, equations (24)–(26) and Corollary 3. Contains the finite-supply selection equation underlying Theorem 2.
- [Sun et al., Static Pricing for Online Selection Problem and its Variants](https://rboutaba.cs.uwaterloo.ca/Papers/Conferences/2023/sun-wine24.pdf), Lemma 1 and Theorem 1. Contains the geometric deterministic thresholds and continuous randomized threshold distribution.
- [Saad et al., The Fast Loaded Dice Roller](https://people.csail.mit.edu/rinard/paper/popl20.sampling.pdf), Theorem 2.9. Restates the Knuth–Yao binary-expansion sampling principle used in Lemma 4.

## 4. Reproducible Computational Verification
All verification scripts are bundled in `./verify/` and were executed by the host in isolation:

| Script | Command | Exit | Key Output |
|---|---|---:|---|
| `audit_a_check.py` | `python3 verify/audit_a_check.py` | `0` | `Verified continuous probability polytopes at 637 vertex/breakpoint pairs. / Verified exact primal and dual certificates on seven unrestricte` |
| `check_main.py` | `python3 verify/check_main.py` | `0` | `b=0  k=  1  ratio=2.000000000000 / b=1  k=  1  ratio=2.000000000000 / b=2  k=  3  ratio=1.829708431025 / b=3  k=  5  ratio=1.761467412249 / ` |

## 5. Manuscript Build & Cold Referee Summary
- **LaTeX Build**: `pdflatex + bibtex` passed (`main.pdf`: `257,320` bytes, `0` undefined citations, `0` undefined references, `0` severe overfull boxes).
- **Cold Referee (`gpt-6.2-astra`)**: **`ACCEPT`** — The proofs establish the stated results in the adaptive fair-coin model. The expected-cost lower bound constrains all terminal strings on one finite input, and the matching tree attains the claimed additive o(1) even when z crosses an integer. The hard-budget proof establishes both necessity and attainment for every b. The introduction credits the existing selection thresholds and identifies the additional arguments needed for knapsack. The abstract and introduction use appropriate scholarly language.
- **Minor Items Flagged Before Journal Submission**:
  - The bibliography and in-text attributions appear consistent. I did not independently verify the equation numbers against the linked preprint versions.

## 6. 20-Minute Human Expert Reading Map
1. Lemma 1. Follow the product inequality from stopping prefixes to individual terminal strings on the same input. Including strings that never accept enlarges the product and makes the complementary masses sum to exactly 1−a.
2. Lemma 2. In the case 1−1/r < s ≤ 1/2, check how the moment bounds at 1/2 and U=2s give Pr(T>U) ≤ Pr(T=1/2)/2. This is the step that extends the selection guarantee to inputs containing small items.
3. Lemmas 4 and 5, Theorem 1. Check that the collision bound C ≤ (2ε/c²)(1+O(√ε)) gives qF(z)−o(1) at n=⌊z⌋, while lower semicontinuity gives K−o(1) for the first-item leaves. Both errors are uniform over algorithms.
4. Lemma 3, Theorem 1. In the matching tree, rounding a upward and bisecting ⌈θM⌉ intervals keeps C ≤ C*. The ε^{3/2} margin absorbs the O(ε²) product error, and continuity of F across integers preserves the additive o(1) cost.
5. Theorem 2 and Corollary 1. Check the maximizing index k=⌈N/r⌉, including the tie at integral N/r. In the corollary, h(rk/N−1)=O(N⁻²), so rounding k preserves the leading coefficient qc²/2.

---
_AI Assistance Transparency: This manuscript and verification dossier were developed with OpenAI Codex (`gpt-6.3-astra` / `gpt-6.2-astra`) under an isolated dual-model cold-audit pipeline. All artifacts are published openly for independent community inspection._

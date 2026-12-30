# Verification & Adversarial Audit Dossier
## `consecutive-cycle-saturation-four-seven`

> **Verification Status**: Automated Dual-Model Cold Audit (`gpt-6.2-astra` + `gpt-6.3-astra`) + Host LaTeX Build + Cold Referee (`ACCEPT`) — **Pending Final Human Mathematician Sign-Off**.
> **Target Calibration**: **L1 (Discrete Mathematics)** · Backup: **L1 (Graphs and Combinatorics)** · Desk-Reject Risk: `MEDIUM`

---

## 1. Main Theorem & Scope Integrity
- **Scope Narrowed from Motivating Problem**: `NO`
- **Proved Theorem**: For every integer n≥8, sat(n,{C4,C5,C6,C7})=⌈(5n−8)/4⌉. If the unique block containing a long cycle is triangle-free and G has t triangles, then e(G)≥max{⌈(5n−8)/4⌉,⌈(4n−8−t)/3⌉}, with infinitely many equality examples.
- **Explicitly Remaining Open**: None. The original conjecture is proved for every n≥8.
- **Scope Audit Note**: The main theorem resolves the original problem for every n≥8, with the exact proposed formula. The triangle-dependent inequality is a genuine additional result whose structural hypothesis is stated explicitly. The manuscript correctly attributes the upper bound and construction to Liu, Wang and Gong. No material scope reduction or overclaim was identified.

## 2. Adversarial Stress-Test Record (What Tried to Break This Proof)
### Caught & Resolved During Pipeline Review
- `2026-12-29T17:32:51Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T17:35:22Z` — `audit_b_done` flagged **`REVISE`** (next stage: `AUDIT`)
- `2026-12-29T17:37:40Z` — `audit_a_done` flagged **`REVISE`** (next stage: `PROVE`)
- `2026-12-29T17:43:18Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`

### Independent Cold-Review Clearances
- **[Cold Audit A (gpt-6.2-astra, Adversarial + Code)] Verdict: PASS**: The proof establishes sat(n,{C4,C5,C6,C7}) = ⌈(5n−8)/4⌉ for every n≥8. The cycle-group rank bound, simultaneous spoke transfers, and residual rank count cover the exceptional cases. The triangle-dependent inequality also holds, with equality for every stated pair p≥2 and t≥0 when all leaves are present. The new independent script in verify/audit_a_check.py confirmed exact minima 8, 10, 11, 12, 13, 15 for orders 8 through 13. It also checked all 256 ways to attach triangles along a single 8-cycle, 30 equality examples, and 400 saturated graphs of orders 13 through 32. All three other verification scripts passed.
- **[Cold Audit B (gpt-6.3-astra, Independent Math + Novelty)] Verdict: PASS**: The proof establishes both claimed inequalities and the equality constructions. The block reduction, weighted cycle-space lemma, simultaneous redistribution, exceptional diameter argument, and residual rank accounting are mathematically sound. An independent enumeration of all 6,561 singleton-cycle words also confirmed the numerical accounting. The literature search found the known upper bound and the exact result for r=6, but no previous proof of the matching lower bound for r=7 or the triangle-dependent refinement. These constitute a nontrivial contribution.

## 3. Novelty Boundary & Prior-Work Comparison
Fresh literature searches found no prior proof of the r=7 equality or the stated triangle-dependent refinement. [Liu, Wang and Gong (2026)](https://arxiv.org/abs/2608.18551) establish the general upper bound and equality for r=6. Their result does not imply the new lower bound, since saturation is not monotone under enlarging the forbidden family. Six published benchmarks support L1 calibration. (1) [Ma (2025)](https://doi.org/10.1016/j.disc.2025.114690) determines the exact r=5 case, the closest direct precedent. (2) [Lan et al. (2025)](https://doi.org/10.1016/j.disc.2025.114504) establish additive-constant bounds for C6 saturation, whereas this manuscript obtains exact equality for a restricted cycle family. (3) [Ma (2025)](https://doi.org/10.1016/j.disc.2025.114418) determines both the minimum and spectrum for two disjoint cycles, a broader structural conclusion. (4) [Song et al. (2026)](https://doi.org/10.1016/j.disc.2026.115107) determine W4 saturation and classify all extremizers, exceeding the present classification scope. (5) [Xu, He and Lu (2026)](https://doi.org/10.1016/j.disc.2025.114802) obtain asymptotically tight bounds and exact cases for partite cycle saturation across a broader parameter range. (6) [Gould, Kündgen and Kang (2024)](https://doi.org/10.1002/jgt.23052) determine the complete C5 spectrum and substantial odd-cycle generalizations, illustrating a stronger L2 benchmark. The weighted cycle-space argument provides genuine methodological novelty, but the principal contribution remains one additional fixed endpoint. L1 is realistic. Venue constraint exception: both recommended journals appear on the avoid list. The supplied ladder ends mid-entry and contains no realistic unsaturated graph-theory pair from different publishers. These are conditional recommendations using verified frozen tiers and distinct publishers, Elsevier and Springer. Discussiones Mathematicae Graph Theory is a plausible alternative whose frozen tier was unavailable. The empty supplied benchmark arrays were independently supplemented through literature searches.

### Specific Prior Results Checked Against This Theorem
- Yue Ma, Discrete Mathematics 348 (2025), 114690. Theorem 1.2 gives the exact result for r=5, and Conjecture 3.1 has the stated eventual quantifier. https://arxiv.org/pdf/2503.16839
- Qi Liu, Dijian Wang and Shicai Gong, arXiv:2608.18551 (2026). Theorem 1.2 supplies the r=7 upper bound. Theorem 1.3 proves equality for r=6. Sections 2 and 4 confirm the construction and the strict examples for odd r≥11. https://arxiv.org/pdf/2608.18551
- Yue Ma, [Minimum saturated graphs without 4-cycles and 5-cycles](https://arxiv.org/pdf/2503.16839), Discrete Mathematics 348 (2025), 114690. Theorem 1.2 and Conjecture 3.1 establish the preceding result and conjectural context.
- Qi Liu, Dijian Wang and Shicai Gong, [Minimizing the number of edges in C[4,6]-saturated graphs](https://arxiv.org/pdf/2608.18551), arXiv:2608.18551 (2026). Theorems 1.2 and 1.3 establish the general upper bound and equality for r=6. Sections 2 and 4 provide the related constructions. The manuscript appropriately credits these results.

## 4. Reproducible Computational Verification
All verification scripts are bundled in `./verify/` and were executed by the host in isolation:

| Script | Command | Exit | Key Output |
|---|---|---:|---|
| `audit_a_check.py` | `python3 verify/audit_a_check.py` | `0` | `n=8: exact minimum 8 (23 free trees) / n=9: exact minimum 10 (47 free trees) / n=10: exact minimum 11 (106 free trees) / n=11: exact minimum` |
| `check_accounting.py` | `python3 verify/check_accounting.py` | `0` | `All 6561 words and intersection checks passed.` |
| `check_constructions.py` | `python3 verify/check_constructions.py` | `0` | `All construction checks passed.` |
| `check_cores.py` | `python3 verify/check_cores.py` | `0` | `2 2 {'kernels': 1, 'weights': 2, 'max_score': 11} / 3 2 {'kernels': 1, 'weights': 1, 'max_score': 14} / 3 3 {'kernels': 1, 'weights': 3, 'ma` |

## 5. Manuscript Build & Cold Referee Summary
- **LaTeX Build**: `pdflatex + bibtex` passed (`main.pdf`: `255,631` bytes, `0` undefined citations, `0` undefined references, `0` severe overfull boxes).
- **Cold Referee (`gpt-6.2-astra`)**: **`ACCEPT`** — The proof establishes the formula for every n ≥ 8, including the separate construction for n = 9. The triangle-free block refinement and both claims of strict sharpness hold after rounding. The abstract and introduction accurately describe the results and use an appropriate scholarly tone.
- **Minor Items Flagged Before Journal Submission**:
  - The citation statements are internally consistent. I could not independently verify the bibliographic records or theorem numbers against the cited preprints. Those locators merit a check at author sign-off.

## 6. 20-Minute Human Expert Reading Map
1. Lemma 2.1 and Theorem 1. Check why a witnessing path between the ends of two incident plain edges must avoid their common vertex. This forces an 8-cycle and also gives a quick check on saturation of the n = 9 construction.
2. Lemma 4.1. In the quotient by the current span, the j selected cycles gain exactly j−1 in rank. Their nonzero sum accounts for at least eight units of old edge weight, and each new edge occurs an even number of times.
3. Lemma 5.1. Focus on the singleton gap with one shared edge, one triangle step and exactly two marked vertices. A competing request would put z at distance four from both ends of the six-edge private path, forcing its midpoint to be at distance seven from z.
4. Lemmas 6.1–6.3 and Proposition 3.3. Trace a type (B) group through the incidence count. Its two closing-step endpoints give one incidence, restoring its private path adds seven edges and five vertices, and the diameter argument forces degree-two group nodes to have intersecting neighbor sets.
5. Lemma 7.1 and Theorem 2. With multiple groups, the shared edges in each union have minimum degree two and hence contain at least eight edges. Check the two strict comparisons after rounding using G_{p,t,0} with p ≥ 6 and G_{2,t,3} with t ≥ 2.

---
_AI Assistance Transparency: This manuscript and verification dossier were developed with OpenAI Codex (`gpt-6.3-astra` / `gpt-6.2-astra`) under an isolated dual-model cold-audit pipeline. All artifacts are published openly for independent community inspection._

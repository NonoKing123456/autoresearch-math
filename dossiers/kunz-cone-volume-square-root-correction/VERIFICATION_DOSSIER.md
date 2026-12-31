# Verification & Adversarial Audit Dossier
## `kunz-cone-volume-square-root-correction`

> **Verification Status**: Automated Dual-Model Cold Audit (`gpt-6.2-astra` + `gpt-6.3-astra`) + Host LaTeX Build + Cold Referee (`ACCEPT`) — **Pending Final Human Mathematician Sign-Off**.
> **Target Calibration**: **L4 (Geometric and Functional Analysis)** · Backup: **L3 (IEEE Transactions on Information Theory)** · Desk-Reject Risk: `HIGH`

---

## 1. Main Theorem & Scope Integrity
- **Scope Narrowed from Motivating Problem**: `NO`
- **Proved Theorem**: For absolute constants 0<c<C and every sufficiently large prime p, exp(c√p) ≤ 4^{p−1}V_p = 4^{p−1}(p−2)!γ(p) ≤ exp(C√p).
- **Scope Audit Note**: The proved theorem matches the original problem exactly, including both exponential bounds, absolute constants and every sufficiently large prime. The additional counting identity is correctly normalized. No leading constant in the square-root exponent is claimed. The supplied proof appears complete on editorial inspection, subject to the technical checks below.

## 2. Adversarial Stress-Test Record (What Tried to Break This Proof)
### Caught & Resolved During Pipeline Review
- `2026-12-29T13:12:06Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T13:16:01Z` — `audit_b_done` flagged **`REVISE`** (next stage: `PROVE`)
- `2026-12-29T13:19:59Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T13:22:41Z` — `audit_b_done` flagged **`REVISE`** (next stage: `AUDIT`)
- `2026-12-31T06:11:25Z` — `prove` R2 returned **`PROVED`** -> `AUDIT`

### Independent Cold-Review Clearances
- **[Cold Audit A (gpt-6.2-astra, Adversarial + Code)] Verdict: PASS**: The proof establishes both square-root bounds and the identity V_p=(p−2)!γ(p). The lower bound accounts for repeated inputs separately and retains a positive coefficient of √n. In the upper bound, the tail-entropy estimate takes the sequence limit at fixed L before sending L to infinity. The exposure argument obtains the entropy and violation bounds on one conditioning where the distance lower bound holds for every b, including the b subsequently chosen by stability. I replaced verify/audit_a_check.py with an independent script. It computed V_7=1633/302400 by exact rational arithmetic in two triangulation orders, checked the exposure inequality over the full sampling range for unequal-volume box models at p=7 and p=11, and tested 97 scales for repeated and distinct inputs. All four verification scripts passed.
- **[Cold Audit B (gpt-6.3-astra, Independent Math + Novelty)] Verdict: PASS**: The proof is rigorous. The lower bound, entropy stability lemma, random exposure estimate, simultaneous conditioning argument, and counting interpretation all withstand independent scrutiny. In particular, the tail estimates retain the required uniform little-o bounds, and the exposure argument achieves the square-root scale without logarithmic loss. Live literature searches found no prior proof or routine corollary establishing the claimed correction. The stability lemma and its application constitute a substantial original contribution.

## 3. Novelty Boundary & Prior-Work Comparison
Fresh searches found no prior proof of the square-root correction. [Kaplan–O’Neill (2021)](https://arxiv.org/pdf/1912.03741#page=17) establish the volume interpretation. [Li (2023)](https://arxiv.org/abs/2208.14587) treats fixed depth, which does not yield this coefficient asymptotic. [Kozma et al. (2024)](https://doi.org/10.1214/22-AIHP1262) provide the closest methodological precedent, obtaining a sharp-order logarithmic volume correction for metric polytopes. Their convex stability theorem does not directly cover the transformed Kunz constraints. The six-constraint stability argument and common-interval recovery constitute substantial new work. Both supplied benchmark lists were empty, so five candidate-journal papers were independently located. GAFA's [Sharp Bound for the Erdős–Straus Non-averaging Set Problem (2025)](https://doi.org/10.1007/s00039-025-00728-8) resolves a more established extremal problem, while [Affirmative Resolution of Bourgain’s Slicing Problem (2025)](https://doi.org/10.1007/s00039-025-00718-w) has substantially broader geometric significance. IEEE TIT's [Information Inequalities via Ideas from Additive Combinatorics (2025)](https://doi.org/10.1109/TIT.2025.3557796) develops general equivalences, [Entropic Additive Energy and Entropy Inequalities for Sums and Products (2026)](https://doi.org/10.1109/TIT.2026.3653549) develops reusable differential-entropy inequalities, and [An Entropy Power Inequality for Dependent Variables (2024)](https://doi.org/10.1109/TIT.2024.3385728) establishes a general conditional-entropy inequality. The present paper has comparable technical substance but a narrower application. Its intrinsic calibration is approximately L3 specialist combinatorics. GAFA is an ambitious reach under the saturation exclusions, and IEEE TIT is defensible if the entropy stability contribution is foregrounded. Neither is a safe placement.

### Specific Prior Results Checked Against This Theorem
- Kaplan and O’Neill, Numerical semigroups, polyhedra, and posets I. Theorem 1.3, Definition 3.1, and equation (6.1) confirm the quasipolynomial and relative-volume claims. https://arxiv.org/abs/1912.03741
- Kozma, Meyerovitch, Peled, and Samotij, The bounded diameter of a random metric space. Sections 4.2–4.3 give the related local-lemma and entropy arguments for metric polytopes. Their Theorem 3.1 requires convexity, and the submitted proof supplies its own stability lemma for the cyclic product constraints. https://arxiv.org/abs/2104.01689
- [Kaplan and O’Neill, Numerical semigroups, polyhedra, and posets I: the group cone](https://arxiv.org/pdf/1912.03741#page=17). Equation (6.1) establishes the leading-coefficient volume identity, without the claimed asymptotic estimate.
- [Kozma, Meyerovitch, Peled and Samotij, What does a typical metric space look like?](https://arxiv.org/pdf/2104.01689). Theorem 3.1 and Sections 4.2–4.3 provide closely related entropy and exposure techniques. Their convexity hypothesis prevents direct application to the multiplicative constraints here.
- [Sean Li, Counting numerical semigroups by Frobenius number, multiplicity, and depth](https://arxiv.org/pdf/2208.14587). Theorem 1.3 concerns fixed-depth enumeration and does not establish the proposed square-root correction.

## 4. Reproducible Computational Verification
All verification scripts are bundled in `./verify/` and were executed by the host in isolation:

| Script | Command | Exit | Key Output |
|---|---|---:|---|
| `audit_a_check.py` | `python3 verify/audit_a_check.py` | `0` | `97 exact enclosures for distinct and repeated inputs down to delta=2^-100 / p=3: 2 rays, exact V=1/3, cube hits=66674/200000 / p=5: 8 rays, ` |
| `check_main.py` | `python3 verify/check_main.py` | `0` | `Symmetric residue subsets checked: 2926 / Feasible six-coordinate boxes checked: 5000 / Exposure checked for p=7, 250 feasible ternary state` |
| `check_normalization.py` | `python3 verify/check_normalization.py` | `0` | `V_5 = 2/45, relative volume = 1/135 / Third differences agree on all 30 classes at three starting points each.` |
| `check_selection.py` | `python3 verify/check_selection.py` | `0` | `525 feasible boxes, 5396 conditioning classes / t=0.05  selected mass=0.967323  conditional mean H=-1.520053 / t=0.10  selected mass=0.90229` |

## 5. Manuscript Build & Cold Referee Summary
- **LaTeX Build**: `pdflatex + bibtex` passed (`main.pdf`: `315,766` bytes, `0` undefined citations, `0` undefined references, `0` severe overfull boxes).
- **Cold Referee (`gpt-6.2-astra`)**: **`ACCEPT`** — The manuscript proves the stated two-sided bound. Proposition 2.1 accounts separately for repeated inputs, and the upper bound preserves the error scales needed to apply the stability lemma after conditioning. The appendix independently establishes the normalization V_p = (p−2)!γ(p). The leading constant is correctly left open. The abstract and introduction use appropriate scholarly language, and the cited works fit their stated roles.

## 6. 20-Minute Human Expert Reading Map
1. Lemma 3.1 (3 minutes). Trace the factor 1/t to conditioning on the presence of the first input block. For each of the three mutual information terms, the specified coordinate and block determine at most two ordered triples.
2. Lemma 4.2 (4 minutes). Check the discarded-tail entropy estimate. The mean tail mass is o(D), the mean comparison integral is O_L(D), and weighted Jensen gives o(D) for fixed L. Taking L to infinity afterward removes the remaining O(D/√L) term.
3. Lemma 4.3 (4 minutes). Check the centering by μ in the missing-completion estimate. It makes the error proportional to the mean deviation B, so the two inequalities for A and B imply both are o(D) even when the proportion of missing completions exceeds D.
4. Lemma 4.1 (4 minutes). In the final tail argument, fix a low output or a high input. Each has at least n/2 completions with two suitable partner coordinates, producing the t⁻² tail bound. Integration above D then turns o(D³) into o(D³ᐟ²).
5. Lemma 5.2 and Proposition 5.1 (5 minutes). Check that the distance lower bound holds simultaneously for every b after exposure. Then use the pointwise entropy bound H ≤ 17D to select an outcome that also retains the entropy hypothesis of Lemma 4.1. This permits the final interval b to depend on the selected marginals.

---
_AI Assistance Transparency: This manuscript and verification dossier were developed with OpenAI Codex (`gpt-6.3-astra` / `gpt-6.2-astra`) under an isolated dual-model cold-audit pipeline. All artifacts are published openly for independent community inspection._

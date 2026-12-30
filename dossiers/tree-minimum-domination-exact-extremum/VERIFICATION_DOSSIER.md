# Verification & Adversarial Audit Dossier
## `tree-minimum-domination-exact-extremum`

> **Verification Status**: Automated Dual-Model Cold Audit (`gpt-6.2-astra` + `gpt-6.3-astra`) + Host LaTeX Build + Cold Referee (`MINOR_REVISION`) — **Pending Final Human Mathematician Sign-Off**.
> **Target Calibration**: **L3 (Mathematics of Computation)** · Backup: **L1 (Information Processing Letters)** · Desk-Reject Risk: `HIGH`

---

## 1. Main Theorem & Scope Integrity
- **Scope Narrowed from Motivating Problem**: `NO`
- **Proved Theorem**: For every integer k ≥ 8, M(2k+1) = 5^k + 3^k and M(2k+2) = 11·5^(k−1) + 7·3^(k−1).
- **Scope Audit Note**: The final theorem exactly matches both original formulas, including the threshold k ≥ 8. This covers every domination number g ≥ 17 without additional structural assumptions. The supplied proof is truncated during Lemma 2, and workspace access was blocked. I independently reproduced the finite certificate, checked its inductive extension and enumerated both extremal constructions.

## 2. Adversarial Stress-Test Record (What Tried to Break This Proof)
### Caught & Resolved During Pipeline Review
- `2026-12-29T16:07:17Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T16:09:58Z` — `audit_b_done` flagged **`REVISE`** (next stage: `AUDIT`)
- `2026-12-29T16:13:30Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`

### Independent Cold-Review Clearances
- **[Cold Audit A (gpt-6.2-astra, Adversarial + Code)] Verdict: PASS**: The proof establishes both formulas for every k ≥ 8. The rooted reduction covers every tree, and the induction preserves the two coefficients 5^h − 3^h and 3^h for every cost split. The new independent script in verify/audit_a_check.py verified all 324,866 indexed closure cases by exact rational polygon clipping. A separate computation retaining unrestricted child configurations recovered M(17) = 397,186 and M(18) = 874,684 and agreed with both formulas through g = 30. It also confirmed that both formulas fail at k = 7. Both constructions attain the claimed counts. The cited papers support their attributed results, and the appendix matches the executed verifier.
- **[Cold Audit B (gpt-6.3-astra, Independent Math + Novelty)] Verdict: PASS**: The proof is rigorous and establishes both claimed formulas for every k ≥ 8. The rooted recurrences, cost-preserving reductions, cone monotonicity, separation argument, finite closure criterion, and two-scale induction are correct. Independent exact-integer verification reproduced all small-list sizes and all 18,596,860 closure comparisons with zero violations. The boundary values M(17) = 397186 and M(18) = 874684 also agree. Live literature searches found no prior proof or routine derivation of the exact bounds. The two-scale convex certificate constitutes a substantive contribution beyond the known exponential-rate bound.

## 3. Novelty Boundary & Prior-Work Comparison
Fresh searches found no prior proof of either exact maximum. [Petr, Portier and Versteegen (2024)](https://doi.org/10.1002/jgt.23107) establish the exponential upper bound, the odd construction and a weaker even construction. [Rote (2019)](https://arxiv.org/abs/1903.04517) supplies methodological precedent for convex certificates. [Allagan et al. (2026)](https://arxiv.org/abs/2601.03485) address selected tree families. Five journal benchmarks support the calibration. Mathematics of Computation published [Occupancy fraction counterexamples (2026)](https://doi.org/10.1090/mcom/4121), a comparable computational extremal investigation, [Few Hamiltonian cycles (2024)](https://doi.org/10.1090/mcom/3943), which resolves several structural questions, and [Counting realizations of rigid graphs (2024)](https://doi.org/10.1090/mcom/3886), which develops a broader counting framework. Information Processing Letters published [Maximum linear arrangement on trees (2024)](https://doi.org/10.1016/j.ipl.2023.106400), combining exact tree extremals with linear-time algorithms, and [Graph isolation and extremal graphs (2025)](https://doi.org/10.1016/j.ipl.2024.106521), combining extremal characterization with algorithmic results. The present theorem is a substantial exact refinement with a distinctive two-scale certificate. Its narrow application makes L3 ambitious. The AMS primary is defensible if the certificate is presented as a reproducible computational method. The Elsevier backup requires concise presentation and explicit algorithmic relevance. Both respect the saturation exclusions.

### Specific Prior Results Checked Against This Theorem
- Petr, Portier and Versteegen (2024), Theorems 1.2 and 2.11, prove the forest upper bound and give the stated earlier constructions. https://arxiv.org/pdf/2206.13182
- Rote (2019), Sections 6.2–6.4, develops the bilinear convex-hull method for inclusion-minimal dominating sets at fixed tree order. https://arxiv.org/pdf/1903.04517
- [Petr, Portier and Versteegen (2024), Theorems 1.2 and 2.11](https://arxiv.org/pdf/2206.13182) establish the forest upper bound 5^(g/2), the same odd construction, and a weaker even construction. Neither exact upper bound follows directly.
- [Rote (2019), Sections 6.2–6.4](https://arxiv.org/pdf/1903.04517) develops the bilinear convex-hull method for inclusion-minimal dominating sets indexed by tree order. The present two-scale certificate addresses a distinct extremal problem.
- [Alvarado, Dantas, Mohr and Rautenbach (2018)](https://arxiv.org/abs/1804.00158) establishes an earlier, weaker exponential upper bound for minimum dominating sets in forests.
- [Dominion in trees (2026)](https://pisrt.org/psr-press/journals/odam/04-vol-9-2026-issue-2/dominion-in-trees-structural-forcing-fibonacci-growth-and-periodic-rigidity/) gives exact results for particular tree families without resolving the unrestricted extremum.

## 4. Reproducible Computational Verification
All verification scripts are bundled in `./verify/` and were executed by the host in isolation:

| Script | Command | Exit | Key Output |
|---|---|---:|---|
| `audit_a_check.py` | `python3 verify/audit_a_check.py` | `0` | `All finite inclusions passed rational polygon clipping: {'X': [7352, 106626], 'D': [5024, 96820], 'Z': [7342, 101702]} / Unrestricted child ` |
| `check_counts.py` | `python3 verify/check_counts.py` | `0` | `Rooted trees checked: 1205 / Both branches and both constructions checked for 8 <= k <= 100.` |
| `check_main.py` | `python3 verify/check_main.py` | `0` | `1 1 1 1 2 / 2 2 2 1 4 / 3 3 4 2 8 / 4 3 7 4 18 / 5 7 14 8 40 / 6 12 20 8 84 / 7 15 30 18 176 / 8 15 36 18 372 / 9 22 47 23 808 / 10 26 54 21` |

## 5. Manuscript Build & Cold Referee Summary
- **LaTeX Build**: `pdflatex + bibtex` passed (`main.pdf`: `279,482` bytes, `0` undefined citations, `0` undefined references, `0` severe overfull boxes).
- **Cold Referee (`gpt-6.2-astra`)**: **`MINOR_REVISION`** — The stated recurrence and certificate establish Theorem 1 for both parities. An independent integer calculation reproduced every entry in the small-cost table and all 18,596,860 comparisons in Lemma 5, with zero violations. The constructions attain the resulting upper bounds, and the values at k = 7 establish sharpness of the threshold. The supplied text ends mid-sentence in Lemma 6, so the manuscript’s closing proof text, appendix listing, and AI-assistance disclosure remain unverified.
- **Minor Items Flagged Before Journal Submission**:
  - Before sign-off, inspect the complete PDF for the appendix listing and an AI-assistance disclosure that accurately describes the assistance used and the human authors’ verification.
  - The abstract and introduction state the scope accurately and use appropriate scholarly language. The cited works are consistent with the topics attributed to them. The PPV theorem numbers are explicitly identified as preprint numbers.

## 6. 20-Minute Human Expert Reading Map
1. Proposition 3 and Corollary 4. Check the case of two or more Z children. Replacing each by its child forest preserves the child cost and bounds the first coordinate, so J(d,L) bounds all three root counts. Rooting at a leaf’s neighbor then gives the upper bound for every nontrivial tree.
2. Lemma 5. Check that the normal list includes the coordinate vectors and all within-list differences from both hulls. Their pairwise cross products cover every vertex direction of the subdivided weight triangle, which makes the finite comparisons exhaustive.
3. Lemma 6. Follow the induction order X,D,Z when an input has the same cost as the output. In the bilinear expansion, only the pair (1,1) contributes to the second hull, giving its required coefficient of 3^(h+ℓ+m).
4. Theorem 1. Check the final projection onto the second coordinate. At base cost 17 the maxima for e = 0,1 are 390625 and 397186. At base cost 18 they are 859375 and 874684. Their differences are 3^8 and 7·3^7, respectively, yielding exactly the smaller term in each attained bound.

---
_AI Assistance Transparency: This manuscript and verification dossier were developed with OpenAI Codex (`gpt-6.3-astra` / `gpt-6.2-astra`) under an isolated dual-model cold-audit pipeline. All artifacts are published openly for independent community inspection._

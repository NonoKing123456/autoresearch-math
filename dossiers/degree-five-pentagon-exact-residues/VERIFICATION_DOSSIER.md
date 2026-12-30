# Verification & Adversarial Audit Dossier
## `degree-five-pentagon-exact-residues`

> **Verification Status**: Automated Dual-Model Cold Audit (`gpt-6.2-astra` + `gpt-6.3-astra`) + Host LaTeX Build + Cold Referee (`MINOR_REVISION`) — **Pending Final Human Mathematician Sign-Off**.
> **Target Calibration**: **L2 (European Journal of Combinatorics)** · Backup: **L2 (Electronic Journal of Combinatorics)** · Desk-Reject Risk: `MEDIUM`

---

## 1. Main Theorem & Scope Integrity
- **Scope Narrowed from Motivating Problem**: `NO`
- **Proved Theorem**: For every n=8q+r≥8 with 0≤r<8, F(n)=106q+a_r, where (a₀,…,a₇)=(0,0,16,20,38,46,72,80). Moreover, c(G)≤53|V(G)|/4, with equality exactly for disjoint unions of H=overline(K₃ ⊔ C₅).
- **Explicitly Remaining Open**: None. The complete proof is computer-assisted.
- **Scope Audit Note**: The theorem resolves the original problem exactly, retaining all eight residue classes, every n≥8, maximum degree at most five, and non-induced unoriented cycle counting. The sharp density bound and equality characterization strengthen the requested result. The computer-assisted nature is explicitly disclosed. I independently reproduced all 505 enumeration records, the construction counts and the superadditivity matrix. Local file access was blocked, so I reconstructed the concluding argument from the truncated excerpt without inspecting the original Python appendix.

## 2. Adversarial Stress-Test Record (What Tried to Break This Proof)
### Caught & Resolved During Pipeline Review
- `2026-12-29T14:10:53Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T14:14:15Z` — `audit_b_done` flagged **`REVISE`** (next stage: `AUDIT`)
- `2026-12-29T14:18:21Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`

### Independent Cold-Review Clearances
- **[Cold Audit A (gpt-6.2-astra, Adversarial + Code)] Verdict: PASS**: The proof establishes the exact formula for every n ≥ 8 and the claimed equality characterization, including the empty graph. Both enumeration prunings preserve every ball meeting the threshold. The leaf-padding argument covers lower degrees, and the exceptional 11-vertex ball is handled correctly: retaining its shared vertex leaves exactly n−10 vertices for induction. The odd-order loss bound and all eight residue comparisons hold. All four verification scripts passed. The appendix reproduced all 505 records in 14 groups. The new independent check in verify/audit_a_check.py exhausted 232,551 rooted-ball records with at most three second-layer vertices without cycle-count pruning. Its 1,484 threshold hits reproduced all five applicable table rows. The separate saturation search confirmed the exact maxima through order 11.
- **[Cold Audit B (gpt-6.3-astra, Independent Math + Novelty)] Verdict: PASS**: The proof is rigorous and establishes both the exact residue formula and the equality characterization. An independent in-memory enumeration reproduced all 505 records, every finite-lemma table entry, and the intermediate multiset counts. The constructions, superadditivity matrix, leaf extensions, exceptional cut-vertex argument, odd-order loss bound, and equality cases all check out. The supplied Python listing was audited directly, although local execution was blocked. Live literature searches found no prior proof or routine derivation of the claimed result. The contribution resolves a previously open degree-five density problem and establishes the stronger exact finite-order theorem.

## 3. Novelty Boundary & Prior-Work Comparison
Fresh literature searches found no prior proof of the exact theorem. [Lippner and Ortiz San Miguel (2026)](https://arxiv.org/pdf/2601.20988#page=16) explicitly leave degree five unresolved and identify H as their best construction. [Davey et al. (2026)](https://arxiv.org/pdf/2607.12461#page=2) obtain 12n under triangle-freeness, which excludes H. [Cambie et al.](https://arxiv.org/pdf/1911.08452#page=13) treat a different order and degree range. The novelty is credible and substantive. Six published benchmarks support L2 calibration. In European Journal of Combinatorics, [Chakraborti and Chen (2024)](https://doi.org/10.1016/j.ejc.2024.103955) establish broader exact extremal classifications, [Fang, Zhu and Chen (2025)](https://doi.org/10.1016/j.ejc.2025.104137) treat parameterized clique-counting problems for sufficiently large orders, and [Gerbner (2025)](https://doi.org/10.1016/j.ejc.2025.104135) develops more widely applicable degree-power and star-counting results. The submitted theorem has narrower parameter scope but unusually complete finite-order precision. In Electronic Journal of Combinatorics, [Ma, Hou and Yin (2026)](https://doi.org/10.37236/13563) give comparable exact generalized Turán results across broader families, [Bodnár and Pikhurko (2026)](https://doi.org/10.37236/14612) obtain substantially broader computer-assisted classifications, and [Chen and Noel (2026)](https://doi.org/10.37236/14204) resolve a single open cycle-counting case asymptotically. The present result compares favorably with the last benchmark through its exact residue formula and elementary structural reduction. Both journals are realistic, with different publishers. The fixed degree and cycle length, limited demonstrated methodological generality, and dependence on exhaustive enumeration make L3 difficult to justify.

### Specific Prior Results Checked Against This Theorem
- Cambie, de Joannis de Verclos and Kang, Question 24 and Proposition 25. The question concerns sufficiently large degree bounds, and the fixed-order proposition assumes d ≥ 6. https://doi.org/10.1002/jgt.22857
- Lippner and Ortiz San Miguel, Appendix A, Proposition A.1 and p. 16. They identify H as their best degree-five construction and explicitly leave its optimality open. https://arxiv.org/pdf/2601.20988#page=16
- Davey, Hurley, de Joannis de Verclos, Kang and Volec, Theorem 1.5. Their sharp bound of 12|V(G)| assumes triangle-freeness, which excludes H. https://arxiv.org/pdf/2607.12461#page=2
- [Lippner and Ortiz San Miguel, Maximizing subgraph counts in regular graphs (2026), Appendix A](https://arxiv.org/pdf/2601.20988#page=16) explicitly leave degree five unresolved and identify H as their best construction.
- [Cambie, de Joannis de Verclos and Kang, Regular Turán numbers and some Gan–Loh–Sudakov-type problems, Question 24 and Proposition 25](https://onlinelibrary.wiley.com/doi/10.1002/jgt.22857) address the broader problem and a different parameter range.
- [Davey et al., Local flag algebras (2026), Theorem 1.5](https://arxiv.org/pdf/2607.12461#page=2) establish the sharp triangle-free degree-five bound. Their hypothesis excludes H.

## 4. Reproducible Computational Verification
All verification scripts are bundled in `./verify/` and were executed by the host in isolation:

| Script | Command | Exit | Key Output |
|---|---|---:|---|
| `audit_a_check.py` | `python3 verify/audit_a_check.py` | `0` | `Unpruned small-ball check: 232551 legal balls, 1484 threshold hits, all 5 table rows agree. / order 0: 1 saturation records, F = 0 / order 1` |
| `check_appendix.py` | `python3 verify/check_appendix.py` | `0` | `Both tables match the appendix (14 groups, 505 records).` |
| `check_main.py` | `python3 verify/check_main.py` | `0` | `witness 1 [0] 0 / witness 6 [60, 60, 60, 60, 60, 60] 72 / witness 7 [48, 56, 56, 60, 60, 60, 60] 80 / witness 8 [65, 65, 65, 67, 67, 67, 67,` |
| `cross_check.py` | `python3 verify/cross_check.py` | `0` | `A 14590 / 8 0 3 65 67 106 / 9 1 11 61 61 103 / 10 0 28 61 68 122 / 11 1 18 61 62 122 / 11 3 2 62 62 84 / 12 0 168 61 64 136 / B 2040 / 7 0 1` |

## 5. Manuscript Build & Cold Referee Summary
- **LaTeX Build**: `pdflatex + bibtex` passed (`main.pdf`: `284,355` bytes, `0` undefined citations, `0` undefined references, `0` severe overfull boxes).
- **Cold Referee (`gpt-6.2-astra`)**: **`MINOR_REVISION`** — The exact formula in Theorem 1 and the equality classification in Corollary 2 are sound. An independent implementation reproduced all 505 records in Lemma 3, every row of Table 1, and the bound of one second-layer vertex with positive deficit. Direct cycle counts also confirmed every construction and the counts used to distinguish the eight-vertex equality case. The abstract and introduction state the scope accurately and use appropriate scholarly language.
- **Minor Items Flagged Before Journal Submission**:
  - The supplied excerpt ends mid-program in Appendix A, and workspace access was blocked. Confirm that the compiled appendix contains the complete runnable program and that the final manuscript includes an accurate AI-assistance disclosure describing the tools used, their roles, and the human authors’ verification.
  - All three citation keys have bibliographic entries with plausible identifiers. I could not verify the cited passages against the original publications. At sign-off, check Question 24 and Proposition 25 in CJK, Appendix A in LO, and Theorem 1.5 in DHJKV, particularly the cycle-count normalization and degree ranges.

## 6. 20-Minute Human Expert Reading Map
1. Lemma 3. Trace the opposite-edge count to the balance identity. Both subtracted terms are nonnegative, so discarding a negative balance preserves every qualifying ball. The independent enumeration gave 230, 75, and 200 records in cases A, B, and C.
2. Lemma 4. Check why the degree completion leaves the original ball intact. Any added second-layer leaf would contribute 4 to h, whereas every qualifying row has h at most 3. Any new neighbour of the root would require such leaves.
3. Lemma 5 and Theorem 1. In the exceptional row with m = 11 and h = 3, retain the unique boundary vertex in both pieces. Every cycle belongs to exactly one piece, and removing the other ten vertices justifies using 84 ≤ B(10) in the induction.
4. Theorem 1. For a unique deficient vertex of degree four at odd order, its loss of at least 16 and its four neighbours’ losses of at least 3 each give 28. Rounding the resulting cycle bound down gives 12n − 6, which is sharp at n = 11.
5. Corollary 2. Apply the density bound to each component before using divisibility by eight. A vertex on at least 67 cycles forces a closed ball of order eight or ten. Divisibility selects eight, and the three possible complements give 104, 96, and 106 cycles.

---
_AI Assistance Transparency: This manuscript and verification dossier were developed with OpenAI Codex (`gpt-6.3-astra` / `gpt-6.2-astra`) under an isolated dual-model cold-audit pipeline. All artifacts are published openly for independent community inspection._

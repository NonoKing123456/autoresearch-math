# Verification & Adversarial Audit Dossier
## `matching-sumset-three-missing-residues`

> **Verification Status**: Automated Dual-Model Cold Audit (`gpt-6.2-astra` + `gpt-6.3-astra`) + Host LaTeX Build + Cold Referee (`ACCEPT`) — **Pending Final Human Mathematician Sign-Off**.
> **Target Calibration**: **L1 (Ars Mathematica Contemporanea)** · Backup: **L1 (Information Processing Letters)** · Desk-Reject Risk: `MEDIUM`

---

## 1. Main Theorem & Scope Integrity
- **Scope Narrowed from Motivating Problem**: `NO`
- **Proved Theorem**: For every odd integer n ≥ 11, the extremal cardinality in Z/nZ is ⌊9n/16⌋. In particular, M₃(p) = ⌊9p/16⌋ for every prime p ≥ 11. The omitted residues can always be chosen as {0,1,5}.
- **Scope Audit Note**: The theorem strictly strengthens the original problem by covering every odd cyclic modulus n ≥ 11, retaining the symmetric matching and diagonal conventions, and exhibiting a universal omitted triple {0,1,5}. The proof supports this extension. Independent enumeration confirmed the face inequality for all 98 admissible local labelings and the construction for all 996 odd moduli through 2001. Shell restrictions prevented running the supplied verifier directly.

## 2. Adversarial Stress-Test Record (What Tried to Break This Proof)
### Caught & Resolved During Pipeline Review
- `2026-12-29T15:57:49Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`

### Independent Cold-Review Clearances
- **[Cold Audit A (gpt-6.2-astra, Adversarial + Code)] Verdict: PASS**: The proof establishes M₃(n) = ⌊9n/16⌋ for every odd n ≥ 11. For any three omitted residues, the face incidences justify edgewise cancellation even when the graph has chords or disconnected components. The local score bound then gives 192|A| ≤ 108n. For the lower bound, the construction omits {0,1,5}, handles n = 11 and 13, and covers all sixteen odd classes modulo 32. Each insertion preserves the boundary state and adds exactly 18 elements as n increases by 32. The new verifier verify/audit_a_check.py passed every displayed table and independently computed exact maxima of 6, 7, 8, and 9 for n = 11, 13, 15, and 17 by searching over unrestricted omitted triples. The host verifier also passed.
- **[Cold Audit B (gpt-6.3-astra, Independent Math + Novelty)] Verdict: PASS**: The proof is correct and establishes the stronger theorem for every odd n ≥ 11. The hexagon incidences, score cancellation, outside-label constraints and complete face classification are valid, including for composite moduli. Independent enumeration of 29,744 local decorations confirms the face inequality. All construction tables, boundary tests, base cases and periodic extensions check out. Direct verification succeeded for every odd modulus from 11 through 4001. The literature search found weaker results but no existing proof or routine derivation of the claimed exact formula. Both the sharp discharging argument and the uniform construction appear genuinely novel.

## 3. Novelty Boundary & Prior-Work Comparison
The fresh search found no prior proof of the exact theorem. [Ouyang, Mathematika (2025), Theorem 1.11(ii)](https://arxiv.org/pdf/2503.09121) constructs symmetric examples of density 6/11 with three missing sums. The present result improves that density to 9/16 and establishes optimality. [Duan–Ouyang–Wang (2026)](https://ouyangminghui.me/papers/restricted-sumsets-ii.pdf) study the number of missing residues near the critical line. A particularly important antecedent is [Ionascu (2012), Section 2.3](https://arxiv.org/pdf/1201.4624), which proposes 9/16 as the likely optimal half-domination density for the triangular tessellation's adjacency graph. The manuscript should acknowledge this connection and explain the implications of its face inequality. Five recent journal benchmarks support L1 calibration. In Ars Mathematica Contemporanea, [Domination in cylindrical graphs (2026)](https://doi.org/10.26493/1855-3974.3608.fc9) gives comparable residue-class constructions and bounds, [The 2-rainbow domination number of Cartesian product of cycles (2025)](https://doi.org/10.26493/1855-3974.3168.74d) gives exact values for selected infinite families, and [Domination of subcubic planar graphs with large girth (2026)](https://doi.org/10.26493/1855-3974.3389.86c) establishes a broader structural bound. The present theorem has competitive exactness and a narrower graph family. In Information Processing Letters, [New bounds for the number of lightest cycles in undirected graphs (2025)](https://research.ibm.com/publications/new-bounds-for-the-number-of-lightest-cycles-in-undirected-graphs) combines extremal estimates with an algorithm, while [The harmonious coloring game (2026)](https://doi.org/10.1016/j.ipl.2025.106609) combines graph bounds with complexity results. Both have stronger computing motivation. The backup is consequently conditional on developing the finite-state construction into a credible computational contribution under its [editorial scope](https://www.sciencedirect.com/science/journal/00200190%3B). The primary is the substantially better fit. The supplied note's missing literature discussion is its main editorial weakness.

### Specific Prior Results Checked Against This Theorem
- Minghui Ouyang, Theorem 1.11(ii), constructs a symmetric example of size 6⌊p/11⌋ − 3 with three missing residues. https://doi.org/10.1112/mtk.70045
- Boyan Duan, Minghui Ouyang, and Zheng Wang study the number of missing residues near the critical line. https://ouyangminghui.me/papers/restricted-sumsets-ii.pdf
- Eugen J. Ionascu, Section 2, exhibits honeycomb density 9/16 and reports the upper bound 70/121. https://arxiv.org/abs/1201.4624
- Lars Bonnes, Hanspeter Büchler, and Stefan Wessel identify a 9/16 packing phase on the honeycomb lattice. https://arxiv.org/abs/0911.0312
- V. F. Lev, [Restricted set addition in groups, II. A generalization of the Erdős–Heilbronn conjecture](https://www.combinatorics.org/ojs/index.php/eljc/article/download/v7i1r4/pdf), Electronic Journal of Combinatorics 7 (2000), R4. Gives an earlier symmetric construction of size (p+1)/2 omitting three sums.
- Minghui Ouyang, [On restricted sumsets with bounded degree relations](https://arxiv.org/pdf/2503.09121), Mathematika (2025), Theorems 1.11(ii) and 1.14. The symmetric construction achieves density 6/11 asymptotically, while the general counting bound gives an upper density of 3/5 for three omitted sums. Neither establishes the sharp density 9/16.

## 4. Reproducible Computational Verification
All verification scripts are bundled in `./verify/` and were executed by the host in isolation:

| Script | Command | Exit | Key Output |
|---|---|---:|---|
| `audit_a_check.py` | `python3 verify/audit_a_check.py` | `0` | `Face incidences verified for normalized triples, odd n = 11..31. / Maximal face scores by occupancy: [(0, 0), (1, 10), (2, 20), (3, 12), (4,` |
| `check_main.py` | `python3 verify/check_main.py` | `0` | `29744 decorated faces, maxima by occupancy [(0, 0), (1, 10), (2, 20), (3, 12), (4, -20)] / 301132 6 1-111 - 1 01132 / 322132 7 1--11 - 1 221` |

## 5. Manuscript Build & Cold Referee Summary
- **LaTeX Build**: `pdflatex + bibtex` passed (`main.pdf`: `225,695` bytes, `0` undefined citations, `0` undefined references, `0` severe overfull boxes).
- **Cold Referee (`gpt-6.2-astra`)**: **`ACCEPT`** — Theorem 1 proves the stated formula for every odd n ≥ 11, including composite orders. The face argument gives the upper bound, and independent recomputation confirms the prefix, transition, terminal-state, and base-word tables used for the lower bound. The construction omits exactly {0,1,5} because its size exceeds n/2 and the matching forbids only pairs with those sums. The honeycomb corollary follows with the stated limit. The abstract and introduction accurately describe the results, and the acknowledgment explicitly identifies the AI contributions and the author's responsibility.
- **Minor Items Flagged Before Journal Submission**:
  - The bibliography is internally consistent. I could not independently verify the cited page and theorem numbers against the external texts. At sign-off, check Lev p. 3 and Ouyang Theorems 1.11(ii) and 1.14, and add a version date to the Duan–Ouyang–Wang preprint citation if available.

## 6. 20-Minute Human Expert Reading Map
1. Proposition 2 (4 minutes). Trace the three color pairs at a vertex. Each pair occurs in exactly one designated face, so the two faces through an edge take different continuations at both endpoints. This justifies score cancellation even when a face has a chord.
2. Lemma 3 (5 minutes). Check the four allowed outside-label pairs at a vacancy. They force a score of −10 per vacancy on a four-occupied face. For three occupied vertices, check the alternating case with two labels 3 and the adjacent-pair case giving 8+5−1=12.
3. Theorem 1 (7 minutes). Trace the base word BTQ for n=45 through its two transitions. Then check why retaining five digits validates every window after a period insertion. Each insertion adds 16 digits and 18 elements, advancing n by 32. The separate word J covers n=13.
4. Corollary 4 (4 minutes). Check that the vacant row and column prevent occupied wraparound edges in the upper bound. For the lower bound, verify that the signed values of the three neighbors are −a, 1−a, and 5−a on either side of the lattice.

---
_AI Assistance Transparency: This manuscript and verification dossier were developed with OpenAI Codex (`gpt-6.3-astra` / `gpt-6.2-astra`) under an isolated dual-model cold-audit pipeline. All artifacts are published openly for independent community inspection._

# Verification & Adversarial Audit Dossier
## `harary-kainen-schwenk-toroidal-grid-crossing`

> **Verification Status**: Automated Dual-Model Cold Audit (`gpt-6.2-astra` + `gpt-6.3-astra`) + Host LaTeX Build + Cold Referee (`ACCEPT`) — **Pending Final Human Mathematician Sign-Off**.
> **Target Calibration**: **L4 (Advances in Mathematics)** · Backup: **L3 (Journal of the European Mathematical Society)** · Desk-Reject Risk: `UNKNOWN`

---

## 1. Main Theorem & Scope Integrity
- **Scope Narrowed from Motivating Problem**: `NO`
- **Proved Theorem**: For every pair of integers 3 ≤ m ≤ n, the ordinary crossing number of the Cartesian product C_m □ C_n equals (m−2)n.

## 2. Adversarial Stress-Test Record (What Tried to Break This Proof)
### Independent Cold-Review Clearances
- **[Cold Audit A (gpt-6.2-astra, Adversarial + Code)] Verdict: PASS**: The geometric steps withstand review. In Lemma 3, a duplicated charge would require two intervals of at most half the total weight to cover the circle and overlap at a positive-weight label. In Lemma 4, opposite mod-two sides separate the two parameter intervals even when a walk self-intersects, which justifies the simultaneous contractions. For m ≥ 21, the independent lower bound for Φ is 131231/147456 > 7/8. Across all 154 smaller dimension pairs, the audit reproduced exactly eight surviving tuples. Each requires at least four red components, contradicting the proved maximum of three. The cited 2026 result concerns 1-planar drawings. I could not independently inspect Gu’s reported single-square preprint.
- **[Cold Audit B (gpt-6.3-astra, Independent Math + Novelty)] Verdict: PASS**: The supplied proof passes my independent mathematical audit. I checked the deletion induction, complementary-component arguments, parity pairing, both endpoint-cut bounds, weighted allocation and its equality cases, six-cycle contractions, triple estimates, cyclic multiplicities, polynomial inequalities and residual exclusions. The arguments accommodate self-intersecting fundamental cycles and unrestricted edge-crossing multiplicities. Independent in-memory recomputation reproduced every coefficient table, the exact polynomial certificates, all 14,842 base-case planarizations, both allocation diagnostics and both finite calculations. Solving the interval inequalities directly for B at each R, without using either projection test for rejection, reproduced all 770,778 parameter choices, 132 interval survivors and exactly eight matrix survivors. The alternative calculation reproduced 178 intermediate survivors and the six final rectangles with P=0. I inspected the supplied Python program and independently implemented its numerical checks rather than executing the original Python block. Live literature searches found no earlier proof of the unrestricted theorem. [Felsner et al. (2026)](https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.GD.2026.31) establish the restricted 1-planar result. [Glebsky–Salazar](https://www.ifisica.uaslp.mx/~gsalazar/RESEARCH/cmXcn.pdf) establish the sufficiently elongated regime, and [Adamsson–Richter](https://doi.org/10.1016/j.jctb.2003.05.001) establish earlier dimension and component results. The full resolution appears genuinely novel and comparable in significance to an L4 result. The remaining concerns concern attribution and bibliographic verification.

## 4. Reproducible Computational Verification
All verification scripts are bundled in `./verify/` and were executed by the host in isolation:

| Script | Command | Exit | Key Output |
|---|---|---:|---|
| `top_audit_a.py` | `python3 verify/top_audit_a.py` | `0` | `Round 1, archived certificate / Paired-exit configurations checked for Lemma 1: 23378 / Simple graphs checked for the triple bounds: 33864 /` |

## 5. Manuscript Build & Cold Referee Summary
- **LaTeX Build**: `pdflatex + bibtex` passed (`main.pdf`: `368,468` bytes, `0` undefined citations, `0` undefined references, `0` severe overfull boxes).
- **Cold Referee (`gpt-6.2-astra`)**: **`ACCEPT`** — The manuscript proves the ordinary crossing-number formula for all stated dimensions. On the cited record, settling the comparable-dimension cases with no restriction on crossings per edge merits publication in Advances in Mathematics. The introduction distinguishes the result from both the long-grid theorem and the 1-planar result, and it credits the earlier path and mesh arguments. The tone is measured. The AI declaration identifies the tool, credits the author with supplying the proof and initial program, and specifies the drafting and computational assistance. My novelty assessment is relative to the cited literature. I did not independently verify the two 2026 bibliographic records.

## 6. 20-Minute Human Expert Reading Map
1. The path-pairing lemma accounts for intersections between opposite arms of the same contact. Interchanging the two parity vectors cancels these diagonal terms. Since both vectors have even coordinate sum, the remaining identity gives self-orthogonality and hence the claimed bound on the number of contacts.
2. The weighted allocation works even at exactly half the total weight. Reusing a crossing with reversed roles would require two intervals to cover the cyclic label set while sharing a positive-weight label. Edge-disjointness of backward arms handles repeated use in the same role.
3. The six-cycle contraction remains valid for self-crossing walks. The two complementary open parameter intervals have opposite parity relative to the other walk, so their images are disjoint. This justifies the simultaneous contractions before the plane K₃,₃ contradiction.
4. For the large dimensions, I reproduced the coefficient tuple (76, 196, 72, 26, 60, 24). The cubic argument uses concavity in the aspect ratio before substituting t = 1/21, so the endpoint comparison also covers z > 20/21.
5. An independent implementation of the distance formulas and finite inequalities reproduced all six totals and all eight residual tuples. As a second check, imposing the component bounds X ≥ 2(n−3) and Y ≥ 2(m−3) at the outset left 36 tuples after the interval tests, all on squares of side 3 through 7. The matrix tests eliminated all 36.

---
_AI Assistance Transparency: This manuscript and verification dossier were developed with OpenAI Codex (`gpt-6.3-astra` / `gpt-6.2-astra`) under an isolated dual-model cold-audit pipeline. All artifacts are published openly for independent community inspection._

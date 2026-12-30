# Verification & Adversarial Audit Dossier
## `three-type-chore-efx-first-obstruction`

> **Verification Status**: Automated Dual-Model Cold Audit (`gpt-6.2-astra` + `gpt-6.3-astra`) + Host LaTeX Build + Cold Referee (`MINOR_REVISION`) — **Pending Final Human Mathematician Sign-Off**.
> **Target Calibration**: **L2 (Social Choice and Welfare)** · Backup: **L1 (Information Processing Letters)** · Desk-Reject Risk: `HIGH`

---

## 1. Main Theorem & Scope Integrity
- **Scope Narrowed from Motivating Problem**: `NO`
- **Proved Theorem**: The minimum is m*=13. Up to permutation, (3,5,5) is the unique positive multiplicity triple attaining this minimum.
- **Scope Audit Note**: The theorem resolves both original questions exactly, preserving four agents, arbitrary strictly positive real additive costs, three chore types and complete EFX. The symmetric cost restriction applies only to the nonexistence witness. I independently reimplemented the calculation using integer polygon clipping and reproduced all 65 verified triples, 8,190 roots, 148,629 leaves and maximum depth 37. Exhaustive enumeration also confirmed zero EFX allocations among the 62,720 allocations of the exceptional instance. Workspace access was blocked, so the supplied certificate files themselves remain unaudited.

## 2. Adversarial Stress-Test Record (What Tried to Break This Proof)
### Caught & Resolved During Pipeline Review
- `2026-12-29T15:33:07Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T15:36:46Z` — `audit_b_done` flagged **`REVISE`** (next stage: `AUDIT`)
- `2026-12-29T15:40:25Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`

### Independent Cold-Review Clearances
- **[Cold Audit A (gpt-6.2-astra, Adversarial + Code)] Verdict: PASS**: The minimum is 13, and (3,5,5) is the unique obstructing triple up to permutation. The new independent verifier in verify/audit_a_check.py checked every occupied-type deletion at every relevant vertex across 8,190 roots and 148,629 leaves. The closed regions cover ties and split boundaries, so the certificate applies to arbitrary positive real cost vectors. The standalone appendix reproduced every table row, and regeneration matched the certificate byte for byte. For (3,5,5), the direct counting proof holds. Independently, none of the 62,720 labelled count allocations was EFX anywhere in the claimed open parameter family. The checker found 300 allocations feasible on its boundary.
- **[Cold Audit B (gpt-6.3-astra, Independent Math + Novelty)] Verdict: PASS**: The theorem is rigorously established. The obstruction argument, normalization, rank symmetry, vertex characterization, leaf criterion and finite termination argument are sound. An independent implementation reproduced all 65 triples, 8,190 roots, 148,629 leaves, maximum depth 37 and the stated SHA-256 digest. Independent enumeration also confirmed the obstruction throughout the claimed open parameter range. Direct workspace access was blocked, so verification used the supplied proof and independently regenerated trees. Literature searches found the known upper bound and certificate methodology, but no prior proof of the minimum or uniqueness classification. The universal lower bound and classification constitute a nontrivial computational contribution.

## 3. Novelty Boundary & Prior-Work Comparison
Fresh searches found no prior proof of the minimum and uniqueness together. [He and Tao](https://arxiv.org/html/2606.08872#S3) establish the upper bound. [Kobayashi et al.](https://arxiv.org/abs/2305.04168) cover totals through eight. [Atashbar](https://hexagonmath.org/pdf/2612.00537v1#page=4) supplies the central certificate method and tests 5,280 restricted chore profiles. [Qin et al.](https://arxiv.org/pdf/2611.07468#page=24) use six distinct chore types. The genuine contribution is universal existence for 50 additional sorted triples and the resulting sharp classification. Five independently located journal benchmarks support the calibration. Social Choice and Welfare's [Fair division with binary valuations](https://link.springer.com/article/10.1007/s00355-026-01685-3) establishes broader axiomatic characterizations, [Weighted envy-freeness for submodular valuations](https://link.springer.com/article/10.1007/s00355-025-01599-6) develops more general fairness guarantees, and [Truthful cake sharing](https://doi.org/10.1007/s00355-023-01503-0) combines incentive and welfare results. All three have greater conceptual breadth. Information Processing Letters' [Fair and truthful allocations under leveled valuations](https://doi.org/10.1016/j.ipl.2025.106577) provides exact EFX for a general restricted valuation class, while [Connected equitable cake division via Sperner's lemma](https://doi.org/10.1016/j.ipl.2024.106554) demonstrates the viability of a concise, focused fair-division contribution. The present result is nontrivial and reproducible, but its fixed-size scope and substantial methodological dependence make L2 ambitious and L1 realistic. The backup requires a concise presentation with accessible supplementary certificates.

### Specific Prior Results Checked Against This Theorem
- Kobayashi, Mahara and Sakamoto prove existence for m ≤ 2n, covering totals through eight here. https://arxiv.org/abs/2305.04168
- He and Tao, Theorem 1 and Table 1, give the (3,5,5) obstruction and its numerical costs. Their example supplies the upper bound. https://arxiv.org/html/2606.08872#S3
- Qin et al., Appendix D, Table 3, give a ten-chore obstruction with six distinct cost columns, including in its strictly positive variant. https://arxiv.org/pdf/2611.07468#page=24
- Atashbar, Sections 3–5, gives the certificate method, proves bounded-size existence for goods, and tests a finite symmetric family for chores. The universal chore classification is distinct. https://hexagonmath.org/pdf/2612.00537v1
- [He and Tao, Theorem 1 and Table 1](https://arxiv.org/html/2606.08872#S3) establish the thirteen-chore obstruction with multiplicities (3,5,5).
- [Atashbar, Sections 3–5](https://hexagonmath.org/pdf/2612.00537v1) develops the certificate methodology and examines restricted chore profiles. Its universal existence certificates concern goods.
- [Kobayashi, Mahara and Sakamoto, Theorem 3.1](https://arxiv.org/pdf/2305.04168) guarantees existence through eight chores for four agents.
- [Qin et al., Appendix D](https://arxiv.org/pdf/2611.07468#page=24) establishes a ten-chore obstruction using six distinct chore types.
- [The Agent Threshold for EFX with Three Types of Indivisible Chores](https://aixiv.science/abs/aixiv.261129.000005) addresses the agent threshold and establishes existence for three agents.

## 4. Reproducible Computational Verification
All verification scripts are bundled in `./verify/` and were executed by the host in isolation:

| Script | Command | Exit | Key Output |
|---|---|---:|---|
| `audit_a_check.py` | `python3 verify/audit_a_check.py` | `0` | `65 triples, 8190 roots, 148629 valid leaves, maximum depth 37 / 62720 allocations, zero feasible anywhere in the open obstruction family / 3` |
| `build.py` | `python3 verify/build.py` | `0` | `1 1 2 126 0 / 1 1 3 126 0 / 1 2 2 126 0 / 1 1 4 126 0 / 1 2 3 142 2 / 2 2 2 126 0 / 1 1 5 132 2 / 1 2 4 149 4 / 1 3 3 234 6 / 2 2 3 175 7 / ` |
| `check.py` | `python3 verify/check.py` | `0` | `a b c leaves depth / 1 1 2 126 0 / 1 1 3 126 0 / 1 2 2 126 0 / 1 1 4 126 0 / 1 2 3 142 2 / 2 2 2 126 0 / 1 1 5 132 2 / 1 2 4 149 4 / 1 3 3 2` |
| `check_obstruction.py` | `python3 verify/check_obstruction.py` | `0` | `[(20, 1, 7), (20, 1, 7), (20, 7, 1), (20, 7, 1)] 62720 allocations, zero EFX / [(35, 2, 12), (35, 2, 12), (35, 12, 2), (35, 12, 2)] 62720 al` |

## 5. Manuscript Build & Cold Referee Summary
- **LaTeX Build**: `pdflatex + bibtex` passed (`main.pdf`: `253,733` bytes, `0` undefined citations, `0` undefined references, `0` severe overfull boxes).
- **Cold Referee (`gpt-6.2-astra`)**: **`MINOR_REVISION`** — Theorem 1 is sound. Lemma 2 proves nonexistence at (3,5,5), and an independent implementation of the stated subdivision procedure reproduced every row of Table 1. It checked the EFX inequalities at all 148,629 leaves across 8,190 trees and confirmed that the maximum depth of 37 occurs at (3,4,6). The abstract and introduction use appropriate scholarly language, and the AI disclosure identifies the tool, its contributions, and the author’s responsibility.
- **Minor Items Flagged Before Journal Submission**:
  - Qualify the abstract’s final sentence with “For the supplies covered by the existence proof” so the 37-comparison guarantee has an explicit domain.
  - Before sign-off, verify the preprint identifiers and cited theorem, table, and section numbers against the originals, particularly the Atashbar version on Hexagon and the Song arXiv entry. The bibliography is internally consistent, but I could not independently authenticate those records.
  - The supplied excerpt ends midway through Appendix A, and the workspace policy blocked local file reads. The independent computation confirms Proposition 7. The distributed checker, certificate digest, and remainder of the appendix still need a package-level check.

## 6. 20-Minute Human Expert Reading Map
1. Lemma 2. Follow the argument from the perspective of the agent receiving Z. Once Z contains at least three chores of each abundant type, deleting a cheap chore leaves cost at least 3M+2L. One A-holder’s bundle costs that same agent at most H+2L.
2. Lemmas 4 and 5. Check that a retained cross product has positive coordinate sum and satisfies every row. At each resulting vertex, deleting the cheapest occupied type tests the largest residual cost. Convexity then extends each individual linear EFX inequality to the whole polygon.
3. Proposition 6. Check that sorting the four rankings gives 126 roots while allowing agents with identical rankings to choose cost vectors independently. Weak inequalities put a tied profile in either applicable child.
4. Proposition 7 and Theorem 1. Run the Appendix A checker on the distributed certificate. Confirm it covers all 65 eligible triples, including the 13 nonexceptional triples at total thirteen. The direct three-chore allocation and Lemma 2 then complete the threshold and uniqueness claims.

---
_AI Assistance Transparency: This manuscript and verification dossier were developed with OpenAI Codex (`gpt-6.3-astra` / `gpt-6.2-astra`) under an isolated dual-model cold-audit pipeline. All artifacts are published openly for independent community inspection._

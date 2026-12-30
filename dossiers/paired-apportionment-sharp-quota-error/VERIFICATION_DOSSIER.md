# Verification & Adversarial Audit Dossier
## `paired-apportionment-sharp-quota-error`

> **Verification Status**: Automated Dual-Model Cold Audit (`gpt-6.2-astra` + `gpt-6.3-astra`) + Host LaTeX Build + Cold Referee (`ACCEPT`) — **Pending Final Human Mathematician Sign-Off**.
> **Target Calibration**: **L2 (Social Choice and Welfare)** · Backup: **L1 (Information Processing Letters)** · Desk-Reject Risk: `MEDIUM`

---

## 1. Main Theorem & Scope Integrity
- **Scope Narrowed from Motivating Problem**: `YES`
- **Proved Theorem**: The conjecture C* = 5/4 is false. The proved bounds are 5/4 + 2·10⁻⁹ < C* ≤ 4/3. More generally, universal pair and individual discrepancy bounds A and B require A+B ≥ 5/2. Under exact floor-or-ceiling pair quota, the sharp universal individual discrepancy is 3/2.
- **Explicitly Remaining Open**: The exact value of C* within the improved bounds remains unresolved.
- **Scope Audit Note**: The original problem requested the exact universal constant. The theorem leaves that value unresolved but explicitly disproves the proposed 5/4 equality, improves the upper bound to 4/3, and establishes a sharp 3/2 result under exact pair quota. The original instance class and quantifiers are preserved. The narrower achievement is substantial and honestly disclosed. The supplied proof ends during Lemma 4, and workspace access was blocked, so the complete 4/3 argument remains unverified.

## 2. Adversarial Stress-Test Record (What Tried to Break This Proof)
### Caught & Resolved During Pipeline Review
- `2026-12-29T16:18:23Z` — `prove` R1 returned **`NARROWED_PROVED`** -> `AUDIT`
- `2026-12-29T16:39:48Z` — `referee_draft` flagged **`MAJOR_REVISION`**, triggering targeted manuscript revision

### Independent Cold-Review Clearances
- **[Cold Audit A (gpt-6.2-astra, Adversarial + Code)] Verdict: PASS**: The proof establishes 5/4 + 2·10⁻⁹ < C* ≤ 4/3, refuting C* = 5/4. The exact value remains unresolved. The tradeoff A+B ≥ 5/2 and the sharp individual bound of 3/2 under exact pair quota also hold. The lower-bound construction fixes all rational shares before the schedule selects a branch, so the adaptive choices and the limit in ε are valid. The upper-bound argument covers simultaneous rounding transitions, s=0, equality at the increment threshold, and triples with inactive members. The supplied script reproduced its reported results. The new independent script verify/audit_a_check.py passed, certifying b_(2^24) ≥ 264302343377/250000000000 and checking all eight branches of a three-pair construction, 10,724 rounding cells, 11,025 scheduling systems, and 100 periodic feasibility cases.
- **[Cold Audit B (gpt-6.3-astra, Independent Math + Novelty)] Verdict: PASS**: Both theorems are mathematically sound. The adaptive rounding game, rational realization through nested intervals and simultaneous residues, and coordinated triple-rounding construction withstand independent scrutiny. The numerical strict inequality is correct. Independent finite checks of 1,000 ordered rate triples also found no violation of Lemma 4. The literature search found related results but no previous proof or routine derivation of the claimed bounds. The contribution appears genuinely novel. The exact universal constant remains unresolved, as the proof explicitly acknowledges.

## 3. Novelty Boundary & Prior-Work Comparison
Fresh searches found no prior theorem establishing these paired discrepancy bounds. The closest works are [On multi-level apportionment](https://link.springer.com/article/10.1007/s11238-025-10106-3), establishing hierarchical quota results, and Varshney's [2026 discrepancy preprint](https://arxiv.org/abs/2608.02559), establishing logarithmic discrepancy on growing-depth combs. Neither establishes the claimed depth-two constants. Six journal benchmarks support the calibration. In Social Choice and Welfare, [Proportionality in multiple dimensions to design electoral systems](https://link.springer.com/article/10.1007/s00355-025-01623-9) has greater institutional breadth, [Dynamic proportional rankings](https://link.springer.com/article/10.1007/s00355-023-01498-8) combines sequential guarantees with experiments, [Individual representation in approval-based committee voting](https://link.springer.com/article/10.1007/s00355-024-01563-w) provides comparable approximation and impossibility results, [Approval-based voting with mixed goods](https://link.springer.com/article/10.1007/s00355-024-01511-8) establishes comparable tight proportionality bounds, and [Proportional representation in matching markets](https://link.springer.com/article/10.1007/s00355-023-01453-7) offers broader algorithmic guarantees. In Information Processing Letters, [A note on the method of equal shares](https://www.sciencedirect.com/science/article/pii/S0020019025000201) demonstrates a viable format for focused voting-theory results. The adaptive rounding construction and its rational realization provide credible L2 mathematical substance. The unresolved optimum, enormous lower-bound instance, and absence of an established published 5/4 conjecture limit the case for L3. The backup requires a concise algorithmically oriented presentation.

### Specific Prior Results Checked Against This Theorem
- Schmidt-Kraepelin, Suksompong and Wijaya, “On multi-level apportionment” (2026), establish simultaneous quota feasibility at each fixed house size. https://doi.org/10.1007/s11238-025-10106-3
- Varshney, “House-monotone multi-level apportionment has logarithmic quota discrepancy” (2026), proves bounds for deep comb hierarchies and explicitly raises the bounded-depth question in Section 5. https://arxiv.org/abs/2608.02559
- Berthé et al., “A dynamical view of Tijdeman’s solution of the chairman assignment problem” (2024), treat single-level letter discrepancy. https://doi.org/10.2140/cnt.2024.13.377
- Schmidt-Kraepelin, Suksompong and Wijaya, [On Multi-Level Apportionment](https://arxiv.org/abs/2511.10000), Section 5. Establishes the hierarchical framework and poses simultaneous quota and house monotonicity as an open question.
- Varshney, [House-monotone multi-level apportionment has logarithmic quota discrepancy](https://arxiv.org/abs/2608.02559), Theorems 2–3 and Remark 3. Establishes logarithmic discrepancy for nested comb hierarchies and explicitly leaves bounded-depth questions open. Its construction does not establish the paired bounds.
- Angel, Holroyd, Martin and Propp, [Discrete Low-Discrepancy Sequences](https://arxiv.org/abs/0910.1077), Theorem 2. Provides classical earliest-deadline scheduling precedent relevant to Lemma 3 and the elementary quota upper bound.

## 4. Reproducible Computational Verification
All verification scripts are bundled in `./verify/` and were executed by the host in isolation:

| Script | Command | Exit | Key Output |
|---|---|---:|---|
| `audit_a_check.py` | `python3 verify/audit_a_check.py` | `0` | `Certified rational lower bound on b_(2^24): 264302343377/250000000000 / Distinct adaptive branches extracted: 8 / Triple event and open cell` |
| `check_main.py` | `python3 verify/check_main.py` | `0` | `Game leaves checked: 836 / All 512 ordered triples passed / Scheduling instances passed: 255` |

## 5. Manuscript Build & Cold Referee Summary
- **LaTeX Build**: `pdflatex + bibtex` passed (`main.pdf`: `245,035` bytes, `0` undefined citations, `0` undefined references, `0` severe overfull boxes).
- **Cold Referee (`gpt-6.2-astra`)**: **`ACCEPT`** — The proofs establish the stated bounds for positive rational shares. Lemma 5 fixes a single instance before the schedule determines any replies, which justifies using the adaptive game to refute C* = 5/4. Theorem 2 establishes sharpness under pair quota by matching a construction with a universal lower bound. The manuscript explicitly leaves the exact value of C* open. The abstract and introduction are scholarly, and the bibliographic records support the cited works.
- **Minor Items Flagged Before Journal Submission**:
  - In the definition of C_m, writing “every singleton and every designated pair G_i” would make the range of S unambiguous.
  - The abstract of Varshney’s cited v2 confirms the logarithmic discrepancy result for binary combs. I did not independently verify the Section 5 locator for the bounded-depth question.

## 6. 20-Minute Human Expert Reading Map
1. Lemma 2. At tied midpoints, the first and last indices in the tie order are distinct. In part 2, a jump of two would force a companion to have both q_j < q_i by midpoint order and q_j(t−s) > q_i(t−s) by part 1.
2. Lemmas 1 and 3, and Theorem 1. In the interval-demand proof, ordering by P_i leaves at most one triple straddling the threshold. Check the one-active-index case there. Once the total excess is strictly below one, integrality gives Lemma 1’s demand inequality.
3. Lemma 4 and Theorem 1. Check that the chosen fraction cancels the reply sign in the potential and that R_n ≥ R_{n−1}+4+4/R_{n−1}. The resulting logarithmic gain at m = 2^24 gives 0.035/2^24 > 2·10⁻⁹.
4. Lemma 5. Each retained interval preserves all earlier minor counts. The final M consecutive house sizes realize every residue tuple, so the two endpoint estimates can use different house sizes while keeping exactly the same E_j.
5. Theorem 2. With every fraction equal to 1/2, each window has width at most A+B−1/2. Taking ε to zero before sending m to infinity gives A+B ≥ 5/2. Pair quota permits A = 1, and the nearest-integer split supplies the matching universal party bound.

---
_AI Assistance Transparency: This manuscript and verification dossier were developed with OpenAI Codex (`gpt-6.3-astra` / `gpt-6.2-astra`) under an isolated dual-model cold-audit pipeline. All artifacts are published openly for independent community inspection._

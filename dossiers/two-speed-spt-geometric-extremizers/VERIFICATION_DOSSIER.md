# Verification & Adversarial Audit Dossier
## `two-speed-spt-geometric-extremizers`

> **Verification Status**: Automated Dual-Model Cold Audit (`gpt-6.2-astra` + `gpt-6.3-astra`) + Host LaTeX Build + Cold Referee (`ACCEPT`) — **Pending Final Human Mathematician Sign-Off**.
> **Target Calibration**: **L2 (Operations Research Letters)** · Backup: **L2 (Algorithmica)** · Desk-Reject Risk: `MEDIUM`

---

## 1. Main Theorem & Scope Integrity
- **Scope Narrowed from Motivating Problem**: `NO`
- **Proved Theorem**: For every real s>1, the exact price of anarchy is ρ(s)=s/(∑_{k≥1} a_k(1−1/s)^{k−1}). The all-fast geometric equilibria are asymptotically extremal.
- **Explicitly Remaining Open**: None. The full conjecture is proved for every real speed ratio s>1.
- **Scope Audit Note**: The proved theorem matches the original problem completely, including irrational speeds, arbitrary finite instances, common deterministic job priorities, either equilibrium choice at machine indifference, and asymptotic geometric extremality. The manuscript appropriately credits the earlier lower-bound construction and identifies the matching upper bound as its contribution. I found no substantive proof gap.

## 2. Adversarial Stress-Test Record (What Tried to Break This Proof)
### Caught & Resolved During Pipeline Review
- `2026-12-29T13:05:01Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T13:09:34Z` — `audit_b_done` flagged **`REVISE`** (next stage: `PROVE`)
- `2026-12-29T13:12:58Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`

### Independent Cold-Review Clearances
- **[Cold Audit A (gpt-6.2-astra, Adversarial + Code)] Verdict: PASS**: The proof establishes the exact ratio for every real s>1. The slope-jump pairing proves concavity even when several jumps coincide, and uniform convergence justifies passage to the infinite sum. The equilibrium argument covers equal job sizes, either machine choice at indifference, and a final unpaired slow job. The finite all-fast geometric assignments are strict equilibria whose ratios converge to the claimed value. All three verification scripts passed. The new independent test in verify/audit_a_check.py certified 635 equilibrium profiles over eight real-speed intervals for all eight-job multisets with sizes in {1, 2, 4}, including 172 profiles supported at a single speed.
- **[Cold Audit B (gpt-6.3-astra, Independent Math + Novelty)] Verdict: PASS**: The proof is mathematically rigorous for every real s>1. I independently verified the slot representation, concavity argument, potential recurrence, coefficient inequalities, equilibrium induction, disjoint pairing and telescoping identity. Coincident slots, equal processing requirements, indifferent deviations and boundary indices are handled correctly. All infinite series converge for fixed s, and no uniformity across speeds is required. The geometric lower bound has prior precedent, but the matching upper bound is a substantive contribution. Live literature searches found no earlier proof or routine derivation of the exact formula. The full text of Gong et al. was inaccessible during this audit, although its indexed abstract confirms the remaining gap and its bibliography confirms Yan’s thesis.

## 3. Novelty Boundary & Prior-Work Comparison
Fresh searches in English and Chinese found no prior proof of the complete formula. [Gong, Tan and Yan (2022)](https://www.ort.shu.edu.cn/CN/10.15960/j.cnki.issn.1007-6093.2022.03.007) reported a remaining gap of 0.0147. [Brokkelkamp (2022), Chapter 5](https://pure.uva.nl/ws/files/86433413/Thesis.pdf#page=139) established the relevant lower-bound construction. [Berger, Rouhani and Schröder (2025)](https://doi.org/10.1016/j.disopt.2025.100911) obtained the weaker two-machine upper bound of 3/2. The [December 2026 mixed-policy preprint](https://arxiv.org/abs/2612.13182) concerns different scheduling policies. The 2017 Yan thesis was not independently accessible, so priority cannot be certified exhaustively. Since both supplied literature lists were empty, I independently identified six published venue benchmarks. In Operations Research Letters, [Epstein et al. (2023)](https://doi.org/10.1016/j.orl.2023.08.003) establish a tight competitive ratio for a restricted scheduling case, [Miguelez et al. (2023)](https://doi.org/10.1016/j.orl.2023.10.004) characterize PoA in an information-update game, [Rohwedder et al. (2025)](https://doi.org/10.1016/j.orl.2025.107244) bound smoothed scheduling local-search complexity, and [Gu and Liu (2026)](https://doi.org/10.1016/j.orl.2026.107454) give an optimal algorithm for two-agent uniform-machine scheduling. The present exact characterization is competitive with these focused contributions. In Algorithmica, [Gong, Chen and Hayashi (2024)](https://doi.org/10.1007/s00453-023-01198-w) develop several approximation algorithms for scheduling with testing, while [Gao and Zhang (2025)](https://doi.org/10.1007/s00453-024-01277-6) establish distribution-dependent guarantees for strategic scheduling mechanisms. Both have broader algorithmic coverage. Operations Research Letters (Elsevier) is the strongest fit for this concise proof. Algorithmica (Springer) is a credible alternative with expanded exposition. The specialized two-machine scope and unestablished transferability of the potential method make L3 an aggressive target.

### Specific Prior Results Checked Against This Theorem
- Horowitz and Sahni (1976) give the optimal minimum-mean-flow-time algorithm. https://doi.org/10.1145/321941.321951
- Hoeksma and Uetz (2019), Sections 3–4, give the optimal-schedule characterization and the greedy equilibrium condition. https://doi.org/10.1016/j.disopt.2018.08.001
- Gong, Tan and Yan (2022), Theorem 1, give a parametric upper bound. Their introduction credits Yan’s 2017 thesis for the lower bounds and gives the exact value 7/6 at s=2. At s=3/2 their upper bound is 6/5, strictly above the proved value 121/102. https://www.ort.shu.edu.cn/article/2022/1007-6093/20220307.shtml
- Brokkelkamp (2022), Section 5.5 and Table 5.1, gives the all-fast recurrence with the same geometric tail and reports 1.1880 at s=1.58605 for 250 jobs. https://ir.cwi.nl/pub/32132/32132D.pdf#page=138
- Berger, Rouhani and Schröder (2025) give a speed-independent upper bound of 3/2 for two machines. https://doi.org/10.1016/j.disopt.2025.100911
- [Horowitz and Sahni (1976), Exact and Approximate Algorithms for Scheduling Nonidentical Processors](https://doi.org/10.1145/321941.321951) establishes the classical optimal scheduling rule.
- [Hoeksma and Uetz (2019), The price of anarchy for utilitarian scheduling games on related machines](https://doi.org/10.1016/j.disopt.2018.08.001) establishes the greedy equilibrium characterization and earlier bounds.
- [Gong, Tan and Yan (2022), On the worst-case ratio of algorithm SPT for two uniform machines scheduling with minisum criteria](https://www.ort.shu.edu.cn/CN/10.15960/j.cnki.issn.1007-6093.2022.03.007) reports a remaining overall gap of 0.0147 and attributes the lower bound to Yan (2017).
- [Brokkelkamp (2022), How Close Does It Get?, Section 5.5](https://ir.cwi.nl/pub/32132/32132D.pdf#page=138) gives the all-fast recurrence and numerical lower bound of 1.1880. Its geometric tail yields the claimed limiting lower bound.
- [Berger, Rouhani and Schröder (2025), An improved bound for the price of anarchy for related machine scheduling](https://arxiv.org/abs/2401.05740) proves the speed-independent two-machine upper bound of 3/2.
- [Zhang (2026), The price of anarchy in scheduling games under mixed SPT–LPT coordination mechanisms](https://arxiv.org/abs/2612.13182) distinguishes the pure SPT problem from its mixed-policy results and cites the earlier 3/2 upper bound.

## 4. Reproducible Computational Verification
All verification scripts are bundled in `./verify/` and were executed by the host in isolation:

| Script | Command | Exit | Key Output |
|---|---|---:|---|
| `audit_a_check.py` | `python3 verify/audit_a_check.py` | `0` | `Passed 982 equilibrium-vertex checks at 11 exact speeds for all ordered real job sizes with at most 5 jobs. / Certified 635 equilibrium prof` |
| `check_main.py` | `python3 verify/check_main.py` | `0` | `Passed exact slot and potential checks for 716 speeds. / Checked 3290 instances and 4445 equilibria at 10 speeds.` |
| `check_related_work.py` | `python3 verify/check_related_work.py` | `0` | `Passed exact comparisons and recurrence checks. Table 5.1 ratio 1.1880309037` |

## 5. Manuscript Build & Cold Referee Summary
- **LaTeX Build**: `pdflatex + bibtex` passed (`main.pdf`: `226,784` bytes, `0` undefined citations, `0` undefined references, `0` severe overfull boxes).
- **Cold Referee (`gpt-6.2-astra`)**: **`ACCEPT`** — The proof establishes the exact ratio for every real s>1. The finite geometric instances give strict equilibria approaching the claimed value, and the potential argument bounds every pure equilibrium, including either choice at indifference. The manuscript distinguishes the known lower-bound construction from its matching upper bound. The abstract and introduction use appropriate scholarly language, and the AI disclosure identifies the proof work that received assistance.
- **Minor Items Flagged Before Journal Submission**:
  - The bibliography and in-text attributions are internally consistent. I did not independently verify the cited publications. At sign-off, the most useful source checks are Gong, Tan and Yan’s Theorem 1 and Brokkelkamp’s Section 5.5, which support the numerical comparisons and attribution of the lower bound.

## 6. 20-Minute Human Expert Reading Map
1. Theorem 1, lower bound. Pair the largest requirements with the smallest feasible slots to obtain OPT. On the finite geometric instance, job k finishes at p_k(1−q^{n−k+1})<p_k on the fast machine, so the limiting ratio applies under every machine tie rule.
2. Lemma 2. Check the slot count at x=s, where two slots coincide. Counting slots strictly below y=m+1 as well as those at or below it establishes the claimed rank even at a tie.
3. Lemma 3. In each finite partial sum, every upward slope jump from term j≥2 pairs with a larger downward jump from term j−1. This gives concavity before taking the uniform limit, including for irrational s. The endpoint identity H(s)=qH(0) then gives the chord bound.
4. Lemma 1 and Theorem 1, upper bound. Trace how slot subadditivity gives Δ_k≤1 and the chord bound gives A_i≥0. In each slow–fast pair these inequalities control the coefficients of p−d and d, both nonnegative. A final slow job is covered separately by u_0=0.

---
_AI Assistance Transparency: This manuscript and verification dossier were developed with OpenAI Codex (`gpt-6.3-astra` / `gpt-6.2-astra`) under an isolated dual-model cold-audit pipeline. All artifacts are published openly for independent community inspection._

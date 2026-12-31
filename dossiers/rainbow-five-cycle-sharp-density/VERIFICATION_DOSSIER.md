# Verification & Adversarial Audit Dossier
## `rainbow-five-cycle-sharp-density`

> **Verification Status**: Automated Dual-Model Cold Audit (`gpt-6.2-astra` + `gpt-6.3-astra`) + Host LaTeX Build + Cold Referee (`ACCEPT`) — **Pending Final Human Mathematician Sign-Off**.
> **Target Calibration**: **L2 (Journal of Graph Theory)** · Backup: **L1 (Discrete Mathematics)** · Desk-Reject Risk: `MEDIUM`

---

## 1. Main Theorem & Scope Integrity
- **Scope Narrowed from Motivating Problem**: `NO`
- **Proved Theorem**: The conjecture holds: rsat(n,C₅) = (9/5 + o(1))n. Additionally, rssat(n,C₅) = 7n/4 + O(1).
- **Explicitly Remaining Open**: None for the original problem.
- **Scope Audit Note**: The main theorem answers the original question in full, with identical coloring quantifiers and asymptotic precision. The semisaturation theorem is an additional contribution, establishing a strict separation between the two densities. The rooted finite inequality is appropriately qualified. No overclaim was identified.

## 2. Adversarial Stress-Test Record (What Tried to Break This Proof)
### Caught & Resolved During Pipeline Review
- `2026-12-29T17:07:32Z` — `prove` R1 returned **`NARROWED_PROVED`** -> `AUDIT`
- `2026-12-29T17:11:13Z` — `audit_b_done` flagged **`REVISE`** (next stage: `PROVE`)
- `2026-12-29T17:18:55Z` — `prove` R1 returned **`NARROWED_PROVED`** -> `AUDIT`
- `2026-12-29T17:25:56Z` — `audit_a_done` flagged **`REVISE`** (next stage: `PARKED`)
- `2026-12-31T08:17:19Z` — `prove` R2 returned **`PROVED`** -> `AUDIT`
- `2026-12-31T08:28:00Z` — `audit_a_done` flagged **`REVISE`** (next stage: `PROVE`)
- `2026-12-31T08:35:13Z` — `prove` R2 returned **`PROVED`** -> `AUDIT`

### Independent Cold-Review Clearances
- **[Cold Audit A (gpt-6.2-astra, Adversarial + Code)] Verdict: PASS**: The proof establishes both claimed densities. In the sharp lower bound, a leaf’s choice is protected against an earlier transfer on the same link. This makes the successive transfers well-defined, and Section 13 accounts for the units lost at the receiving trees. The exceptional demand is o(n) for every fixed ε>0, which suffices for the claimed lower limit. The bounded-hub argument for semisaturation gives the stronger O(1) additive error stated there. I wrote and ran a new independent verify/audit_a_check.py. It checked 6,117 construction nonedges, all ten possible color equalities on the exceptional five-cycle in eight attachment configurations, and the exact minima through order five. All nine other verification scripts also passed.
- **[Cold Audit B (gpt-6.3-astra, Independent Math + Novelty)] Verdict: PASS**: Both claimed asymptotic results withstand independent mathematical review. The common-hub reduction, exceptional-tree estimates, successive transfer invariants, and final accounting are valid. Independent enumeration reproduced the semisaturation construction's path table and verified edge avoidance for all 57 internal nonedges. The rooted consequence also follows correctly. Live literature searches found the known saturation upper bound and weaker lower bounds, but no prior proof of either claimed sharp density. The contribution appears genuinely nontrivial and novel.

## 3. Novelty Boundary & Prior-Work Comparison
Fresh searches found no prior proof of either claimed density. [Xu, He and Lu](https://arxiv.org/pdf/2501.06782v2), Theorem 1.2 and Problem 8.1, establish the coefficients 3/2 and 9/5 as lower and upper bounds and leave convergence open. [Qiu et al.](https://arxiv.org/pdf/2609.34898) give a general dichotomy and weight bound that does not yield either sharp coefficient. Five published benchmarks support L2 calibration. (1) [Gould et al., JGT 2024](https://doi.org/10.1002/jgt.23052) determine the complete ordinary C5 saturation spectrum and obtain broader odd-cycle results, exceeding this manuscript in structural coverage. (2) [Li, Ma and Xie, JGT 2025](https://doi.org/10.1002/jgt.23211) establish weak rainbow saturation limit existence for general graphs, substantially broader than the present result. (3) [Halfpap, Lidický and Masařík, Discrete Mathematics 2026](https://doi.org/10.1016/j.disc.2026.115053) asymptotically determine proper rainbow C4 saturation and give C5 and C6 constructions, a close benchmark involving different coloring quantifiers. (4) [Lan et al., Discrete Mathematics 2025](https://doi.org/10.1016/j.disc.2025.114504) establish ordinary C6 saturation within an additive constant, stronger error control than the present main theorem. (5) [Song et al., Discrete Mathematics 2026](https://doi.org/10.1016/j.disc.2026.115107) determine exact W4 saturation and characterize extremizers, exceeding the present finite precision. The two sharp densities and substantial color-sensitive transfer argument justify an L2 attempt. The single target graph, lengthy local case analysis and absence of an exact saturation formula limit the case for L3. Both recommendations are conditional exceptions to the saturation preference because every suitable graph-theory journal in the supplied ladder is marked saturated. The publishers are different, Wiley and Elsevier. This is an editorial assessment, not a complete proof certification.

### Specific Prior Results Checked Against This Theorem
- Xu, He and Lu, The Rainbow Saturation Number of Cycles, Theorem 1.2, Proposition 4.1 and Problem 8.1. The paper gives the 9/5 upper construction, a lower bound of (3n−5)/2, and the open limit question. https://arxiv.org/pdf/2501.06782v2
- Chakraborti, Hendrey, Lund and Tompkins, Rainbow saturation for complete graphs, Section 1. The paper defines rainbow semisaturation and records the injective-coloring equivalence. https://arxiv.org/pdf/2212.04640#page=3
- Qiu, Lu, Pan and Xu, On rainbow saturated graphs with minimum number of edges, Proposition 2.1. Its prescribed-color criterion specializes to the length-four path condition used here. https://arxiv.org/pdf/2609.34898#page=4
- [Xu, He and Lu, The Rainbow Saturation Number of Cycles, arXiv:2501.06782v2](https://arxiv.org/pdf/2501.06782v2) — Theorem 1.2 gives the earlier bounds, Proposition 4.1 gives the construction, and Problem 8.1 asks about existence of the limiting density.
- [Qiu, Lu, Pan and Xu, On rainbow saturated graphs with minimum number of edges, arXiv:2609.34898](https://arxiv.org/pdf/2609.34898) — Proposition 2.1 establishes the general color-avoidance criterion. Theorem 1.2 gives a weaker general lower bound.
- [Chakraborti, Hendrey, Lund and Tompkins, Rainbow saturation for complete graphs, arXiv:2212.04640](https://arxiv.org/pdf/2212.04640) — Introduces rainbow semisaturation and the injective-coloring equivalence.

## 4. Reproducible Computational Verification
All verification scripts are bundled in `./verify/` and were executed by the host in isolation:

| Script | Command | Exit | Key Output |
|---|---|---:|---|
| `audit_a_check.py` | `python3 verify/audit_a_check.py` | `0` | `Construction nonedges checked: 6117 / Four-vertex exception color equalities excluded: 80 / Potential reversal paths tested: 4 / Admissible ` |
| `check_limit.py` | `python3 verify/check_limit.py` | `0` | `Indirect marks {'T only': 29588, 'D-leaf': 5173, 'D-center': 5010} minima in half units {'T only': 8, 'D-leaf': 8, 'D-center': 8} / Direct m` |
| `check_linked_pairs.py` | `python3 verify/check_linked_pairs.py` | `0` | `four 1 Counter({'representatives': 1, 'nodes': 1}) / four 2 Counter({'nodes': 185, 'representatives': 5}) / four 3 Counter({'nodes': 436, 'r` |
| `check_main.py` | `python3 verify/check_main.py` | `0` | `('ring',) (n,m,nonedges) = (13, 21, 57) / ('ring', 'ring') (n,m,nonedges) = (25, 42, 258) / (4,) (n,m,nonedges) = (6, 9, 6) / (4, 4) (n,m,no` |
| `check_proof.py` | `python3 verify/check_proof.py` | `0` | `check_single passed / check_four passed / check_accounts passed / check_table passed` |
| `check_semisaturation.py` | `python3 verify/check_semisaturation.py` | `0` | `5 vertices: 1024 graphs, 41 satisfy (E) / 6 vertices: 32768 graphs, 3568 satisfy (E)` |
| `check_sharp.py` | `python3 verify/check_sharp.py` | `0` | `Route families checked {'reversal': 1024, 'leaf': 1344, 'center': 1920} and color implications passed` |
| `check_transfers.py` | `python3 verify/check_transfers.py` | `0` | `Shared choices: [((1, 2), (1, 2))] / Single leaf route cases: 36 forced S = Y / Triples by center (bare, unreduced, reduced): [408, 2820, 25` |
| `search_blocks.py` | `python3 verify/search_blocks.py` | `0` | `Leaf route configurations checked: 729 / [0, 2] [('0a', '1a')] 27 48 None / [0, 2] [('0a', '1a'), ('0a', '1a')] 28 50 None / [0, 2] [('0a', ` |
| `search_first_witness.py` | `python3 verify/search_first_witness.py` | `0` | `15 {'templates': 1775, 'after_choices': 99, 'nodes': 469} / 20 {'templates': 318900, 'after_choices': 12199, 'nodes': 63079}` |

## 5. Manuscript Build & Cold Referee Summary
- **LaTeX Build**: `pdflatex + bibtex` passed (`main.pdf`: `268,499` bytes, `0` undefined citations, `0` undefined references, `0` severe overfull boxes).
- **Cold Referee (`gpt-6.2-astra`)**: **`ACCEPT`** — The manuscript proves both claims in Theorem 1.1 at the stated precision. The saturation argument uses only edge avoidance to find the common hub, then uses color avoidance and the absence of rainbow five-cycles to complete the sharp lower bound. The semisaturation argument gives a bounded additive error in both directions. I checked every path pair in Table 1 and confirmed that its symmetry classes cover all 54 nonadjacent pairs of cycle vertices. The abstract and introduction describe the results accurately and use appropriate scholarly language.
- **Minor Items Flagged Before Journal Submission**:
  - In Lemma 7.4, add that the candidate routes through ux and tx are excluded because both edges have the prescribed color C(a). The preceding sentence gives the equality, but stating its consequence would make the deduction t = u easier to follow.
  - The bibliography is internally consistent, and the manuscript proves the path criterion and constructions it uses. I could not independently verify the external publication records or the version-specific theorem and proposition numbers in the two arXiv references.

## 6. 20-Minute Human Expert Reading Map
1. Lemmas 3.1 and 3.2. Check why the comparison bound drops to at most 2|H| exceptional bare trees, and why a clean pair with fewer than two costly incidences must have three common neighbors in B. Both facts enter the semisaturation count.
2. Proposition 5.1. Follow the transition from one link whose endpoints have hub x to linearly many such links. Avoiding each edge at the ordinary vertex in turn is what forces both endpoints to have hub x.
3. Lemmas 6.2 and 7.1. For an external choice v,b,t, check how the path from w to b excludes both link colors for C(a). The absence of a rainbow cycle x,a,v,b,t,x then forces C(t) = C(a).
4. Lemma 7.2 and Proposition 7.3. Check that a leaf which has already lost a unit can claim its remaining choice while preserving (II). In the internal-link case, verify that the two units on the internal link and the opposite leaf’s claim are permanent.
5. Lemmas 8.1 and 8.2. Trace the one-loss case at a leaf and the forced equality χ(st) = χ(sz) = C(v) at a center. These are the last cases needed to show that transfers leave every eligible tree fully paid.

---
_AI Assistance Transparency: This manuscript and verification dossier were developed with OpenAI Codex (`gpt-6.3-astra` / `gpt-6.2-astra`) under an isolated dual-model cold-audit pipeline. All artifacts are published openly for independent community inspection._

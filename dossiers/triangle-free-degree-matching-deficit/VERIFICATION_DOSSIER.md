# Verification & Adversarial Audit Dossier
## `triangle-free-degree-matching-deficit`

> **Verification Status**: Automated Dual-Model Cold Audit (`gpt-6.2-astra` + `gpt-6.3-astra`) + Host LaTeX Build + Cold Referee (`ACCEPT`) — **Pending Final Human Mathematician Sign-Off**.
> **Target Calibration**: **L2 (European Journal of Combinatorics)** · Backup: **L2 (Electronic Journal of Combinatorics)** · Desk-Reject Risk: `MEDIUM`

---

## 1. Main Theorem & Scope Integrity
- **Scope Narrowed from Motivating Problem**: `NO`
- **Proved Theorem**: For every integer d ≥ 10¹² and every integer d < m < Z(d), F(d,m) = dm + m − d + 1. More generally, writing m = kZ(d) + r with 0 ≤ r < Z(d), we prove F(d,m) = dm + k⌊d/2⌋ + max(0,r−d+1). The sharp even-degree vertex-deletion stability theorem is also proved.
- **Explicitly Remaining Open**: None for the original sufficiently-large-degree problem. The explicit threshold 10¹² has not been optimized.
- **Scope Audit Note**: The explicit threshold d ≥ 10¹² satisfies the original sufficiently-large-degree quantifier. Both parities and the entire requested interval are covered. The arbitrary-m formula and even-degree deletion theorem extend the original objective. Fresh searches found no prior proof of the complete large-degree formula. [Ahanjideh–Ekim–Yıldız](https://arxiv.org/pdf/2207.02271) conjectured it, and [Banak–Ekim–Taşkın](https://arxiv.org/pdf/2304.01729) supplied the construction and computational cases. A [recent formal proof of Conjecture 6.5](https://www.trureturing.org/research/ahanjideh-ekim-yildiz-2022-z-of-d-conjecture-6-5/) overlaps the odd-degree threshold argument and merits citation. The supplied proof ends during §5.3, and workspace policy blocked retrieval of the complete note. This PASS concerns scope and apparent novelty, with full mathematical certification outstanding.

## 2. Adversarial Stress-Test Record (What Tried to Break This Proof)
### Caught & Resolved During Pipeline Review
- `2026-12-29T13:44:21Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T14:01:19Z` — `referee_draft` flagged **`MAJOR_REVISION`**, triggering targeted manuscript revision

### Independent Cold-Review Clearances
- **[Cold Audit A (gpt-6.2-astra, Adversarial + Code)] Verdict: PASS**: The proof establishes the formula for every integer d ≥ 10¹² and m ≥ 0. The deficit argument covers every parity and boundary case. In particular, both exceptional configurations at h = 1 or 3 force D ≥ B, including equality, which suffices to contradict D < B. The matching reduction and packing argument cover arbitrary m, and the blow-up at d = 4j, m = 5j − 1 proves sharpness of the uniform even-degree deletion threshold. Both scripts passed. The new independent script verify/audit_a_check.py certified 19 numerical margins uniformly for d ≥ 10¹², checked the matching reduction on all 33,868 labeled graphs through six vertices, and verified 314,729 small and 15,000 large five-class instances using cut bounds.
- **[Cold Audit B (gpt-6.3-astra, Independent Math + Novelty)] Verdict: PASS**: The proof is mathematically sound. The deficit estimates, five-class reduction, exceptional configurations, integer inequalities, constructions, matching reduction and packing argument all check out uniformly for d ≥ 10¹². The deletion threshold is sharp as a uniform statement. Live literature searches found no prior proof of the claimed large-degree formula or deletion theorem. A related result establishes the odd-degree value of Z(d), but the substantially stronger deficit bounds remain a genuine contribution.

## 3. Novelty Boundary & Prior-Work Comparison
Five verified benchmarks support L2. European Journal of Combinatorics published [Chakraborti–Chen (2024)](https://doi.org/10.1016/j.ejc.2024.103955), which obtains broader extremal classifications, [Fang–Zhu–Chen (2025)](https://doi.org/10.1016/j.ejc.2025.104137), which similarly resolves exact forbidden-subgraph problems for sufficiently large parameters, and [On hypergraph Turán problems with bounded matching number (2025)](https://doi.org/10.1016/j.ejc.2025.104155), a close methodological benchmark. Electronic Journal of Combinatorics published [Ma–Hou–Yin (2026)](https://doi.org/10.37236/13563), obtaining exact clique and star counts under matching restrictions, and [Wang–Wang–Yang (2026)](https://doi.org/10.37236/14444), combining an exact matching-constrained extremal result with a two-colored Mantel theorem and uniqueness. The present uniform formula and deletion stability are competitive at L2. The specialized deficit analysis, enormous threshold and reliance on an existing packing framework make L3 ambitions difficult to justify without broader structural consequences.

### Specific Prior Results Checked Against This Theorem
- Ahanjideh, Ekim and Yıldız state the intermediate formula as Conjecture 6.1 and the arbitrary-m formula as Conjecture 6.4. https://arxiv.org/pdf/2207.02271
- Banak, Ekim and Taşkın give the intermediate construction on pp. 12–13. Proposition 4.1 verifies its edge count and states extremality conditionally. https://arxiv.org/pdf/2304.01729
- The separate formal result reported for Conjecture 6.5 concerns the odd-degree value of Z(d). https://www.trureturing.org/research/ahanjideh-ekim-yildiz-2022-z-of-d-conjecture-6-5/
- [Ahanjideh, Ekim and Yıldız, Maximum size of a triangle-free graph with bounded maximum degree and matching number](https://arxiv.org/pdf/2207.02271), especially Conjectures 6.1, 6.4 and 6.5.
- [Banak, Ekim and Taşkın, Constructing extremal triangle-free graphs using integer programming](https://arxiv.org/pdf/2304.01729), pp. 12–13, gives the intermediate construction and computational results through d = 10.
- [Trureturing, The extremal matching number of almost regular triangle-free graphs](https://www.trureturing.org/research/ahanjideh-ekim-yildiz-2022-z-of-d-conjecture-6-5/), reports a formal proof of Conjecture 6.5 using related five-class missing-edge inequalities. Its scope is restricted to almost regular factor-critical graphs.
- [Nistal, The minimum number of triangles in regular graphs of odd order below half density](https://aixiv.online/pdf/2612.04108), studies related vertex-deletion stability under exact regularity.

## 4. Reproducible Computational Verification
All verification scripts are bundled in `./verify/` and were executed by the host in isolation:

| Script | Command | Exit | Key Output |
|---|---|---:|---|
| `audit_a_check.py` | `python3 verify/audit_a_check.py` | `0` | `Uniform square-root margin certificates: 19 / Matching reductions on labeled graphs: 33868 / Small five-class cut certificates: 314729 / Lar` |
| `check_main.py` | `python3 verify/check_main.py` | `0` | `Graph constructions passed for d = 12..100 / Packing DP passed for d = 12..400 through 5Z / Class-size vectors checked: 65505 / Single-verte` |

## 5. Manuscript Build & Cold Referee Summary
- **LaTeX Build**: `pdflatex + bibtex` passed (`main.pdf`: `229,785` bytes, `0` undefined citations, `0` undefined references, `0` severe overfull boxes).
- **Cold Referee (`gpt-6.2-astra`)**: **`ACCEPT`** — The fixed-order deficit argument proves Theorem 2 for the stated degree range, and the constructions and component-packing argument give the formula in Theorem 1 for every matching bound. The sharpness example establishes exactly the uniform claim made for even degrees. The abstract and introduction state the scope accurately, and the disclosure identifies the AI contribution to proof development, testing, and drafting.
- **Minor Items Flagged Before Journal Submission**:
  - The citation to the online Conjecture 6.5 record is attributed as a reported result, and the manuscript proves its own threshold statement in Corollary 4. I found no internal citation inconsistency. The release identifier and its claimed range of odd degrees still merit an external check at author sign-off.

## 6. 20-Minute Human Expert Reading Map
1. Theorem 1 and Corollary 4. In the endpoint construction for even b and odd d, check that the shifted matching avoids the previously deleted pairs and exposes exactly one vertex. The resulting edge count gives the strict inequality needed to force a perfect matching after any vertex deletion.
2. Lemma 3 and Theorem 1. Check that deleting a vertex covered by every maximum matching lowers the matching number by exactly one. In the packing step, check the case a+b−Z<d, where discarding the remainder still preserves the upper bound on excess.
3. Lemmas 5 and 6. In the even case with two mixed vertices, follow the bound of 10√d on the remaining deficit. It gives each mixed vertex a degree-d neighbor on each side, which yields D≥d−2 and contradicts D≤d−4.
4. Lemmas 7–9. Check how the disjoint 5-cycles exclude h≤−3. For positive h, verify the cancellation of the two neighbor counts in the unlabeled-vertex case and the deduction s₀≥1 in the incompatible-edge case.
5. Theorem 2, final odd-degree case. When h=3 and three entries equal one, the two nonconsecutive classes count disjoint sets of missing edges. Their contribution gives D≥2(Q*−2)−Q*=B, so equality suffices.

---
_AI Assistance Transparency: This manuscript and verification dossier were developed with OpenAI Codex (`gpt-6.3-astra` / `gpt-6.2-astra`) under an isolated dual-model cold-audit pipeline. All artifacts are published openly for independent community inspection._

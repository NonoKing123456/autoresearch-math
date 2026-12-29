# Verification & Adversarial Audit Dossier
## Ordinal maximin shares can be incompatible under a common valuation

- **Preprint DOI**: https://doi.org/10.5281/zenodo.24520710
- **Calibrated Venue**: `L2` — Operations Research Letters (Preprint)
- **Audit Coverage**: Independent Code Verification (`PASS`) · **1** Isolated Cold Red-Team(s) · **2** Classical Reduction(s) Explicitly Checked

---

## 1. Strongest Adversarial Objections Tested & Clearances
### Independent Cold Red-Team #1 — Verdict: `PASS` · Confidence: `HIGH`
The two-agent case is already covered by a stronger theorem, and the grid rigidity argument extends from the earlier equal-axis construction by finite hyperplane avoidance. The distinct contribution is the choice of unequal axis lengths and entitlement denominators that forces incompatible bundles under one common valuation.

## 2. Classical Reductions & Prior-Art Overlaps Explicitly Ruled Out
- **[CHECKED] The two-agent result is an immediate corollary of Babaioff, Ezra, and Feige. Observation 3.9 guarantees exact AnyPrice Share allocations for two agents with arbitrary additive valuations and entitlements. Proposition 3.7 gives APS ≥ OMMS. This covers heterogeneous valuations as well. [Fair-Share Allocations for Agents with Arbitrary Entitlements](https://arxiv.org/pdf/2103.04304)** (Cold Red-Team #1)
- **[CHECKED] The negative result has a short reduction using the earlier grid argument and standard finite hyperplane avoidance. On the stated rectangular grid, let A be the slice-incidence matrix and vary the valuation in 1 + ker A. Every row-space indicator is a sum of single-coordinate functions. Two nonconstant coordinate functions would give at least three distinct values on the full product, so a binary indicator in the row space is a union of slices of one axis. For each other subset S and each target q_i |M|, the corresponding subset-sum equality cuts out a proper hyperplane in 1 + ker A. Choose a positive rational point near 1 outside all these finitely many hyperplanes and clear denominators. The equal-valued slices witness proportional OMMS, and bundles using distinct axes intersect. The stated entitlements then give the same contradictions. [Procaccia and Wang, draft §2, Lemma 2.7](https://procaccia.info/courses/15896s16/docs/paper12b.pdf)** (Cold Red-Team #1)

## 3. Independent Computational & Symbolic Verification
Reconstructed the grid valuation by solving slice-balance equations from the theorem statement. Used exact integer and rational arithmetic, exhaustive Boolean checks for grid rigidity, and exact affine coefficient identities for every n ≥ 3. The script documents the general proofs that connect these checks to OMMS, including averaging and attainment for arbitrary real inputs when n ≤ 2.

Runnable standalone scripts bundled in [`./verify/`](./verify/):
- `python3 verify/check_omms.py`

### Claims Independently Checked
- **`PASS`** OMMS allocations exist for every one-agent and two-agent instance.
- **`PASS`** For every n ≥ 3, the construction has positive integer good values and rational entitlements, every OMMS equals its proportional share, and no allocation meets all shares.
- **`PASS`** The 900-good instance with entitlements (1/6, 1/10, 11/15) has no OMMS allocation.
- **`PASS`** The 24-good instance with entitlements (1/4, 1/4, 1/6, 1/3) has no OMMS allocation, and exhaustive subset sums confirm the exact-demand bundle counts.
- **`PASS`** The auxiliary search exhausts all positive OMMS demand profiles with total least breakpoint cost at most one for multisets of one to eight goods valued from one to five.

## 4. Independent Referee, Scope & Transparency Notes
- **Venue Calibration Note**: 预计 L2（Operations Research Letters）/ 备选 L2（Social Choice and Welfare）. A short impossibility note answering an explicit AAAI 2022 and ACM TEAC 2024 question. The construction shows that exact ordinal maximin share (OMMS) allocations can fail for every agent count from three onward, even when all agents value the goods identically and each OMMS equals the agent’s proportional share. The two-agent guarantee follows from the stronger AnyPrice Share theorem. The new step is making entitlement denominators force incompatible bundles in an extension of the classical maximin-share grid. [AAAI question](https://doi.org/10.1609/aaai.v36i5.20425) [ACM TEAC question](https://doi.org/10.1145/3665799) [AnyPrice Share theorem](https://arxiv.org/html/2103.04304) [Earlier grid argument](https://procaccia.info/courses/15896s16/docs/paper12b.pdf)
- **Caveat [MINOR] (`PROOF_NOTE.md §4, exact checks`)**: The referenced checker and search log were outside the authorized inputs. Independent exact arithmetic verified both grids' positivity, slice sums, and eligible axes. The 24-good grid has four bundles of value 6B and six of value 4B, with zero disjoint pairs across those classes. Independent enumeration found zero infeasible positive demand profiles among 1,046,360 profiles across the 1,286 stated multisets. The theorem is proved in §§1–3.

---
_Published openly for peer scrutiny under AutoResearch 2.0 (Yiheng Fang, New York University). All code and audit records are archived alongside the Zenodo preprint._

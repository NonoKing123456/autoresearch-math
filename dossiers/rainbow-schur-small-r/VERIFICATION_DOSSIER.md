# Verification & Adversarial Audit Dossier
## Extremal sets for rainbow sum-free colorings with four to seven colors

- **Preprint DOI**: https://doi.org/10.5281/zenodo.24520300
- **Calibrated Venue**: `L2` — European Journal of Combinatorics (Preprint)
- **Audit Coverage**: Independent Code Verification (`PASS`) · **1** Isolated Cold Red-Team(s) · **3** Classical Reduction(s) Explicitly Checked

---

## 1. Strongest Adversarial Objections Tested & Clearances
### Independent Cold Red-Team #1 — Verdict: `PASS` · Confidence: `HIGH`
The finite certificate would be insufficient if the two matchings formed a cycle or if a Schur triple could involve a vertex outside the two windows. For m>n/3, every matching edge goes from below 2m to above 2m. An alternating walk shifts its lower endpoint by a fixed nonzero signed amount b−m every two steps, so a cycle cannot close. Every restricted triple has both summand offsets in [0,L] and sum offset in [1,L], with L=n−2m<m. All other vertices are free, so deleting their holes contributes exactly through the normalization. Both scripts reproduced all 38 parameter cases, 154 hole patterns, and seven equality cases using integer and rational arithmetic. A separate enumeration using literal color labels reproduced both n=14 counts.

## 2. Classical Reductions & Prior-Art Overlaps Explicitly Ruled Out
- **[CHECKED] The dense four-color branch follows directly from the published estimate. For even n the dense upper bound is (6+o(1))2^n, below the interval's (25/4)2^n. For odd n a proper dense subset has at most (3+o(1))2^n colorings, while two-color maps alone give [n] at least 6·2^n−8. [Cheng et al., Theorem 1.5](https://arxiv.org/html/2005.14384v2#S1.SS3)** (Cold Red-Team #1)
- **[CHECKED] I found no classical shortcut to the full classification. The published one-vertex argument gives an excess multiplier (3r−2)^2/r^3 greater than one for all four target values of r. The standard operator-norm bound supplies decay once the two matchings are proved to form paths. The exact maxima and uniqueness still require the finite comparisons. [Cheng et al., Proposition 5.1 and §5](https://arxiv.org/html/2005.14384v2#S5)** (Cold Red-Team #1)
- **[CHECKED] Disproving the printed even-n formula alone is elementary. At n=4 the two triples share vertices 1 and 3. Conditioning on whether their colors agree gives g([4],r)=r^3+4r(r−1), which exceeds the printed (3r−2)^2 by (r−1)(r−2)^2. The n=14 example separately shows a strict loss for the proposed interval even when that interval's two triples share only one vertex. [Cheng et al., Conjecture 6.1](https://arxiv.org/html/2005.14384v2#S6)** (Cold Red-Team #1)

## 3. Independent Computational & Symbolic Verification
Integer enumeration of labelled colorings on restricted Schur triples generated from actual subsets. The checker propagates color constraints in vertex-degree order and counts the remaining independent vertices by a product. Fraction arithmetic certifies the scalar inequalities and both infinite tails beyond a fixed search rectangle. Each surviving hole pattern is realized on an integer interval, and the offset description shows that translating the two windows preserves its normalized count.

Runnable standalone scripts bundled in [`./verify/`](./verify/):
- `python3 verify/independent_check.py`

### Claims Independently Checked
- **`PASS`** The coloring counter agrees with exhaustive enumeration of all labelled maps on the test domain.
- **`PASS`** Theorem 1 gives the exact two coloring counts and their strict ordering.
- **`PASS`** The scalar bounds hold exactly, and the cutoffs exclude all excesses and hole counts beyond the search rectangle.
- **`PASS`** Every surviving hole placement satisfies its target bound. Equality occurs exactly at the seven stated interval cases, and the odd four-color maximum among survivors is 83/32.

### Recorded Verification Boundaries / Caveats
- The verification takes the cited dense-set bound and stability theorem (Theorems 1.5 and 1.8) in the form stated in PROOF_NOTE.md. Their original statements and proofs were outside the supplied inputs.

## 4. Independent Referee, Scope & Transparency Notes
- **Venue Calibration Note**: Concise extremal combinatorics research paper. It proves the sufficiently-large-n version of all three parts of Cheng et al.’s Conjecture 6.1, including uniqueness for every r from 4 through 7, and gives an n=14, r=4 counterexample to the printed even-n statement. The threshold is existential. The published dense-set bound and stability theorem supply the global reduction. The new step uses two matchings and a path-counting bound to reduce the remaining comparison to 38 parameter cases and 154 hole patterns. The cold red team passed the result, and the supplied certificate reproduced those checks and the counterexample on rerun. [Source conjecture](https://arxiv.org/html/2005.14384v2#S6).

---
_Published openly for peer scrutiny under AutoResearch 2.0 (Yiheng Fang, New York University). All code and audit records are archived alongside the Zenodo preprint._

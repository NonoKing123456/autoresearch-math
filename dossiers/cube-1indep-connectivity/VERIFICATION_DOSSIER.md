# Verification & Adversarial Audit Dossier
## Connectivity in 1-independent bond percolation on the three-dimensional cube

- **Preprint DOI**: https://doi.org/10.5281/zenodo.24548165
- **Calibrated Venue**: `L2` — Journal of Theoretical Probability (Submitted)
- **Audit Coverage**: Independent Code Verification (`PASS`) · **1** Isolated Cold Red-Team(s) · **3** Classical Reduction(s) Explicitly Checked

---

## 1. Strongest Adversarial Objections Tested & Clearances
### Independent Cold Red-Team #1 — Verdict: `PASS` · Confidence: `HIGH`
The sharp conclusion depends on a support restriction with no available reduction from unrestricted laws. At p = 0.5828, the unrestricted certificate gives 0.04906 while the signs value is about 0.06003. The numerical and structural results therefore leave unrestricted signs optimality undecided. Both supplied verifiers completed successfully. The stored certificates passed all 33 interval checks using exact arithmetic, and the independent checker regenerated multipliers and verified them with exact residual corrections.

## 2. Classical Reductions & Prior-Art Overlaps Explicitly Ruled Out
- **[CHECKED] The two asymptotic bounds are direct corollaries of published renormalization theorems. Set k = 3, p = 1457/2500, and P = 2453/50000. With a = 16181/10000, exact arithmetic gives P − a(1−p)^4 = 15217155313019/390625000000000000 > 0 and (2a−1)^2 − 5 = 14761/25000000 > 0. Since 2a−1 > 0, the required strict inequality follows. The finite Q3 bound supplies the new input. [Theorems 1.7 and 1.9](https://arxiv.org/html/2206.12335v2#S1)** (Cold Red-Team #1)
- **[CHECKED] Theorem 1 adds standard McCormick envelopes and interval splitting to the published LP. I independently thinned the exact primal witness from p = 0.583 to p = 0.5828 and checked all equalities of the published LP. Its connectivity is below 0.043951, so that LP alone cannot certify the claimed 0.04906 floor. [Published Q3 LP](https://arxiv.org/html/2206.12335v2#S3.SS1), [McCormick's original paper](https://doi.org/10.1007/BF01580665)** (Cold Red-Team #1)
- **[CHECKED] The existence of a disjoint-path pairing for every even vertex set has a short direct proof. List the selected vertices around the Hamiltonian cycle 0, 1, 3, 2, 6, 7, 5, 4, 0 and pair successive selected vertices in order. The connecting arcs are vertex-disjoint. This removes that enumeration from Theorem 2. The prescribed four-vertex comparisons and the positivity argument for the complex factorization still carry the cutoff result. I found no classical reduction for either finite theorem in full.** (Cold Red-Team #1)

## 3. Independent Computational & Symbolic Verification
Reconstructed the cube and its moment constraints from the definitions. SciPy proposed dual multipliers, and integer arithmetic certified every interval bound by checking the residual on all 2,112 orbit columns. Exhaustive routing and exact polynomial arithmetic checked the finite claims in Theorem 2. The sharp minimization result applies to cut-supported laws.

Runnable standalone scripts bundled in [`./verify/`](./verify/):
- `python3 verify/check.py`

### Claims Independently Checked
- **`PASS`** Theorem 1 holds at all three stated values of p. The 33 cases cover the full path-moment ranges.
- **`PASS`** Every disjoint-path pairing required by the spin-moment argument in Theorem 2 exists.
- **`PASS`** Theorem 2's cutoff construction has nonnegative normalized masses through the cutoff, common edge marginal p, 1-independence, and strictly lower connectivity than the signs law for p > 1/2 through the cutoff.
- **`PASS`** The p=1457/2500 connectivity floor satisfies the strict numerical threshold invoked in the corollary.

### Recorded Verification Boundaries / Caveats
- The corollary's published renormalization hypotheses and prior 0.5847 bounds were taken as cited premises. Their source statements and proofs were outside the permitted input.

## 4. Independent Referee, Scope & Transparency Notes
- **Venue Calibration Note**: Compact specialist probability paper. The sharp cutoff and unique signs-law minimizer for cut-supported laws on Q3 supply the main structural result. Three exact connectivity bounds for unrestricted 1-independent laws supply a separate contribution, lowering two published high-dimensional threshold bounds from 0.5847 to 0.5828. The unrestricted signs conjecture remains open. 预计 L2（Journal of Theoretical Probability）/ 备选 L2（Electronic Journal of Probability）
- **Caveat [MINOR] (`PROOF_NOTE.md, §2, corollary`)**: The pointer to §5 for the published 0.5847 bounds is incorrect. The lattice bound is Theorem 2 in the Oxford author copy, and the giant-component bound follows from Theorem 7 and Lemma 6 in §1. [Oxford author copy](https://people.maths.ox.ac.uk/scott/Papers/1independent.pdf#page=3)

---
_Published openly for peer scrutiny under AutoResearch 2.0 (Yiheng Fang, New York University). All code and audit records are archived alongside the Zenodo preprint._

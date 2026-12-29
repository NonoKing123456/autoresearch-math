# Verification & Adversarial Audit Dossier
## A single-exponential size bound above the binary Plotkin point for odd forbidden list sizes

- **Preprint DOI**: https://doi.org/10.5281/zenodo.24596321
- **Calibrated Venue**: `L2` — Designs, Codes and Cryptography (Preprint)
- **Audit Coverage**: Independent Code Verification (`PASS`) · **2** Isolated Cold Red-Team(s) · **6** Classical Reduction(s) Explicitly Checked · Mock Referee (`MAJOR_REVISION`)

---

## 1. Strongest Adversarial Objections Tested & Clearances
### Independent Cold Red-Team #1 — Verdict: `PASS` · Confidence: `HIGH`
The five-word expurgation leaves a correlation ceiling of order 1/√ln(1/ε), whereas the cubic size bound requires order ε. The affine and projection theorems impose extra hypotheses that the expurgation does not supply. The retained theorems survive the audit, but their combination leaves the polynomial headline unproved.

### Independent Cold Red-Team #2 (Cross-Model) — Verdict: `PASS` · Confidence: `HIGH`
The project title overstates what passed. The proof establishes a single-exponential unrestricted bound and conditional polynomial bounds. The missing implication is precise: the five-word expurgation does not reach the linear-in-ε correlation ceiling needed for the cubic estimate. I found no mathematical defect in the four theorems as stated in the proof note.

## 2. Classical Reductions & Prior-Art Overlaps Explicitly Ruled Out
- **[CHECKED] The unrestricted bound has a short reduction from the quadratic refinement of the published mean-radius calculation and a standard conditional-expectation argument. In any capped subcode of size m ≥ 4L², put u = ε + τ_L‖μ‖². The mean majority disagreement of each row is at most τ_L − τ_L‖μ‖². On a distinct tuple, some row exceeds this mean by more than u, so one of the L² reveal increments exceeds u/L. The collision bound and averaging fix a row, reveal step, and prefix where this happens for at least m/(2L²) words. The increment is ⟨a,x−μ⟩ with ‖a‖ ≤ 1/2. Split off exactly ⌊m/(2L²)⌋ witnesses, whose mean moves by more than 2u/L. The law of total variance gives a child with squared mean gain at least u²/L⁴, and both children retain at least m/(4L²) words. Each step lowers 1/u by at least b_L/(1+b_L), giving the stated bound. This makes the reciprocal iteration and the quantitative mean estimate the points to compare with prior work. [Alon–Bukh–Polyanskiy, §4](https://arxiv.org/html/1710.10663v2#S4)** (Cold Red-Team #1)
- **[CHECKED] The covariance-decay corollary is a direct covering argument. Markov retains at least half the words within distance 1/4 of their mean in the complementary projection. Cover the projected unit ball by at most 9^r balls of radius 1/4. Two retained words in a cell have squared distance at most 1/2, hence relative Hamming distance at most 1/8. The cap allows at most four per cell, giving |C| ≤ 8·9^r.** (Cold Red-Team #1)
- **[CHECKED] The unrestricted bound has a short proof once the quadratic bias estimate is established. For a subcode of size at least 4L², a distinct random tuple occurs with probability greater than 1/2. The cap then forces one of L² row-reveal increments above u/L. Fixing a prefix gives a set of relative size at least 1/(4L²) whose mean shifts by more than 2u/L, since the increment is linear in the next word with coefficient norm at most 1/2. The squared-mean identity gives a child with u′ ≥ u + b_L u². Thus 1/u drops by at least b_L/(1+b_L) per split. This proves the stated exponential bound. The quantitative bias estimate and its use at every split are the steps beyond the published qualitative bias lemma. [Alon–Bukh–Polyanskiy, Lemmas 8 and 13](https://arxiv.org/html/1710.10663v2)** (Cold Red-Team #2)
- **[CHECKED] The conditional cubic bound admits a shorter Walsh expansion proof. A row's majority-disagreement indicator has constant coefficient τ_L, and sign reversal eliminates all odd degrees. For independent sampled words, each remaining degree-d column average has second moment n⁻²Σ_{j,h}(E X_jX_h)^d ≤ E G², where G is the correlation of two independent words. Parseval and Cauchy–Schwarz give E(D_i−τ_L)² ≤ 2^L E G². Also (E G²)^{3/2} ≤ E|G|³ ≤ 2E(G_+)³ because E G³ is a sum of squares. The pair ceiling and the diagonal probability 1/|C| now give the claimed cubic cutoff by a union bound over rows and collisions.** (Cold Red-Team #2)
- **[CHECKED] The entropy iteration in the five-word path proof can be removed. In the notation of (P2), every leaf-position subfamily of size at least K has mean norm below v=β/32 by Theorem 1. The selected decrement event moves that leaf mean by more than β/16=2v, so its child has mean norm greater than v and hence size below K. The child retains at least γ/768 of the r paths, giving r<768K/γ in one step. The five-word slack calculation and the integral shortening argument still supply the substantive parts of Theorem 2.** (Cold Red-Team #2)
- **[CHECKED] The trace-tail corollary follows directly from Markov's inequality and a Euclidean covering bound. At least half the words have centered tail norm at most 1/4. A radius-1/4 cover of the projected unit ball uses at most 9^r cells. Two retained words in one cell differ by at most 1/2 in each orthogonal component, giving relative Hamming distance at most 1/8. The cap allows four words per cell, yielding 8·9^r.** (Cold Red-Team #2)

## 3. Independent Computational & Symbolic Verification
Independent integer enumeration and Fraction arithmetic. I eliminated the normalization variable and used fraction-free determinants to enumerate every active set of the five-word weight arrangement. The 800 exact column equalities establish the radius formula at every block length by linearity on each weight cell and averaging over columns. I also reviewed the general arguments for rounding, bias refinement, path expurgation, affine extraction, and projection bounds. The finite diagnostics supplement those arguments.

Runnable standalone scripts bundled in [`./verify/`](./verify/):
- `python3 verify/check_independent.py`
- `python3 verify/gate2_raw_definitions.py`

### Claims Independently Checked
- **`PASS`** The five-word fractional-radius formula exhausts the weight arrangement and gives the stated cost on every sign column.
- **`PASS`** Theorem 1 majority bias, variance bound, split gain, and reciprocal drop agree with the raw definitions.
- **`PASS`** Theorem 2 path expurgation uses the stated leaf coefficients, pooled expectation, shortening margin, and retention constants.
- **`PASS`** Theorem 3 circuit exchange holds across the full four-dimensional circuit range. Character averaging, cube counting, and shortening passed exact diagnostics.
- **`PASS`** The one-sided pair moments, projected covariance identities, and constants used in Theorem 4 and its covariance corollary passed exact diagnostics.

## 4. Independent Referee, Scope & Transparency Notes
- **Mock Referee (`MAJOR_REVISION`)**: The main theorem is correct. For every fixed odd forbidden list size L ≥ 5, it gives a block-length-uniform bound of exp(O_L(1/ε)) for arbitrary binary codes. The quadratic deficit in expected majority disagreement supplies the margin ε + τ_L‖μ‖². Revealing the words one at a time locates an affine increment that forces a squared-mean gain in a subcode of controlled size. Iterating the reciprocal of the margin gives the claimed exponent. The majority center is integral, and the proof handles collisions and the radius floor. I also checked the covariance estimate, the five-word path argument and shortening, the affine circuit exchange, and the projection bounds. The independent checker reproduced all 800 exact column identities for the five-word dual formula. The unrestricted theorem warrants a focused paper in this journal after substantial revision.
- **Venue Calibration Note**: Theorem-driven extremal coding theory paper. The block-length-uniform exp(O_L(1/ε)) bound replaces the published Ramsey tower for every fixed odd forbidden list size L ≥ 5, including for nonlinear codes. The proof is short, but the improvement applies to the full class, and five-word expurgation adds independent substance. The unrestricted polynomial conjecture remains open. 预计 L2（Designs Codes and Cryptography）/ 备选 L1（Discrete Mathematics）. [Published Ramsey bound](https://arxiv.org/html/1710.10663v2#S10) [Polynomial conjecture](https://web.math.princeton.edu/~nalon/PDFS/ll70.pdf#page=15)
- **Caveat [MINOR] (`PROOF_NOTE.md, opening summary`)**: The phrase 'Polynomial bounds require' suggests that the listed structural hypotheses are necessary. The theorems establish sufficient conditions and leave the unrestricted polynomial bound open.

---
_Published openly for peer scrutiny under AutoResearch 2.0 (Yiheng Fang, New York University). All code and audit records are archived alongside the Zenodo preprint._

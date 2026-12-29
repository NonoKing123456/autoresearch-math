# Verification & Adversarial Audit Dossier
## Planar monomials in extension degree five and in selected odd degrees in large characteristic

- **Preprint DOI**: https://doi.org/10.5281/zenodo.24596436
- **Calibrated Venue**: `L2` — Finite Fields and Their Applications (Preprint)
- **Audit Coverage**: Independent Code Verification (`PASS`) · **2** Isolated Cold Red-Team(s) · **5** Classical Reduction(s) Explicitly Checked · Mock Referee (`MAJOR_REVISION`)

---

## 1. Strongest Adversarial Objections Tested & Clearances
### Independent Cold Red-Team #1 — Verdict: `PASS` · Confidence: `HIGH`
The degree-21 parity argument must handle every possible affine lift coset. The exact replay checked all 28 cosets compatible with the three-zero lower bound and found, in each, a zero set of size at most four containing the prescribed pair. Two negative inverse entries on that pair then give |Z|−2L ≤ 0, contradicting the required lower bound of one. I also reproduced the denominator-32 search over 11,647 orbits with minimum gain 81/32. The full read-only interval replay used the existing executable and covered 3,227 primes and 12,908 roots with zero uncovered cases. I inspected the C++ source for box coverage, cyclic carries, integer bounds, and positive residue normalization.

### Independent Cold Red-Team #2 (Cross-Model) — Verdict: `PASS` · Confidence: `HIGH`
In composite degree, the positive odd mass on one coset does not control negative entries outside it. Using total mass one to infer a unit vector there would invalidate Theorem 10. The proof uses that inference only after establishing global nonnegativity in the prime-degree and denominator-two branches. For larger denominators it uses the separate zero-set inequality |Z|−2L≥1. In degree 21 I reproduced all 128 projected patterns and all 28 admissible lift cosets. These force the negative entries into one residue class modulo three, while a different class contributes at least 1 to a folded inverse entry bounded above by 1/2. The objection is resolved for the stated degrees.

## 2. Classical Reductions & Prior-Art Overlaps Explicitly Ruled Out
- **[CHECKED] Theorem 2 and the sufficiency directions of Theorems 1 and 10 are classical. Write x^(p^i+p^j) = (x^(1+p^(j−i)))^(p^i). Postcomposition by the additive Frobenius bijection preserves planarity. Apply the Coulter–Matthews criterion to x^(1+p^(j−i)). When i = j, the step-one difference is an affine bijection with nonzero linear coefficient. [Coulter–Matthews, Theorem 3.3](https://cpb-us-w2.wpmucdn.com/sites.udel.edu/dist/a/6463/files/2017/08/planar-1vircig.pdf)** (Cold Red-Team #1)
- **[CHECKED] No classical reduction of the new necessity claims surfaced. Zieve's theorem requires q ≥ (t−1)^4 after Frobenius normalization to an exponent t coprime to p. Theorems 1 and 10 quantify over the entire exponent range. [Zieve's theorem](https://arxiv.org/abs/1301.5004)** (Cold Red-Team #1)
- **[CHECKED] Theorem 2 and both sufficiency directions have a short classical proof. Scaling reduces planarity to step one. With k=j−i, Frobenius substitution reduces its linear part to y+y^(p^k). For k=0 this is 2y. For k>0 a nonzero kernel exists exactly when (p^n−1)/(p^gcd(k,n)−1) is even. This quotient has the parity of n/gcd(k,n). [Coulter–Matthews, Theorem 3.3](https://cpb-us-w2.wpmucdn.com/sites.udel.edu/dist/a/6463/files/2017/08/planar-1vircig.pdf)** (Cold Red-Team #2)
- **[CHECKED] Zieve’s Theorem 1.4 requires p∤t and p^n≥(t−1)^4. Frobenius rotation cannot guarantee the size condition. At p=67, n=5, the candidate d=4622 has digit sum 68, satisfies d≡2 mod 66 and gcd(d,67^5−1)=2, and is the smallest positive representative in its Frobenius orbit. Yet 4621^4>67^5. The classical theorem leaves this candidate for a further argument. [Zieve, Theorem 1.4](https://websites.umich.edu/~zieve/papers/planar-monomials.pdf)** (Cold Red-Team #2)
- **[CHECKED] A semifield classification would require the polarization of x^d to be bilinear. Establishing that condition for an arbitrary planar exponent is already the quadraticity problem. The 2026 Nagy–Zhou preprint also reports counterexamples to the broader prime-dimensional semifield classification attributed to Menichetti. I found no short classical reduction of either new necessity statement. [Nagy–Zhou](https://arxiv.org/abs/2609.32651)** (Cold Red-Team #2)

## 3. Independent Computational & Symbolic Verification
Exact integer and rational arithmetic, exhaustive enumeration of the finite proof cases, and algebraic review of the reductions for unbounded degrees. The checkers use direct modular scoring, finite-field collisions, and binary polynomial factorization derived from the definitions. The analytic review is in verify/g2a_analytic_review.md. Commands were run from the project directory.

Runnable standalone scripts bundled in [`./verify/`](./verify/):
- `python3 verify/g2a_finite_independent.py`
- `python3 verify/independent_track_a_finite.py`
- `python3 verify/verify_exact_examples.py`
- `python3 verify/verify_signed_grid.py`

### Claims Independently Checked
- **`PASS`** Degree-five necessity for every prime 5 ≤ p ≤ 61
- **`PASS`** Every degree-five exponent of weight P+2 or 2P+2 violates the digit-sum bound at every prime 67 ≤ p < 30001
- **`PASS`** The degree-five large-characteristic reduction and strict-gain bounds hold for P ≥ 30000
- **`PASS`** Every bounded negative signed degree-five vector has a strict denominator-32 witness
- **`PASS`** Composite-degree denominator branches and binary-code obstructions in degrees 9, 15, 21, and 25

### Recorded Verification Boundaries / Caveats
- The general necessary digit-sum inequality, Beierle–Beyne Corollary 1.3, was taken as a published premise.

## 4. Independent Referee, Scope & Transparency Notes
- **Mock Referee (`MAJOR_REVISION`)**: The supplied argument establishes the classification over F_{p^5} for every prime p > 3 and over F_{p^n} above an explicit characteristic threshold for odd prime n and n ∈ {9, 15, 21, 25}. For Theorem 1, I checked the reduction to digit weights 2, P+2 and 2P+2, the validity and coverage of the interval certificates, and the strict margin in the large-characteristic digit transfer. For Theorem 10, the unique zero of the step-one difference excludes singular circulants. The first-crossing and odd-orbit arguments control the inverse in prime degree, while the torus-kernel inequality and binary-code calculations handle the remaining composite cases. The rational floor-cell margin controls both rounding and carrying. I replayed the supplied independent interval executable across all 3,227 intermediate primes and 12,908 roots, with zero uncovered cases. I also reran the Python checks for the 115,485 signed vectors and the composite certificates, including all 28 admissible degree-21 lift cosets. The C++ replay used the existing binary. The results meet the journal's substantive standard, but the proof and computational supplement require substantial revision before acceptance.
- **Venue Calibration Note**: Full-length finite-field classification paper. It settles the degree-five case of the published planar-monomial conjecture for every p > 3 and proves an effective large-characteristic classification for every odd prime extension degree and for degrees 9, 15, 21, and 25. The new mathematics is the necessity argument, especially the inverse-circulant lemma and its use of torus kernels and binary cyclic codes. The two-term sufficiency criterion is classical. Independent verification and both cold red-team reviews passed, with two minor checker issues to fix before submission.
- **Caveat [MINOR] (`prove_work/check_composite_odd.py`)**: The certificate predicates use Python assert statements. Running with -O or PYTHONOPTIMIZE removes them while retaining the success messages. I replayed the script with assertions enabled and independently reproduced the degree-15, 21 and 25 results with verify/g2a_finite_independent.py, whose checks remain active under optimization.
- **Caveat [MINOR] (`verify/independent_track_a_middle.cpp, main`)**: The optional range 68 70 exits successfully and prints ALL CHECKS PASSED after checking zero primes. The default full-range check enforces the prime and root counts. This affects the interpretation of partial runs only.

---
_Published openly for peer scrutiny under AutoResearch 2.0 (Yiheng Fang, New York University). All code and audit records are archived alongside the Zenodo preprint._

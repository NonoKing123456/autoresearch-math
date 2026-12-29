# Verification & Adversarial Audit Dossier
## Nonexistence of perfect two-error-correcting codes when the alphabet size has exactly two prime divisors

- **Preprint DOI**: https://doi.org/10.5281/zenodo.24596384
- **Calibrated Venue**: `L2` — Electronic Journal of Combinatorics (Preprint)
- **Audit Coverage**: Independent Code Verification (`PASS`) · **2** Isolated Cold Red-Team(s) · **4** Classical Reduction(s) Explicitly Checked · Mock Referee (`MAJOR_REVISION`)

---

## 1. Strongest Adversarial Objections Tested & Clearances
### Independent Cold Red-Team #1 — Verdict: `PASS` · Confidence: `HIGH`
The main spectral obstruction is a standard projector-denominator argument, and prior work already covers substantial subfamilies. The claimed advance rests on closing all two-prime cases uniformly. The case analysis survives, including q = 6 and the shared factors 2 and 3. For Theorem 4, the independent verifier reproduced the 51 surviving triples, the log d < 104 cutoff for both pair sets, and zero passing quotients in 1,622,621 and 153,134 exact evaluations. I found no floating-point or enumeration-boundary leak.

### Independent Cold Red-Team #2 (Cross-Model) — Verdict: `PASS` · Confidence: `HIGH`
Theorem 1 can be proved with a standard spectral projection, Reuvers’s root identities and a short divisibility argument. A referee can therefore challenge any claim that a new spectral method or the extensive three-prime computation is needed for the headline result. The uniform two-prime conclusion survives that objection, and the exact three-prime exclusions are separate results.

## 2. Classical Reductions & Prior-Art Overlaps Explicitly Ruled Out
- **[CHECKED] The prime support of the gap follows directly from the classical Hamming eigenspace projectors over ℤ[1/q]. Write the indicator as f = 1/V + g_r + g_s. At a layer-one word x₁ and a layer-two word x₂, f vanishes and A₁f differs by one. Subtracting the two spectral equations gives q(s−r)(g_r(x₁)−g_r(x₂)) = 1. Since both projector values lie in ℤ[1/q], every prime dividing s−r divides q. Under the stated root range, the displayed divisibility d | q^(n−r−1) is equivalent to this support condition, since v_p(d) ≤ d−1 ≤ n−r−1.** (Cold Red-Team #1)
- **[CHECKED] This gives a short reduction of Theorem 1 using prior exclusions and elementary arithmetic. Bassalygo et al. cover q = 2^h3^ℓ, and Bennett covers q = 2p^ℓ. For the remaining even q, 4 | q forces d odd by the root-sum identity. The gap is then a power of the odd prime, forcing both roots to be powers of two, contrary to s/r < 3/2. For odd q coprime to 3, the odd root, half the even root, and d require three disjoint prime supports. For q = 3^h p^ℓ with p > 3, p | d would force roots of the form 3^i and 2·3^j, again violating the ratio bound. Hence d is a power of 3. A root avoiding p exceeds 2d and is divisible by d. Now d ≥ 9 and q = 6 + td with 1 ≤ t < d. The length congruence gives 5 + td | 25−t², leaving t = 5. Thus s/d = (qd−3)/4 has prime support in {2,3} and both valuations at most one, contradicting s/d > 6. [Bassalygo et al.](https://www.mathnet.ru/php/archive.phtml?jrnid=ppi&option_lang=eng&paperid=1590&wshow=paper) [Bennett, Theorem 2](https://arxiv.org/html/2607.27555v1)** (Cold Red-Team #1)
- **[CHECKED] The prime-support step has a short proof from the standard Hamming eigenspace projections. Write f=1/V+E_r f+E_s f. The entries of E_r lie in Z[1/q], since E_r is a sum of products of coordinate projections J_i/q and I−J_i/q. At words x and y in covering layers one and two, f(x)=f(y)=0 and (A₁f)(x)−(A₁f)(y)=1. Subtracting the two spectral equations gives 1=qd((E_r f)(x)−(E_r f)(y)). Hence every prime of d divides q. This suffices for Theorem 1. The sharper exponent n−r−1 follows from the transformed enumerator in the note.** (Cold Red-Team #2)
- **[CHECKED] The rest of Theorem 1 also admits a short reduction. Existing results dispose of q≤26 and of alphabets supported on {2,3}. For q>26, equation (1) gives r>2d, s/r<3/2 and q−1 dividing d²−1. Every prime of rs divides 2q, and any p>3 dividing q divides at most one of r,s,d. If both alphabet primes exceed three, the odd root, half the even root and d require three disjoint nonempty prime supports. Otherwise write the alphabet primes as ℓ∈{2,3} and p>3. If p divides d, the roots are two powers of 2 when ℓ=2, or are 3^i and 2·3^j when ℓ=3. Either case violates s/r<3/2. Thus d=ℓ^e. A root free of p exceeds 2d, so d divides that root and hence both. Equation (1) now gives q=6+td for a positive integer t, even when q is even. Since t<d and q−1 divides t²−25, the inequalities t²<q−1 and 25<q−1 force t=5. Hence q is odd and d is a power of 3. But 4s/d=qd−3, so every odd prime of s/d divides 3, its 3-adic valuation is exactly one, and its 2-adic valuation is at most one. This gives s/d≤6, contradicting qd−3>24. The earlier exclusions used here are recorded in [Cazorla García, §1](https://www.mdpi.com/2227-7390/12/11/1642).** (Cold Red-Team #2)

## 3. Independent Computational & Symbolic Verification
Re-derived the checks from the definitions and proof text. Used exact integer enumeration, rational logarithm enclosures, lattice bounds computed from cross products, and symbolic polynomial arithmetic. Reviewed the general root-support cases, valuation arguments, and nearby-prime argument algebraically. The combined run exited 0 and printed ALL CHECKS PASSED.

Runnable standalone scripts bundled in [`./verify/`](./verify/):
- `python3 verify/verify_finite.py`
- `python3 verify/verify_symbolic.py`

### Claims Independently Checked
- **`PASS`** Theorem 4 progression and fixed-triple exclusions hold for all positive alphabet exponents.
- **`PASS`** Theorem 4 excludes every retained prime pair through 97 across all six role assignments.
- **`PASS`** Theorem 4 reproduces the complete sieve through 500 and excludes every survivor.
- **`PASS`** The root formulas, logarithmic elimination, and length-bound coefficients and exceptional cases agree with exact derivations.
- **`PASS`** The coordinate formula agrees with an independent two-level solve, and exact examples check the divided differences and slice counts.

### Recorded Verification Boundaries / Caveats
- The cited Matveev lower bound and Dirichlet prime progression theorem were taken as external results. Their applications were checked, and their proofs were outside the audit.

## 4. Independent Referee, Scope & Transparency Notes
- **Mock Referee (`MAJOR_REVISION`)**: Theorem 1 is correct and complete. The standard Hamming eigenspace projections have entries in ℤ[1/q]. Subtracting the adjacency equations at words in covering layers one and two gives 1 = q(s−r) times a difference of projected indicator values, so every prime dividing s−r divides q. The ensuing arithmetic rules out all admissible two-prime parameters. I checked the separate q = 6 argument, the exceptional candidate (q,d) = (22,8), and the shared factors 2 and 3 in the four support cases. I also checked the reverse implication of Proposition 3, the partial gap modulus in the fourth-order argument of Theorem 5, and the two divided differences in Theorem 6. The independent symbolic and finite verifiers passed on rerun. The central theorem is publishable in scope. The literature comparison, organization of the three-prime results, and reproducibility of the advertised certificates require revision before acceptance.
- **Venue Calibration Note**: A focused full research article on perfect Hamming codes. The main theorem closes the radius-two case for alphabet sizes with exactly two distinct prime divisors, uniformly in both primes, both exponents, and the code length. The decisive step is a classical spectral projector argument followed by short arithmetic casework. The exact three-prime reduction and certified exclusions give the article enough additional depth for a full specialist paper. Uniform nonexistence for three independently varying prime bases remains open.
- **Caveat [MINOR] (`TWO_FIXED_PRIMES.md §1 and AUXILIARY_MODULI.md §4`)**: The cross-references to equation (7) and §9 do not resolve in ROOT_ARITHMETIC.md. The root-size bound is in §3 and the root-ratio bound is in §1.
- **Caveat [MINOR] (`prove_work/check_two_fixed_primes.py and prove_work/check_auxiliary_moduli.py`)**: Python optimization disables the assert statements that perform the decisive lattice and quotient checks. The scripts can then print success without performing those checks. This did not affect the audit. All four advertised scripts passed, and verify_finite.py independently reproduced the exclusions using explicit failure checks.

---
_Published openly for peer scrutiny under AutoResearch 2.0 (Yiheng Fang, New York University). All code and audit records are archived alongside the Zenodo preprint._

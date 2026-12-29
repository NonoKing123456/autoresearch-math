# Verification & Adversarial Audit Dossier
## Extremal coefficients and a hook inequality for type-B Narayana Hankel immanants

- **Preprint DOI**: https://doi.org/10.5281/zenodo.24548171
- **Calibrated Venue**: `L2` — Linear Algebra and its Applications (Submitted)
- **Audit Coverage**: Independent Code Verification (`PASS`) · **1** Isolated Cold Red-Team(s) · **3** Classical Reduction(s) Explicitly Checked

---

## 1. Strongest Adversarial Objections Tested & Clearances
### Independent Cold Red-Team #1 — Verdict: `PASS` · Confidence: `HIGH`
The order-four headline combines known determinant positivity, two generic minor identities, and one case of the near-column hook bound. The exact deletion polynomial and its general real inequality already appear in prior work. The distinct claims are its coefficientwise inequality on the type-B Hankel matrix and the all-shape endpoint theorem.

## 2. Classical Reductions & Prior-Art Overlaps Explicitly Ruled Out
- **[CHECKED] Wang–Zhu, Corollary 3.4(vi), already gives coefficientwise nonnegativity of every ordered determinant in H. The permanent follows term by term. For the order-four shapes (3,1) and (2,2), substitute H[I,J] into the generic identities in the note. Every summand is a positive integer times a product of ordered minors, so the result follows immediately from Wang–Zhu. [Wang–Zhu](https://arxiv.org/abs/1612.04114)** (Cold Red-Team #1)
- **[CHECKED] For any fixed real t ≥ 0, specialize the known coefficientwise determinant theorem at q = t. Stembridge then gives every irreducible immanant inequality Fλ(t) ≥ 0, and Skandera's Theorem 5.1 gives F_(2,1^{k−2})(t) ≥ (k−1) det M(t), since the character has degree k−1. This specialization establishes pointwise signs. The polynomial 1−q+q² illustrates why those signs cannot certify the individual coefficients. [Stembridge](https://doi.org/10.1112/blms/23.5.422) [Skandera](https://www.lehigh.edu/~mas906/papers/heyfron.pdf)** (Cold Red-Team #1)
- **[CHECKED] Young's rule and reciprocity supply the endpoint exclusions once the moment factorization is available. Attainment and the lower bound still require the Pascal path witness. The graph satisfies the cited crossed-path compatibility condition, and the chosen arc multiset permits exactly the height-preserving permutations. [Li et al., Corollary 3.5](https://arxiv.org/abs/2106.12816)** (Cold Red-Team #1)

## 3. Independent Computational & Symbolic Verification
Gate 2 Track A passes for Theorems 1 and 2 as stated. Exact rational arithmetic verified independently generated order-four identities for a generic matrix. Integer polynomial arithmetic checked the Hankel claims directly from the defining binomial coefficients. The arbitrary-rank argument is recorded in [verification_notes.md](D:/WorkSpace/Research/verify/verification_notes.md), including the determinant and deletion inequalities and the extremal coefficient bound.

Runnable standalone scripts bundled in [`./verify/`](./verify/):
- `python3 verify/independent_verify.py`

### Claims Independently Checked
- **`PASS`** The (3,1) and (2,2) immanants of a generic 4×4 matrix are nonnegative combinations of products of ordered minors.
- **`PASS`** The moment factorization and production recurrence hold on the 10×10 truncation. Every ordered nonempty minor and every deletion inequality holds on the 6×6 truncations of P, B and H.
- **`PASS`** Through rank 8, the independently computed characters satisfy orthogonality, the conjugate-hook formula, and the Young-subgroup fixed-space dominance and diagonal multiplicity conditions.
- **`PASS`** Direct immanant expansion verifies both endpoint degrees, equality of their coefficients, the lower bound, and the positivity and hook inequalities asserted in Theorem 2. The enumeration covers all index-set pairs up to transposition for ranks 1–4 on indices 0–8 and ranks 5–7 on indices 0–6.

### Recorded Verification Boundaries / Caveats
- The arbitrary-rank audit uses Young’s rule, the sign-twist identity, and the cited compatible-path immanant positivity theorem as inputs. It checks their application here and leaves their proofs outside scope.
- Higher-rank interior coefficients for shapes outside Theorem 2 remain open in the proof note. The full Conjecture 5.1 is outside this verdict.

## 4. Independent Referee, Scope & Transparency Notes
- **Venue Calibration Note**: An algebraic combinatorics note with two main results for arbitrary ordered row and column index sets: exact endpoint degrees with a positive coefficient bound for every irreducible shape, and an all-order coefficientwise domination theorem for the near-column hook. Positivity through order four is a corollary of the hook theorem and two generic minor identities. The cold red-team verdict is PASS.
- **Caveat [MINOR] (`verify/verification_notes.md, Extremal degrees`)**: The notes call σK a right coset. Under standard terminology it is a left coset, and the invariance is under right multiplication by K. The proof note uses σK correctly, so the character cancellation is unaffected.

---
_Published openly for peer scrutiny under AutoResearch 2.0 (Yiheng Fang, New York University). All code and audit records are archived alongside the Zenodo preprint._

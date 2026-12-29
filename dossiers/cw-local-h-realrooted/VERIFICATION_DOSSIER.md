# Verification & Adversarial Audit Dossier
## Nonreal roots of local h-polynomials of barycentric subdivisions

- **Preprint DOI**: https://doi.org/10.5281/zenodo.24519857
- **Calibrated Venue**: `L2` — European Journal of Combinatorics (Submitted)
- **Audit Coverage**: Independent Code Verification (`PASS`) · **1** Isolated Cold Red-Team(s) · **2** Classical Reduction(s) Explicitly Checked

---

## 1. Strongest Adversarial Objections Tested & Clearances
### Independent Cold Red-Team #1 — Verdict: `PASS` · Confidence: `HIGH`
The layer can look like a degenerate prism because its thickness vanishes along ∂S. In the stated coordinates, subtracting the lower height gives a full-dimensional convex polytope whose boundary is exactly the two graphs, since the fibers over ∂S are singletons. The upper cap also has the claimed boundary by radial rescaling. With those incidences, an independent count from cover relations recovered the base chain vector (1,83,846,3156,5408,4344,1328). The discriminant is 45 at m=6 and −699 at m=7, and the excluded points x=−1 and x=0 have the claimed behavior.

## 2. Classical Reductions & Prior-Art Overlaps Explicitly Ruled Out
- **[CHECKED] The dimension-at-most-four assertion is an immediate corollary of Juhnke-Kubitzke–Murai–Sieg Theorem 1.3. Inclusion–exclusion kills γ₀. For ranks 4 and 5, the remaining quadratic factor is γ₁(1+x)²+γ₂x, with discriminant γ₂(4γ₁+γ₂)≥0. Lower ranks are monomials times powers of 1+x or the zero polynomial. [Local h-Vectors of Quasi-Geometric and Barycentric Subdivisions](https://arxiv.org/pdf/1704.08057)** (Cold Red-Team #1)
- **[CHECKED] A short classical reduction gives the qualitative counterexample once the fixed-boundary collar is in place. Cap the base ball with one exterior 5-cell and unzip the inner top-cell/facet cover. Its lower interval has cd-index c⁴ and its upper interval has index 1. Reading's unzipping formula adds c⁴d each time, which specializes to 2x(1+x)⁴. The exterior cell and all proper restrictions stay fixed, so this is also the local increment. Theorem 4.4 gives the base polynomial as the rank-six derangement polynomial plus a γ-nonnegative relative term. The derangement polynomial has γ₃=61, so the transformed quadratic discriminant γ₂²−4γ₃(γ₁+2m) is negative for large m. The explicit base count gives the exact threshold. [Murai–Nevo, Definition 2.1 and Lemma 2.7](https://arxiv.org/pdf/1108.0572) [Juhnke-Kubitzke–Murai–Sieg, Theorems 4.4 and 4.6](https://arxiv.org/pdf/1704.08057)** (Cold Red-Team #1)

## 3. Independent Computational & Symbolic Verification
Constructed a simplicial refinement from the cell definitions, recovered CW incidences by set inclusion, and computed the carrier sums with integer arithmetic. Used exact rational Sturm sequences for m=0 through 6 and a square-completion identity for every m≥7. The geometric construction and the fixed chain contribution of each added layer extend the finite incidence checks to every m. The arguments are recorded in verify/VERIFICATION.md.

Runnable standalone scripts bundled in [`./verify/`](./verify/):
- `python3 verify/check_theorem.py`

### Claims Independently Checked
- **`PASS`** The construction gives a CW-regular subdivision with all proper restrictions unsubdivided for every m≥0.
- **`PASS`** The base local h-polynomial and fixed increment give the stated formula for every m≥0. Coefficients are listed in ascending order.
- **`PASS`** The polynomial has five distinct real roots for m=0 through 6. For every m≥7 its sole real root is a simple zero at x=0.
- **`PASS`** For every simplex of dimension at most four, the cited local gamma-positivity theorem implies real-rootedness, including the zero polynomial.

### Recorded Verification Boundaries / Caveats
- The lower-dimensional check takes the cited local gamma-positivity theorem as a premise and verifies the real-rootedness implication. The published proof of gamma-positivity was outside the supplied inputs.

## 4. Independent Referee, Scope & Transparency Notes
- **Venue Calibration Note**: A sharp counterexample note answering Athanasiadis’s published Question 1.5. An explicit 97-cell CW-regular subdivision of the 5-simplex gives four nonreal roots after barycentric subdivision, with every proper simplex-face restriction unchanged. The construction yields counterexamples for every m ≥ 7 and gives the exact transition within the family. Dimension five is sharp by a short corollary of the published γ-nonnegativity theorem of Juhnke-Kubitzke, Murai and Sieg. The original contribution is the fixed-boundary CW realization and its exact enumeration. Reading’s unzipping formula supplies the underlying operation. [Question 1.5](https://link.springer.com/article/10.1007/s00493-025-00162-2), [γ-nonnegativity theorem](https://arxiv.org/abs/1704.08057), [unzipping formula](https://arxiv.org/abs/1108.0572).
- **Caveat [MINOR] (`PROOF_NOTE.md §4 and prove_work/check.py, verify_counterexamples`)**: The script computes the exact number of real roots with multiplicity, then checks only whether that number equals the degree. It would accept three real roots at m=7 or m=8. The analytic proof establishes the stronger claim that zero is the only real root in those cases.

---
_Published openly for peer scrutiny under AutoResearch 2.0 (Yiheng Fang, New York University). All code and audit records are archived alongside the Zenodo preprint._

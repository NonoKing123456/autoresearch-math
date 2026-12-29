# Verification & Adversarial Audit Dossier
## Largest hyperplane sections of a regular simplex at a prescribed distance from its centroid

- **Preprint DOI**: https://doi.org/10.5281/zenodo.24591315
- **Calibrated Venue**: `L3` — Advances in Mathematics (Preprint)
- **Audit Coverage**: Independent Code Verification (`PASS`) · **2** Isolated Cold Red-Team(s) · **6** Classical Reduction(s) Explicitly Checked · Mock Referee (`MAJOR_REVISION`)

---

## 1. Strongest Adversarial Objections Tested & Clearances
### Independent Cold Red-Team #1 — Verdict: `PASS` · Confidence: `HIGH`
The new global claim depends on excluding every interior three-level maximum, including a candidate tied with a two-level branch. The likely failure points were the sign changes under the reciprocal charts and the extension to h=0 in the uniform certificate. The reciprocal and corner transformations preserve the required signs at physical points, and the uniform test handles boxes touching x+y=0 without dividing by x+y. The independent exact replay closed all six dimension-five charts, all 363 middle-range charts, and all 37 uniform rectangles. I stopped the redundant reference middle-range replay after the independent run completed.

### Independent Cold Red-Team #2 (Cross-Model) — Verdict: `PASS` · Confidence: `HIGH`
The main risk was omission of three-level competitors as the multiplicity l tends to infinity. I checked the substitution u=lx, h=1/l, both orientations, the division-free test on boxes touching x+y=0, and the strict sign used to discard each box. The independent integer-interval checker closed all 37 rectangles, including the face h=0, in 463,095 visits with maximum depth 32. The separate middle-range checker closed all 363 charts in 3,539,315 visits. Neither exclusion relies on floating-point signs or sampling finitely many large dimensions.

## 2. Classical Reductions & Prior-Art Overlaps Explicitly Ruled Out
- **[CHECKED] For the previously stated through-facet value, apply Dirksen's Theorem 2 to −b, which has unit norm and coordinate sum K. Substitute N−K²=N/L² and L²(2−K²)=2−(n²−1)t². The attaining vector transforms back to Foundation (1). Dirksen's termwise Bernoulli comparison has a signed-residue gap, so the independent proof remains relevant. [Dirksen, Theorem 2 and Proposition 3.1](https://arxiv.org/pdf/1509.06408)** (Cold Red-Team #1)
- **[CHECKED] The maximum value at K=√(n−2) follows from König's outer theorem by continuity. For each fixed admissible normal, take t down to √((n−2)/(3N)) in A_n(a,t)≤A_n(a^(1),t). At the endpoint every shifted vector has at least two nonzero coordinates, so the density representation gives continuity. This argument leaves endpoint equality cases open. [König, Theorem 1.1](https://arxiv.org/html/2312.01325v2)** (Cold Red-Team #1)
- **[CHECKED] Grünbaum's centroid inequality gives the facet-approach constant once the limiting density is written as a halfspace probability on Δ_(n−1). The cut x_n=1/n attains it by homothety. The global right limit additionally requires ruling out a larger nonfacet limit at K=1. [Grünbaum, Theorem 2 and §3](https://msp.org/pjm/1960/10-4/pjm-v10-n4-p18-p.pdf)** (Cold Red-Team #1)
- **[CHECKED] The two-level branch formula has a short derivation. For a uniform simplex point X, the sum S of its first j coordinates has distribution Beta(j,N−j). If the two normal values are u and −v, then a·X=(u+v)S−v. Its density times the simplex volume gives the branch value. The remaining mathematical claim is that these branches exhaust the global maxima. [König, Proposition 2.3](https://arxiv.org/html/2312.01325v2)** (Cold Red-Team #2)
- **[CHECKED] The value at the upper endpoint of Theorem 1 follows by continuity. Set t₀=√((n−2)/(3(n+1))). For every fixed normal a, König gives A_n(a,t)≤A_n(a^(1),t) for t>t₀. Both sides are continuous at t₀>t_f, so taking t↓t₀ proves equality of the maximum with the vertex branch at K=√(n−2). This argument alone leaves the endpoint equality cases open. I found no comparable reduction on the open middle interval. [König, Theorem 1.1](https://arxiv.org/html/2312.01325v2)** (Cold Red-Team #2)
- **[CHECKED] Grünbaum’s centroid inequality gives the constant 1−((n−1)/n)^(n−1) for sequences approaching a facet normal. The global right-limit claim also requires control of sequences converging to nonfacet normals. SUPERFACET §3 supplies that strict comparison. [Grünbaum, §3](https://msp.org/pjm/1960/10-4/pjm-v10-n4-p18-p.pdf)** (Cold Red-Team #2)

## 3. Independent Computational & Symbolic Verification
Re-derived the density and stationary equations from the exponential-sum definitions. Used exact rational polynomial arithmetic for identities, resultants, and Bernstein coefficients, and outward-rounded integer intervals for exhaustive coverage of the required parameter domains. Cross-checked the gamma density using an independent Laplace-residue calculation.

Runnable standalone scripts bundled in [`./verify/`](./verify/):
- `python3 verify/check_curvature.py`
- `python3 verify/check_definitions.py`
- `python3 verify/check_dimension_four.py`
- `python3 verify/check_transition.py`
- `python3 verify/check_uniform.py`
- `python3 verify/dyadic.py`
- `python3 verify/exact_intervals.py`
- `python3 verify/verify_curvature.py`
- `python3 verify/verify_definitions.py`
- `python3 verify/verify_polynomials.py`
- `python3 verify/verify_transition.py`
- `python3 verify/verify_uniform.py`

### Claims Independently Checked
- **`PASS`** The density formulas, multiplier identities, tangent identities, and supporting rational bounds hold.
- **`PASS`** The tangent certificates exclude a third negative coordinate throughout the required transition range through K = 119/100.
- **`PASS`** Every uniform rectangle excludes a three-level maximizer for n ≥ 17, with continuous coverage down to h = 0.
- **`PASS`** The re-derived curvature polynomials exclude the relevant three-level stationary maxima in dimensions 5 through 16 and in the outer dimension-four range.
- **`PASS`** The dimension-four resultant, Bernstein signs, branch comparisons, and scalar transition identities hold.

### Recorded Verification Boundaries / Caveats
- The Brascamp–Lieb–Luttinger rearrangement inequality and Grünbaum’s centroid halfspace inequality were taken as stated in the proof text. Their original proofs were outside this audit.

## 4. Independent Referee, Scope & Transparency Notes
- **Mock Referee (`MAJOR_REVISION`)**: The main result is a sharp global classification. For every n ≥ 5 and 119/100 < K ≤ √(n−2), all maximizing normals come from an explicit finite family of two-level normals, including at ties. I found the proof of the two main theorems sound. In Three Levels §§1–2, the integrated multiplier equation forces every same-sign gap to contain the same multiplier ratio. The repeated-level Hessian test then forces a singleton middle level, and the zero-coordinate tangent gives a strict improvement even in the borderline four-coordinate support case. I replayed the exact checks for all six dimension-five charts, 363 charts for dimensions 6–16, and 37 uniform rectangles for n ≥ 17. The last computation covers the limiting face h = 1/l = 0. The strict exclusions apply to a three-level candidate tied with the best two-level section. The theorem has sufficient mathematical weight for Advances, but the proof and the scope of the contribution need substantial revision before acceptance.
- **Venue Calibration Note**: Full research article in convex geometry with an exact computer-assisted proof. For every n ≥ 5, it closes the intermediate superfacet gap by proving that two-level normals exhaust the global maximizers, including all ties in the finite branch comparison. The full-support and singleton-middle-level theorem for all superfacet maximizers in n ≥ 4, the near-facet symmetry breaking, and the exact facet jump give the paper structural depth beyond the branch formulas.
- **Caveat [MINOR] (`PROOF_NOTE.md §6, Author 20-Minute Verification Guide`)**: The two listed commands omit the six dimension-five charts and the 363 middle-range charts required for Theorem 1. They also omit the two tangent certificates used for the near-facet classification.
- **Caveat [MINOR] (`prove_work/DIMENSION_FIVE.md §1, conclusion following equation (2)`)**: The stationary points are strict local minima along the fixed-multiplicity curve. Some are saddles on the full constraint surface. For (k,l)=(2,3) and x=1/10, P23 changes sign between y=3/25 and y=1/8. At a root in this interval, Kp=A/H<1 and B=−∑b_i³≤p. The tilt identity c(1−KB)=(1−K²)F gives c<0. Since K²<2, the multiplier identity gives δ>0. Splitting two equal positive entries therefore gives negative second variation, while the certified curve has positive second variation. The positive direction suffices to exclude a maximum.
- **Caveat [MINOR] (`PROOF_NOTE.md §6, Author 20-minute verification guide`)**: The two listed commands omit the middle-range and transition certificates. I reran those separately. All six dimension-five charts passed, all 363 charts for dimensions 6–16 closed, and the two reference transition checks closed after 6,353 and 447 box visits.

---
_Published openly for peer scrutiny under AutoResearch 2.0 (Yiheng Fang, New York University). All code and audit records are archived alongside the Zenodo preprint._

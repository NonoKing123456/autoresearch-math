# Verification & Adversarial Audit Dossier
## Planar counterexamples to square optimality for every integer Brownian exit moment of order at least two

- **Preprint DOI**: https://doi.org/10.5281/zenodo.24519862
- **Calibrated Venue**: `L1` — Statistics & Probability Letters (Preprint)
- **Audit Coverage**: Independent Code Verification (`PASS`) · **1** Isolated Cold Red-Team(s) · **3** Classical Reduction(s) Explicitly Checked

---

## 1. Strongest Adversarial Objections Tested & Clearances
### Independent Cold Red-Team #1 — Verdict: `PASS` · Confidence: `HIGH`
An incorrect choice of the rounded-diamond algebraic branch or the parity sector would invalidate the lower eigenvalue bound. On the retained branch, t runs from 1/4 to 7/4 and u runs from 0 to 3/4. The vertical parameter covers the entire closed slice, including the collapsed tip. Both exact implementations certify the residual on that branch and the norm bound on the inner rectangle. The isolated ground-state interval gives a normalized second-moment lower bound of approximately 1.58374633 against a square upper bound of 1.58288799. The oval gives approximately 1.61733442 against 1.61309041. No direct prior coverage surfaced in the primary sources checked.

## 2. Classical Reductions & Prior-Art Overlaps Explicitly Ruled Out
- **[CHECKED] The eigenvalue enclosure is a short application of the spectral theorem and min–max. The boundary factor places φ in the Dirichlet operator domain. The inner rectangle gives ‖φ‖₂ ≥ √a/4, while the outer area gives ‖(−Δ−σ)φ‖₂ ≤ 2√aη. The spectral distance in the even-even sector is therefore at most 8η. The simple positive ground state is even under both reflections. Zero extension into the containing rectangle bounds the second even-even eigenvalue below by the stated separated value. The exact gap checks isolate λ₁ in [5.91168, 5.91488] for the rounded diamond and [3.35054, 3.35134] for the oval.** (Cold Red-Team #1)
- **[CHECKED] The Poisson error estimate follows directly from the maximum principle. For strip half-height b, (b²−y²)/2 bounds the Dirichlet torsion function from above. Apply this barrier to both signs of the error at each order. The final absolute errors are 0.000027 at order two and 0.00000925 at order three.** (Cold Red-Team #1)
- **[CHECKED] No certificate-free classical reduction to the finite-order counterexamples emerged from the sources checked. The classical steps reduce the problem to shape-specific inequalities. The bundled rational coefficients supply those inequalities. The large-order ground-state limit gives an eventual comparison and supplies no threshold at order two or three.** (Cold Red-Team #1)

## 3. Independent Computational & Symbolic Verification
Exact rational and integer arithmetic. A harmonic correction solver reconstructed the ellipse Poisson hierarchy from the PDE and verified each solution by substitution. Integer Bernstein subdivision enclosed the polynomial residuals over the full domains. Finite survival series and Machin bounds for pi certified the square comparisons. The verified bounds cover every integer m >= 2.

Runnable standalone scripts bundled in [`./verify/`](./verify/):
- `python3 verify/exact_tools.py`
- `python3 verify/verify_ellipse.py`
- `python3 verify/verify_low_moments.py`
- `python3 verify/verify_square.py`

### Claims Independently Checked
- **`PASS`** Ellipse fourth moment, eigenvalue lower bound, and strict normalized moment comparison
- **`PASS`** Square upper bounds at orders 2, 3, and 4, using the center, which maximizes survival
- **`PASS`** Rounded diamond boundary traces, full-domain residuals, eigenvalue enclosure, and B_2 > 1.5835
- **`PASS`** Quartic oval boundary traces, full-domain residuals, eigenvalue enclosure, and B_3 > 1.6170
- **`PASS`** Exact numerical premises for the ellipse comparison at every real p >= 4, plus the half-integer extension

### Recorded Verification Boundaries / Caveats
- The scripts rely on analytic arguments for domain convexity, the Brownian exit-moment Poisson hierarchy and its uniqueness, the maximum principle, and the Dirichlet spectral and min-max arguments that turn the checked inequalities into eigenvalue bounds.
- The square survival expansion and its alternating enclosure are analytic. Center maximality was reviewed by reflection coupling and documented in the square script.
- The real-order extension relies on the analytic heat-kernel domination and Cauchy–Schwarz inequality giving the (9/20) lambda^(3/2) bound, the justification of termwise integration and differentiation, and the curvature-based interpolation estimate. Their numerical premises were checked exactly.

## 4. Independent Referee, Scope & Transparency Notes
- **Venue Calibration Note**: 预计 L1（Statistics & Probability Letters）/ 备选 L2（Potential Analysis）. A computer-assisted probability note that disproves square extremality in the planar case of Bañuelos–Mariano–Wang’s published Conjecture 5.2 at every integer order p ≥ 2. The rounded diamond and quartic oval resolve the second and third moments, and one fixed ellipse covers every integer order from four onward. The finite-order comparisons are the main contribution. The proof combines classical Poisson and spectral arguments with exact, shape-specific certificates. Benchmark comparisons are based primarily on the papers’ abstracts and available text. [Published conjecture](https://par.nsf.gov/servlets/purl/10460849#page=17)
- **Caveat [MINOR] (`Low-order Python verifiers`)**: Several certificate checks use Python assert. Running with -O or PYTHONOPTIMIZE can suppress the spectral-gap and final comparison checks while still printing a success message. I ran all three verifiers with assertions enabled. They reproduced the strict comparisons.
- **Caveat [MINOR] (`verify_oval_third.py, bernstein and split_line`)**: An empty coefficient sum can produce an integer zero. Subdividing two adjacent integer zeros with / can introduce a float. I instrumented both Bernstein runs and confirmed that every coefficient at all 53 visited boxes was an int or Fraction for the supplied inputs. The generic helper has an avoidable exactness hazard.

---
_Published openly for peer scrutiny under AutoResearch 2.0 (Yiheng Fang, New York University). All code and audit records are archived alongside the Zenodo preprint._

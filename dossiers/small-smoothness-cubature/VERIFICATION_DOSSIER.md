# Verification & Adversarial Audit Dossier
## Sharp deterministic cubature rates for Sobolev spaces of small mixed smoothness

- **Preprint DOI**: https://doi.org/10.5281/zenodo.24557248
- **Calibrated Venue**: `L3` — SIAM Journal on Numerical Analysis (Submitted)
- **Audit Coverage**: Independent Code Verification (`PASS`) · **2** Isolated Cold Red-Team(s) · **4** Classical Reduction(s) Explicitly Checked · Mock Referee (`MINOR_REVISION`)

---

## 1. Strongest Adversarial Objections Tested & Clearances
### Independent Cold Red-Team #1 — Verdict: `PASS` · Confidence: `HIGH`
Equation (1) would lose the claimed logarithmic gains if its constant grew with the number of shapes in a group. For each fixed dyadic block a, disjointness makes the offsets a−s distinct, so their total weight is bounded by the full summable tensor sequence. Weighted Cauchy–Schwarz then leaves a single squared term per group and block. The directional vector maximal inequality acts on the combined list of blocks and groups, and the L^(p/2) triangle inequality gives a bound independent of group size. At r=1/2 the selected layers each contribute O(mK) to the squared norm and contribute order K each to the integral, giving the stated sqrt(log log m) gain.

### Independent Cold Red-Team #2 (Cross-Model) — Verdict: `PASS` · Confidence: `HIGH`
A hidden factor equal to the group size in (1) would destroy the lower bound. For each output block a, however, the nonnegative coefficients c_G(a)=Σ_{s∈G}w(a−s) satisfy Σ_G c_G(a)≤Σ_{v∈ℤ^d}w(v), independently of the number of shapes or layers. Cauchy–Schwarz followed by the vector-valued maximal inequality on the full list (a,G) therefore costs no group-size factor. At r=1/2 each of H+1 layers contributes order K to the integral and at most order 2^L K to the squared norm. Normalization gives 2^(−L/2)√(K(H+1)), including the claimed √log log m. [Vybíral, Theorems 1.9, 1.11 and 1.15](https://www.impan.pl/shop/en/publication/transaction/download/product/88119)

## 2. Classical Reductions & Prior-Art Overlaps Explicitly Ruled Out
- **[CHECKED] The positive-weight upper bounds follow in a few steps from published results. Set the Triebel–Lizorkin sequence exponent to 2 in Ullrich and Ullrich's Corollary 5.3(ii)–(iii) to obtain the supported-cube rate with positive Frolov weights. For the torus, apply that estimate on a fixed support box to ψf, where ψ is a smooth nonnegative partition of unity under integer translation. Nguyen–Ullrich–Ullrich's Theorem 1.4 bounds the lift. The rule weights are ψ(z)/n, and merging coincident nodes modulo one preserves positivity. Taking n proportional to m respects the node budget and preserves D(m). [Frolov upper bounds](https://arxiv.org/pdf/1503.08846#page=13), [Periodic transfer](https://arxiv.org/pdf/1511.02036#page=6)** (Cold Red-Team #1)
- **[CHECKED] The periodic and supported-cube minimax errors were already known to be equivalent throughout this parameter range. The literature checked yielded no reduction of the sharp arbitrary-node lower bound to a prior theorem. The classical single-layer empty-box construction yields the log exponent (d−1)/2. The additional gain depends on sharing one exclusion set across several aspect ratios and controlling the resulting sum through (1). [Boundary-condition equivalence](https://arxiv.org/pdf/1511.02036#page=5), [Classical lower bound](https://arxiv.org/pdf/1503.08846#page=20)** (Cold Red-Team #1)
- **[CHECKED] The grouped norm estimate (1) has a short classical proof. Set u_j(t)=2^(−rj)(1+t²)^(r/2) θ̂(2^(−j)t). Splitting at 2^j≈max(1,|t|), geometric summation and Schwartz decay give sup_t Σ_j(|u_j(t)|+|t u′_j(t)|)<∞. For independent signs ε_G, the symbol M_ε(ξ)=Σ_G ε_G Σ_{s∈G}∏_i u_{s_i}(ξ_i) therefore satisfies the product Marcinkiewicz bounds uniformly: each shape occurs once, so every mixed derivative sum is bounded by a product of the one-dimensional sums. Write T_ε for its multiplier. Sign orthogonality gives J^r f=E T_ε(Σ_G ε_G 2^(rJ_G)h_G). The multiplier theorem, Khintchine’s inequality and Minkowski in L^(p/2) give (1). This reduces the analytic estimate to classical machinery. The remaining construction is the choice of one exclusion set shared by up to 2^v shapes at layer v. [Product Marcinkiewicz theorem](https://arxiv.org/pdf/1706.07201)** (Cold Red-Team #2)
- **[CHECKED] The upper half of Theorem 1 follows from published results. Set the Triebel–Lizorkin sequence exponent to two in the Frolov estimate, apply the periodic cutoff theorem with a nonnegative partition of unity, merge coincident nodes, and take n=⌊m/C⌋. This gives both positive-weight upper rates, including the critical √log log m. [Ullrich–Ullrich, Corollary 5.3](https://arxiv.org/pdf/1503.08846) and [Nguyen–Ullrich–Ullrich, Theorem 1.4](https://arxiv.org/pdf/1511.02036)** (Cold Red-Team #2)

## 3. Independent Computational & Symbolic Verification
Integer arithmetic, Fraction arithmetic, and exhaustive enumeration reproduced every Appendix D check from the definitions. The independent derivations in verify/ANALYTIC_CHECKS.md cover the full parameter range of Theorem 1 and Corollary 2, including the grouped lower bound, the torus transfers, the shifted lattice estimate, and the endpoint logarithmic factor. The verdict uses the background theorems in the forms stated in the proof note.

Runnable standalone scripts bundled in [`./verify/`](./verify/):
- `python3 verify/check_cubature.py`
- `python3 verify/check_definitions.py`

### Claims Independently Checked
- **`PASS`** Lower-bound shape counts, group bounds, and excluded volume
- **`PASS`** Finite grouped offset sums are bounded by the bilateral geometric sum
- **`PASS`** Upper-bound split scale, shape counts, and rational geometric-tail bounds
- **`PASS`** The affine change of variables produces the shifted Fourier phase
- **`PASS`** Exact lattice construction tests for irreducibility conditions, real-root brackets, unimodular pairing, and quotient norms

### Recorded Verification Boundaries / Caveats
- The original publications were outside the permitted inputs. The audit checked how the stated background theorems apply and left the exact published wording of those theorems and Conjecture 8.30 unchecked.

## 4. Independent Referee, Scope & Transparency Notes
- **Mock Referee (`MINOR_REVISION`)**: Theorem 1 proves the sharp deterministic cubature rate for fixed d ≥ 2, 2 < p < ∞, and 1/p < r ≤ 1/2, on both the torus and the supported cube. I checked the lower bound, the boundary transfers, and the shifted Frolov argument. In Appendix A, distinct dyadic shapes give distinct offsets for each output block. Their weights have bounded total mass, so weighted Cauchy–Schwarz and the vector maximal inequality give (1) uniformly in group size. In Section 3, sharing an exclusion set preserves a fixed positive volume and makes the test vanish at every prescribed node for every choice of weights. At r = 1/2, each of order log log m layers contributes order K to the integral and at most order mK to the squared norm, where K = (log m)^(d−1). Normalization yields the claimed square-root log-log gain. Appendix B preserves the integral and nodal zeros under periodization. Appendix C controls shifts through the uniform lattice count and the Fourier phase, and its high-layer series converges because r > 1/p. I found no gap in Theorem 1 or Corollary 2.
- **Venue Calibration Note**: Full theoretical numerical analysis paper on optimal worst-case integration. For every fixed d ≥ 2, 2 < p < ∞, and 1/p < r ≤ 1/2, the sharp lower bound applies to arbitrary nodes and real weights on the supported cube and the torus. It resolves Conjecture 8.30, including the critical √(log log m) factor, and establishes the worst-case rate optimality of Frolov cubature in this regime. The new argument groups dyadic box shapes around shared exclusion sets and controls their combined Sobolev norm uniformly in group size. 预计 L3（SIAM Journal on Numerical Analysis）/ 备选 L2（Journal of Approximation Theory）. [Conjecture 8.30](https://arxiv.org/pdf/1601.03978v3#page=131)
- **Caveat [MINOR] (`Section 5 and Appendix B`)**: The dependencies omit Nguyen, Mario Ullrich and Tino Ullrich (2017). Their Theorem 1.4 and formula (1.11) already establish the periodic cutoff transfer and the resulting weighted rule in the required parameter range. The direct heat-kernel proof is valid. [Change of Variable in Spaces of Mixed Smoothness](https://arxiv.org/pdf/1511.02036#page=6)

---
_Published openly for peer scrutiny under AutoResearch 2.0 (Yiheng Fang, New York University). All code and audit records are archived alongside the Zenodo preprint._

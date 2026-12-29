# Verification & Adversarial Audit Dossier
## An iterated-logarithm lower bound for linear sampling of bivariate first-order mixed Sobolev functions when 1 < p < 2 < q < infinity

- **Preprint DOI**: https://doi.org/10.5281/zenodo.24596283
- **Calibrated Venue**: `L2` — Journal of Approximation Theory (Preprint)
- **Audit Coverage**: Independent Code Verification (`PASS`) · **2** Isolated Cold Red-Team(s) · **5** Classical Reduction(s) Explicitly Checked · Mock Referee (`MAJOR_REVISION`)

---

## 1. Strongest Adversarial Objections Tested & Clearances
### Independent Cold Red-Team #1 — Verdict: `PASS` · Confidence: `HIGH`
The unrestricted result has the correct exponent beta = 1 - 1/p + 1/q and improves the known polynomial lower bound by (log-star n)^beta. Its practical gain is very slow and the logarithmic gap to the published upper bound persists throughout the stated exponent range. The stronger estimates rely on the stated support or matching hypotheses. The title is accurate for the arbitrary fixed-site linear model. Coordinate transport combines weights at repeated images, and the interpolation remainder is absorbed by the unused-index test. The high-probability events are defined before the choice of additions or reconstruction and the zero-data sign argument works for arbitrary maps under the indicated hypotheses. The proof uses no finite certificate or published square-function or sampling upper estimate as a dependency.

### Independent Cold Red-Team #2 (Cross-Model) — Verdict: `PASS` · Confidence: `HIGH`
The threshold bands must simultaneously spare enough boxes and force a trace contradiction at volume of order log-star(n)/n. The trace sum charges each anchor and each surviving endpoint through its dyadic overlap moment. Dividing produces the factor k^(1/q'+beta)=k^(1+a). Below a threshold band the gap cost is at most T^(1/(2q)); above it the cost is at most 2. Every second tower level separates consecutive bands. Among the last half of J bands one has at most 2n/J gaps, and removing both endpoints loses at most 8/32 of each shape when V<=2J/(32n). Its T grows at least exponentially in J, contradicting T^(1/(2q)) <= C J^(1+a) for large J. R8 bounds log-star(n) by 2J+O(1); an unused row covers all remaining n. The transfer absorbs the mesh interpolation error using that same row baseline. These steps use neither a two-sided estimate nor published norm equivalences or sampling bounds. All retained estimates are analytic.

## 2. Classical Reductions & Prior-Art Overlaps Explicitly Ruled Out
- **[CHECKED] The projection estimate is the classical one-dimensional empty-gap construction. A fitted zero-endpoint tent over a gap of length h has L_q norm proportional to h^(1/q) and Sobolev norm at most a constant times h^(-a), and the two signs yield the bound. The projection consequence for a >= 1/q follows directly from the row-count hypothesis.** (Cold Red-Team #1)
- **[CHECKED] The dispersion estimate within Theorem 5 follows from binary net occupancy. Corollary 4 then uses an elementary empty-box test once its uniform fixed-marginal occupancy event has been established. These ingredients do not supply an unrestricted iterated-logarithm improvement.** (Cold Red-Team #1)
- **[CHECKED] In Theorem 2 the low-error assumption forces a positive integral of every reconstructed box tent. This is used through the row-anchor and row-gap telescoping identity and an intersection moment bound summed across shapes. With R_S plus the number of indexed internal gaps equal to |S|, disjoint discarded bands supply a window with at most 2n/J discarded gaps. A dyadic volume comparable to J/n forces a contradiction between T^(1/(2q)) and a constant times J^(1+a). The two-level spacing of tower indices leaves J comparable to log-star n for large J. No classical shortcut yielding this unrestricted gain was identified.** (Cold Red-Team #1)
- **[CHECKED] The projection corollary follows from the one-dimensional largest-gap tent. This already yields Theorem 3(2) for arbitrary reconstruction if a >= 1/q. When a < 1/q its row-count hypothesis alone gives a smaller logarithmic exponent.** (Cold Red-Team #2)
- **[CHECKED] The random matching estimate uses hypergeometric avoidance and negative pairwise covariance followed by a single tensor tent. Hammersley occupancy also directly explains the deterministic dispersion assertion. Neither yields the all-site lower bound.** (Cold Red-Team #2)

## 3. Independent Computational & Symbolic Verification
Independent analytic rederivation over all stated ranges in independent_review.md, supplemented by exact rational arithmetic and exhaustive finite enumeration in a new checker. Theorems 1?6 and the unnumbered projection consequence were checked. No finite check is a premise.

Runnable standalone scripts bundled in [`./verify/`](./verify/):
- `python3 verify/check_definitions.py`
- `python3 verify/independent_gate2_audit.py`

### Claims Independently Checked
- **`PASS`** Theorem 1, Theorem 3 and the projection consequence: exact extraction moments and mesh-peak balance; arbitrary-size proofs in independent_review.md.
- **`PASS`** Theorems 2 and 3: dyadic common-cell intersections and exact row reconstruction identity; full trace, tower argument and exponents in independent_review.md.
- **`PASS`** Corollary 4 and Theorem 5: avoidance probability and pairwise covariance; uniform probability and joint-event proofs in independent_review.md.
- **`PASS`** Theorem 5: fixed-net occupancy and exact rescaled coordinates; expansion, cutoff and norm proofs in independent_review.md.
- **`PASS`** Theorem 6: analytic two-strip bound and disjoint-support summation; no finite computational premise.

## 4. Independent Referee, Scope & Transparency Notes
- **Mock Referee (`MAJOR_REVISION`)**: Theorem 2 proves that for every fixed 1 < p < 2 < q < ∞, arbitrary fixed sampling sites and linear reconstruction incur worst-case L_q error at least of order (log₂* n/n)^β, where β = 1 − 1/p + 1/q. I find the main proof correct and complete. The coordinate transport in Appendix A permits coincident image nodes, and the bounded extraction operator transfers the error back to the array model without evaluating arbitrary L_q outputs. In Appendix B, rowwise telescoping and the dyadic intersection estimate give the trace inequality. The disjoint gap bands then supply a window in which deleting both endpoints of each discarded gap still leaves enough rectangles for the contradiction. I also checked the arguments for the site-specific results and reran the independent finite checks. The recommendation reflects the presentation of the proof and the need to show what the stronger geometric results add.
- **Venue Calibration Note**: 预计 L2（Journal of Approximation Theory）/ 备选 L2（BIT Numerical Mathematics）. Full specialist paper on sampling numbers. For every fixed 1 < p < 2 < q < ∞, it improves the known n^(−β) lower bound by (log₂* n)^β for arbitrary fixed sites and linear reconstruction, where β = 1 − 1/p + 1/q. The continuous-to-lattice equivalence and the multiscale trace estimate over row gaps give the paper its technical depth. Independent verification and cold red-team review passed. The unrestricted rate remains open.

---
_Published openly for peer scrutiny under AutoResearch 2.0 (Yiheng Fang, New York University). All code and audit records are archived alongside the Zenodo preprint._

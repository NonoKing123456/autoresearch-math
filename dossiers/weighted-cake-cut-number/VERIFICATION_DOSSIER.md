# Verification & Adversarial Audit Dossier
## Cut bounds for proportional cake division with unequal entitlements

- **Preprint DOI**: https://doi.org/10.5281/zenodo.24596421
- **Calibrated Venue**: `L2` — Social Choice and Welfare (Preprint)
- **Audit Coverage**: Independent Code Verification (`PASS`) · **2** Isolated Cold Red-Team(s) · **6** Classical Reduction(s) Explicitly Checked · Mock Referee (`MAJOR_REVISION`)

---

## 1. Strongest Adversarial Objections Tested & Clearances
### Independent Cold Red-Team #1 — Verdict: `PASS` · Confidence: `HIGH`
The unqualified sharp-number title overstates what is proved. Several prominent subclaims already follow from Segal-Halevi or from classical envelope theory. The strict-majority three-agent region and the prescribed-rank recurrence survive the proof and precedent checks, while unrestricted f(3)=4 remains unresolved.

### Independent Cold Red-Team #2 (Cross-Model) — Verdict: `PASS` · Confidence: `HIGH`
The project title suggests that the unrestricted sharp number of cuts has been determined. Even for three agents the proof leaves a one-cut gap. The defensible sharp claim is already concrete: four cuts suffice for every atomless three-agent profile with a majority entitlement, and four are necessary at every vector in the two stated strict subregions, including (1,2,4)/7. I found no major mathematical or certificate defect in those claims.

## 2. Classical Reductions & Prior-Art Overlaps Explicitly Ruled Out
- **[CHECKED] Theorem 3's upper bound follows from the two-measure Stromquist–Woodall theorem and the classical last-diminisher argument. On the remaining circle, find an arc worth exactly the common share t to one repeated-share agent and the exceptional agent. Trim from the same start to the first endpoint where a repeated-share agent reaches t. Give that agent the arc. Every survivor loses at most t, so divide the surviving demands by 1−t and repeat. Each removal adds at most two cuts. [Stromquist and Woodall](https://doi.org/10.1016/0022-247X(85)90021-6), [Jankó and Joó](https://doi.org/10.37236/10897).** (Cold Red-Team #1)
- **[CHECKED] Theorem 4 with an empty matching follows from convex separation and the classical order-two Davenport–Schinzel bound. Let V be the compact convex set of fractional utility vectors, obtained as the image of the weak-* compact feasible set of fractional allocations. Separate V from the open orthant u+(0,∞)^n to obtain a nonzero supporting weight vector λ≥0 with λ·v≤λ·u for every v∈V. Feasibility of u gives a maximizing allocation that dominates u. Almost everywhere the unique winner of max_i λ_i g_i must get the entire point in every maximizer, so the weighted envelope also dominates u. Four alternating occurrences of two labels would force three ratio intersections. The envelope has at most 2n−1 runs and hence at most 2n−2 cuts. [Gao and Kroer, weighted-envelope characterization](https://arxiv.org/pdf/2010.03025), [Pettie, order-two bound](https://web.eecs.umich.edu/~pettie/papers/Davenport-Schinzel.pdf).** (Cold Red-Team #1)
- **[CHECKED] Theorem 1's a+b=1/k case lies entirely inside c≥1/2. It also follows directly from two-agent circular division at shares ka and kb. Split each agent's arc into k equal own-value tiles and keep the tile cheapest to C in each pool. The combined cost to C is at most 1/k.** (Cold Red-Team #1)
- **[CHECKED] The entire three-agent repeated-share line follows from Segal-Halevi’s Theorem 3(b) by closure. Fix the profile, take rational v_j tending to v, pad each four-cut allocation to four cut coordinates, and extract a subsequence with constant labels and convergent cuts. Atomlessness gives convergence of every interval payoff. This proves the bound at (v,v,1−2v). The open neighbourhood transverse to that line needs a separate argument. [Segal-Halevi, Theorem 3](https://arxiv.org/pdf/1803.05470v3)** (Cold Red-Team #2)
- **[CHECKED] Theorem 3 for general n has a short reduction to the classical two-measure circular-arc result. At common demand t, find an arc worth t to the exceptional agent and at least t to one ordinary agent. From its start, stop at the first point where any ordinary agent reaches t. Give that agent the resulting arc. Every survivor loses at most t. Divide the surviving demands by 1−t, normalize each measure on the complement, and repeat. Each removal costs at most two cuts. This explains the arbitrary-real extension beyond the previously published reciprocal-share family. [Crew, Narayanan and Spirkl, §2](https://arxiv.org/pdf/1909.07141)** (Cold Red-Team #2)
- **[CHECKED] The empty-matching upper bound in Theorem 4 reduces to supporting weights and the order-two Davenport–Schinzel bound. Choose a Pareto-efficient feasible payoff dominating u and a nonzero nonnegative supporting weight vector. A maximizing allocation assigns almost every point to a maximizer of the weighted densities. Positive densities exclude zero-weight winners, and ties among positive-weight winners have measure zero. An alternating winner subsequence i,j,i,j would force three distinct equality points. The winner sequence therefore has length at most 2n−1, giving at most 2n−2 cuts. The matching-dependent correction requires the additional sequence argument. [Davenport and Schinzel](https://doi.org/10.2307/2373068) [Gao and Kroer](https://arxiv.org/pdf/2010.03025)** (Cold Red-Team #2)

## 3. Independent Computational & Symbolic Verification
Exact rational arithmetic and exhaustive integer enumeration. The independent implementation enumerates active constraints for polygon vertices and endpoint configurations for tile losses. Concavity extends the exact comparisons to every real point in the certified domains. The general arguments for all four theorems were checked analytically and recorded in verify/ANALYTIC_AUDIT.md.

Runnable standalone scripts bundled in [`./verify/`](./verify/):
- `python3 verify/verify_certificates.py`
- `python3 verify/verify_structural.py`

### Claims Independently Checked
- **`PASS`** The four closed-domain residual-loss minima exceed one, and all ten five-agent seam pairs yield certified triples.
- **`PASS`** The strict margins for the neighbourhoods at (5,6,7)/18 and (25,33,42)/100 hold.
- **`PASS`** At least 193 of the 208 sorted grid triples have four-cut certificates covering every feasible real pool coordinate.
- **`PASS`** The majority-share polynomial identity holds, and the floor inequality passes the specified exact fixtures.
- **`PASS`** The five- and seven-cell witnesses force four cuts throughout the stated entitlement ranges.
- **`PASS`** The prescribed-rank and tie-exchange fixtures satisfy the seam and payoff conditions.
- **`PASS`** The envelope sequence bound matches the exhaustive small-alphabet cases, and the equal-share periodic seam cases are exhaustive.

## 4. Independent Referee, Scope & Transparency Notes
- **Mock Referee (`MAJOR_REVISION`)**: The main theorem is sound. For three agents with atomless valuations, four cuts suffice whenever one entitlement is at least one half. The seven-cell construction proves that four are necessary on the stated strict subregion and settles the previously open vector (1,2,4)/7. I checked the circular coupling, the floor estimates in the majority proof, the lower-bound constructions, and the adjacent-swap argument for tied cumulative values in the prescribed-rank split. Both exact-arithmetic implementations reproduced the four polygon minima and the certification of 193 of 208 grid vectors. The paper warrants reconsideration after substantial revision of its framing, attribution, and proof presentation.
- **Venue Calibration Note**: Focused full-length fair-division theory paper. The four-cut theorem for strict-majority entitlements applies to all atomless three-agent profiles, and the prescribed-rank split gives a recurrence for arbitrary agent counts. The circular-arc analysis and seven-cell lower bound give the paper enough substance for a specialist article. 预计 L2（Social Choice and Welfare）/ 备选 L1（Mathematical Social Sciences）
- **Caveat [MINOR] (`PROOF_NOTE.md, §3, fixed-budget limit`)**: State fixed-budget closure for general payoff targets as well as entitlements. Theorem 4 takes limits of targets u−ε that need not lie in the entitlement simplex. The existing proof applies unchanged because it uses only convergence of the interval payoffs and the coordinatewise inequalities.
- **Caveat [MINOR] (`prove_work/THREE_AGENT_PROOF.md, final sentence of “Sharpness”`)**: The appendix specializes the three-cut lower bound to c=5/12. The example named in the current proof note is (5,6,7)/18, with c=7/18. The proof covers it because 7/18>1/3. Correct the cross-reference.

---
_Published openly for peer scrutiny under AutoResearch 2.0 (Yiheng Fang, New York University). All code and audit records are archived alongside the Zenodo preprint._

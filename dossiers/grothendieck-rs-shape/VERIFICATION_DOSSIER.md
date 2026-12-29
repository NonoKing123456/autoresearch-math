# Verification & Adversarial Audit Dossier
## Right-to-left records and the linear-scale Robinson--Schensted shape of Grothendieck permutations

- **Preprint DOI**: https://doi.org/10.5281/zenodo.24596176
- **Calibrated Venue**: `L2` — Journal of Theoretical Probability (Preprint)
- **Audit Coverage**: Independent Code Verification (`PASS`) · **1** Isolated Cold Red-Team(s) · **2** Classical Reduction(s) Explicitly Checked

---

## 1. Strongest Adversarial Objections Tested & Clearances
### Independent Cold Red-Team #1 — Verdict: `PASS` · Confidence: `HIGH`
Once the finite row coupling converts a right-to-left record into a rank-passage event, established local equilibrium and one bond-current identity yield the pointwise law. Greene and Dubach then supply the shape bounds. The novelty therefore rests on the finite pipe-dream identification and its consequences for the dependent permutation. A claim of new exclusion hydrodynamics or of a full solution to §7.5 would overstate the result.

## 2. Classical Reductions & Prior-Art Overlaps Explicitly Ruled Out
- **[CHECKED] The analytic argument has a short classical reduction once the finite record event is identified with passage of the kth particle. Martin–Schmidt already give the same right-to-left update, its geometric last-passage recursion, and its step local equilibrium. Their second-class speed theorem uses an unsuppressed first sweep, so the reduction must account for the suppressed bond. [Martin–Schmidt, §§2.2–2.3 and Theorems 3.6 and 3.9](https://alea.math.cnrs.fr/articles/v8/08-17.pdf)** (Cold Red-Team #1)
- **[CHECKED] 1. Use the row coupling to write D_y = 1{Z_y < X_{n-y}(y)}.
2. Let η be the binary step process and J(s,d) the probability of a jump across (d,d+1) in sweep s. Conservation and (1) give P(Z_s ≤ d) = 1 − Eη_{s−1}(d) + J(s,d).
3. At d = floor(c(s−1)) − 1, Martin–Schmidt's Theorem 3.6 gives Bernoulli local equilibrium with density ρ(c), where ρ(c) = (1 − sqrt(q/(1−c)))/p in the fan and equals 1 or 0 outside its left or right edge.
4. If the first hole to the right of an occupied d is at d+r, passage across (d,d+1) requires r consecutive successes. Truncation at r = R has error at most p^(R+1). Thus J(s,d) tends to pρ(c)(1−ρ(c))/(1−pρ(c)).
5. Hence Z_s/s has limiting CDF F(c) = (1−ρ(c))/(1−pρ(c)), continuous at both fan edges.
6. The integrated density limit in Theorem 3.6 gives X_{n−y}(y)/y → c_v, where ∫ from c_v to p of ρ(c) dc = (1−v)/v. Inverting gives c_v = h(1−v,v)/v.
7. Squeeze at c_v ± ε. Continuity gives P(D_y=1) → F(c_v) = a_p(v), including v=q. No independence of the tag and rank is needed.
8. Integrate to get E[Q_n/n] → γ_p. Greene and Dubach give the upper bounds 0 for each fixed row sum and γ_p for each fixed column sum. The inequality Q_n ≤ λ′_1 then gives the first-column and record-count limits and forces the later fixed columns to be sublinear.
9. Apply the same decreasing-set upper bound to fμ_n and (M−f)μ_n for 0 ≤ f ≤ M. The record-count limit gives the matching lower bound and hence convergence of the record measure. [Martin–Schmidt](https://alea.math.cnrs.fr/articles/v8/08-17.pdf) · [Dubach](https://arxiv.org/html/2307.05768v2)** (Cold Red-Team #1)

## 3. Independent Computational & Symbolic Verification
Exhaustive enumeration with exact integer coefficients, exact rational comparisons, and symbolic algebra. The verifier compares literal pipe routing with independently implemented row and particle scans. The derivation in verify/analytic_checks.md establishes the geometric last-passage limit, limiting measure, record law, and Robinson–Schensted shape limits for general n asymptotics.

Runnable standalone scripts bundled in [`./verify/`](./verify/):
- `python3 verify/verify_records.py`

### Claims Independently Checked
- **`PASS`** Literal pipe routing, row comparators, three-class projection, and the finite Robinson–Schensted checks agree.
- **`PASS`** Finite record probabilities match extended rank passage, and the packed binary scan gives the prefix height distribution.
- **`PASS`** The tag CDF and shifted binary tail moments satisfy identity (1) throughout the stated diagnostic range.
- **`PASS`** Binary hop-time probabilities agree with independently enumerated geometric last-passage probabilities.
- **`PASS`** The symbolic identities for the shape, record density, limiting height, arc jump, and arc mass hold.
- **`PASS`** The geometric stationary update preserves the product weights, and its characteristic parameter gives the claimed passage shape.

### Recorded Verification Boundaries / Caveats
- The analytic verification uses Greene’s classical subsequence identities as stated in the supplied note. It does not re-prove those identities.

## 4. Independent Referee, Scope & Transparency Notes
- **Venue Calibration Note**: A short probability paper that resolves the linear-scale part of the published Robinson–Schensted question for every fixed p in (0,1). The new finite coupling identifies right-to-left records with second-class rank passage. It yields the explicit first-column and record-count limits, convergence of the empirical record measure to the singular arc, and sublinearity of every other fixed row and column. The source already computes the arc density and mass. The residual square-root scale and limit shape remain open. [Published question, §7.5](https://arxiv.org/html/2407.21653v2#S7.SS5)

---
_Published openly for peer scrutiny under AutoResearch 2.0 (Yiheng Fang, New York University). All code and audit records are archived alongside the Zenodo preprint._

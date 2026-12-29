# Verification & Adversarial Audit Dossier
## Stockout-calibrated static thresholds with minimax optimality over varying horizons

- **Preprint DOI**: https://doi.org/10.5281/zenodo.24520966
- **Calibrated Venue**: `L2` — Operations Research Letters (Submitted)
- **Audit Coverage**: Independent Code Verification (`PASS`) · **1** Isolated Cold Red-Team(s) · **2** Classical Reduction(s) Explicitly Checked

---

## 1. Strongest Adversarial Objections Tested & Clearances
### Independent Cold Red-Team #1 — Verdict: `PASS` · Confidence: `HIGH`
The title can be read as claiming instancewise or fixed-n optimality among all static thresholds. At n=k with every value equal to 1, calibration forces t=1 and ρ=s_k^(1/k)<1, giving that same reward ratio. A threshold t=0 attains ratio 1 on this instance, and accepting everyone attains ratio 1 on every instance with n=k. The stated theorem survives because its optimality is minimax over variable n.

## 2. Classical Reductions & Prior-Art Overlaps Explicitly Ruled Out
- **[CHECKED] The main guarantee follows in eight steps from Newton's inequalities, single crossing, and the existing payoff decomposition.
1. Newton gives relative log-concavity of D with respect to Z=Pois(k), including Bernoulli parameters 0 and 1 by continuity of the coefficients.
2. The indices where P(D=j)≥P(Z=j) form an interval.
3. Equal tail mass makes the sum of the mass differences zero on each side of k, so the interval intersects both sides.
4. Within the lower block the signs can only go from negative to positive, and within the upper block they can only go from positive to negative. This gives the two conditional stochastic orders.
5. U_k increases below k and is constant above it. A_k is constant below k and decreases above it. Hence both expectations for D are at least their Poisson counterparts.
6. The Poisson shift identity makes both reference expectations equal to 1−P(Z=k)=γ_k.
7. Monotonicity gives E[A_k(D_{-i})]≥E[A_k(D)].
8. The payoff decomposition gives E[ALG]≥γ_k(kt+Σ_i E[(V_i−t)_+])≥γ_k E[OPT]. [Yu, relative log-concavity](https://arxiv.org/pdf/1010.2043) · [Arnosti–Ma, Lemma 1 and Appendix A](https://arxiv.org/pdf/2108.12893v2)** (Cold Red-Team #1)
- **[CHECKED] The finite-n lower bound uses the same argument with a binomial reference. For the acceptance term, couple D_{-i} to a larger Bernoulli sum by increasing its parameters continuously until its tail reaches s, then apply the upper-block order. The matching rare-value construction supplies the additional sharpness argument. No numerical certificate is invoked. An independent rational-arithmetic check found no prefix-sign violation in 2,290 equal-tail binomial comparisons, including 1,794 with deterministic Bernoulli parameters.** (Cold Red-Team #1)

## 3. Independent Computational & Symbolic Verification
Re-derived the theorem from the report’s definitions using integer polynomial interpolation, exact rational enumeration, and rational interval bounds. The [independent derivation](/D:/WorkSpace/Research/verify/derivation.md) extends the checks to every inventory and arrival count, arbitrary stockout targets in (0,1), and worst-case optimality within the common-tie static-threshold class.

Runnable standalone scripts bundled in [`./verify/`](./verify/):
- `python3 verify/verify_stockout.py`

### Claims Independently Checked
- **`PASS`** Normalized Bernoulli mass is log-concave, and matching the stockout tail gives the two conditional stochastic orders and payoff comparisons.
- **`PASS`** Independent tie breaking and uniform arrival order give the stated online payoff identity, stockout probability, and offline upper bound.
- **`PASS`** Both Poisson payoff coefficients equal gamma_k. At fixed arrival count the calibrated worst-case ratio strictly improves for k >= 2 and equals gamma_1 for k = 1. The Poisson slope identities support sharpness over varying arrival counts.
- **`PASS`** The all-unit and rare-spike instances give the two matching upper bounds for the fixed-arrival-count infimum.

## 4. Independent Referee, Scope & Transparency Notes
- **Venue Calibration Note**: A short theoretical note in online selection. For independent, potentially heterogeneous values in uniformly random order, it proves that the Poisson-tail stockout rule attains the known static-threshold minimax guarantee when the horizon can vary. Its strongest new result is the exact fixed-horizon worst-case ratio for every prescribed stockout probability. The cold red team passed the result with a minor proof correction. 预计 L2（Operations Research Letters）/ 备选 L1（Information Processing Letters）
- **Caveat [MINOR] (`REPORT.md §3, conditioning before equation (1)`)**: Conditioning on B_i=1 is undefined when applicant i has zero qualification probability. Condition on the full realized qualification vector and write the acceptance probability as B_i A_k(D_{-i}). This identity handles deterministic Bernoulli parameters and gives equation (1) because B_i(V_i−t)_+=(V_i−t)_+.

---
_Published openly for peer scrutiny under AutoResearch 2.0 (Yiheng Fang, New York University). All code and audit records are archived alongside the Zenodo preprint._

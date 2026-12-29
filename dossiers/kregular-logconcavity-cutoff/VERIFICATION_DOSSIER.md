# Verification & Adversarial Audit Dossier
## The exact log-concavity cutoff for $k$-regular partitions with $k\ge 30$

- **Preprint DOI**: https://doi.org/10.5281/zenodo.24596158
- **Calibrated Venue**: `L2` — Journal of Number Theory (Preprint)
- **Audit Coverage**: Independent Code Verification (`PASS`) · **1** Isolated Cold Red-Team(s) · **3** Classical Reduction(s) Explicitly Checked

---

## 1. Strongest Adversarial Objections Tested & Clearances
### Independent Cold Red-Team #1 — Verdict: `PASS` · Confidence: `HIGH`
Deleting multiples of k could leave angles where the saddle contribution is overwhelmed by the Fourier tails. The proof closes this uniformly by bounding the deleted m = 1 contribution by θ²/(kt³) for θ ≤ t and by 1/(kt) at every angle. The rational comparisons give a normalized central contribution above 3/50 and total tail magnitudes below 50/1000, leaving a strict margin of 1/100. The tail starts at n = 4167. The finite checks include weight 4167 for the determinant at n = 4166, and k ≥ n+2 gives the ordinary determinant exactly. An independent Euler-pentagonal implementation reproduced all 8,563,591 restricted comparisons and both boundary determinants.

## 2. Classical Reductions & Prior-Art Overlaps Explicitly Ruled Out
- **[CHECKED] For n ≤ k−2, all three coefficients are ordinary partition counts, so the classical result and the small-index signs apply immediately. At n = k−1, only the coefficient at k changes, by exactly one, so D_k(k−1) = D_∞(k−1) + p(k−2) > 0 for k ≥ 30. This leaves n ≥ k. [DeSalvo–Pak](https://arxiv.org/pdf/1310.7982)** (Cold Red-Team #1)
- **[CHECKED] Craig–Pun's degree-two Jensen polynomial at base index n−1 has discriminant 4D_k(n). Their Hermite limit gives strict eventual positivity for each fixed k, with a threshold that can depend on k. It supplies no common cutoff. [Craig–Pun, Theorem 1.1 and Corollary 1.2](https://arxiv.org/html/1911.05264)** (Cold Red-Team #1)
- **[CHECKED] For the eta quotient defining p_k, Chern's condition at ℓ = 1 becomes 1/k ≥ (1−1/k)/24, which requires k ≤ 25. A direct invocation therefore misses the entire claimed range. I found no classical reduction of the full theorem. [Chern, Theorem 1.1](https://arxiv.org/pdf/1805.08759)** (Cold Red-Team #1)

## 3. Independent Computational & Symbolic Verification
Verified the Fourier reduction and uniform estimates analytically, then checked their numerical bounds with exact fractions. Independently enclosed the exponentials with alternating Taylor sums and integrated a polynomial lower bound for the central contribution. Computed ordinary partitions by a divisor-sum recurrence and obtained k-regular counts through the base-k multiplicity bijection and formal series inversion. Checked every remaining finite case with unbounded integers and cross-checked small counts by direct enumeration. This establishes N_k = 26 for every k >= 30 and confirms sharpness at k = 29.

Runnable standalone scripts bundled in [`./verify/`](./verify/):
- `python3 verify/check_gate2.py`

### Claims Independently Checked
- **`PASS`** For n >= 4167, the saddle satisfies t < 1/50, and the uniform cumulant and damping constants in A1 and B1 hold.
- **`PASS`** All six exponential lower bounds and the central integral bound in Appendix B hold.
- **`PASS`** All three tail bounds hold and give I > t^(9/2)/100 uniformly, yielding strict log-concavity for n >= 4167.
- **`PASS`** Direct enumeration agrees with the computed small counts. For ordinary partitions through n = 4166, the determinant is negative exactly at odd n <= 25 and strictly positive elsewhere. The k = 29 sharpness example has determinant -1858.
- **`PASS`** Every determinant in the remaining finite range 30 <= k <= 4167 and k-1 <= n <= 4166 is strictly positive.

## 4. Independent Referee, Scope & Transparency Notes
- **Venue Calibration Note**: Concise, computer-assisted specialist research article. It resolves the published Heim–Neuhauser conjecture with the exact common cutoff N_k = 26 for every k ≥ 30, gives the complete determinant sign pattern in that range, and shows that k = 30 is sharp. The substantive proof is the uniform control of the central contribution and tails of a weighted Fourier integral. The exact finite certificate closes the remaining range. The closest audience is researchers working on partition inequalities and effective coefficient bounds. The apparent public overlap at cutoff 26 concerns D’Arcais polynomials, a different family. 预计 L2（Journal of Number Theory）/ 备选 L2（The Ramanujan Journal）. [Heim–Neuhauser, §4](https://doi.org/10.1007/s40993-025-00684-0) [D’Arcais listing](https://itsdavis.com/solved-conjectures/)
- **Caveat [MINOR] (`prove_work/verify_finite.py`)**: All certificate comparisons use assert. I ran the script with Python -O and it printed the same success messages with the comparisons disabled. Both scripts passed with assertions enabled, and verify/check_gate2.py uses explicit failure checks.

---
_Published openly for peer scrutiny under AutoResearch 2.0 (Yiheng Fang, New York University). All code and audit records are archived alongside the Zenodo preprint._

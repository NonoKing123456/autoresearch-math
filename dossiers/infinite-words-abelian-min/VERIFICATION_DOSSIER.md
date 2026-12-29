# Verification & Adversarial Audit Dossier
## Sharp 2^{d-1} minimal abelian complexity for rationally independent frequencies

- **Preprint DOI**: https://doi.org/10.5281/zenodo.24520493
- **Calibrated Venue**: `L2` — Electronic Journal of Combinatorics (Submitted)
- **Audit Coverage**: Independent Code Verification (`INCONCLUSIVE`) · **1** Isolated Cold Red-Team(s) · **2** Classical Reduction(s) Explicitly Checked

---

## 1. Strongest Adversarial Objections Tested & Clearances
### Independent Cold Red-Team #1 — Verdict: `PASS` · Confidence: `HIGH`
The volume bound counts displacements over a single Kronecker fiber, and the theorem needs all of them to occur at one actual length. Projecting only to the frequency torus would leave possible extra eigenvalues in the correlation error and could invalidate that step. The supplied proof uses the full Kronecker factor. The finitely many box correlations then have continuous positive lower bounds on one common open neighborhood. Equidistribution supplies positive lower density of visits, and the union of the exceptional lag sets from Wiener’s lemma has density zero. This yields a common lag with distinct actual displacements.

## 2. Classical Reductions & Prior-Art Overlaps Explicitly Ruled Out
- **[CHECKED] The geometric inequality is an essential-difference-set consequence of McCrudden’s exponent-splitting theorem. The compact kernel satisfies BM(0) by translation invariance, and the Euclidean quotient satisfies BM(d−1). The proof note’s layer-cake argument independently establishes the needed inequality. [Jing–Tran–Zhang, Proposition 4.2](https://link.springer.com/article/10.1007/s00039-023-00647-6#Sec6)** (Cold Red-Team #1)
- **[CHECKED] Short reduction of the main theorem using exponent splitting and Wiener’s lemma, for m=d−1≥1.
1. If the complexity is unbounded, the lower bound follows. Otherwise, sliding windows and prefix frequencies give uniformly bounded signed count discrepancies F_n on the two-sided language subshift.
2. The bounded Borel function Z=−sup_n F_n, taken coordinatewise over signed n, satisfies Z∘S−Z=F_1.
3. Under any ergodic invariant measure, Z modulo the lattice is an affine factor of the full Kronecker rotation (G,a). Recenter Z to obtain a surjection χ:G→T^m.
4. Pull back R^m→T^m along χ to form H. Its projection to R^m is open and surjective with compact kernel. Normalize Haar measure λ by integrated lattice counting over G.
5. The set A of positive conditional atoms of Z over G has λ(A)≥1. Let D be the set of shifts with positive overlap of A.
6. Along a subsequence of shrinking Haar neighborhoods, normalized local averages of 1_A converge almost everywhere to 1_A. The points of A where the averages tend to 1 form a full-measure A*. Two such points have overlapping translates of A because both occupy more than half of a common translated neighborhood. Thus A*−A*⊂D.
7. Compact inner approximation of A* and BM(m) on H give λ(D)≥2^mλ(A).
8. Integrated lattice counting gives a fiber of D with at least 2^m distinct displacements.
9. Select small pairs of boxes witnessing the corresponding positive conditional correlations at that fiber. Their displacement regions are disjoint by lattice spacing.
10. Continuity preserves all these correlations near the chosen fiber. Equidistribution visits that neighborhood with positive lower density, and Wiener’s lemma removes only a density-zero set of lags. At one common lag all box pairs occur, giving at least 2^m Parikh vectors.
11. For sharpness at each prescribed frequency vector, use that vector as the positive billiard momentum. [Andrieu–Vivion, §3.2 and Theorem 8](https://www.i2m.univ-amu.fr/perso/andrieu-es.m/research/andrieu_vivion_minimal.pdf)** (Cold Red-Team #1)

## 3. Independent Computational & Symbolic Verification
All finite checks passed. The universal lower bound remains analytically dependent. The verifier generates words from local mechanical clocks, enumerates Parikh vectors with integer prefix differences, and certifies additional occurrences from exact endpoint counts. Algebraic quantities use outward-rounded dyadic enclosures with integer endpoints. Volume models use exact cell enumeration. The full run is recorded in verify/verification.log. The problem is [Andrieu–Vivion, Question 1](https://arxiv.org/html/2605.01577v2#S1).

Runnable standalone scripts bundled in [`./verify/`](./verify/):
- `python3 verify/verify_words.py`

### Claims Independently Checked
- **`PASS`** The recursive constructions in dimensions 2, 3, and 4 have the predicted Parikh support and respect the 2^(d-1) bound through length 1,024.
- **`PASS`** The equal-slope examples have the stated initial complexity counts and the stated four-letter witness.
- **`PASS`** The prime-square-root frequency examples reproduce the reported finite maxima and first attainment lengths.
- **`PASS`** Six delayed-onset examples have exactly d patterns for the prescribed early lengths and attain every full-onset pattern at the predicted length.
- **`PASS`** The lower-bound stress words reach 2^(d-1) or higher within the tested horizon.
- **`PASS`** The coordinate discrepancy and range bounds hold on the tested factors and construction supports.
- **`PASS`** The positive-correlation volume is at least 2^m times the original volume in the tested Euclidean cube models with finite compact factors.

### Recorded Verification Boundaries / Caveats
- The decisive universal lower bound was not machine-checked. The finite tests do not certify the all-time Borel coboundary, the full Kronecker factor and compact-group splitting, or the conditional-support construction for arbitrary invariant measures.
- The volume enumeration covers finite unions of unit cubes with finite cyclic factors. The general Haar volume inequality for measurable supports uses Tonelli, Lebesgue density, and Brunn–Minkowski.
- The passage from Kronecker correlations to simultaneous Parikh vectors at a single length remains analytic, as do the Cesàro estimates, the average and arithmetic-progression conclusions in general, and the pure-point consequence.
- The finite constructor checks do not certify the general claims for every frequency vector and every length, including the equidistribution argument for limiting pattern frequencies, arbitrary onset delays, and eventual constancy for general optimal words.

## 4. Independent Referee, Scope & Transparency Notes
- **Venue Calibration Note**: Compact full research article in combinatorics on words and symbolic dynamics. The universal sharp lower bound settles Andrieu–Vivion’s Question 1 in every previously open alphabet size, improving the known bound from d+1 to 2^(d−1) for d≥4. The main proof uses the full Kronecker factor to turn a Brunn–Minkowski volume bound into distinct Parikh vectors at one common word length. The mean lower bound, density-one saturation for extremizers, and pure point spectrum for every ergodic invariant measure on an extremizer’s language subshift add structural content. The prescribed-frequency billiard upper bound is prior work. [Andrieu–Vivion, Question 1](https://arxiv.org/html/2605.01577v2#S1), [WORDS 2023, Theorem 8 and Corollary 1](https://www.i2m.univ-amu.fr/perso/andrieu-es.m/research/andrieu_vivion_minimal.pdf)
- **Caveat [MINOR] (`RESULT.md, lower-bound setup`)**: State the d=1 boundary explicitly before using the Brunn–Minkowski exponent 1/(d−1). The one-letter word has complexity 1 at every positive length.
- **Caveat [MINOR] (`check_coloring.py and example_onset.py`)**: Both scripts reproduced the reported counts with Python assertions enabled. The strict rational upper endpoint in check_coloring.py is converted correctly to an integer floor bound, and the nested integer square roots in example_onset.py compute the exact fourth-root floors. Python -O disables the checks, including the floor certification in check_coloring.py. The analytic theorem is independent of both scripts.

---
_Published openly for peer scrutiny under AutoResearch 2.0 (Yiheng Fang, New York University). All code and audit records are archived alongside the Zenodo preprint._

# Verification & Adversarial Audit Dossier
## The minimum distance of the dual point--line code of PG(2,p2)

- **Preprint DOI**: https://doi.org/10.5281/zenodo.24596355
- **Calibrated Venue**: `L2` — Designs, Codes and Cryptography (Preprint)
- **Audit Coverage**: Independent Code Verification (`PASS`) · **2** Isolated Cold Red-Team(s) · **4** Classical Reduction(s) Explicitly Checked · Mock Referee (`MINOR_REVISION`)

---

## 1. Strongest Adversarial Objections Tested & Clearances
### Independent Cold Red-Team #1 — Verdict: `PASS` · Confidence: `HIGH`
The long-secant contradiction relies on the ordinary third derivative in characteristic p, where nonconstant rational functions can have zero derivative. The degree bounds close that loophole. The local reciprocal expansion gives a zero of order at least K−1 at every low point, and those multiplicities exceed the numerator degree bound 4s−9. If the denominator had a root, the pole order m would satisfy 1≤m≤p−3, so m(m+1)(m+2) stays nonzero modulo p. With a constant denominator, 4≤s≤p−1 likewise keeps the third derivative's leading coefficient nonzero.

### Independent Cold Red-Team #2 (Cross-Model) — Verdict: `PASS` · Confidence: `HIGH`
The most vulnerable step is passing from row identities in different affine charts to one rational function W on a long secant. Both changes of variable check out. First, T=x^p permutes the q rows. Singleton rows give double determinant roots because every cofactor of a rank-one 3×3 matrix vanishes. The resulting count q+Δ−1 exceeds the degree bound p(p+1) by at least 3. Second, at each low point z_i the chart ordinate and 1/(z−z_i) differ by an affine map, so normalized centered moments transfer. Inverting the local series gains two orders, giving a zero of W''' of order at least K−1. The numerator root count forces W'''=0. Characteristic p allows nonquadratic rational functions with zero third derivative, but every possible finite pole here has order 1≤m≤p−3, so its leading derivative coefficient −m(m+1)(m+2) survives. With no finite pole, W has polynomial degree 4≤s≤p−1, and its leading derivative coefficient also survives. The p=7 boundary is covered: a high point would force w−2≡49 modulo 4, which fails for both 89 and 90. I found no mathematical gap in this argument or in the two- and four-symbol exclusions it uses.

## 2. Classical Reductions & Prior-Art Overlaps Explicitly Ruled Out
- **[CHECKED] I found no classical reduction proving the equality. The upper bound is classical. Every line meets a Baer subplane and an ambient line in 1 modulo p points. Subtracting their indicators gives a dual word, and choosing an ambient line that meets the subplane in p+1 points gives weight 2p²−p. [Clark and Key](https://cecas.clemson.edu/~keyj/Key/ClaKey.pdf)** (Cold Red-Team #1)
- **[CHECKED] De Boeck and Van de Voorde's Lemma 3.15 can replace the final counting contradiction once long secants are excluded. Every opposite-symbol class then has size Δ by the pencil identity, and Lemma 3.15 forbids an opposite pair with both class sizes equal to Δ. The reduction still requires the new exclusion of long secants. [De Boeck and Van de Voorde](https://link.springer.com/article/10.1007/s10623-022-01131-2)** (Cold Red-Team #1)
- **[CHECKED] The upper bound is classical. For a Baer subplane B and an extended subplane line L, every ambient line meets each of B and L in 1 modulo p points. Thus 1_B−1_L is in the kernel and has weight (p²+p+1)+(p²+1)−2(p+1)=2p²−p. [Clark and Key](https://cecas.clemson.edu/~keyj/Key/ClaKey.pdf)** (Cold Red-Team #2)
- **[CHECKED] I found no reduction of the matching lower bound in 15 lines. Combining the higher-dimensional lower bound with the cylinder distance formula and dividing by q^(n−2) gives only 2(q−q/p+1)=2p²−2p+2. The sharper published plane bound still leaves p−5 integer weights to exclude. [Higher-dimensional lower bound](https://arxiv.org/abs/2510.04307) · [Cylinder reduction and plane bounds](https://arxiv.org/html/2601.12451v1)** (Cold Red-Team #2)

## 3. Independent Computational & Symbolic Verification
Exact finite-field enumeration, symbolic polynomial identities, and rational arithmetic, backed by an independent proof for every prime p≥7 in verify/REVIEW.md. The proof replaces both uses of the cited lower bound with pencil and symbol counts. Together with the Baer-subplane construction, it establishes d(C)=2p²−p.

Runnable standalone scripts bundled in [`./verify/`](./verify/):
- `python3 verify/check_distance.py`

### Claims Independently Checked
- **`PASS`** The Baer-subplane indicator minus the line indicator is a dual word of weight 2p²−p. The construction was proved for all p and checked against every line in three planes.
- **`PASS`** The affine moment degree bound, double roots at singleton rows, and vanishing minors imply the stated variance and centered-moment restrictions.
- **`PASS`** The two- and four-symbol cases are impossible. At most one point is high, and p=7 admits no high point.
- **`PASS`** The reciprocal expansion and third-derivative bounds exclude long secants. The resulting symbol counts exclude every word below the claimed distance.

### Recorded Verification Boundaries / Caveats
- The cited Corollary 1.5 was outside the supplied inputs and was left unaudited. The independent proof establishes the distance without that dependency.

## 4. Independent Referee, Scope & Transparency Notes
- **Mock Referee (`MINOR_REVISION`)**: The proof note and its two appendices establish that the p-ary dual point–line code of PG(2,p²) has minimum distance 2p²−p for every prime p≥7. I found no gap in the proof. The affine moment argument handles the endpoint i+j=q−1 correctly and counts singleton rows twice because every cofactor of the rank-one evaluated moment matrix vanishes. The two-symbol grid argument supplies two complete columns, and the four-symbol estimates cover p=7 separately. The high-point argument leaves at most one exceptional point, and the congruence at p=7 excludes that exception at both candidate weights, 89 and 90. On a long secant, the local reciprocal expansion gives zeros of order at least K−1 in the third derivative. The total multiplicity exceeds the numerator degree, and the bounds on pole order and polynomial degree ensure that the relevant leading coefficients survive in characteristic p. The final pencil count and the cited lower bound give the contradiction. I reran the checker successfully. Its finite-field examples cover p=7, 11 and 13, and the written proof supplies the universal exclusion.
- **Venue Calibration Note**: Full-length finite-geometry and coding-theory paper. It determines the exact minimum distance of the dual point–line code of PG(2,p²) for every prime p ≥ 7, settling a square-order case of the broader published problem. The matching lower bound requires affine moment identities, restrictions on small symbol alphabets, and a rational-function argument that excludes long secants. 预计 L2（Designs Codes and Cryptography）/ 备选 L3（Journal of Combinatorial Theory Series A）. The fallback is a stretch among the supplied candidates.
- **Caveat [MINOR] (`verify/check_distance.py, arithmetic_bounds`)**: The check labeled 'two full grid columns' asserts strict positivity of the column bound. The proof needs at least two columns. The expression simplifies exactly to 2, so the written proof supplies the stronger bound and remains valid.
- **Caveat [MINOR] (`verify/check_distance.py:277, check labelled “two full grid columns”`)**: The assertion checks p−1−2k_max > 0. The grid argument needs at least two full columns, so a value of 1 would incorrectly pass this check. With the stated k_max=(p−3)/2 the expression equals 2 exactly, and the written proof uses the correct inequality.

---
_Published openly for peer scrutiny under AutoResearch 2.0 (Yiheng Fang, New York University). All code and audit records are archived alongside the Zenodo preprint._

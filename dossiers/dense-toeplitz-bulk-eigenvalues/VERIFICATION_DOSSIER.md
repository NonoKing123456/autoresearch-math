# Verification & Adversarial Audit Dossier
## Bulk eigenvalue asymptotics for dense Fisher--Hartwig Toeplitz matrices

- **Preprint DOI**: https://doi.org/10.5281/zenodo.24596398
- **Calibrated Venue**: `L2` — Numerical Linear Algebra with Applications (Preprint)
- **Audit Coverage**: Independent Code Verification (`PASS`) · **2** Isolated Cold Red-Team(s) · **4** Classical Reduction(s) Explicitly Checked · Mock Referee (`MAJOR_REVISION`)

---

## 1. Strongest Adversarial Objections Tested & Clearances
### Independent Cold Red-Team #1 — Verdict: `PASS` · Confidence: `MEDIUM`
The pole–cut balance had already been proposed for this exact symbol, and the inverse-corner identity is classical. The surviving contribution is the explicit dense phase and a uniform additive estimate through the cancellation window. In that window the compressed Hankel product is O(n^{−2q}) and the inverse-corner correction is O(n^{−p−2q}), which is small enough to preserve the Rouché count and the stated rate.

### Independent Cold Red-Team #2 (Cross-Model) — Verdict: `PASS` · Confidence: `HIGH`
The decisive question is whether the finite inverse corner changes the phase at order 1/n when the moving pole and the branch-cut contribution cancel. In the claimed strip, the row and column norms in (4) are each O(n^(1/2−p)), the intervening Hankel tail is O(n^(1−p)), and the resolvent is bounded since ‖QKQ‖=O(n^(2−2p)). Their product is O(n^(2−3p)). After scaling by n^p this is O(n^(−2q)), smaller than n^(−η) throughout the stated range. The signed residue and cut terms then give D(w)(1−exp(−s)) with D(w) bounded away from zero on the arc. This establishes the simple-root count at the required scale. The remaining objection concerns priority for the phase prediction.

## 2. Classical Reductions & Prior-Art Overlaps Explicitly Ruled Out
- **[CHECKED] The finite-section argument has a short classical reduction. Put K = H(U)H(Ṽ) and let Q project onto coordinates n+1 onward. Böttcher–Widom's Theorem 1.3, equation (3), with κ = 1 and symbol f_t gives F_n = e_n^*(I−KQ)^{-1}T(U)e_0. Expanding the resolvent gives equation (4). The coefficient bounds in the moving strip give ∥QKQ∥ = O(n^{−2q}) and F_n−U_n = O(n^{−p−2q}). Inserting the pole and cut terms reduces the root count to Rouché against D(w)(1−e^{−s}), followed by Taylor expansion. The classical identity handles the algebra. The fixed-symbol asymptotic theorem supplies no uniform error for this moving strip. [Böttcher–Widom, Theorems 1.3–1.4](https://arxiv.org/pdf/math/0604009)** (Cold Red-Team #1)
- **[CHECKED] Widom's canonical distribution theorem applies to the single-singularity Jordan curve and gives a limiting eigenvalue distribution. The indexed log n/n displacement, the 1/n phase, and algebraic simplicity require individual root control. The supplied Fisher–Hartwig determinant precedents also leave the moving spectral parameter and the cancellation of two terms of size n^{−p} to be justified. [Discussion of Widom's theorem](https://www.math.cinvestav.mx/~grudsky/Papers/116.pdf), [Deift–Its–Krasovsky](https://arxiv.org/abs/0905.0443), [Fahs](https://link.springer.com/article/10.1007/s00220-021-03943-0)** (Cold Red-Team #1)
- **[CHECKED] Equation (4) reproduces the one-step Toeplitz minor identity of Böttcher and Widom. With their factors b=U and c=V, Jacobi's identity gives D_n(a−a(t))=t^n D_{n+1}(f_t)F_n(t). Their exact formula expresses F_n as U_n plus the Hankel resolvent correction in (4). Their fixed-symbol asymptotic estimate does not give uniform control as the pole approaches the circle at distance of order log(n)/n. I found no 15-line deduction of the full theorem from that estimate. [Böttcher–Widom, Theorems 1.3–1.4](https://arxiv.org/pdf/math/0604009)** (Cold Red-Team #2)
- **[CHECKED] There is a direct reduction on the entire slice v=1. Here β=γ−1, 0<q=2γ<1, and a(z)=−(1−z)^q/z. The Hessenberg theorem applies with h(z)=−(1−z)^q. The normalized exterior factor B_t is 1, so its phase gives exp(c(w))=−πa(w)^2/[Γ(1+q)sin(πq)w²a′(w)]. Its remainder O(n^(−1−q)+n^(−2)log²n) implies the claimed rate for every η<q. Away from this slice, a_{−2}=a_0 v(v−1)/[(1+u)(2+u)] is nonzero, so za fails the Hardy-space hypothesis. [Bogoya–Böttcher–Grudsky, Theorems 1.1–1.3](https://www.math.cinvestav.mx/~grudsky/Papers/116.pdf)** (Cold Red-Team #2)

## 3. Independent Computational & Symbolic Verification
Exact rational elimination and exact summation of the infinite Hankel tails independently checked the inverse corner and determinant identities. Symbolic algebra checked the phase, signs, and exponent margins. The continuum arguments, including uniformity, simplicity, and the common labeling, were checked analytically and recorded in verify/ANALYTIC_AUDIT.md.

Runnable standalone scripts bundled in [`./verify/`](./verify/):
- `python3 verify/check_bulk_independent.py`
- `python3 verify/verify_exact.py`

### Claims Independently Checked
- **`PASS`** The finite inverse-corner identity (4) and the shifted Toeplitz cofactor agree with direct exact elimination.
- **`PASS`** On the Fisher–Hartwig slice v=1, the reciprocal-series corner and determinant scaling agree with matrices constructed from the symbol.
- **`PASS`** The logarithmic derivative, winding displacement sign, and pole and cut amplitudes give the stated phase identity.
- **`PASS`** The Hankel and inverse-corner errors, amplitude variation, and Taylor remainder have the required exponent margins throughout the stated parameter range.

## 4. Independent Referee, Scope & Transparency Notes
- **Mock Referee (`MAJOR_REVISION`)**: Theorem 1 gives an explicit 1/n correction to the known logarithmic displacement of individual eigenvalues, a bulk-uniform O(n^{-1−η}) remainder, and eventual algebraic simplicity. I find the proof correct and complete for the stated fixed-parameter, fixed-bulk regime. In §3, the winding calculation gives a continuous logarithm, and the signed residue and cut jump give the two terms in (3). The Schur complement and cofactor signs in (4) check out. The two vector tails and the intervening Hankel tail give a finite-section correction of O(n^{2−3p}), which becomes O(n^{-2q}) after scaling by n^p. This is smaller than the error used in the Rouché comparison. The disjoint disks give distinct simple eigenvalues, and uniqueness on the fixed disks makes the nested labeling consistent. The revisions concern attribution and the evidence that the phase formula improves finite-size spectral approximation.
- **Venue Calibration Note**: Full specialist paper in non-Hermitian Toeplitz spectral asymptotics. The theorem gives an explicit 1/n correction, a bulk-uniform O(n^{-1-η}) remainder, and eventual algebraic simplicity for individual eigenvalues of a two-parameter Fisher–Hartwig family. The main proof work is controlling the finite-section error uniformly where the pole and branch-cut contributions cancel. The result is confined to fixed bulk fractions and fixed interior parameter pairs. 预计 L2（Numerical Linear Algebra with Applications）/ 备选 L3（SIAM Journal on Matrix Analysis and Applications）. The L3 fallback is high-risk and requires a materially stronger version.
- **Caveat [MINOR] (`PROOF_NOTE.md, §3, equation (4), and §5`)**: The inverse-corner identity and its cofactor reduction reproduce the index-minus-one case of Böttcher–Widom. The self-contained derivation checks out. The proof note omits the attribution. [Böttcher–Widom, Theorem 1.3 and Corollary 2.3](https://arxiv.org/pdf/math/0604009)

---
_Published openly for peer scrutiny under AutoResearch 2.0 (Yiheng Fang, New York University). All code and audit records are archived alongside the Zenodo preprint._

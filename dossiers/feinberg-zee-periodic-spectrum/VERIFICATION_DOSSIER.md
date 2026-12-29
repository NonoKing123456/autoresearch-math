# Verification & Adversarial Audit Dossier
## Periodic approximation of the boundary of the Feinberg--Zee spectrum

- **Preprint DOI**: https://doi.org/10.5281/zenodo.24596267
- **Calibrated Venue**: `L2` — Journal of Spectral Theory (Preprint)
- **Audit Coverage**: Independent Code Verification (`PASS`) · **2** Isolated Cold Red-Team(s) · **2** Classical Reduction(s) Explicitly Checked · Mock Referee (`MAJOR_REVISION`)

---

## 1. Strongest Adversarial Objections Tested & Clearances
### Independent Cold Red-Team #1 — Verdict: `PASS` · Confidence: `HIGH`
Established dichotomy and uniform-growth theorems, together with Harnack’s inequality, recover the main result in a few steps. This limits the methodological novelty even though the sources checked did not state the Feinberg–Zee conclusion.

### Independent Cold Red-Team #2 (Cross-Model) — Verdict: `PASS` · Confidence: `HIGH`
The main objection is the weight of the contribution. An existing bounded-solution identity and a published uniform-growth criterion replace A.1–A.3 for purposes of Theorem 1. The remaining inference is Harnack’s inequality applied before taking the infimum over words. The identifiable contribution is this application to the Feinberg–Zee spectral boundary and its resolution of Conjecture 2.

## 2. Classical Reductions & Prior-Art Overlaps Explicitly Ruled Out
- **[CHECKED] The component dichotomy has a short reduction to established results.
1. On ℓ²(Z,C²), write D_z(x,y)_j = (x_{j+1} − zx_j + b_{*,j}y_j, y_{j+1} − x_j). For output (f,k), the second row gives y_j = x_{j−1} + k_{j−1}, and the first then gives (A_{b_*} − zI)x = f − (b_{*,j}k_{j−1})_j. Thus D_z is invertible exactly when A_{b_*} − zI is.
2. At p outside Σ, the discrete dichotomy theorem gives an exponential dichotomy for the transfer sequence along b_*. Unit absolute determinant rules out two stable or two unstable directions, so every length-n block has transfer norm at least C⁻¹λⁿ for some λ > 1. [Baskakov and Duplischeva, Theorem 2](https://doi.org/10.1070/IM2015v079n02ABEH002740)
3. Every repetition w^k occurs in b_*. Hence ‖M_w(p)^k‖ ≥ C⁻¹λ^(k|w|), and Gelfand’s formula gives h_w(p) ≥ log λ for every w.
4. On a component U of C∖P, Floquet theory excludes unit-modulus multipliers. Unit absolute determinant makes the expanding multiplier simple and unique, so h_w is positive harmonic. Harnack gives h_w(q) ≥ c(p,q) log λ throughout U, with c(p,q) independent of w.
5. Therefore all length-n blocks along b_* at q have norm at least exp(n c(p,q) log λ). Multiplying each determinant-minus-one step by i normalizes the steps to SL(2,C) without changing product norms or the dichotomy. Uniform exponential growth gives an exponential dichotomy, and step 1 gives q outside Σ. [Sun and Zhang, §1](https://arxiv.org/pdf/2501.15940)
6. Thus any component meeting the resolvent lies wholly in it. The norm bound puts the unbounded component there. The known inclusion P ⊆ Σ gives the boundary claim, and Theorem 4.6 gives the closure-of-interior claim. [Chandler-Wilde and Hagger, equation (1.4) and Theorem 4.6](https://arxiv.org/pdf/1509.00791)** (Cold Red-Team #1)
- **[CHECKED] Theorem 1 has the following eight-line reduction. The published inputs apply to the exact sign model and to complex two-dimensional cocycles with |det|=1.
1. Chandler-Wilde, Chonchaiya and Lindner, equation (2), identify Σ with the union over all sign sequences of energies admitting a nonzero bounded two-sided solution. Their equation (3) also gives P⊆Σ after closure.
2. Such a solution gives a bounded transfer orbit. Translate its states toward their supremum norm, normalize, and extract a diagonal limit over the compact full shift. This gives a unit initial state whose orbit has norm at most one in both time directions. Conversely, such an orbit gives a bounded solution.
3. Damanik–Fillman–Lukić–Yessen, Theorem 1.2, therefore gives z∉Σ exactly when all word products satisfy ‖M_w(z)‖≥cλ^|w| for some c>0 and λ>1. Negative iterates add no condition because ‖M⁻¹‖=‖M‖ for two-dimensional matrices with |det M|=1.
4. Apply this bound to w repeated k times and take kth roots. Gelfand’s formula gives ρ(M_w)≥λ^|w|. Conversely, g(z)>0 gives the norm bound directly. Thus z∉Σ exactly when g(z)>0.
5. On a component U of ℂ∖P, Floquet theory excludes unit-modulus multipliers. The unique expanding multiplier is locally holomorphic, so every h_w=log ρ(M_w)/|w| is positive harmonic on U.
6. Harnack’s inequality gives h_w(q)≥C(p,q)⁻¹h_w(p), with the same constant for every word. Taking infima propagates g(p)>0 throughout U.
7. This proves the dichotomy. The connected exterior |z|>2 is in the resolvent, and Σ∖P is open, so ∂Σ⊆P.
8. Chandler-Wilde and Hagger’s Theorem 4.6 gives P=closure(int P). Together with Σ∖P⊆int Σ and closedness of Σ, this gives Σ=closure(int Σ). [Bounded-solution identity](https://files.ele-math.com/articles/oam-05-46.pdf) · [Cocycle Theorem 1.2](https://arxiv.org/pdf/1409.6259) · [Periodic-closure theorem](https://arxiv.org/abs/1509.00791)** (Cold Red-Team #2)

## 3. Independent Computational & Symbolic Verification
Exact symbolic and rational arithmetic checked the local identities and induction steps from the operator definitions. Determinant-one moving frames independently recover the transfer bound for arbitrary word lengths. The analytic derivation in verify/INDEPENDENT_VERIFICATION.md covers the infinite-volume limits, growth criterion, and component argument. I verified the identification of P and the statement of Theorem 4.6 in the cited source, which supplies the published dependency for the closure-of-interior conclusion. [Chandler-Wilde and Hagger, arXiv:1509.00791v6](https://arxiv.org/html/1509.00791v6)

Runnable standalone scripts bundled in [`./verify/`](./verify/):
- `python3 verify/gate2_independent_exact.py`
- `python3 verify/gate2_track_a_rederived.py`
- `python3 verify/independent_checks.py`
- `python3 verify/verify_component_exact.py`

### Claims Independently Checked
- **`PASS`** A.1. Spectral points admit localization to a bounded nonzero solution, and the universal lower-norm comparison implies P is contained in Sigma.
- **`PASS`** A.2. A bounded nonzero solution gives a linear transfer-norm bound along intervals of unbounded length, implying g(z)=0 on Sigma.
- **`PASS`** A.3. A unit-modulus transfer eigenvalue implies periodic spectral membership. At a resolvent point, every word has normalized log spectral radius strictly greater than log(1+m/4).
- **`PASS`** A.4. Word-independent harmonic comparison gives the component dichotomy and boundary inclusion. The cited periodic-closure theorem then implies Sigma is the closure of its interior.

## 4. Independent Referee, Scope & Transparency Notes
- **Mock Referee (`MAJOR_REVISION`)**: Theorem 1 is correct. Every component of the complement of the periodic spectral closure P lies entirely in the pseudoergodic spectrum Σ or entirely in its resolvent. It follows that every point of ∂Σ is approximable by exact periodic spectral points and that Σ is the closure of its interior. I checked Appendix A in full. The antiunitary symmetry in A.1 makes the lower-norm test valid for this non-self-adjoint operator. The two cases in A.2 cover bounded solutions whose state norms approach zero along subsequences in both tails. The periodic cutoff and tilt in A.3 give a positive lower bound uniform in the word length. In A.4 the expanding multiplier is simple for either determinant sign, and the Harnack constants are independent of the word, so the estimate survives taking the infimum. Both exact checkers passed. The revisions concern the scope, attribution, and presentation of the result.
- **Venue Calibration Note**: A concise theorem-driven spectral theory paper. The dichotomy for every component of the complement of the periodic spectral closure gives exact periodic approximation of the boundary and resolves Chandler-Wilde and Hagger’s published Conjecture 2 that the spectrum is the closure of its interior. The structural conclusion carries the paper. The proof combines established tools, and full periodic density remains open. 预计 L2（Journal of Spectral Theory）/ 备选 L2（Linear Algebra and its Applications）. [Chandler-Wilde and Hagger](https://arxiv.org/abs/1509.00791)

---
_Published openly for peer scrutiny under AutoResearch 2.0 (Yiheng Fang, New York University). All code and audit records are archived alongside the Zenodo preprint._

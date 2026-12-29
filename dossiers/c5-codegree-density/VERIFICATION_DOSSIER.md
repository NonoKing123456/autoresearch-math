# Verification & Adversarial Audit Dossier
## An improved upper bound on the codegree Turán density of the tight five-cycle

- **Preprint DOI**: https://doi.org/10.5281/zenodo.24596229
- **Calibrated Venue**: `L2` — Journal of Graph Theory (Preprint)
- **Audit Coverage**: Independent Code Verification (`PASS`) · **2** Isolated Cold Red-Team(s) · **6** Classical Reduction(s) Explicitly Checked · Mock Referee (`MAJOR_REVISION`)

---

## 1. Strongest Adversarial Objections Tested & Clearances
### Independent Cold Red-Team #1 — Verdict: `PASS` · Confidence: `HIGH`
The project title asks about equality at 1/3, but the proof note establishes the unrestricted bound 0.39045. The finite certificate survived independent integer enumeration of both embedded tables across all 5,635,379 rooted extensions. The maxima were −201269828325027574800000 and 28263300811306191. The local checks also reproduced the matched-copy maximum of four. The unresolved step toward equality is establishing a stability premise for arbitrary near-threshold hosts.

### Independent Cold Red-Team #2 (Cross-Model) — Verdict: `PASS` · Confidence: `HIGH`
The unrestricted improvement rests on a computer certificate, and reproducing the count of free extensions alone would leave the decisive weighted inequality unchecked. I independently decoded both tables and recomputed the scores with integer arithmetic across 497,783 seven-vertex isomorphism classes covering all 5,635,379 free rooted extensions. The main maximum was −201269828325027574800000 at mask 1048576. The optional discrepancy maximum was 28263300811306191 at mask 15737042609. I checked the marked-pair relabelling, link closure including its diagonal, and the O(1/n) sampling loss. The strictly negative main maximum contradicts the host expectation for sufficiently large n. The remaining objection is scope: the certificate settles the numerical improvement while the proposed equality remains open.

## 2. Classical Reductions & Prior-Art Overlaps Explicitly Ruled Out
- **[CHECKED] No short classical deduction of the unrestricted 0.39045 bound emerged. Averaging pair codegrees gives γ(C₅³) ≤ π(C₅³), which yields only about 0.46410 even using Graham's claimed exact edge density. The homomorphism C₁₀³ → C₅³ gives γ(C₁₀³) ≤ γ(C₅³), so the known C₁₀³ value supplies a lower bound. [Graham](https://hexagonmath.org/pdf/2611.00770v1) · [Piga–Sanhueza-Matamala–Schacht](https://www.math.uni-hamburg.de/home/schacht/2026/codeg-cycles.pdf)** (Cold Red-Team #1)
- **[CHECKED] The discrepancy corollary follows from the known edge-density cap K and a change of weights. Every weighted blow-up is C₅³-free because each pair of cycle positions shares an edge. If sₓ is the normalized link density, p its mean and σ² its variance, symmetrization and completing the square give J/n⁶ ≤ p²/4 + σ²/8. Reweighting vertices by 1+sₓ−p gives weighted density at least p+σ², since the three linear terms contribute 3σ² and the remaining terms cost at most 2σ². For p ≥ 1/4 use σ² ≤ K−p and monotonicity to get K²/4. For p ≤ 1/4 use σ² ≤ p(1−p) to get 5/128. Razborov's K = 0.4683 gives the stated constant. [Razborov, §6.3](https://people.cs.uchicago.edu/~razborov/files/turan.pdf#page=17)** (Cold Red-Team #1)
- **[CHECKED] Theorem 3's implication t(F) → 0 ⇒ J = o(n⁶) is a standard sampling transfer of the 2015 stability theorem. Choose a large fixed sample size s. Codegree concentration puts the sample above the stability threshold with probability tending to one as s grows, and t(F) → 0 makes the sample F-free with probability 1−oₙ(1) at each fixed s. Stability makes the normalized sample discrepancy small because the cyclic model has J = 0 and one edit affects O(s³) tuples. The expected normalized sample discrepancy is exactly J(H)/(n)₆. [Mubayi–Zhao, Lemma 2.1](https://www.math.cmu.edu/~mubayi/papers/finalcodegree.pdf) · [Falgas-Ravry et al., Theorem 2](https://opikhurko.warwick.ac.uk/E/FalgasravryMarchantPikhurkoVaughan15siamjdm.pdf)** (Cold Red-Team #1)
- **[CHECKED] I found no deduction of the unrestricted 0.39045 bound from the cited cycle theorems. The homomorphism C10 → C5 gives γ(C10) ≤ γ(C5), the wrong direction for an upper bound on γ(C5). [Piga, Sanhueza-Matamala and Schacht, Theorem 1.2](https://www.math.uni-hamburg.de/home/schacht/2026/codeg-cycles.pdf)** (Cold Red-Team #2)
- **[CHECKED] The discrepancy corollary has a short reduction. Write K for an ordinary Turán upper bound, p for edge density under uniform independent sampling, and v for the variance of the normalized link densities. Blow-up invariance permits the vertex weighting (1+s_x−p)/n. Expanding gives K ≥ p+v. Completing the square in the link overlap gives J/n⁶ ≤ p²/4+v/8. For p ≥ 1/4 this is at most K²/4. For p ≤ 1/4, use v ≤ p(1−p) to get 5/128. Razborov's K=0.4683 gives the printed constant. Graham's reported K=2√3−3 would strengthen it to 21/4−3√3. [Razborov, §6.3](https://people.cs.uchicago.edu/~razborov/files/turan.pdf) [Graham, Theorem 1](https://hexagonmath.org/pdf/2611.00770v1)** (Cold Red-Team #2)
- **[CHECKED] The implication t(F₃,₂)→0 ⇒ J=o(n⁶) follows from published stability by fixed-size sampling. A large fixed sample avoids F₃,₂ with probability tending to one, inherits the required codegree with high probability, and thus has small discrepancy by the edit bound. Averaging transfers this to the host. The distinct step in Theorem 3 is t(F⁺)→0 ⇒ t(F₃,₂)→0. I reproduced its local maximum of 4 against the required expectation of at least 14/3−o(1). [Falgas-Ravry, Marchant, Pikhurko and Vaughan, Theorem 2](https://opikhurko.warwick.ac.uk/E/FalgasravryMarchantPikhurkoVaughan15siamjdm.pdf)** (Cold Red-Team #2)

## 3. Independent Computational & Symbolic Verification
An independently written C++ checker used exhaustive enumeration and checked signed 128-bit arithmetic to score all 5,635,379 free rooted seven-vertex extensions. I checked the host transfer row by row by hand and used exact rational arithmetic and exhaustive enumeration for the auxiliary claims. Commands run from autoresearch/runs/c5-codegree-density.

Runnable standalone scripts bundled in [`./verify/`](./verify/):
- `python3 verify/check_definitions.py`
- `python3 verify/check_discrepancy_algebra.py`
- `python3 verify/check_local_claims.py`
- `python3 verify/check_template_witnesses.py`
- `python3 verify/crossing_checks.py`
- `python3 verify/decode_appendix.py`
- `python3 verify/gate2_independent.py`
- `python3 verify/gate2_local.py`
- `python3 verify/gate2_tables.py`
- `python3 verify/run_verification.py`
- `python3 verify/secondary_checks.py`
- `python3 verify/template_checks.py`
- `python3 verify/track_a_independent_exact.py`
- `python3 verify/verify.py`

### Claims Independently Checked
- **`PASS`** Both coefficient tables decode to the bytes specified in Appendix E.
- **`PASS`** The independent C++ checker builds with static linking and warnings treated as errors.
- **`PASS`** Both exact weighted maxima and both documented attaining masks reproduce. All four link-closure implications hold on every free five-vertex mask.
- **`PASS`** The marked, product, quadratic, link-closure, and square rows transfer to hosts with the stated error bound. Certificate normalization and the finite subclaims of Theorems 2–4 hold. The hand derivation is recorded in verify/gate2_hand_review.txt.

### Recorded Verification Boundaries / Caveats
- Mubayi–Zhao Proposition 1.2 on the existence of the codegree-density limit was taken as a premise.
- Falgas-Ravry–Marchant–Pikhurko–Vaughan Theorem 2 on F_{3,2}-free stability was taken as a premise for Theorem 3.
- Razborov’s edge-density bound pi(C5^3) < 0.4683 was taken as a premise for the stronger discrepancy corollary and Theorem 4.

## 4. Independent Referee, Scope & Transparency Notes
- **Mock Referee (`MAJOR_REVISION`)**: The paper proves the unrestricted bound γ(C₅³) ≤ 0.39045, improving 0.3993, and gives a sharp weighted-template theorem with a quantitative stability result for hosts whose pair neighbourhoods admit bounded approximation. The exact unrestricted value remains open. I checked the proof in Appendices A–D and reran the supplied independent integer scanner and local checkers. The scanner reproduced the maximum score of −201269828325027574800000 across 5,635,379 free rooted extensions. Deleting the last vertex and canonically labelling the six-vertex remainder gives exhaustive coverage up to relabelling. Conditioning on the marked roots gives a lower bound of −O(1/n) on the expected score under the claimed minimum-codegree hypothesis, so the strictly negative finite maximum proves Theorem 1. The matched-copy check in Appendix C also reproduced the maximum of 4 against a codegree lower bound tending to 14/3. I found no correctness gap in the stated theorems. The revision is substantial because the principal proof is buried in the appendices, the proposed title misstates the paper's emphasis, and the closest paper in this journal is missing.
- **Venue Calibration Note**: Full specialist paper in extremal hypergraph theory. An exact seven-vertex certificate lowers the unrestricted minimum-codegree upper bound from 0.3993 to 0.39045, closing about 13% of the gap between the previous bound and 1/3. The weighted-template equality classification, quantitative rounding theorem, and conditional stability results give the paper substance beyond the numerical improvement. The exact unrestricted density remains open. 预计 L2（Journal of Graph Theory）/ 备选 L2（European Journal of Combinatorics）. [Balogh–Clemen–Lidický, §3.17](https://arxiv.org/pdf/2108.10406v3#page=17)
- **Caveat [MINOR] (`PROOF_NOTE.md, Theorem 1 lower-bound proof`)**: The cyclic construction and the modulo-three proof are already in Example 1.1 of Piga, Sanhueza-Matamala and Schacht. Cite that example where the argument is used. [Source paper](https://www.math.uni-hamburg.de/home/schacht/2026/codeg-cycles.pdf)
- **Caveat [MINOR] (`prove_work/check_single_link_cut.py, check_extension() and check_residual_example()`)**: These checks use Python assert statements. An optimized interpreter skips the forbidden-window and affine-codegree tests while still printing that they passed. I reproduced the results with assertions enabled and with the independent checker. This affects verification reliability under optimization.

---
_Published openly for peer scrutiny under AutoResearch 2.0 (Yiheng Fang, New York University). All code and audit records are archived alongside the Zenodo preprint._

# Verification & Adversarial Audit Dossier
## `lp-slicing-fixed-angle-stability`

> **Verification Status**: Automated Dual-Model Cold Audit (`gpt-6.2-astra` + `gpt-6.3-astra`) + Host LaTeX Build + Cold Referee (`ACCEPT`) — **Pending Final Human Mathematician Sign-Off**.
> **Target Calibration**: **L3 (Discrete & Computational Geometry)** · Backup: **L2 (Proceedings of the American Mathematical Society)** · Desk-Reject Risk: `MEDIUM`

---

## 1. Main Theorem & Scope Integrity
- **Scope Narrowed from Motivating Problem**: `NO`
- **Proved Theorem**: For every T>0, the original fixed-angle inequality holds uniformly for all n≥3, sufficiently large real p≥p_T, and 0<t≤T, with c_T=(√2/1440)sech²(2T)tanh(2T)/(2T). The maximizing normals are exactly those with h=0 and |z_j|=t/√m.
- **Explicitly Remaining Open**: None. The threshold p_T is established existentially.
- **Scope Audit Note**: The proved theorem matches every original quantifier, including dimension uniformity, real p, arbitrarily small positive t, both deficit terms and the complete equality classification. The explicit positive c_T strengthens the requested conclusion. An existential p_T fully satisfies the problem. No substantive proof gap was identified in the supplied note.

## 2. Adversarial Stress-Test Record (What Tried to Break This Proof)
### Caught & Resolved During Pipeline Review
- `2026-12-29T16:34:13Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T16:36:41Z` — `audit_a_done` flagged **`REVISE`** (next stage: `AUDIT`)
- `2026-12-29T16:37:43Z` — `audit_b_done` flagged **`REVISE`** (next stage: `PROVE`)
- `2026-12-29T16:42:30Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T16:46:33Z` — `audit_a_done` flagged **`REVISE`** (next stage: `PARKED`)
- `2026-12-31T07:30:51Z` — `prove` R2 returned **`PROVED`** -> `AUDIT`
- `2026-12-31T07:39:36Z` — `audit_a_done` flagged **`REVISE`** (next stage: `PROVE`)
- `2026-12-31T07:42:26Z` — `prove` R2 returned **`PROVED`** -> `AUDIT`

### Independent Cold-Review Clearances
- **[Cold Audit A (gpt-6.2-astra, Adversarial + Code)] Verdict: PASS**: The proof establishes the stated constant and the claimed equality cases uniformly for all n ≥ 3, real p ≥ p_T, and 0 < t ≤ T. The critical step is (17). Tail permutation symmetry makes the gradient difference vanish at equal squares, and the dimension-independent fourth-derivative estimate bounds its error by O_T(|y_i−y_j|/p), even when a square vanishes. Integrating (18) therefore retains the claimed deficit for arbitrarily small t. The m = 1 case and the Gaussian infimum and sequence characterization also hold. The new verify/audit_a_check.py passed 36 finite-angle and 36 tiny-angle comparisons, including t = 10⁻¹³ and relative square perturbations of 10⁻⁷. The existing check_main.py also passed.
- **[Cold Audit B (gpt-6.3-astra, Independent Math + Novelty)] Verdict: PASS**: The proof is rigorous, and the stated constant is correct. I verified the squared-coordinate derivatives at boundary faces, the convolution and gradient inequalities, the section normalization, the uniform fourth-order kernel approximation, the dimension-independent moment estimates, and the transfer through coinciding tail squares. The argument handles real p, arbitrarily small positive t, zero coordinates, and m=1. The Gaussian infimum and minimizing-sequence characterization also follow. The literature search found no prior theorem establishing the fixed-angle comparison or making it a routine corollary. The principal novel contribution is the quantitative comparison between competing normals at the same angle, supported by the dimension-uniform derivative approximation.

## 3. Novelty Boundary & Prior-Work Comparison
Fresh searches found no prior theorem establishing this same-angle quantitative comparison. [Eskenazis–Nayar–Tkocz, Duke Math. J. (2024)](https://arxiv.org/abs/2211.01986), [Brazitikos–Eskenazis (2026)](https://arxiv.org/abs/2611.07619) and [Hernanz (2026)](https://github.com/marcoshernanz/lp-ball-projections-sections/blob/main/paper-sections/sec-intro.tex) address global maximizers. Their conclusions do not order competing normals at a prescribed positive angle. An important missing citation is [Jakimiuk–Tang–Tkocz (2026), Theorem 2](https://link.springer.com/article/10.1007/s00209-026-04016-5), which already establishes the analogous squared-coefficient deficit for spherical power moments. The dimension-uniform fourth-derivative approximation and its transfer to finite-p sections remain substantial contributions. Five independently retrieved venue benchmarks support calibration. (1) [Stability of Simplex Slicing, DCG (2026)](https://link.springer.com/article/10.1007/s00454-025-00758-x) is the closest precedent, with comparable dimension-free geometric stability and broader global applicability. (2) [Shadow Systems, Decomposability and Isotropic Constants, DCG (2026)](https://link.springer.com/article/10.1007/s00454-026-00829-7) develops a broader structural theory of local extremizers. (3) [Equality Conditions for the Fractional Superadditive Volume Inequalities, DCG (2025)](https://link.springer.com/article/10.1007/s00454-024-00672-8) treats a wider class of bodies, while this manuscript supplies stronger quantitative control in its specialized setting. (4) [Freyer–Henk, Proc. AMS (2024)](https://repositum.tuwien.at/handle/20.500.12708/209052) achieves a more conspicuous exponential-to-polynomial improvement in discrete slicing. (5) [Artstein-Avidan–Putterman, Proc. AMS (2025)](https://arxiv.org/abs/2412.05308) proves consequences of a longstanding mixed-volume conjecture, with broader motivation. Overall, L3 is defensible and L2 realistic after compression. L4 would overstate the present result's reach. Both venue choices are conditional exceptions to the saturation preference because every fully specified L1–L4 journal in the supplied ladder is saturated. The selected publishers are Springer and AMS, respectively.

### Specific Prior Results Checked Against This Theorem
- Chasapis, Nayar and Tkocz, Theorem 2, establishes dimension-free cube slicing stability. https://arxiv.org/abs/2109.05645
- Eskenazis, Nayar and Tkocz establish unrestricted maximality of Ball’s section for sufficiently large finite p. https://arxiv.org/abs/2211.01986
- Brazitikos and Eskenazis establish the sharp dimension-free threshold for unrestricted maximality. https://arxiv.org/abs/2611.07619
- Hernanz, Part II, Theorems 1.3–1.5, claims unrestricted maximizers in every dimension n ≥ 3. https://github.com/marcoshernanz/lp-ball-projections-sections/blob/main/paper-sections/sec-intro.tex#L50-L70
- Eskenazis, Nayar and Tkocz, Theorem 6, gives the qualitative Gaussian comparison at h = 0. Its reverse inequality applies because (log cosh)‴ is nonpositive on the positive half-line. https://webusers.imj-prg.fr/~alexandros.eskenazis/khintchBpn.pdf#page=5
- [Chasapis, Nayar and Tkocz, Slicing ℓp-balls reloaded](https://arxiv.org/abs/2109.05645) establishes stability for cube slicing.
- [Eskenazis, Nayar and Tkocz, Resilience of cube slicing in ℓp](https://arxiv.org/abs/2211.01986) establishes global maximality for sufficiently large p.
- [Brazitikos and Eskenazis, The dimension-free threshold for maximal sections of ℓp](https://arxiv.org/abs/2611.07619) identifies the sharp global threshold.
- [Hernanz, Maximal hyperplane sections of ℓp balls](https://github.com/marcoshernanz/lp-ball-projections-sections/blob/main/paper-sections/sec-intro.tex#L50-L70) addresses global maximizers and dimension-dependent thresholds.
- [Eskenazis, Nayar and Tkocz, Sharp comparison of moments and the log-concave moment problem, Theorem 6](https://webusers.imj-prg.fr/~alexandros.eskenazis/khintchBpn.pdf#page=5) implies the qualitative Gaussian comparison acknowledged in the proof.
- [Tang and Tkocz, Szarek and Ball made simple, equation (14)](https://arxiv.org/pdf/2610.28384#page=9) recalls related Schur convexity for first moments of spherical sums. This provides qualitative precedent for the limiting tail comparison without establishing the quantitative finite-p result.

## 4. Reproducible Computational Verification
All verification scripts are bundled in `./verify/` and were executed by the host in isolation:

| Script | Command | Exit | Key Output |
|---|---|---:|---|
| `audit_a_check.py` | `python3 verify/audit_a_check.py` | `0` | `36 finite-angle comparisons passed, minimum gap/penalty 0.0011182746 / 36 tiny-angle comparisons passed, minimum gap/penalty 0.0036735403` |
| `check_main.py` | `python3 verify/check_main.py` | `0` | `Gaussian deficit (21) passed 48 comparisons / p= 48.5  min gap/penalty=0.0009382  max p*error=17.646707  max scaled quadrature change=3.23e-` |

## 5. Manuscript Build & Cold Referee Summary
- **LaTeX Build**: `pdflatex + bibtex` passed (`main.pdf`: `324,034` bytes, `0` undefined citations, `0` undefined references, `0` severe overfull boxes).
- **Cold Referee (`gpt-6.2-astra`)**: **`ACCEPT`** — Theorem 1.1 proves the requested inequality with the stated constant and characterizes every maximizer, including when n=3. The decisive step is permutation symmetry in the squared tail coordinates. It makes the derivative error proportional to |y_i−y_j|, so the comparison remains strict for arbitrarily small imbalances and arbitrarily small positive t. The estimates are uniform in dimension. The Gaussian limit and the characterization of minimizing sequences in Theorem 1.2 also follow. The abstract and introduction accurately describe the scope and use appropriate scholarly language.
- **Minor Items Flagged Before Journal Submission**:
  - Theorems 1.3–1.5 of the cited Hernanz preprint support the stated range 2<p≤26.3 for classification of all maximizers. Pinning the bibliography link to the reviewed revision would preserve those theorem references if the preprint changes.

## 6. 20-Minute Human Expert Reading Map
1. 4 minutes — Lemmas 4.1–4.3. Trace the graph factor D and the two half-line contributions to K. In Lemma 4.3, the split at |s|=p/4 determines where the single-profile estimate applies and where the reflected profile near −2p must also be retained.
2. 3 minutes — Lemma 5.1 and Proposition 1.3. Check that the tenth moment controls the fifth-power kernel error by Cauchy–Schwarz. The product estimate uses at most four factors and allows repeated indices, which gives the same derivative bound in every dimension.
3. 5 minutes — Lemma 3.1 and Proposition 3.2. Follow the factor 1/2 from the event R≤T and the factor 8/45 from E[(V²−U²)²]. Together with the symmetrized integration-by-parts identity, these give β_T=√2 L_T/360.
4. 5 minutes — Lemmas 2.1–2.2 and Theorem 1.1. Check the squared-coordinate formulas at zero and the cancellation at y_i=y_j. Transferring the tail derivative gap costs a factor of two, and integrating along the segment to the equal tail costs another, giving c_T=β_T/4.
5. 3 minutes — Proposition 6.1 and Theorem 1.2. Appending zeros preserves the deficit and changes the dispersion to ∑z_j⁴−‖z‖₂⁴/N. Sending N to infinity gives the two-sided gap, while Gaussian replacement on the equal tail identifies its limiting value.

---
_AI Assistance Transparency: This manuscript and verification dossier were developed with OpenAI Codex (`gpt-6.3-astra` / `gpt-6.2-astra`) under an isolated dual-model cold-audit pipeline. All artifacts are published openly for independent community inspection._

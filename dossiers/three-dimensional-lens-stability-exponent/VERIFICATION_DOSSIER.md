# Verification & Adversarial Audit Dossier
## `three-dimensional-lens-stability-exponent`

> **Verification Status**: Automated Dual-Model Cold Audit (`gpt-6.2-astra` + `gpt-6.3-astra`) + Host LaTeX Build + Cold Referee (`ACCEPT`) — **Pending Final Human Mathematician Sign-Off**.
> **Target Calibration**: **L3 (Discrete & Computational Geometry)** · Backup: **L2 (Proceedings of the American Mathematical Society)** · Desk-Reject Risk: `MEDIUM`

---

## 1. Main Theorem & Scope Integrity
- **Scope Narrowed from Motivating Problem**: `NO`
- **Proved Theorem**: For every compact interval I contained in (0,1), there exists c_I>0 such that every convex intersection K of closed unit balls with S(K)=4π(1−a), a∈I, satisfies V(K)−V(L_a)≥c_I d_a(K)^{3/2} and r(K)−(1−a)≥c_I d_a(K)^{3/2}. Both exponents are optimal, witnessed by three-ball intersections with d_a(K_h) asymptotic in order to h and both deficits asymptotic in order to h^{3/2}, uniformly on I.
- **Explicitly Remaining Open**: None.
- **Scope Audit Note**: The final theorem proves the entire original conjecture, including the optimal exponent, arbitrary intersections, and uniformity on compact parameter intervals. It additionally establishes sharp inradius stability using the same extremizing family. No substantive gap or overclaim emerged from the proof review. The established comparison arguments are appropriately attributed.

## 2. Adversarial Stress-Test Record (What Tried to Break This Proof)
### Caught & Resolved During Pipeline Review
- `2026-12-29T16:55:51Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T16:59:17Z` — `audit_b_done` flagged **`REVISE`** (next stage: `AUDIT`)
- `2026-12-29T16:59:34Z` — `audit_a_done` flagged **`REVISE`** (next stage: `PROVE`)
- `2026-12-29T17:01:59Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T17:05:18Z` — `audit_a_done` flagged **`REVISE`** (next stage: `PARKED`)
- `2026-12-31T07:30:44Z` — `prove` R2 returned **`PROVED`** -> `AUDIT`

### Independent Cold-Review Clearances
- **[Cold Audit A (gpt-6.2-astra, Adversarial + Code)] Verdict: PASS**: The proof establishes both inequalities with constants uniform on each compact interval in (0,1). The critical meridian estimate survives changes of active ball because, wherever the minimum radius is differentiable, every active radius has that same derivative. The finite-family estimates pass to arbitrary intersections on a single enlarged compact parameter interval. For sharpness, the odd support function gives a lower bound against every rigid motion, so the three-ball construction rules out every exponent below 3/2. The new verify/audit_a_check.py independently computed area and volume from horizontal disk sections. It passed 12 noncoplanar global-gap checks and four oblique lens calibrations. At four fixed areas, the finest-scale exponents for both deficits lay between 1.49972 and 1.50020. Both existing comparison scripts also passed.
- **[Cold Audit B (gpt-6.3-astra, Independent Math + Novelty)] Verdict: PASS**: The proof is rigorous and establishes both sharp stability inequalities uniformly on compact parameter intervals. I verified the truncation calculations, localization argument, area–volume cancellation, meridian estimate through changes of active center, passage to arbitrary intersections, and three-ball sharpness construction against all rigid motions. The decisive new contribution is Lemmas 5–6, which yield the sharp 3/2 exponent. The live literature search found no prior proof of these three-dimensional quantitative estimates or result making them routine corollaries. The existing qualitative comparisons are appropriately credited.

## 3. Novelty Boundary & Prior-Work Comparison
Fresh literature searches found no prior proof of either sharp three-dimensional stability estimate. [Drach–Tatarko](https://arxiv.org/abs/2610.40291) establish qualitative minimization in arbitrary dimensions, [Drach–Solanes–Tatarko](https://ems.press/journals/rmi/articles/14300012) establish three-dimensional rigidity, and [Drach–Tatarko](https://doi.org/10.1112/blms.70292) establish planar stability. The new contribution is the quantitative meridian argument and matching three-ball construction. Five independently retrieved journal benchmarks support the calibration. (1) [Myroshnychenko et al., Stability of Simplex Slicing](https://doi.org/10.1007/s00454-025-00758-x), DCG, 2026, is the closest methodological benchmark. Its dimension-free scope is stronger, while the present paper resolves two sharp deficits for a nonsmooth extremizer. (2) [Hynd, On Extreme Constant Width Bodies in R³](https://doi.org/10.1007/s00454-025-00779-6), DCG, 2026, demonstrates comparable interest in three-dimensional ball geometry. (3) [Averkov–Soprunov, Bézout-type inequality for three-dimensional zonoids](https://doi.org/10.1007/s00454-025-00745-2), DCG, 2025 online, offers a new proof of an existing inequality. The present result has a stronger claim to theorem novelty. (4) [Artstein-Avidan–Putterman, On unbalanced difference bodies and Godbersen’s conjecture](https://doi.org/10.1090/proc/17428), Proc. AMS, 2025, establishes sharp consequences of a broader conjecture. The present result completely resolves a more specialized quantitative problem. (5) [Haddad, Planar radial mean bodies are convex](https://doi.org/10.1090/proc/17444), Proc. AMS, 2026, provides a comparable dimension-specific resolution. L3 is defensible and L2 is a credible fallback after compression. Both recommended journals are marked saturated. The supplied ladder ends mid-entry and contains no suitable unsaturated L1–L4 geometry or general mathematics pair. These are therefore conditional recommendations from different publishers. The original benchmark lists were empty, so the comparisons were independently sourced.

### Specific Prior Results Checked Against This Theorem
- Drach and Tatarko, Reverse isoperimetric problems under curvature constraints. Theorems A and B establish the qualitative volume and inradius inequalities with rigidity. https://arxiv.org/pdf/2303.02294v2
- Drach, Solanes and Tatarko, A reverse isoperimetric inequality in three-dimensional space forms. The lens is the unique fixed-area volume minimizer. https://doi.org/10.4171/RMI/1655
- Drach and Tatarko, Stability of reverse isoperimetric inequalities in the plane. The quantitative results concern dimension two. https://arxiv.org/abs/2410.06096
- Drach and Tatarko, A complete solution to the reverse isoperimetric problem for λ-convex bodies. Lemma 2.6, Theorem 3.2 and Section 3.2 support the manuscript’s attribution of the spherical distribution and truncated radial comparisons. https://arxiv.org/abs/2610.40291
- Drach and Tatarko, [Reverse isoperimetric problems under curvature constraints](https://arxiv.org/pdf/2303.02294v2), Theorems A and B. Establishes the qualitative volume and inradius inequalities with rigidity.
- Drach and Tatarko, [A complete solution to the reverse isoperimetric problem for λ-convex bodies](https://arxiv.org/pdf/2610.40291), Lemma 2.6, Theorem 3.2 and Section 3.2. Supplies the spherical and truncated radial comparisons acknowledged in the proof.
- Drach and Tatarko, [Stability of reverse isoperimetric inequalities in the plane](https://arxiv.org/abs/2410.06096). Establishes quantitative stability in dimension two.
- Drach, Solanes and Tatarko, [A reverse isoperimetric inequality in three-dimensional space forms](https://ems.press/journals/rmi/articles/14300012). Establishes qualitative minimization and uniqueness.

## 4. Reproducible Computational Verification
All verification scripts are bundled in `./verify/` and were executed by the host in isolation:

| Script | Command | Exit | Key Output |
|---|---|---:|---|
| `audit_a_check.py` | `python3 verify/audit_a_check.py` | `0` | `12 noncoplanar global gap checks and 4 oblique lens calibrations / a=0.06 fixed-area inradius and volume slopes [1.50019354 1.49972366] / a=` |
| `check_comparison.py` | `python3 verify/check_comparison.py` | `0` | `3 contacts D=0.03  gap=0.0001375503  bound=7.783523e-05 / 3 contacts D=0.40  gap=0.008525976  bound=0.004136586 / 3 contacts D=0.85  gap=0.0` |
| `check_main.py` | `python3 verify/check_main.py` | `0` | `Meridian samples 5436 active-center changes 54 / a    h        (a-A)/h^1.5    deficit/h^1.5    removed volume/h^2.5 / 0.20 1e-03       0.214` |

## 5. Manuscript Build & Cold Referee Summary
- **LaTeX Build**: `pdflatex + bibtex` passed (`main.pdf`: `297,928` bytes, `0` undefined citations, `0` undefined references, `0` severe overfull boxes).
- **Cold Referee (`gpt-6.2-astra`)**: **`ACCEPT`** — The proof establishes both stability inequalities with constants uniform on each compact interval I. The meridian estimate supplies the claimed power of 3/2, and the three-ball construction proves sharpness even after optimization over all Euclidean isometries. The passage to arbitrary intersections preserves the area constraint in the limit. The abstract and introduction accurately describe the results and use an appropriate scholarly tone.
- **Minor Items Flagged Before Journal Submission**:
  - The bibliography is internally consistent. I could not independently verify the external records. At sign-off, confirm the version-specific pointers to Theorems A and B in arXiv:2303.02294v2 and to Lemma 2.6 and Theorem 3.2 in arXiv:2610.40291. The manuscript proves the comparisons it uses.

## 6. 20-Minute Human Expert Reading Map
1. In Lemma 3.2, check the two truncation integrals. The normalized area loss is ℓ²/[2D(B+y²)], and the normalized volume loss is ℓ²/(8D). These identities give the positive global deficit bound used outside the local regime.
2. In Lemma 3.3, check the equality case of Lemma 3.1 along a convergent subsequence. Three distinct limiting directions give strict excess cap area for s close to 1. The two remaining directions must be antipodal, which forces D−A→0.
3. In Lemmas 4.1 and 4.2, trace the bound g_c ≥ −Mt² through the surface density difference. It limits the negative contribution to order t² while preserving the positive integral of g_{c,+} needed in Lemma 4.3.
4. In Lemma 4.3, check the hemisphere choice and the integration of the derivative bound. On each selected longitude, either the radial gap persists or its decrease forces an integral of g_{c,+} of order t. The longitude interval has length √(2t).
5. For sharpness in Theorem 1, check that restoring the area shifts A by order h^{3/2}, while the cut removes only O(h^{5/2}) volume. The three odd support values then give d_a(K_h) ≥ h/[2(1+√2)] for every placement of the comparison lens.

---
_AI Assistance Transparency: This manuscript and verification dossier were developed with OpenAI Codex (`gpt-6.3-astra` / `gpt-6.2-astra`) under an isolated dual-model cold-audit pipeline. All artifacts are published openly for independent community inspection._

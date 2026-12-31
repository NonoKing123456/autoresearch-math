# Verification & Adversarial Audit Dossier
## `fractional-perimeter-disk-quartic-deficit`

> **Verification Status**: Automated Dual-Model Cold Audit (`gpt-6.2-astra` + `gpt-6.3-astra`) + Host LaTeX Build + Cold Referee (`ACCEPT`) — **Pending Final Human Mathematician Sign-Off**.
> **Target Calibration**: **L4 (Duke Mathematical Journal)** · Backup: **L2 (Potential Analysis)** · Desk-Reject Risk: `HIGH`

---

## 1. Main Theorem & Scope Integrity
- **Scope Narrowed from Motivating Problem**: `NO`
- **Proved Theorem**: For every fixed 0<s<1, over all measurable planar sets of area π and finite perimeter, M_s(d)=s(s+2)d/3+K_s d²+o(d²), where K_s=s(s+2)(1−s)(288+34s²−5s³)/(144(4−s)(12−s)). The positive coefficient establishes failure of local minimality at the critical coupling, even among smooth strictly convex competitors.
- **Scope Audit Note**: The theorem answers the original problem in full, retaining every fixed 0<s<1 and all measurable finite-perimeter competitors of area π. The coefficient agrees exactly. The smooth strictly convex recovery family strengthens the critical-coupling conclusion. The additional rigidity statement is appropriately restricted to small centered graphs. No substantive proof gap emerged from this editorial review.

## 2. Adversarial Stress-Test Record (What Tried to Break This Proof)
### Caught & Resolved During Pipeline Review
- `2026-12-29T14:25:22Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T14:28:25Z` — `audit_b_done` flagged **`REVISE`** (next stage: `AUDIT`)
- `2026-12-29T14:29:13Z` — `audit_a_done` flagged **`REVISE`** (next stage: `PROVE`)
- `2026-12-29T14:35:10Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T14:38:51Z` — `audit_a_done` flagged **`REVISE`** (next stage: `PARKED`)
- `2026-12-31T06:34:16Z` — `prove` R2 returned **`PROVED`** -> `AUDIT`

### Independent Cold-Review Clearances
- **[Cold Audit A (gpt-6.2-astra, Adversarial + Code)] Verdict: PASS**: The expansion holds for every fixed 0<s<1. The graph calculation gives the stated K_s, and the smooth strictly convex family realizes every sufficiently small positive deficit. The unrestricted upper bound also closes: (22) charges the bad arcs to saved length and higher-mode coercivity, and (23) makes the fractional-perimeter error absorbable uniformly in the polygon. This uniformity justifies passage to arbitrary finite-perimeter sets. Since K_s>0, the critical energy decreases along the constructed family. The new verify/audit_a_check.py passed 54 exact rational quartic checks in conformal coordinates and 600 polygonal chord checks, including 318 with a reversed edge. Both existing verification scripts also passed.
- **[Cold Audit B (gpt-6.3-astra, Independent Math + Novelty)] Verdict: PASS**: The proof is rigorous and establishes the claimed expansion for arbitrary planar finite-perimeter competitors. Independent verification confirms the spectral recurrence, optimal fourth harmonic, quartic coefficient, and critical-coupling normalization. The chord-replacement argument successfully absorbs the fractional-perimeter errors through the saved length and higher-mode coercivity, with a uniform remainder sufficient for passage to general measurable sets. The smooth strictly convex construction proves failure of local minimality at equality. The literature search found no previous proof or routine corollary yielding this expansion.

## 3. Novelty Boundary & Prior-Work Comparison
Novelty appears genuine. [Mellet–Wu, Proposition 6.2 and Theorem 6.3](https://arxiv.org/pdf/2009.03794) leave local minimality at equality unresolved. [Frank–Ivanisvili](https://arxiv.org/abs/2609.14513) and [Lin et al.](https://arxiv.org/abs/2609.19052) optimize with area free. [Frank et al., Remark 2.10](https://arxiv.org/pdf/2612.22544) discuss global deficit constants. [Alberti et al.](https://arxiv.org/abs/2605.07543) establish near-spherical stability for two fractional orders. None supplies this sharp constrained quartic expansion. Six published benchmarks inform calibration. Duke's [Deng–Sun–Wei (2025)](https://doi.org/10.1215/00127094-2024-0026) obtains sharp multibubble stability, [Karpukhin–Stern (2024)](https://doi.org/10.1215/00127094-2023-0041) connects sharp spectral optimization with minimal-surface convergence, and [Nicola–Riccardi–Tilli (2026)](https://doi.org/10.1215/00127094-2025-0070) resolves an equality conjecture with quantitative stability. These have broader consequences than the present planar expansion. Potential Analysis provides closer benchmarks through [Amato et al. (2026)](https://link.springer.com/article/10.1007/s11118-026-10328-2) on constrained shape optimization and ball stability, [Cupini–Lanconelli (2025)](https://link.springer.com/article/10.1007/s11118-025-10200-9) on sharp sphere stability, and [Gimeno i Garcia–González-Ibáñez (2026)](https://link.springer.com/article/10.1007/s11118-025-10243-y) on geometric comparison inequalities. The unrestricted fourth-order upper bound makes this a strong specialist contribution, plausibly L3 in a suitable analysis journal. The supplied ladder ends mid-entry and leaves Duke as the only clearly relevant unsaturated option. Duke is therefore an ambitious primary with high rejection risk. Potential Analysis is a saturated-backup exception and a credible substantive fit, from a different publisher.

### Specific Prior Results Checked Against This Theorem
- Mellet and Wu, Theorem 2.4(ii), Proposition 6.2 and equation (6.9). Their normalization gives the stated threshold. Their local-minimality theorem leaves equality open. https://arxiv.org/pdf/2009.03794
- Frank and Ivanisvili, Theorem 1.1. The disk maximizes fractional perimeter at fixed planar perimeter with area free. https://arxiv.org/abs/2609.14513
- Frank et al., Theorem 1.2 and Remarks 2.2 and 2.10. Their global deficit comparison has a larger linear coefficient and leaves optimal global constants open. https://arxiv.org/pdf/2612.22544
- De Regibus, Grossi and Musso study bifurcation for liquid-drop interactions. https://arxiv.org/abs/2604.19170
- [Mellet and Wu, An isoperimetric problem with a competing nonlocal singular term](https://arxiv.org/pdf/2009.03794), Proposition 6.2 and Theorem 6.3. Establishes the second-variation threshold and leaves local minimality at equality unresolved.
- [Frank and Ivanisvili, Sharp comparison between the perimeter and its fractional analogue in two dimensions](https://arxiv.org/abs/2609.14513). Establishes maximization at fixed perimeter with unrestricted area.
- [Frank et al., A Sharp Fractional Perimeter Inequality and a Comparison of Isoperimetric Deficits](https://arxiv.org/pdf/2612.22544), Theorem 1.2 and Remarks 2.2 and 2.10. Establishes global deficit comparisons with a larger linear coefficient and discusses optimal global constants.
- [De Regibus, Grossi and Musso, Bifurcations in Isoperimetric Problems with Nonlocal Interactions](https://arxiv.org/abs/2604.19170). Studies related bifurcation phenomena for different nonlocal interactions.

## 4. Reproducible Computational Verification
All verification scripts are bundled in `./verify/` and were executed by the host in isolation:

| Script | Command | Exit | Key Output |
|---|---|---:|---|
| `audit_a_check.py` | `python3 verify/audit_a_check.py` | `0` | `54 exact conformal quartic checks passed / 600 polygonal chord checks passed, including 318 reversed edges` |
| `check_boundary.py` | `python3 verify/check_boundary.py` | `0` | `s=0.2, fourth=0.375212, third=0.00, predicted=0.01577223, measured=0.01577223 / s=0.2, fourth=0.750000, third=0.00, predicted=-0.03128889, m` |
| `check_main.py` | `python3 verify/check_main.py` | `0` | `Eigenvalue, ellipse, optimizer and K identities passed. / s=0.00001   beta=0.375000000   K=8.333319444e-07 / s=0.20000   beta=0.375211864   ` |

## 5. Manuscript Build & Cold Referee Summary
- **LaTeX Build**: `pdflatex + bibtex` passed (`main.pdf`: `305,457` bytes, `0` undefined citations, `0` undefined references, `0` severe overfull boxes).
- **Cold Referee (`gpt-6.2-astra`)**: **`ACCEPT`** — Theorem 1.1 proves the stated expansion for every fixed 0<s<1 over the full finite-perimeter class. The fourth-mode optimization gives the displayed positive coefficient K_s. The upper bound retains enough control of the higher Fourier modes to absorb the fractional-perimeter error from chord replacement, uniformly in the number of polygonal edges and components. The smooth strictly convex family realizes every sufficiently small prescribed deficit and proves Corollary 1.2. The abstract and introduction accurately describe the scope and use appropriate scholarly language.
- **Minor Items Flagged Before Journal Submission**:
  - The five 2026 preprint titles and arXiv identifiers are corroborated by external records. For final bibliographic sign-off, the precise theorem and remark numbers cited from Mellet–Wu and Frank et al. merit a check against the cited versions. The proof of Theorem 1.1 is self-contained.

## 6. 20-Minute Human Expert Reading Map
1. Lemmas 2.1 and 2.2. Check that translation of the disk fixes λ₁=s(2−s)/2 and that the decreasing ratios j_k/(2k+1) give an H¹ gap on every frequency k≥3.
2. Proposition 3.1. Track the factor ⟨cos²4θ⟩=1/2 when completing the square. The ellipse has fourth-mode amplitude 3t²/4, so its quartic coefficient gains g₄(β−3/4)²/2 upon optimization. This gives A=9K_s/16.
3. Lemmas 4.3 and 5.2. Check the cancellation of boundary flux on the retained parts of the curves. It yields the variation bound 2Rm, which combines with the O(m²) symmetric-difference estimate to give the O_s(m^{2−s}) fractional error.
4. Lemma 6.1. Follow the chord velocity in the frame about the new centroid. The variance identity controls tangent oscillation by the saved length σ, and the radial derivative contributes at most C_s(‖z‖²_H+dm). The relation d=o(η²) then permits absorption of dm.
5. Theorem 1.1 and Lemma 4.2. Check that the polygonal upper bound is uniform and continuous in the deficit. This permits passage to area-normalized polygons with D(E_n)→d and S(E_n)→S(E), closing the argument at the prescribed deficit.

---
_AI Assistance Transparency: This manuscript and verification dossier were developed with OpenAI Codex (`gpt-6.3-astra` / `gpt-6.2-astra`) under an isolated dual-model cold-audit pipeline. All artifacts are published openly for independent community inspection._

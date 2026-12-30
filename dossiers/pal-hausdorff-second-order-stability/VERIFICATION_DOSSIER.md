# Verification & Adversarial Audit Dossier
## `pal-hausdorff-second-order-stability`

> **Verification Status**: Automated Dual-Model Cold Audit (`gpt-6.2-astra` + `gpt-6.3-astra`) + Host LaTeX Build + Cold Referee (`MINOR_REVISION`) — **Pending Final Human Mathematician Sign-Off**.
> **Target Calibration**: **L3 (Discrete & Computational Geometry)** · Backup: **L2 (Proceedings of the American Mathematical Society)** · Desk-Reject Risk: `MEDIUM`

---

## 1. Main Theorem & Scope Integrity
- **Scope Narrowed from Motivating Problem**: `NO`
- **Proved Theorem**: For planar convex bodies of minimum width one, F(ε) = 2ε/(3√3) + 64ε²/(9√3) + o(ε²) as ε ↓ 0. Both coefficients are sharp, and every sufficiently small positive ε is feasible.
- **Scope Audit Note**: The stated theorem answers the original problem exactly, retaining all planar convex bodies, minimum width one, optimization over rigid motions, and the prescribed-distance constraint. It establishes both requested coefficients and adds small-distance feasibility. The distinction between local asymptotics and the optimal global stability constant is explicit and appropriate. The supplied proof excerpt ends during Lemma 2, and workspace policy prevented access to the complete file. This verdict assesses scope, apparent novelty and publication potential, without certifying the entire proof.

## 2. Adversarial Stress-Test Record (What Tried to Break This Proof)
### Caught & Resolved During Pipeline Review
- `2026-12-29T13:21:44Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T13:25:47Z` — `audit_a_done` flagged **`REVISE`** (next stage: `PROVE`)
- `2026-12-29T13:28:52Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`

### Independent Cold-Review Clearances
- **[Cold Audit A (gpt-6.2-astra, Adversarial + Code)] Verdict: PASS**: The proof establishes both sharp coefficients and feasibility for every sufficiently small positive ε. The cap estimate applies to every choice of deepest point, including a flat bottom. Taking the lower limit at fixed tilt before sending the tilt to one is valid. For the matching kites, inequalities (19)–(20) force every minimizing rotation to have angle O(t²), so optimizing over rigid motions preserves the quadratic coefficient. Continuity then realizes each prescribed distance without requiring monotonicity. The new verify/audit_a_check.py passed 24,321 exact cap configurations, including 1,457 positive-gain equality cases. Its high-precision kite calculation recovered the normalized coefficient 64/9. Both supplied verification scripts also passed when rerun.
- **[Cold Audit B (gpt-6.3-astra, Independent Math + Novelty)] Verdict: PASS**: The proof is rigorous and establishes both sharp coefficients and feasibility for every sufficiently small positive distance. The concentration argument, tilted-width cap estimate, second-order Hausdorff comparison, and optimization over rigid motions all check out. The sequential lower-bound argument correctly handles asymptotic uniformity and passage to the infimum. Independent literature searches found no prior proof or routine corollary yielding this expansion. The sharp local coefficient and quadratic correction constitute a substantial novel contribution.

## 3. Novelty Boundary & Prior-Work Comparison
Fresh literature searches found no prior determination of either sharp coefficient. [Lucardesi and Zucco (2025)](https://doi.org/10.1007/s12220-025-01931-7) establish the sharp linear exponent with a nonoptimal constant. [Fodor and Sagmeister (2026)](https://arxiv.org/abs/2606.02882) establish optimal stability orders for ball convex bodies. Neither supplies the proposed expansion. Five independently retrieved journal benchmarks support the calibration. In Discrete & Computational Geometry, [Stability of Simplex Slicing](https://doi.org/10.1007/s00454-025-00758-x) has substantially greater dimensional breadth, while the present theorem offers finer asymptotic precision. [A Stability Version of the Jones Opaque Set Inequality](https://doi.org/10.1007/s00454-026-00835-9) is a particularly close precedent for a focused planar stability result. [Averkov and Soprunov's Bézout-type inequality for zonoids](https://doi.org/10.1007/s00454-025-00745-2) offers broader methodological connections, whereas this manuscript determines genuinely new extremal quantities. In Proceedings of the American Mathematical Society, [Planar radial mean bodies are convex](https://doi.org/10.1090/proc/17444) demonstrates the viability of a self-contained planar convexity theorem, and [A note on the convex body isoperimetric conjecture in the plane](https://doi.org/10.1090/proc/16555) provides a close precedent for local extremal analysis. The sharp leading coefficient, quadratic correction and matching construction justify a realistic L3 submission. The restricted dimensional scope and uncertain applicability of the method elsewhere limit the case for L4. The AMS backup is appropriate if the manuscript fits its short-paper format.

### Specific Prior Results Checked Against This Theorem
- Lucardesi and Zucco, Three Quantitative Versions of the Pál Inequality, J. Geom. Anal. 35, article 102 (2025). Theorem 1.2 and Remark 1.4 give 1/(25√5) as a nonoptimal Hausdorff coefficient. Section 6 proves sharpness of the exponent. https://doi.org/10.1007/s12220-025-01931-7
- Fodor and Sagmeister, Optimal stability of Pál's isominwidth inequality for ball convex bodies in planes of constant curvature (2026). Theorem 1.2 and Section 5 establish the optimal Hausdorff stability order for r-ball convex bodies. https://arxiv.org/abs/2606.02882
- [Lucardesi and Zucco, Three Quantitative Versions of the Pál Inequality (2025)](https://doi.org/10.1007/s12220-025-01931-7). Theorem 1.2 and Remark 1.4 establish linear stability with an explicitly nonoptimal constant. Section 6 establishes exponent sharpness.
- [Fodor and Sagmeister, Optimal stability of Pál's isominwidth inequality for ball convex bodies in planes of constant curvature (2026)](https://arxiv.org/abs/2606.02882). Theorem 1.2 establishes optimal stability order without determining the claimed sharp coefficients.
- [Ftouhi, Lucardesi and Saracco, A reverse isoperimetric inequality for the Cheeger constant under width constraint](https://arxiv.org/abs/2504.18848). Theorem 3.4 concerns a different deficit and invokes the earlier quantitative Pál inequality.

## 4. Reproducible Computational Verification
All verification scripts are bundled in `./verify/` and were executed by the host in isolation:

| Script | Command | Exit | Key Output |
|---|---|---:|---|
| `audit_a_check.py` | `python3 verify/audit_a_check.py` | `0` | `24321 exact cap configurations passed; 1457 positive-gain equalities. / z=1e-02: aligned normalized coefficient 7.1332555068512483987686 / z` |
| `check_main.py` | `python3 verify/check_main.py` | `0` | `Normal cone projection checks passed. / 5000 caps passed, including flat bottoms and endpoint limits. /  t        (D-t/3)/t^2    (rho-t/2)/t` |

## 5. Manuscript Build & Cold Referee Summary
- **LaTeX Build**: `pdflatex + bibtex` passed (`main.pdf`: `252,522` bytes, `0` undefined citations, `0` undefined references, `0` severe overfull boxes).
- **Cold Referee (`gpt-6.2-astra`)**: **`MINOR_REVISION`** — The kite construction establishes feasibility at every sufficiently small positive distance. The concentration and tilted-width estimates support the sharp lower bound. The supplied text ends mid-sentence in Lemma 6, and I could not inspect the compiled ending. I independently checked that the stated estimates close the proof of Theorem 1. The requested revision is to supply the complete review copy. The abstract and introduction describe the result accurately, and the AI disclosure explicitly credits assistance with both proof development and drafting.
- **Minor Items Flagged Before Journal Submission**:
  - Supply the remainder of Lemma 6 and the closing proof of Theorem 1 for sign-off. The decisive reverse-inclusion calculation is that the segment from the deepest point to the base endpoint of sign σ has depth t(x−a−σh)/(x(1−σp)) at the corresponding comparison vertex. Since x−a=at/3+o(t), h=o(t), and p=o(1), this depth is t²/3+o(t²), as required.
  - Move the Fodor–Sagmeister preprint into refs.bib for consistency. The Pál and Lucardesi–Zucco citations have matching bibliography entries. I could not independently verify the preprint identifier and theorem attribution.

## 6. 20-Minute Human Expert Reading Map
1. Proposition 2. Check the optimization over rigid motions. The bottom-vertex inequality first gives d′≥t/2−O(t²). Substitution into the two base-corner inequalities then forces θ=O(t²), making H sin θ negligible at quadratic order.
2. Lemma 3. Check equality in the support-function estimate for each sign of the support error. Every positive B_i requires the same limiting direction to lie in {n_i,−n_i}. These pairs are disjoint, forcing exactly one cap depth to be asymptotic to 2ε.
3. Lemma 4. Check that the determinant places each added triangle outside the original cap triangle and that their interiors are disjoint. The order of the argument matters. Using r=1/3 first proves p=o(1), which then permits every fixed r<1 in the estimate for s+e.
4. Lemma 6. Check both Hausdorff inclusions. The two outer-polygon vertices at height −t project inside the comparison base. In the reverse direction, the depth t²/3+o(t²) at each comparison base vertex gives distance at most d−t²/3+o(t²)=R+o(t²).
5. Corollary 5 and Theorem 1. Along a sequence within o(ε²) of the infimum, the kite upper bound permits application of Lemma 3. Subtracting two thirds of the Lemma 6 distance bound from the Corollary 5 area bound gives D−2ε/3≥(16/9)t²+o(t²). Using t∼2ε and dividing by √3 gives the claimed quadratic coefficient.

---
_AI Assistance Transparency: This manuscript and verification dossier were developed with OpenAI Codex (`gpt-6.3-astra` / `gpt-6.2-astra`) under an isolated dual-model cold-audit pipeline. All artifacts are published openly for independent community inspection._

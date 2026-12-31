# Verification & Adversarial Audit Dossier
## `equilateral-polygon-diameter-saturation`

> **Verification Status**: Automated Dual-Model Cold Audit (`gpt-6.2-astra` + `gpt-6.3-astra`) + Host LaTeX Build + Cold Referee (`MINOR_REVISION`) — **Pending Final Human Mathematician Sign-Off**.
> **Target Calibration**: **L4 (Journal of the European Mathematical Society)** · Backup: **L4 (Duke Mathematical Journal)** · Desk-Reject Risk: `HIGH`

---

## 1. Main Theorem & Scope Integrity
- **Scope Narrowed from Motivating Problem**: `NO`
- **Proved Theorem**: For all sufficiently large dyadic n, there is an absolute constant C such that 0 ≤ E_n−D_n ≤ C n³(U_n−E_n)². Moreover, U_n−E_n > 0 and (U_n−D_n)/(U_n−E_n) → 1 as n → ∞ through powers of two.
- **Scope Audit Note**: Both original claims are proved with the requested quantifiers and absolute constant. The manuscript additionally establishes two-sided bounds involving η_n and a local replacement theorem for all sufficiently large integers. It correctly avoids claiming exact equality of the suprema or classification of maximizers.

## 2. Adversarial Stress-Test Record (What Tried to Break This Proof)
### Caught & Resolved During Pipeline Review
- `2026-12-29T13:56:04Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T13:59:38Z` — `audit_a_done` flagged **`REVISE`** (next stage: `PROVE`)
- `2026-12-29T14:02:31Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T14:05:45Z` — `audit_a_done` flagged **`REVISE`** (next stage: `AUDIT`)
- `2026-12-31T06:21:14Z` — `prove` R2 returned **`PROVED`** -> `AUDIT`

### Independent Cold-Review Clearances
- **[Cold Audit A (gpt-6.2-astra, Adversarial + Code)] Verdict: PASS**: The quadratic bound and ratio limit follow. Lemma 3 gives the uniform inradius 1/(2n). In Lemma 4, increasing the allowed radial mass by 10Mn²t² absorbs the full closure error of 5Mnt², while the lift uses at most two nonzero coordinates. Reconstruction therefore gives at least n−2 distinct diameter pairs. The perimeter cost is O(nt²), and t ≤ CnΔ gives the claimed O(n³Δ²). The dyadic sign product gives n³(U_n−E_n) → 0, and irreducibility gives strict positivity. The passage to the supremum takes the polygon limit at fixed n before the dyadic limit. Both verification scripts passed. The new independent test in verify/audit_a_check.py checked 48 directly constructed equilateral polygons at n = 64, 128, 256 and verified the replacement perimeters and diameter pairs from vertex coordinates.
- **[Cold Audit B (gpt-6.3-astra, Independent Math + Novelty)] Verdict: PASS**: The proof is rigorous and establishes both requested conclusions. The localization, uniform Taylor estimates, derivative convex-hull bound, sparse fixed-point construction, and reconstruction are valid. The constants remain uniform in n and the sign choices. The dyadic construction supplies the required starting deficit, and irreducibility ensures positivity. Passage to the suprema requires no attainment assumption. The literature search found related techniques and fixed-order results, but no previous proof or routine implication of the uniform quadratic replacement estimate.

## 3. Novelty Boundary & Prior-Work Comparison
Fresh searches found no prior proof of the quadratic replacement theorem. [Bingane–Audet](https://arxiv.org/abs/2105.10618) obtained an O(n⁻⁴) equilateral deficit. [Mulansky–Potschka](https://link.springer.com/article/10.1007/s10107-025-02244-x) developed the zonogon formulation for unrestricted polygons. [Guo–Luo](https://arxiv.org/abs/2608.08001) established unrestricted finite-order results. [Ayala Hoffmann–Ayala Coppola](https://arxiv.org/abs/2611.23066) certified individual local maxima, while [Eriksson](https://airr.science/papers/ARR-2026-4PJX52SSBK9X8B5N/) reports radial concentration at n=32. The uniform equilateral replacement argument appears genuinely new. Five independently retrieved journal benchmarks establish a substantially higher general-interest threshold. [Sharp quantitative stability of the planar Brunn–Minkowski inequality](https://ems.press/content/serial-article-files/42575?nt=1) (JEMS, 2024) establishes broader geometric stability. [Milman](https://ems.press/journals/jems/articles/12753574) (JEMS, 2025) resolves an isomorphic log-Minkowski problem. [Adamczak et al.](https://ems.press/journals/jems/articles/14298440) (JEMS, 2024 online) unify families of isoperimetric inequalities. [Guang–Li–Wang](https://ems.press/journals/jems/articles/14299304) (JEMS, 2026) resolve supercritical Minkowski existence. [Pohoata–Zakharov](https://doi.org/10.1215/00127094-2024-0034) (Duke, 2025) establish subexponential Erdős–Szekeres bounds in every dimension at least three. This manuscript has an elegant, substantial specialist contribution, realistically L2 with an arguable specialist L3 ceiling. The supplied ladder is truncated and excludes the suitable specialist journals. Both named venues are consequently stretch candidates from distinct publishers, with no realistic unsaturated alternative identifiable in the visible ladder. The mathematical PASS does not imply L4 competitiveness.

### Specific Prior Results Checked Against This Theorem
- Mulansky and Potschka study the zonogon formulation and the signed-root minimum. https://arxiv.org/abs/2404.01841
- Xue, Lian, Wang and Zhang, Theorem 1.1, give a superpolynomial dyadic perimeter bound for unrestricted small polygons. https://arxiv.org/abs/2108.13284
- Guo and Luo, Lemma 3.2, preserve signed closure under vertex perturbations that can change edge lengths. Their global results cover the unrestricted orders 16, 32 and 64. https://arxiv.org/abs/2608.08001
- Bingane and Audet, Theorem 1, construct dyadic equilateral polygons with deficit π⁴/n⁴ + O(n⁻⁵). https://arxiv.org/abs/2105.10618
- Ayala Hoffmann and Ayala Coppola certify strict local maximality for five specified equilateral polygons. https://arxiv.org/abs/2611.23066
- Wang proves uniqueness for the equilateral order 16 using radial deficits and signed closure. https://github.com/Wangzhonghan311/reinhardt16/blob/5843daf6edfa39c8b808efa573f400c3ae302eb5/REPORT.md
- Eriksson’s working paper reports a unique equilateral order-32 maximizer with exactly one interior antipodal pair in its difference polygon. https://airr.science/papers/ARR-2026-4PJX52SSBK9X8B5N/
- [Mulansky and Potschka, A zonogon approach for computing small convex polygons of maximum perimeter](https://link.springer.com/article/10.1007/s10107-025-02244-x) develops the zonogon and sign-code framework.
- [Xue et al., A note on the maximal perimeter and maximal width of a convex small polygon](https://arxiv.org/abs/2108.13284) establishes strong unrestricted constructions.
- [Bingane and Audet, Tight bounds on the maximal perimeter of convex equilateral small polygons](https://arxiv.org/abs/2105.10618) provides the earlier equilateral construction with deficit O(n⁻⁴).
- [Guo and Luo, Reinhardt's Maximum-Perimeter Polygon Problem for n=16, 32, and 64](https://arxiv.org/pdf/2608.08001) proves unrestricted saturation using perturbations that need not preserve equal edge lengths.
- [Ayala Hoffmann and Ayala Coppola, First Order Geometry of Equilateral Small Polygons](https://arxiv.org/abs/2611.23066) establishes sufficient conditions for strict local maximality and verifies individual examples.
- [Wang, The maximum perimeter of a convex equilateral 16-gon of diameter at most one](https://github.com/Wangzhonghan311/reinhardt16/blob/5843daf6edfa39c8b808efa573f400c3ae302eb5/REPORT.md) uses radial displacement and signed closure for order 16.
- [Eriksson, The minimum diameter of a convex equilateral 32-gon](https://airr.science/papers/ARR-2026-4PJX52SSBK9X8B5N/) reports single-pair radial deficit concentration for order 32 in a working paper.

## 4. Reproducible Computational Verification
All verification scripts are bundled in `./verify/` and were executed by the host in isolation:

| Script | Command | Exit | Key Output |
|---|---|---:|---|
| `audit_a_check.py` | `python3 verify/audit_a_check.py` | `0` | `Zero-mass closures and all diameter pairs verified for n=9,12,18. / n=64  boundary samples=172  winding=1  min outward projection=7.862e-06 ` |
| `check_main.py` | `python3 verify/check_main.py` | `0` | `n=  8  qualifying sign classes=    8  min n*inradius=10.5074 / n= 10  qualifying sign classes=   22  min n*inradius=15.3477 / n= 12  qualify` |

## 5. Manuscript Build & Cold Referee Summary
- **LaTeX Build**: `pdflatex + bibtex` passed (`main.pdf`: `288,880` bytes, `0` undefined citations, `0` undefined references, `0` severe overfull boxes).
- **Cold Referee (`gpt-6.2-astra`)**: **`MINOR_REVISION`** — The proofs establish the quadratic bound and the dyadic limit. The decisive estimate is that exact signed closure costs only O(n²t²) in additional radial displacement. This gives O(nt²) in perimeter loss, and localization gives t = O(nΔ). The passage to the two suprema is valid without assuming attainment. The introduction uses an appropriate scholarly tone. One phrase in the abstract needs a scope clarification.
- **Minor Items Flagged Before Journal Submission**:
  - In the abstract, replace “a polygon with deficit” with “a convex equilateral n-gon of diameter one with deficit.” Theorem 1.2 uses equilaterality of the input when it identifies a common chord length in the difference polygon.
  - The bibliography distinguishes published articles, preprints, a project report, and a working paper. I could not independently verify the external citation records. At sign-off, check the exact theorem attributions in the 2026 sources, particularly the uniqueness statements attributed to Wang and Eriksson.

## 6. 20-Minute Human Expert Reading Map
1. Lemma 2.1. A padded zero or a turn at most θ/2 contributes at least cθ³ to the tangent-line error. Excluding both gives all 2n edges and makes the radial term control t by CnΔ.
2. Lemma 3.1. Check the total variation estimate for qʲpⱼ. Taking successive differences keeps the cumulative angle error at O(ns²), uniformly over the signs. Proposition 3.2 then recovers exactly n−r diameter pairs from a displacement supported on r coordinates.
3. Lemma 4.1. Rotating one edge and adding the uniform contraction gives v ≥ 0 with ‖v‖₁ ≤ na and projection of Av at least a/2 in the prescribed direction. Normalization gives the disk radius 1/(2n).
4. Lemma 5.1 and Theorem 1.2. The affine lifts agree on shared radii and use at most two coordinates. The identity (T−t)/(2n) = 5Mnt² absorbs both closure errors, so Brouwer’s theorem gives exact closure within the claimed perimeter budget.
5. Lemma 6.1 and Theorem 1.1. The binary product puts the dyadic supremum within the range of Theorem 1.2. Take the maximizing-sequence limit at fixed n. The lower bound cηₙ/n² and dyadic irreducibility then justify division by Uₙ−Eₙ.

---
_AI Assistance Transparency: This manuscript and verification dossier were developed with OpenAI Codex (`gpt-6.3-astra` / `gpt-6.2-astra`) under an isolated dual-model cold-audit pipeline. All artifacts are published openly for independent community inspection._

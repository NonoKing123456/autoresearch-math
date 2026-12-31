# Verification & Adversarial Audit Dossier
## `pentagon-self-chebyshev-perimeter`

> **Verification Status**: Automated Dual-Model Cold Audit (`gpt-6.2-astra` + `gpt-6.3-astra`) + Host LaTeX Build + Cold Referee (`ACCEPT`) — **Pending Final Human Mathematician Sign-Off**.
> **Target Calibration**: **L3 (Discrete & Computational Geometry)** · Backup: **L2 (Proceedings of the American Mathematical Society)** · Desk-Reject Risk: `MEDIUM`

---

## 1. Main Theorem & Scope Integrity
- **Scope Narrowed from Motivating Problem**: `NO`
- **Proved Theorem**: Every convex Euclidean pentagon satisfies L(P) ≥ 10 tan(π/10) δ(P), with equality exactly for regular pentagons. Moreover, w(P) < δ(P) implies L(P) > 13δ(P)/4, so the restricted infimum is at least 13/4 > 10 tan(π/10).
- **Scope Audit Note**: Both original assertions are established in full. The explicit bound 13/4 strengthens the requested qualitative separation. The manuscript correctly distinguishes the strict pointwise inequality from the non-strict lower bound on the restricted infimum. It makes no claim that 13/4 is optimal. An independent implementation of the supplied pseudocode reproduced all 363,234 visits, both depth profiles, every test count and both root volumes. Workspace restrictions prevented direct inspection of the supplied Python files.

## 2. Adversarial Stress-Test Record (What Tried to Break This Proof)
### Caught & Resolved During Pipeline Review
- `2026-12-29T16:26:12Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T16:33:15Z` — `audit_a_done` flagged **`REVISE`** (next stage: `PROVE`)
- `2026-12-29T16:39:10Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T16:58:54Z` — `audit_a_done` flagged **`REVISE`** (next stage: `PARKED`)
- `2026-12-31T07:32:39Z` — `prove` R2 returned **`PROVED`** -> `AUDIT`

### Independent Cold-Review Clearances
- **[Cold Audit A (gpt-6.2-astra, Adversarial + Code)] Verdict: PASS**: The proof establishes both claims, including the equality classification. The decisive implication is that every pentagon with L ≤ 13δ/4 has w = δ. Both diameter normalizations cover their subdivision boundaries, and the corner checker verified all 181,618 leaves of the main computation. All three scripts passed on rerun and reproduced the reported counts. I added an independent exact disk-intersection test to verify/audit_a_check.py. It passed 443 cases, including 381 with w < δ, repeated vertices, and a three-way farthest-vertex tie tested on both sides of the width transition. The strict pointwise bound gives the claimed infimum bound of at least 13/4, which strictly exceeds 10 tan(π/10).
- **[Cold Audit B (gpt-6.3-astra, Independent Math + Novelty)] Verdict: PASS**: The proof is rigorous. The supporting-line argument, difference-polygon inequality, equality characterization, normalization, and four certification tests are valid. An independent exact-integer implementation reproduced all reported Section 4 counts, split-depth distributions, maximum depths, and full box volumes. The strict quantitative bound follows correctly. Live literature searches found the known width inequality and the odd-polygon conjecture, but no previous proof of the pentagonal result or its quantitative strengthening. Lemma 4 supplies a substantive new contribution.

## 3. Novelty Boundary & Prior-Work Comparison
Fresh literature searches found no prior proof of either assertion. [Nikitenko and Nikonorov](https://arxiv.org/pdf/2301.03218#page=39) solve the quadrilateral problem and explicitly conjecture regularity for odd n. [Audet, Hansen and Messine](https://doi.org/10.1007/s00454-008-9103-9) establish the width inequality, which leaves the essential w<δ case unresolved. The new contribution is substantial but specialized. Five recent benchmarks support calibration. (1) [Kobos and Varivoda, DCG 2025](https://doi.org/10.1007/s00454-024-00641-1) resolve two low-dimensional Banach–Mazur conjectures and obtain additional planar results, exceeding this manuscript in breadth. (2) [Lavollée and Swanepoel, DCG](https://doi.org/10.1007/s00454-023-00530-z) settle the matchstick graph conjecture for every n using a geometric inequality, a substantially broader achievement. (3) [Packing Disks into Disks with Optimal Worst-Case Density, DCG 2023](https://doi.org/10.1007/s00454-022-00422-8) provides a relevant precedent for computer-assisted geometric inequalities, with greater algorithmic reach. (4) [Wang and Wang, PAMS 2024](https://doi.org/10.1090/proc/16555) establish two special cases of a planar isoperimetric conjecture, comparable in editorial scope. (5) [Pan, Yao and Zhang, PAMS 2026](https://doi.org/10.1090/proc/17686) establish sharp Reuleaux-polygon extremal results across a family of side counts, broader than the pentagonal theorem. Overall, solid L2 quality with a defensible L3 specialist submission. Springer and AMS are different publishers. Both recommendations are saturation exceptions because the only unsaturated L1–L4 journals on the supplied ladder are Journal of the ACM and Theory of Computing, neither a credible subject fit.

### Specific Prior Results Checked Against This Theorem
- Nikitenko and Nikonorov, Theorem 1 and §9. Theorem 1 solves the quadrilateral case. Section 9 reports regularity for odd-sided minimizers as a conjecture. https://arxiv.org/pdf/2301.03218#page=39
- Audet, Hansen and Messine, Theorem 1. Its unit-perimeter width bound gives exactly Lemma 3 for five sides. https://doi.org/10.1007/s00454-008-9103-9
- Hare and Mossinghoff, pp. 1–2. Their account of Reinhardt polygons confirms the width extremal result and uniqueness for a prime number of sides. https://arxiv.org/pdf/1203.4107#page=2
- [Nikitenko and Nikonorov, The extreme polygons for the self Chebyshev radius of the boundary, §9](https://arxiv.org/pdf/2301.03218#page=39) establishes the quadrilateral result and records the odd-polygon conjecture.
- [Audet, Hansen and Messine, Isoperimetric Polygons of Maximum Width, Theorem 1 (2009)](https://doi.org/10.1007/s00454-008-9103-9) establishes the width inequality used in Lemma 3.
- [Hare and Mossinghoff, Sporadic Reinhardt Polygons, pp. 1–2](https://arxiv.org/pdf/1203.4107#page=2) discusses the classical width optimization and uniqueness for prime numbers of sides.

## 4. Reproducible Computational Verification
All verification scripts are bundled in `./verify/` and were executed by the host in isolation:

| Script | Command | Exit | Key Output |
|---|---|---:|---|
| `audit_a_check.py` | `python3 verify/audit_a_check.py` | `0` | `disk oracle cases=443 strict_width=381 / lattice pentagons=2556 redundant=1708 strict_width=2036 cutoff bracket=[1000611313546/1000000000000` |
| `check_corners.py` | `python3 verify/check_corners.py` | `0` | `corner audit passed 1 [5783, 1596, 5, 4183, 0] volume 1152921504606846976 depth 23 / corner audit passed 2 [175833, 26034, 2, 137893, 11905]` |
| `check_main.py` | `python3 verify/check_main.py` | `0` | `d = 1 counts = [5783, 1596, 5, 4183, 0] visited = 11567 / splits by depth = [1, 2, 4, 8, 16, 32, 64, 112, 189, 299, 404, 537, 439, 563, 662,` |

## 5. Manuscript Build & Cold Referee Summary
- **LaTeX Build**: `pdflatex + bibtex` passed (`main.pdf`: `253,192` bytes, `0` undefined citations, `0` undefined references, `0` severe overfull boxes).
- **Cold Referee (`gpt-6.2-astra`)**: **`ACCEPT`** — Theorem 1 proves both requested claims, including the regular-pentagon equality case. I independently reimplemented the two subdivisions from the manuscript and reproduced every leaf count and maximum depth in Tables 1 and 2, as well as every reported split count by depth for Lemma 5. I verified the computations from the printed specifications without running the accompanying Python files. The abstract and introduction accurately describe the scope and the computer-assisted step. I found no mathematical, citation, or scholarly-tone issue requiring revision.

## 6. 20-Minute Human Expert Reading Map
1. Lemmas 2 and 3. Check the case where the perpendicular foot lies outside the side segment. Nearest-point projection gives R(q) ≥ δ there. The side half-planes of P−P then convert the five normal-width bounds into w ≥ δ.
2. Proposition 4. Trace equality through the perimeter bound to a regular difference decagon. Its ten distinct side normals force equal edge lengths in P. A mixed sign choice among the five alternate edge directions would give a zero sum of one or two nonopposite unit vectors, which is impossible.
3. Lemma 5, Test 3. Check that the same side parameter t works throughout a box and for all five vertices. The expansion combines the linear error terms before bounding them by J, and B₀ > 0 justifies passing from the squared inequality to WR(q) < F(p).
4. Lemma 5, Test 4 and exhaustion. Check that Dᵢ > 0 and the strict product inequalities force each required Dℓ > 0 before multiplying lower bounds. The two diameter placements cover all pentagons, and the closed children retain points on every splitting plane.
5. Theorem 1. Check that a side midpoint realizes δ = ρ + a for a regular pentagon. For the restricted class, the contrapositive of Lemmas 3 and 5 gives the strict pointwise bound L/δ > 13/4 and hence the stated infimum bound ≥ 13/4.

---
_AI Assistance Transparency: This manuscript and verification dossier were developed with OpenAI Codex (`gpt-6.3-astra` / `gpt-6.2-astra`) under an isolated dual-model cold-audit pipeline. All artifacts are published openly for independent community inspection._

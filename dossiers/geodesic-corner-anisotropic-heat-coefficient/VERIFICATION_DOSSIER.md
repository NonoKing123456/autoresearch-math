# Verification & Adversarial Audit Dossier
## `geodesic-corner-anisotropic-heat-coefficient`

> **Verification Status**: Automated Dual-Model Cold Audit (`gpt-6.2-astra` + `gpt-6.3-astra`) + Host LaTeX Build + Cold Referee (`ACCEPT`) — **Pending Final Human Mathematician Sign-Off**.
> **Target Calibration**: **L2 (Journal of Spectral Theory)** · Backup: **L2 (Potential Analysis)** · Desk-Reject Risk: `MEDIUM`

---

## 1. Main Theorem & Scope Integrity
- **Scope Narrowed from Motivating Problem**: `NO`
- **Proved Theorem**: For every admissible angle, the geodesic polar finite part is c₂(p)=A(α)K(p)²−B(α)ΔK(p)+C(α)H₀(b,b), with A and B exactly as predicted and C(α)=sin(α)(2q⁶+21q⁴+985)/(30240π). Thus C is positive for convex angles and negative for reentrant angles. The normal-coordinate subtraction satisfies C−C_normal=57 sin(α)/(1680π).
- **Scope Audit Note**: The theorem answers the original problem in full, including reentrant angles, both exceptional right-angle cases, the predicted A and B, and an explicit nonzero C. The additional normal-coordinate conversion is substantive. Fresh searches found no prior publication establishing the full result. [Schueth (2019), Theorem 5.3 and Conjecture 5.5](https://www.numdam.org/article/AIF_2019__69_7_2827_0.pdf) establishes the symmetric special case and conjectures the isotropic extension. The manuscript resolves that conjecture within the requested angle range and goes beyond isotropy. It should avoid claiming resolution at the excluded slit angle 2π. [Nursultanov–Rowlett–Sher](https://link.springer.com/article/10.1007/s40316-024-00237-4) establish a general expansion with explicit coefficients through order zero. [Looi–Sher](https://arxiv.org/pdf/2512.04422) compute the planar curved-corner contribution at order t^(1/2). Neither supplies this fourth-order curvature invariant. This is an editorial assessment, not a complete independent proof certification.

## 2. Adversarial Stress-Test Record (What Tried to Break This Proof)
### Caught & Resolved During Pipeline Review
- `2026-12-29T15:03:14Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T15:05:55Z` — `audit_b_done` flagged **`REVISE`** (next stage: `AUDIT`)
- `2026-12-29T15:08:06Z` — `audit_a_done` flagged **`REVISE`** (next stage: `PROVE`)
- `2026-12-29T15:14:16Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T15:16:36Z` — `audit_b_done` flagged **`REVISE`** (next stage: `AUDIT`)
- `2026-12-31T07:02:18Z` — `prove` R2 returned **`PROVED`** -> `AUDIT`

### Independent Cold-Review Clearances
- **[Cold Audit A (gpt-6.2-astra, Adversarial + Code)] Verdict: PASS**: The proof establishes the predicted A and B and gives C(α) = sin(α)(2q⁶ + 21q⁴ + 985)/(30240π). Thus C is strictly positive for convex angles and strictly negative for reentrant angles. The scaling estimates justify differentiating the heat expansion and taking the shrinking-radius constant term afterward. Continuity at π/2 and 3π/2 follows by varying the angle with a fixed smooth metric. The endpoint calculation gives C − C_normal = 19 sin(α)/(560π). All three verification scripts passed. The new independent test in verify/audit_a_check.py computed the localized polar variation directly from reflected heat kernels at α = π/k for k = 3 through 17, with maximum relative error 5.00 × 10⁻¹⁵.
- **[Cold Audit B (gpt-6.3-astra, Independent Math + Novelty)] Verdict: PASS**: The proof establishes the claimed formula for every admissible angle. I verified the fourth-order invariant classification, conformal variation, sector transform including its logarithmic contribution, boundary moments, endpoint correction, and spherical-lune calculation. The scaling argument supplies the necessary differentiated remainder estimates, excludes logarithms through order t², and justifies continuity at the exceptional angles. Independent image-method checks for q=3 through 9 agree with the claimed sector moment. The literature search found no prior proof of the general anisotropic coefficient or the conversion between subtraction conventions. Both constitute nontrivial contributions.

## 3. Novelty Boundary & Prior-Work Comparison
The empty supplied benchmark list was supplemented by independent searches. Five recent published comparisons support L2. [Quan (2025)](https://ems.press/journals/jst/articles/14298753) develops a substantially broader wave-kernel construction and trace expansion. [Derkach–Sobolev (2026)](https://ems.press/journals/jst/articles/14300229) obtains sharp polygonal and sector spectral asymptotics with more widely applicable operator estimates. [Filonov–Levitin–Polterovich–Sher (2024)](https://ems.press/content/serial-article-files/47825) resolves a focused magnetic spectral conjecture, comparable in specificity and significance. [Hatcher (2025)](https://ems.press/journals/jst/articles/14299049) establishes a focused mixed-boundary theorem with explicit estimates, comparable in editorial scope. [Beceanu et al. (2026)](https://link.springer.com/article/10.1007/s11118-026-10283-y) develops conformal spectral perturbation and approximation machinery with broader computational applications. The closest older backup-venue precedent is [van den Berg–Gilkey–Gittins (2020)](https://link.springer.com/article/10.1007/s11118-019-09797-5), which calculates polygonal heat-content asymptotics. The manuscript's strongest selling points are the conjectural isotropic extension, explicit anisotropy and convention-dependent endpoint correction. Its principal limitation is that it computes one coefficient for one boundary condition without a further inverse-spectral application. A credible specialist L2 contribution, with insufficient breadth for L4. Both recommendations are saturation exceptions because the supplied frozen ladder contains no realistic unsaturated pair in this subject. Their publishers are distinct, EMS Press and Springer Nature.

### Specific Prior Results Checked Against This Theorem
- D. Schueth, Theorem 5.3, Remark 5.4(ii), and Conjecture 5.5. The theorem treats angles π/k under local dihedral symmetry. The conjecture assumes an isotropic curvature Hessian, so it leaves C undetermined. https://doi.org/10.5802/aif.3338
- E. Uçar, Corollary 3.37, equations (3.111)–(3.114). The order-two specialization gives the stated A for arbitrary angles in constant curvature. https://arxiv.org/pdf/1711.03405#page=99
- S. Watson, The trace function expansion for spherical polygons, New Zealand Journal of Mathematics 34 (2005), 81–95. This establishes the spherical case. https://zbmath.org/2190701
- [Schueth, On the corner contributions to the heat coefficients of geodesic polygons (2019), Theorem 5.3 and Conjecture 5.5](https://www.numdam.org/article/AIF_2019__69_7_2827_0.pdf) proves the symmetric special case and conjectures the isotropic extension.
- [Uçar, Spectral invariants for polygons and orbisurfaces, Corollary 3.37](https://arxiv.org/pdf/1711.03405#page=99) establishes the constant-curvature coefficients.
- [Nursultanov, Rowlett and Sher, The heat kernel on curvilinear polygonal domains in surfaces, Theorem 1.2](https://arxiv.org/abs/1905.00259) establishes the general expansion and computes its initial coefficients.
- [Looi and Sher, The heat trace for domains with curved corners (2026 revision)](https://arxiv.org/abs/2512.04422) computes the planar corner-curvature interaction at order t^{1/2}. Its scope differs from the present fourth-order curvature calculation.

## 4. Reproducible Computational Verification
All verification scripts are bundled in `./verify/` and were executed by the host in isolation:

| Script | Command | Exit | Key Output |
|---|---|---:|---|
| `audit_a_check.py` | `python3 verify/audit_a_check.py` | `0` | `PASS: 9 rational lune checks and 32 radial image checks. / PASS: right-angle polar variation gives 4*pi*(-6)*C = -23/20. / PASS: right-angle` |
| `check_main.py` | `python3 verify/check_main.py` | `0` | `PASS: exact lune, logarithmic moments and both smooth subtractions. / q = 0.61 anisotropic scaled moment error = 6.702E-15 / q = 0.7 anisotr` |
| `check_revision.py` | `python3 verify/check_revision.py` | `0` | `PASS: Ucar (3.114) at order two gives all three coefficients of A. / PASS: 7 sharp and smooth complements, C difference = 19/560 sin(alpha)/` |

## 5. Manuscript Build & Cold Referee Summary
- **LaTeX Build**: `pdflatex + bibtex` passed (`main.pdf`: `349,323` bytes, `0` undefined citations, `0` undefined references, `0` severe overfull boxes).
- **Cold Referee (`gpt-6.2-astra`)**: **`ACCEPT`** — The manuscript is ready for human author review. The calculation gives the predicted A and B and the stated anisotropic multiplier C. The endpoint calculation accounts for the difference between the polar and normal conventions, including its sign. The continuity argument covers both angles where the conformal test is singular. The claim concerning Schueth’s conjecture is appropriately limited to ordinary sector corners. The abstract and introduction use scholarly language, and the citations are consistent with their stated roles on review of the supplied text and bibliography.
- **Minor Items Flagged Before Journal Submission**:
  - At the first use of S_g with a disk indicator in Lemma 2.1, a forward reference to Section 7.2 would help readers locate the distributional interpretation of the normal derivatives at the circle–side intersection.

## 6. 20-Minute Human Expert Reading Map
1. Lemma 2.1. In Section 8.1, check that the fifth h-derivative acquires the factor 2⁻⁵ at each doubling, while the normalized differences for k ≤ 4 are geometrically summable. This places the possible logarithm in the remainder beyond t².
2. Proposition 2.2 and Theorem 1.2. The Jacobi expansion and bisector reflection leave exactly three weight-four invariants. In the lune calculation, the area subtraction leaves two equal pole contributions, so the trace difference gives 2A.
3. Proposition 5.1. After division by sinh(u), the logarithmic multiplier in F₁ − F₂/4 is −z/q. Its product with the −z/12 term of log(u) contributes +1/(3q) after applying 2∂²_z. This finite term enters the anisotropic moment.
4. Theorem 1.2. In Sections 6.3–6.5, track the perpendicular-foot correction −P″/20 and the radial transition contribution 16aᵢ/35 per ray. Using Σaᵢ = 8 sin(α) and the Hessian variation −24 gives C − C_normal = 57 sin(α)/(1680π).

---
_AI Assistance Transparency: This manuscript and verification dossier were developed with OpenAI Codex (`gpt-6.3-astra` / `gpt-6.2-astra`) under an isolated dual-model cold-audit pipeline. All artifacts are published openly for independent community inspection._

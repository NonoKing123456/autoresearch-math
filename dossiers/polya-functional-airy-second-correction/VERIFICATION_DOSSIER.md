# Verification & Adversarial Audit Dossier
## `polya-functional-airy-second-correction`

> **Verification Status**: Automated Dual-Model Cold Audit (`gpt-6.2-astra` + `gpt-6.3-astra`) + Host LaTeX Build + Cold Referee (`ACCEPT`) — **Pending Final Human Mathematician Sign-Off**.
> **Target Calibration**: **L2 (Journal of Spectral Theory)** · Backup: **L2 (Potential Analysis)** · Desk-Reject Risk: `MEDIUM`

---

## 1. Main Theorem & Scope Integrity
- **Scope Narrowed from Motivating Problem**: `NO`
- **Proved Theorem**: The proposed expansion holds: m(ε) = π²/24 + (μ/24)ε^{2/3} + [12π²∫ℝ t²|φ(t)|²dt − μ²/(9π²)]ε^{4/3}/24 + o(ε^{4/3}). Symmetric truncated rhombi with relative end height με^{2/3}/(3π²) attain this expansion and strictly improve on untruncated rhombi for sufficiently small ε.
- **Scope Audit Note**: The theorem resolves the original problem in full, including both sharp coefficients, the little-o remainder, and strict improvement over untruncated rhombi at equal aspect ratio. The lower bound covers arbitrary varying planar convex domains. The construction establishes asymptotic optimality without claiming exact minimizers or uniqueness. No fatal proof gap was identified.

## 2. Adversarial Stress-Test Record (What Tried to Break This Proof)
### Caught & Resolved During Pipeline Review
- `2026-12-29T16:08:57Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T16:10:53Z` — `audit_b_done` flagged **`REVISE`** (next stage: `AUDIT`)
- `2026-12-29T16:11:54Z` — `audit_a_done` flagged **`REVISE`** (next stage: `PROVE`)
- `2026-12-29T16:18:51Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T16:22:59Z` — `audit_a_done` flagged **`REVISE`** (next stage: `PARKED`)
- `2026-12-31T07:23:35Z` — `prove` R2 returned **`PROVED`** -> `AUDIT`

### Independent Cold-Review Clearances
- **[Cold Audit A (gpt-6.2-astra, Adversarial + Code)] Verdict: PASS**: The expansion and the strict improvement over untruncated rhombi both hold. In the lower bound, (15) forces P=o(q), and (13) excludes maxima drifting to an endpoint. This justifies the improved torsion estimate before the proof uses it at second order. The moment bound (17) needs only local convergence and nonnegativity. Completing the square then gives the claimed correction, and the matching family realizes it at the prescribed width-to-diameter ratio. Both verification scripts passed. The new verify/audit_a_check.py independently tested asymmetric tents, flat maxima, and two-sided variational estimates. At ε^{2/3}=1/8192, the numerical bounds for the second-order residual of F were [6.084287, 6.090586] for optimized truncation and [7.655338, 7.661638] for the rhombus, consistent with the predicted 6.089298 and 7.660056.
- **[Cold Audit B (gpt-6.3-astra, Independent Math + Novelty)] Verdict: PASS**: The proof is rigorous and establishes the claimed expansion. The level-length representation, refined torsion estimate, rearranged spectral bound, exclusion of endpoint concentration, and second-order optimization all withstand scrutiny. The matching construction correctly enforces the prescribed aspect ratio and proves strict improvement over untruncated rhombi. Independent literature searches found no prior proof of the optimized coefficients or the uniform second-order lower bound. The contribution appears genuinely nontrivial and novel.

## 3. Novelty Boundary & Prior-Work Comparison
Novelty appears genuine. [Amato et al. (2026), Theorem 1.2 and Section 6](https://arxiv.org/html/2612.39408v1) establish the optimal thickness exponent and employ related truncated profiles, leaving the sharp constant unspecified. [Zhang–Zhou (2026)](https://arxiv.org/abs/2612.37164) establish global endpoint bounds. [Freitas (2007)](https://doi.org/10.1016/j.jfa.2007.04.012) treats rhombus eigenvalue asymptotics. None establishes this optimized second correction. Five verified journal benchmarks support L2 calibration. [Ghanta–Junge–Morin (2024)](https://ems.press/journals/jst/articles/14297651) obtain a comparable quantitative spectral refinement. [Pankrashkin–Vogel (2023)](https://ems.press/journals/jst/articles/11502182) develop broader singular-domain spectral asymptotics. [Le (2026)](https://ems.press/journals/jst/articles/14300149) resolves a convex eigenvalue equality problem of comparable focus. [Frank–Larson–Pfeiffer (2026)](https://ems.press/journals/jst/articles/14299322) obtain spectral improvements of substantially wider applicability. [Amato–Nitsch–Trombetti–Villone (2026)](https://link.springer.com/article/10.1007/s11118-026-10328-2) study closely related eigenvalue–torsion optimization under different constraints. The strongest contribution here is the uniform second-order lower bound over varying convex profiles. Both recommended journals are flagged as saturated, but the supplied ladder is truncated and its remaining fully specified unsaturated L1–L4 choices lack a realistic subject fit. These recommendations preserve the frozen tiers and use distinct publishers, EMS and Springer.

### Specific Prior Results Checked Against This Theorem
- Amato, Della Pietra, Gavitone and Sannipoli, Theorem 1.2 and Proposition 6.1. The theorem gives the optimal exponent 2/3 with an unspecified constant. The proposition uses the same planar height profiles after rescaling, with sections based on a line. Neither gives the optimized second coefficient. https://arxiv.org/html/2612.39408v1
- Van den Berg, Ferone, Nitsch and Trombetti established the sharp leading lower bound for rhombi and isosceles triangles. https://doi.org/10.4171/RMI/1192
- Friedlander and Solomyak derived eigenvalue asymptotics for narrow strips with a fixed width profile. https://arxiv.org/abs/0705.4058
- Deng established the sharp leading planar convex-domain bound for the Pólya functional. https://arxiv.org/abs/2609.13221
- [Amato, Della Pietra, Gavitone and Sannipoli (2026), Theorem 1.2 and Proposition 6.1](https://arxiv.org/html/2612.39408v1) establish the optimal thickness exponent and study related truncated profiles, leaving the sharp coefficient undetermined.
- [Van den Berg, Buttazzo and Pratelli, Section 5](https://arxiv.org/abs/1910.14593) derive the leading thin-domain functional and characterize optimal cone profiles.
- [Friedlander and Solomyak (2007)](https://arxiv.org/abs/0705.4058) establish two-term spectral asymptotics for narrow strips with fixed profiles.
- [Freitas (2007)](https://doi.org/10.1016/j.jfa.2007.04.012) establishes two-term eigenvalue asymptotics for degenerating rhombi, with remainder bounds.
- [Van den Berg, Ferone, Nitsch and Trombetti (2020)](https://ems.press/journals/rmi/articles/16815) establish sharp leading lower bounds for rhombi and isosceles triangles.

## 4. Reproducible Computational Verification
All verification scripts are bundled in `./verify/` and were executed by the host in isolation:

| Script | Command | Exit | Key Output |
|---|---|---:|---|
| `audit_a_check.py` | `python3 verify/audit_a_check.py` | `0` | `Drifting tent apex: energy 17.076236, half-line limit 17.077238 / Six compensated plateau penalties positive / r=1/128 residual bounds [7.35` |
| `check_main.py` | `python3 verify/check_main.py` | `0` | `157 exact rational mixture checks passed / mu=11.812063274  half-line=17.077237527  c_star=0.398937411 / B=7.660055823  corrected B=6.089297` |

## 5. Manuscript Build & Cold Referee Summary
- **LaTeX Build**: `pdflatex + bibtex` passed (`main.pdf`: `292,509` bytes, `0` undefined citations, `0` undefined references, `0` severe overfull boxes).
- **Cold Referee (`gpt-6.2-astra`)**: **`ACCEPT`** — The model expansion and the lower bound for arbitrary convex domains give the same second coefficient. The proof also establishes the claimed improvement over every rhombus at the same sufficiently small width-to-diameter ratio. The manuscript distinguishes attainment of the asymptotic expansion from minimization at fixed positive width. The abstract and introduction use appropriate scholarly language.
- **Minor Items Flagged Before Journal Submission**:
  - I could assess the citations from the supplied bibliography only. At sign-off, verify the two 2026 arXiv records, particularly the attribution of the sharp exponent to ADGS Theorem 1.2 and the profile comparison to ADGS Proposition 6.1. The proof of Theorem 1.1 is independent of these attributions.

## 6. 20-Minute Human Expert Reading Map
1. Lemmas 2.1–2.2. Check that the atom at b = 1 accounts for a plateau at maximum height and that 2P/A ≤ D₁. This inequality pays for the constant potential shift in the lower bound.
2. Lemma 4.2 and Proposition 6.1. Trace how the retained positive-part remainder R_q and the positive Airy ground-state mass near zero force P = o(q). This is what allows the quadratic potential term to recover the full coefficient B.
3. Lemmas 3.1 and 4.1 in Proposition 6.1. Check that a widest section approaching an endpoint would give a normalized half-line limit with energy at most μ. The strict half-line inequality excludes it, allowing the torsion error to improve to O(q³).
4. Proposition 5.1 and Theorem 1.1. Check the two c-dependent contributions in 24G, namely π²c² from torsion and −2μc/3 from the Airy energy. Their minimum gives c* and, after division by 24, the stated gain μ²/(216π²) over the rhombus.
5. Proposition 6.1 and Corollary 7.1. Check that the completed square forces M₀ = c*(1+M)q + o(q) along asymptotically optimal sequences. Together with N = o(q), this gives the claimed superlevel-length estimate uniformly up to level one.

---
_AI Assistance Transparency: This manuscript and verification dossier were developed with OpenAI Codex (`gpt-6.3-astra` / `gpt-6.2-astra`) under an isolated dual-model cold-audit pipeline. All artifacts are published openly for independent community inspection._

# Verification & Adversarial Audit Dossier
## `convex-boundary-distance-thin-asymptotics`

> **Verification Status**: Automated Dual-Model Cold Audit (`gpt-6.2-astra` + `gpt-6.3-astra`) + Host LaTeX Build + Cold Referee (`ACCEPT`) — **Pending Final Human Mathematician Sign-Off**.
> **Target Calibration**: **L2 (Proceedings of the American Mathematical Society)** · Backup: **L2 (Journal of Theoretical Probability)** · Desk-Reject Risk: `MEDIUM`

---

## 1. Main Theorem & Scope Integrity
- **Scope Narrowed from Motivating Problem**: `NO`
- **Proved Theorem**: As a↓0, m(a)=4a² log(1/a)−(6+4 log 2)a²+o(a²). Thin rectangles are asymptotically optimal through the first nonlogarithmic correction. The proof also establishes the uniform first-order expansion and the L² rigidity criterion for normalized section lengths.
- **Scope Audit Note**: The theorem answers the original problem exactly, including both coefficients and the o(a²) remainder, over all planar convex bodies. The uniform expansion and L² criterion add substantive results. The statement correctly limits rectangle optimality to the specified asymptotic order. The supplied proof ends at (19), and local file access was blocked. I independently checked the remaining lower-bound argument and rectangle coefficient, but could not inspect the manuscript's omitted ending.

## 2. Adversarial Stress-Test Record (What Tried to Break This Proof)
### Caught & Resolved During Pipeline Review
- `2026-12-29T13:32:26Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T13:35:55Z` — `audit_a_done` flagged **`REVISE`** (next stage: `PROVE`)
- `2026-12-29T13:38:35Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`

### Independent Cold-Review Clearances
- **[Cold Audit A (gpt-6.2-astra, Adversarial + Code)] Verdict: PASS**: The proof establishes the claimed expansion. The transverse estimate is uniform even with unbounded endpoint slopes. For every sequence with finite centered liminf, the width variance tends to zero, the interior horizontal loss cancels the affine tilt term, and the two ends together cost at most 2 after normalization by A². The rectangle calculation attains the resulting coefficient −6−4 log 2 for every sufficiently small prescribed a. The uniform first-order formula and both directions of the L² criterion also hold. The new verify/audit_a_check.py passed all 234 energy-enclosure checks. At width 2⁻¹⁰⁰, the stadium’s centered coefficient exceeded the rectangle’s limiting coefficient by 12−π² to within 7.1×10⁻²⁸. Both supplied scripts also passed when rerun.
- **[Cold Audit B (gpt-6.3-astra, Independent Math + Novelty)] Verdict: PASS**: The proof is rigorous and establishes the claimed two-term expansion, uniform first-order formula, and L² rigidity criterion. The cap lemma, uniform transverse remainder, endpoint estimates, affine-tilt cancellation, and conversion to normalized area all check out. The rectangle computation independently gives the matching constant −6−4 log 2. Live literature searches found no prior proof or routine corollary establishing the prescribed-area asymptotics. The uniform lower bound constitutes a substantial contribution beyond Shen's sharp inequality.

## 3. Novelty Boundary & Prior-Work Comparison
Fresh searches found no prior proof of the two-term infimum. [Shen (2026)](https://arxiv.org/pdf/2611.21661) establishes the sharp 1/6 bound and rectangle limit without a rate. [Kukushkin (2026)](https://arxiv.org/abs/2608.14833) compares interior and boundary expectations. Neither supplies the constrained expansion. Six independently retrieved journal benchmarks support the calibration. In Proceedings AMS, [Wang and Wang (2024)](https://doi.org/10.1090/proc/16555) resolve two planar isoperimetric cases, a comparable focused geometric contribution. [Artstein-Avidan and Putterman (2025)](https://doi.org/10.1090/proc/17428) prove broader mixed-volume inequalities connected to Godbersen's conjecture. [Barber et al. (2023)](https://doi.org/10.1090/proc/16439) establish substantially broader isoperimetric stability results. In Journal of Theoretical Probability, [Visonà (2025)](https://doi.org/10.1007/s10959-024-01371-z) develops random-set scaling limits, and [Arenas-Velilla et al. (2025)](https://doi.org/10.1007/s10959-025-01426-9) establish quantitative crossing limit theorems. Both have stronger probabilistic content, making this backup less natural. The L3 comparator [Prochno et al., Mathematische Annalen (2025)](https://doi.org/10.1007/s00208-025-03186-7) obtains exact boundary-sampling asymptotics for polygonal approximation using point-process methods. The present paper has comparable precision but a narrower research context. Its genuinely difficult contribution is the uniform second-order lower bound across degenerating shapes. A concise L2 submission is justified.

### Specific Prior Results Checked Against This Theorem
- Eric Shen, A Sharp Perimeter Inequality for Mean Distances on Convex Curves (2026), Theorem 1.1 and p. 10. The theorem proves θ/P > 1/6, and the rectangle argument on p. 10 establishes convergence to 1/6 without identifying either correction at fixed area-to-perimeter ratio. https://arxiv.org/pdf/2611.21661v1
- [Eric Shen, A Sharp Perimeter Inequality for Mean Distances on Convex Curves (2026), Theorem 1.1 and p. 10](https://arxiv.org/pdf/2611.21661). Establishes the sharp lower bound and degenerating-rectangle limit without a quantitative asymptotic expansion.
- [A. S. Tokmachev, Mean distance between random points on the boundary of a convex body (2022/2024)](https://www.mathnet.ru/php/archive.phtml?jrnid=znsl&option_lang=eng&paperid=7205&wshow=paper). Establishes the complementary maximum at the disk and continuity.
- [Eric Shen, The Zaporozhets–Tarasov Conjecture on Mean Distances (2026)](https://arxiv.org/abs/2608.06470). Addresses comparison between interior and boundary mean distances.
- [Maksim Kukushkin, The Zaporozhets–Tarasov Inequality for an Arbitrary Planar Convex Body (2026)](https://arxiv.org/abs/2608.14833). Establishes the interior-boundary comparison and discusses the thin-rectangle limit.

## 4. Reproducible Computational Verification
All verification scripts are bundled in `./verify/` and were executed by the host in isolation:

| Script | Command | Exit | Key Output |
|---|---|---:|---|
| `audit_a_check.py` | `python3 verify/audit_a_check.py` | `0` | `2^-24: 78 enclosures, largest deviation 3.7968e-5 / 2^-56: 78 enclosures, largest deviation 1.8406e-14 / 2^-100: 78 enclosures, largest devi` |
| `check_main.py` | `python3 verify/check_main.py` | `0` | `Passed 2000 monotone step-function cap tests. / rectangle              T finite part    horizontal loss    D/a^2 finite part /   w=1e-02    ` |

## 5. Manuscript Build & Cold Referee Summary
- **LaTeX Build**: `pdflatex + bibtex` passed (`main.pdf`: `210,189` bytes, `0` undefined citations, `0` undefined references, `0` severe overfull boxes).
- **Cold Referee (`gpt-6.2-astra`)**: **`ACCEPT`** — The proof establishes the stated two-term expansion. The lower bound applies along every sequence of thin convex bodies, and rectangles attain the matching coefficient at every sufficiently small prescribed area ratio. The uniform expansion and the L² rigidity criterion also follow with the claimed scope. The abstract and introduction accurately describe the results, the tone is scholarly, and the acknowledgment identifies the role of AI assistance.
- **Minor Items Flagged Before Journal Submission**:
  - Both citations are internally consistent with their use as background. I could not independently verify the source records. At sign-off, confirm Shen’s Theorem 1.1 and page 10 in the cited arXiv version, and Tokmachev’s disk equality statement against the cited DOI. The asymptotic proof is self-contained.

## 6. 20-Minute Human Expert Reading Map
1. Lemma 3. Check the factor 4 in the cap inequality. For u ≥ w ≥ 0, the integrand uw − e(u)e(w) is at least 2e(w), and integration over the two ordered halves of the square gives the stated factor.
2. Proposition 4 and Theorem 2. Check that the pointwise quadratic subtraction leaves 4(C(x)−C(y))² before division by 2|x−y|. The translation estimate controls the integrated remainder uniformly, yielding the coefficient ∫H² = 1 + ∫(H−1)².
3. Lemma 5. Check the order of limits at the endpoints. With d fixed, Lemma 3 controls 4W_I + s_I² at each end. Sending d to zero leaves a total endpoint bound of 2 after division by A², while the interior contribution 2b²/3 cancels the limit of J(C).
4. Theorem 1. Check both constants in the final comparison. For the rectangle, Q = 2w² changes the constant in (E−P³/6)/w² from 2 log 2−1 to 2 log 2−3. Substituting A = aP² and P = 2+O(a) then gives the coefficient −6−4 log 2 in D.

---
_AI Assistance Transparency: This manuscript and verification dossier were developed with OpenAI Codex (`gpt-6.3-astra` / `gpt-6.2-astra`) under an isolated dual-model cold-audit pipeline. All artifacts are published openly for independent community inspection._

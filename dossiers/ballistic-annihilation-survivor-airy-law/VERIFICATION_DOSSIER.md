# Verification & Adversarial Audit Dossier
## `ballistic-annihilation-survivor-airy-law`

> **Verification Status**: Automated Dual-Model Cold Audit (`gpt-6.2-astra` + `gpt-6.3-astra`) + Host LaTeX Build + Cold Referee (`ACCEPT`) — **Pending Final Human Mathematician Sign-Off**.
> **Target Calibration**: **L2 (Electronic Journal of Probability)** · Backup: **L2 (Journal of Theoretical Probability)** · Desk-Reject Risk: `MEDIUM`

---

## 1. Main Theorem & Scope Integrity
- **Scope Narrowed from Motivating Problem**: `NO`
- **Proved Theorem**: The conjectured uniform relative asymptotic holds with error O_{C,Λ}(n^{-1/12}) for every fixed C>0 and |λ|≤Λ, throughout the admissible range k≤C√n. After retaining the leading tilt exp(8λj/m), √n is the sharp scale for the additional composition-dependent correction. At k/√n→κ>0, the tilt-adjusted ratio of the two extremal compositions tends to exp(κ²/2).
- **Scope Audit Note**: The proved theorem covers every original parameter range and strengthens the requested relative o(1) to O_{C,Λ}(n^{-1/12}). The sharpness argument correctly distinguishes the leading tilt at scale n^{1/3} from the additional composition correction at scale √n. The joint scaling limit is an additional contribution. No material proof gap was identified in the supplied text.

## 2. Adversarial Stress-Test Record (What Tried to Break This Proof)
### Caught & Resolved During Pipeline Review
- `2026-12-29T14:47:52Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T14:50:43Z` — `audit_b_done` flagged **`REVISE`** (next stage: `AUDIT`)
- `2026-12-29T14:53:04Z` — `audit_a_done` flagged **`REVISE`** (next stage: `PROVE`)
- `2026-12-29T14:56:22Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T14:59:44Z` — `audit_a_done` flagged **`REVISE`** (next stage: `AUDIT`)
- `2026-12-31T06:51:05Z` — `prove` R2 returned **`PROVED`** -> `AUDIT`

### Independent Cold-Review Clearances
- **[Cold Audit A (gpt-6.2-astra, Adversarial + Code)] Verdict: PASS**: The proof establishes the uniform relative error O_{C,Λ}(n^{-1/12}), including bounded k and k of order √n. The Airy lower bound controls cancellation on the shifted contour, so the integrated error remains relative even for exponentially small probabilities. After removing the leading tilt, the quadratic exponent vanishes uniformly for k=o(√n). At k/√n→κ>0, the two parity-admissible extremal compositions have adjusted probability ratio tending to exp(κ²/2), which proves sharpness. All three scripts passed. The new independent largest-gap enumeration in verify/audit_a_check.py reproduced every joint probability through n=15 at p=1/7, 1/4, and 5/7. Numerical integration also recovered unit mass for the limiting density at λ=−1, 0, and 1.
- **[Cold Audit B (gpt-6.3-astra, Independent Math + Novelty)] Verdict: PASS**: The proof is rigorous throughout the claimed range. The block decomposition, first-arrival equation, coefficient extraction, parity factor, contour localization and uniform Taylor estimates are correct. The positive Airy lower bound justifies the relative error even when the probabilities are exponentially small. The quadratic correction, O(n^(-1/12)) error, sharpness argument and joint scaling limit all check out. Independent literature searches found established structural antecedents but no prior proof or routine corollary yielding the claimed uniform relative asymptotic and composition-dependent correction.

## 3. Novelty Boundary & Prior-Work Comparison
Fresh literature searches found no prior proof of the stated uniform relative asymptotic. [Haslegrave–Sidoravicius–Tournier](https://arxiv.org/pdf/1811.08709) establish the quartic and fixed-p first-arrival asymptotics. [Haslegrave–Tournier](https://arxiv.org/pdf/2004.09119) establish finite survivor universality. Neither supplies the critical-window joint local law or quadratic correction. Five published benchmarks support L2 calibration. (1) [Benitez et al., EJP 2023](https://doi.org/10.1214/23-EJP948) solve a broader coalescing model's phase transition, while this manuscript provides finer finite-size asymptotics. (2) [Corsini, EJP 2024](https://doi.org/10.1214/24-EJP1167) establishes several distinct scaling limits for Mallows trees, offering greater structural breadth. (3) [Beckedorf–Rohde, JTP 2025](https://doi.org/10.1007/s10959-024-01376-8) develop substantially more general quantitative expansion machinery. (4) [Leppänen, JTP 2026](https://doi.org/10.1007/s10959-025-01478-x) provides a comparable model-specific non-Gaussian local limit theorem. (5) [Amankwah et al., JTP 2026](https://doi.org/10.1007/s10959-026-01537-x) obtain a broader geometric scaling limit using conditioned trees. The manuscript's strongest distinction is relative accuracy into exponentially small probabilities. Its reliance on an established algebraic equation and classical saddle-point methods limits the case for L3. Both recommended journals are saturated exceptions because every probability journal in the supplied ladder is marked saturated. They have different publishers. No realistic unsaturated probability pair was available in the supplied, truncated ladder. The supplied benchmark lists were empty, so these comparisons were independently sourced. Local verification scripts could not be executed under the workspace restrictions.

### Specific Prior Results Checked Against This Theorem
- Haslegrave, Sidoravicius and Tournier, Three-speed ballistic annihilation: Phase transition and universality. Theorem 2, equation (1), gives the first-arrival quartic. Theorem 13 gives fixed-p first-arrival asymptotics. https://arxiv.org/abs/1811.08709
- Haslegrave and Tournier, Combinatorial universality in three-speed ballistic annihilation. Definition 1 and Section 3 describe the finite skyline. Theorem 1 and Corollary 2 establish universality for the skyline and joint survivor counts. https://arxiv.org/abs/2004.09119
- Haslegrave, Sidoravicius and Tournier, [Three-speed ballistic annihilation: Phase transition and universality](https://arxiv.org/pdf/1811.08709), Theorems 2 and 13. Establishes the generating-function quartic and fixed-parameter first-arrival asymptotics.
- Haslegrave and Tournier, [Combinatorial universality in three-speed ballistic annihilation](https://arxiv.org/pdf/2004.09119), Definition 1, Theorem 1 and Corollary 2. Establishes finite skyline and joint survivor-count universality.
- Droz, Rey, Frachebourg and Piasecki, [Ballistic annihilation kinetics for a multi-velocity one-dimensional ideal gas](https://arxiv.org/abs/cond-mat/9412099). Earlier exact analysis of three-velocity annihilation kinetics.
- [NIST DLMF §2.4(v)](https://dlmf.nist.gov/2.4#v). Classical background on coalescing saddle points and Airy approximations. The model-specific uniform relative bound and quadratic correction require additional analysis.

## 4. Reproducible Computational Verification
All verification scripts are bundled in `./verify/` and were executed by the host in isolation:

| Script | Command | Exit | Key Output |
|---|---|---:|---|
| `audit_a_check.py` | `python3 verify/audit_a_check.py` | `0` | `Largest-gap enumeration agrees at every size 0..15, p=1/7. / Largest-gap enumeration agrees at every size 0..15, p=1/4. / Largest-gap enumer` |
| `check_isolation.py` | `python3 verify/check_isolation.py` | `0` | `All checks passed through n=6. {'endpoint hits from right': 12066, 'endpoint hits from left': 12066, 'outside particle changes history': 154` |
| `check_main.py` | `python3 verify/check_main.py` | `0` | `exhaustive check passed for n = 0 / exhaustive check passed for n = 1 / exhaustive check passed for n = 2 / exhaustive check passed for n = ` |

## 5. Manuscript Build & Cold Referee Summary
- **LaTeX Build**: `pdflatex + bibtex` passed (`main.pdf`: `290,885` bytes, `0` undefined citations, `0` undefined references, `0` severe overfull boxes).
- **Cold Referee (`gpt-6.2-astra`)**: **`ACCEPT`** — The manuscript proves the stated uniform relative error, including for bounded k and for exponentially small probabilities when k is of order √n. The Airy lower bound is the decisive step that makes the contour error relative throughout this range. The sharpness claim has the correct scope: after removal of the leading tilt, the two extremal compositions at the same k have limiting ratio exp(κ²/2). The cited work is consistent with the results attributed to it, and the abstract and introduction distinguish the new estimate from prior results in an appropriate scholarly tone.

## 6. 20-Minute Human Expert Reading Map
1. Lemmas 2.1–2.2 and Proposition 2.3. Check that reflection gives the factor 1/2 for competing arrivals after summing over block sizes at fixed total size. Then follow the stationary separators through the coefficient formula to verify j=s+1 and the extraction at n+1.
2. Lemmas 4.1–4.2. Check that b=max{1,ρ} gives both the 5/9 lower bound for the normalized Airy integral and J(a,p)≥b/(2m) on the coefficient circle. Together they control cancellation and the discarded contour tails.
3. Lemma 5.1 and Theorem 1.1. Substituting v₀²=2k/(3m) into the retained quartic and quadratic terms gives −k²/(6n)+jk/n. Check that integrating the polynomial error against the Gaussian preserves O(m⁻¹/⁴)=O(n⁻¹/¹²).
4. Corollary 1.2. At fixed n and k, the allowed j satisfy j≡k−1−n modulo 2. Their extremes differ by k/2+O(1), so the logarithm of the tilt-adjusted ratio tends to κ²/2.
5. Lemma 7.1 and Corollary 1.3. Check that the auxiliary systems keep p fixed as their size varies. The resulting O(n¹/³) first-moment bound supplies tightness, and pairing adjacent ℓ values supplies the factor 1/2 in the limiting density.

---
_AI Assistance Transparency: This manuscript and verification dossier were developed with OpenAI Codex (`gpt-6.3-astra` / `gpt-6.2-astra`) under an isolated dual-model cold-audit pipeline. All artifacts are published openly for independent community inspection._

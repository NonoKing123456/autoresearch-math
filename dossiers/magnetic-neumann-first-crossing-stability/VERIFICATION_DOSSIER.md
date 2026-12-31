# Verification & Adversarial Audit Dossier
## `magnetic-neumann-first-crossing-stability`

> **Verification Status**: Automated Dual-Model Cold Audit (`gpt-6.2-astra` + `gpt-6.3-astra`) + Host LaTeX Build + Cold Referee (`ACCEPT`) — **Pending Final Human Mathematician Sign-Off**.
> **Target Calibration**: **L2 (Journal of Spectral Theory)** · Backup: **L2 (Potential Analysis)** · Desk-Reject Risk: `HIGH`

---

## 1. Main Theorem & Scope Integrity
- **Scope Narrowed from Motivating Problem**: `NO`
- **Proved Theorem**: There exist universal constants ε,c,C>0 such that λ(D,b)−λ(Ω,b) ≥ c[1−R(Ω)²] for every smooth bounded simply connected planar domain Ω of area π and every β₀≤b≤β₀+ε. For the prescribed cubic perturbations, the gap is bounded above and below by positive constant multiples of 3t²/(1+3t²), uniformly on the same interval. The deficit order is therefore sharp.
- **Explicitly Remaining Open**: No mathematical gap remains. Bibliographic priority relative to the newer Xu and Duncan records remains unverified.
- **Scope Audit Note**: The proved theorem matches every original quantifier, including the double eigenvalue at β₀, a universal right-hand interval, and all admissible domains. The uniform two-sided cubic estimate establishes the requested sharpness. No scope reduction or mathematical overclaim is apparent. Bibliographic priority remains unresolved.

## 2. Adversarial Stress-Test Record (What Tried to Break This Proof)
### Caught & Resolved During Pipeline Review
- `2026-12-29T14:16:30Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T14:18:50Z` — `audit_b_done` flagged **`REVISE`** (next stage: `AUDIT`)
- `2026-12-29T14:21:11Z` — `audit_a_done` flagged **`REVISE`** (next stage: `PROVE`)
- `2026-12-29T14:27:29Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T14:31:07Z` — `audit_a_done` flagged **`REVISE`** (next stage: `PARKED`)
- `2026-12-31T06:34:55Z` — `prove` R2 returned **`PROVED`** -> `AUDIT`

### Independent Cold-Review Clearances
- **[Cold Audit A (gpt-6.2-astra, Adversarial + Code)] Verdict: PASS**: The lower bound and cubic sharpness estimate hold uniformly on a common closed interval starting at β₀. The torsion-gauge remainder is O_N(δ^{3/2}) independently of boundary derivative size. The proof fixes the high-frequency cutoff before choosing δ_* and ε, so the constants are independent of Ω. At β₀ the cubic perturbation has zero first variation on the full two-dimensional ground eigenspace, which justifies the uniform O(t²) upper bound. Both verification scripts exited successfully. New independent tests in verify/audit_a_check.py reproduced the mixed-mode quadratic coefficient within 3.3×10⁻⁷ and confirmed the torsion trial identity on ellipses up to axis ratio 10⁸.
- **[Cold Audit B (gpt-6.3-astra, Independent Math + Novelty)] Verdict: PASS**: The proof is mathematically sound. Independent exact arithmetic confirms the crossing bracket and finite-mode inequalities. The torsion-gauge estimates justify the uniform expansion without boundary derivative bounds, and the two-sector coercivity argument establishes sharpness even at the double eigenvalue. The extension beyond the radial regime is a substantive contribution relative to the verified literature. Priority remains subject to verification of two inaccessible preprints.

## 3. Novelty Boundary & Prior-Work Comparison
Novelty is provisionally supported. [Colbois–Léna–Provenzano–Savo](https://arxiv.org/abs/2403.11336) establish disk maximality through the radial regime, [Helffer–Léna](https://arxiv.org/abs/2411.11721) analyze disk crossings, and [Xu](https://zenodo.org/records/23474543) establishes quantitative radial-regime stability. The present uniform conformal-deficit estimate beyond the crossing is a substantive advance over these results. The later [Xu](https://zenodo.org/records/23827843) and [Duncan](https://zenodo.org/records/24760329) records could not be independently retrieved, so priority cannot be certified. Five independently located 2026 journal benchmarks support L2 calibration. [Michetti–Provenzano–Savo](https://ems.press/journals/jst/articles/14300282) establish magnetic isoperimetric inequalities with broader geometric coverage. [Benedetto](https://ems.press/journals/jst/articles/14299814) develops substantially deeper semiclassical machinery. [Beceanu et al.](https://link.springer.com/article/10.1007/s11118-026-10283-y) obtain conformal spectral perturbation formulas, while the present manuscript achieves global quantitative control. [Amato et al.](https://link.springer.com/article/10.1007/s11118-026-10328-2) study related torsion-eigenvalue optimization and local stability. [Barbato–Della Pietra](https://link.springer.com/article/10.1007/s11118-026-10280-1) establish nonlinear Robin eigenvalue bounds of comparable specialist scope. The manuscript has a strong specialist contribution, but its short field interval limits the case for L3. Both recommended journals are saturated exceptions because the supplied ladder contains no realistic unsaturated L1–L3 spectral-analysis alternative. Their publishers are EMS Press and Springer, respectively.

### Specific Prior Results Checked Against This Theorem
- Colbois, Léna, Provenzano and Savo prove disk maximality throughout the radial regime. https://doi.org/10.1016/j.matpur.2024.103632
- Helffer and Léna establish the disk crossing formula and the ordering of successive crossings. https://doi.org/10.1063/5.0260068
- Xu proves quantitative torsional-rigidity stability through the radial regime. The later revision also gives the second-order expansion at β₀ for smooth area-preserving paths. https://zenodo.org/records/23474543 and https://zenodo.org/records/23827843
- Duncan reports coercive second variation through crossings and global maximality among ellipses. These results overlap with the local analysis. I found no cited result establishing the conformal-radius bound uniformly over all smooth simply connected domains on a right neighborhood of β₀. https://zenodo.org/records/24760329
- [Colbois, Léna, Provenzano and Savo (2024), A reverse Faber-Krahn inequality for the magnetic Laplacian](https://arxiv.org/abs/2403.11336). Establishes maximality in the radial regime.
- [Helffer and Léna (2025), Eigenvalues of the Neumann magnetic Laplacian in the unit disk](https://arxiv.org/abs/2411.11721). Establishes the disk crossing structure.
- [Xu (2026), Torsional rigidity and quantitative stability for the magnetic Neumann eigenvalue](https://zenodo.org/records/23474543). Establishes quantitative radial-regime comparison and weak-field shape coercivity.
- The cited [later Xu record](https://zenodo.org/records/23827843) and [Duncan record](https://zenodo.org/records/24760329) could not be independently retrieved. Their overlap with the claimed result remains unresolved.

## 4. Reproducible Computational Verification
All verification scripts are bundled in `./verify/` and were executed by the host in isolation:

| Script | Command | Exit | Key Output |
|---|---|---:|---|
| `audit_a_check.py` | `python3 verify/audit_a_check.py` | `0` | `Rayleigh-Ritz crossing b=3.847538710016 / Direct and level-set torsion energies agree through ellipse axis ratio 1e8. / Physical Hessian b=3` |
| `check_main.py` | `python3 verify/check_main.py` | `0` | `S10 at endpoints and last upper term: 0.004925753869108091 -0.008324199230012536 0.000193925124377589 / 3.847538710015 < beta_0 < 3.84753871` |

## 5. Manuscript Build & Cold Referee Summary
- **LaTeX Build**: `pdflatex + bibtex` passed (`main.pdf`: `299,513` bytes, `0` undefined citations, `0` undefined references, `0` severe overfull boxes).
- **Cold Referee (`gpt-6.2-astra`)**: **`ACCEPT`** — The proof establishes the linear conformal-radius deficit bound on a single right-hand interval independent of the domain. The cubic upper bound remains uniform at the double eigenvalue because the first variation vanishes on the entire two-dimensional crossing space. The sharpness and uniqueness claims follow as stated. The abstract and introduction accurately describe the scope and use appropriate scholarly language.
- **Minor Items Flagged Before Journal Submission**:
  - The Xu and Duncan comparisons are explicitly based on abstracts. I could not independently verify the three Zenodo records. At author sign-off, confirm the version-specific DOIs and, if the full texts are available, identify the domain classes and field intervals covered by their closest results. The proof of Theorem 1.1 is independent of those preprints.

## 6. 20-Minute Human Expert Reading Map
1. Lemma 2.1. The truncated Neumann boundary sums at x = 1.92 and 1.93 are approximately 0.004926 and −0.008324. The stated tail bound preserves the second sign. Check the Green identity that converts these signs into the crossing bracket.
2. Lemma 3.1 and Proposition 3.2. The coefficient bound at each recentered map gives max T ≤ 1/4 − δ/8. Integrating the disk distribution over that missing interval yields πδ²/32, which suffices once δ is bounded away from zero.
3. Lemma 4.2. Check that every discarded energy term is O(δ^{3/2}) using only the L² bounds on the potentials, the L¹ bounds on the densities, and the fixed C¹ bound on the finite-mode correction. This is where uniformity over domains with large boundary derivatives enters.
4. Lemma 2.2 and Proposition 4.1. The dilation identity gives the high-frequency limit −(x−1)²/2 per normalized mode. For the weakest low mode, k = 2, the displayed lower bound for the bracket divided by a is 0.05761, above the required 0.05. The cutoff is fixed before the field interval is shortened.
5. Lemma 6.1 and Theorem 1.1. The cubic first variation has frequencies ±2, while products within the crossing space have frequencies 0 and ±1. The complementary spectral gap from Lemma 2.1 then absorbs the mixed term at cost O(t²), including at b = β₀.

---
_AI Assistance Transparency: This manuscript and verification dossier were developed with OpenAI Codex (`gpt-6.3-astra` / `gpt-6.2-astra`) under an isolated dual-model cold-audit pipeline. All artifacts are published openly for independent community inspection._

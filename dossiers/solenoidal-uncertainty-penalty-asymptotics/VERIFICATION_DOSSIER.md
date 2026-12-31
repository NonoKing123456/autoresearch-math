# Verification & Adversarial Audit Dossier
## `solenoidal-uncertainty-penalty-asymptotics`

> **Verification Status**: Automated Dual-Model Cold Audit (`gpt-6.2-astra` + `gpt-6.3-astra`) + Host LaTeX Build + Cold Referee (`ACCEPT`) — **Pending Final Human Mathematician Sign-Off**.
> **Target Calibration**: **L2 (Journal of Spectral Theory)** · Backup: **L2 (Proceedings of the American Mathematical Society)** · Desk-Reject Risk: `MEDIUM`

---

## 1. Main Theorem & Scope Integrity
- **Scope Narrowed from Motivating Problem**: `NO`
- **Proved Theorem**: With h=(1+t)^(-1/4), the sharp expansion is 5−E(t)=[64Γ(1/4)/(3π^(3/2)Γ(3/4))]h³−(64/3)h⁴+O(h⁵). The optimal multiplicative uncertainty constant is E(t)²/4 for every t≥0.
- **Scope Audit Note**: The theorem resolves the original problem on the full stated domain, with both proposed coefficients and the stronger remainder O(h⁵). The multiplicative identity holds for every t≥0. No scope reduction or material proof gap was identified in the supplied note.

## 2. Adversarial Stress-Test Record (What Tried to Break This Proof)
### Caught & Resolved During Pipeline Review
- `2026-12-29T15:25:03Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T15:27:42Z` — `audit_a_done` flagged **`REVISE`** (next stage: `AUDIT`)
- `2026-12-29T15:31:12Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T15:34:11Z` — `audit_a_done` flagged **`REVISE`** (next stage: `PARKED`)
- `2026-12-31T07:17:21Z` — `prove` R2 returned **`PROVED`** -> `AUDIT`

### Independent Cold-Review Clearances
- **[Cold Audit A (gpt-6.2-astra, Adversarial + Code)] Verdict: PASS**: The proof establishes both coefficients and the O(h⁵) remainder. The Fourier construction gives a limiting response in L², which justifies the cutoff and orthogonality estimates. Those estimates change the rescaled supremum by O(h²), preserving the −√π h correction. Dilation gives the sharp product constant E(t)²/4 for every t ≥ 0. The new independent Gaussian Rayleigh–Ritz script in verify/audit_a_check.py recovered E(0) = 3 and, using h = 1/64, 1/128, and 1/256, fitted the cubic and quartic coefficients as 11.335226 and −21.321755 against the predicted 11.335252 and −21.333333. Both verification scripts passed.
- **[Cold Audit B (gpt-6.3-astra, Independent Math + Novelty)] Verdict: PASS**: The proof is mathematically sound and establishes the stronger O(h⁵) remainder. I independently verified the angular reduction, form domains, compactness argument, uniform coercivity, Fourier construction of the limiting response, Gamma-function normalization, and both variational error estimates. The cubic and quartic coefficients are correct. The dilation argument establishes the optimal product constant for every t ≥ 0. Live literature searches found related sharp constrained inequalities and stability results, but no prior derivation of this finite-penalty expansion or result making it a routine corollary. The singular rescaling and controlled first correction constitute a substantive contribution.

## 3. Novelty Boundary & Prior-Work Comparison
Novelty appears credible. [Hamamoto (2023)](https://www.sciencedirect.com/science/article/pii/S0021782423000089) establishes the constrained endpoint. [Huang–Ozawa–Tong (2025)](https://arxiv.org/abs/2504.14176) revisit its scalar minimization problem. The 2026 papers by Do et al. address [sharp stability](https://arxiv.org/abs/2609.31579) and [second-order inequalities](https://arxiv.org/abs/2611.00362). The search uncovered no prior finite-penalty expansion with these coefficients. Five independently retrieved journal benchmarks support L2. In Journal of Spectral Theory, [Boutet de Monvel–Zielinski (2024)](https://ems.press/journals/jst/articles/14298231) derive three-term Rabi spectral asymptotics with greater technical breadth, [Corso–Weidl–Zeng (2025)](https://ems.press/journals/jst/articles/14299047) establish sharp Coulomb inequalities across dimensions, and [Mangoubi–Rosenblatt (2026)](https://ems.press/journals/jst/articles/14299379) demonstrate that a focused model-specific spectral result can merit publication. In Proceedings of the American Mathematical Society, [Jin–Tang–Fan–Yu](https://doi.org/10.1090/proc/17012) obtain a broader family of sharp constrained inequalities, while [Haslinger (2024)](https://doi.org/10.1090/proc/16963) provides a comparable short operator-theoretic uncertainty paper. The present contribution has a genuinely singular perturbation mechanism and explicit coefficients, but limited generality. L2 is defensible, with a concise presentation advisable for the backup. Both recommendations are saturation exceptions because the supplied ladder is truncated and contains no suitable unsaturated analysis journals. They retain their frozen levels and have different publishers.

### Specific Prior Results Checked Against This Theorem
- Hamamoto (2023) proves the exactly divergence-free constant 25/4 in dimension three and classifies the extremizers. https://doi.org/10.1016/j.matpur.2023.01.008
- Do, Duong, Lam, Lu and Nguyen (2026) establish sharp stability under the exact solenoidal constraint. https://arxiv.org/abs/2609.31579
- Do, Duong, Lam, Lu and Nguyen (2026) treat the second-order solenoidal inequality. https://arxiv.org/abs/2611.00362
- [Hamamoto, Sharp Uncertainty Principle inequality for solenoidal fields (2023)](https://www.sciencedirect.com/science/article/pii/S0021782423000089) establishes the exactly constrained endpoint and extremizers.
- [Huang, Ozawa and Tong, On a minimisation problem related to the solenoidal uncertainty (2025)](https://arxiv.org/abs/2504.14176) develops the one-dimensional constrained minimization argument and remainder identity.
- [Do et al., Optimal stability hierarchies of the Heisenberg Uncertainty Principle for solenoidal fields (2026)](https://arxiv.org/abs/2609.31579) establishes sharp stability under the exact solenoidal constraint.
- [Do et al., Second order Heisenberg Uncertainty Principle for solenoidal fields (2026)](https://arxiv.org/abs/2611.00362) treats the higher-order constrained inequality and its stability.

## 4. Reproducible Computational Verification
All verification scripts are bundled in `./verify/` and were executed by the host in isolation:

| Script | Command | Exit | Key Output |
|---|---|---:|---|
| `audit_a_check.py` | `python3 verify/audit_a_check.py` | `0` | `E(0) = 3.000000000000, forward slope at zero = 0.49997500 /  1/h        Ritz energy      inferred quartic    remainder/h^5   basis change/h^` |
| `check_main.py` | `python3 verify/check_main.py` | `0` | `E(0) = 3.0000000001 (exact 3) / Target coefficients 11.335252266 and -21.333333333 /   1/h    gap/h^3      (gap-a*h^3)/h^4     mesh change/h` |

## 5. Manuscript Build & Cold Referee Summary
- **LaTeX Build**: `pdflatex + bibtex` passed (`main.pdf`: `293,481` bytes, `0` undefined citations, `0` undefined references, `0` severe overfull boxes).
- **Cold Referee (`gpt-6.2-astra`)**: **`ACCEPT`** — The proof establishes both coefficients and the stated O(h⁵) remainder. The uniform spectral gap controls the normalization error, and the final cutoff and orthogonality estimates preserve the coefficient of h⁴. Dilation gives the sharp product constant E(t)²/4 for every t ≥ 0. The abstract and introduction accurately describe the results and use an appropriate scholarly tone.
- **Minor Items Flagged Before Journal Submission**:
  - The four references are relevant as described. I could not independently verify their publisher or arXiv records. At sign-off, check the author lists for arXiv:2609.31579 and arXiv:2611.00362 in particular. The entries give different first names for Do and Duong.

## 6. 20-Minute Human Expert Reading Map
1. Proposition 2.1 (3 minutes). Verify |⟨G,Φ⟩|² = 16/(9π). The even oscillator bound then gives 3 + 64/(9π) > 5 on G-perpendicular vectors in each pair. The trial perturbation and min–max argument give exactly one eigenvalue below 5 per pair.
2. Lemma 3.1 (3 minutes). Check the Rayleigh quotient of G + z* and the bound ε₀‖z*‖² ≤ S_h. Together they limit the difference between S_h and the true deficit to O(h⁶) once S_h = O(h³).
3. Proposition 4.1 (6 minutes). Check cancellation of the c/ρ singularity in p and the O(ε) boundary flux at the origin. Then track the two Fourier factors through ∫b₀ = c²∫J to obtain Γ(1/4)/(πΓ(3/4)).
4. Lemma 5.1 (4 minutes). Verify that the linear and quadratic forcing corrections combine through 2δ_h + δ_h² = f_h² − 1. Its integral against s⁻² is −√π h, which fixes the sign and size of the second coefficient.
5. Theorem 1.1, concluding proof in Section 5 (4 minutes). Check that testing with (λ²a₀,0) bounds the truncation cost using only a₀,b₀ ∈ L². After projection onto the constraint, the residual is O(h) in the dual form norm, so optimization changes R_h by O(h²). Multiplication by k²h³ gives the claimed O(h⁵) remainder.

---
_AI Assistance Transparency: This manuscript and verification dossier were developed with OpenAI Codex (`gpt-6.3-astra` / `gpt-6.2-astra`) under an isolated dual-model cold-audit pipeline. All artifacts are published openly for independent community inspection._

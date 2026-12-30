# Verification & Adversarial Audit Dossier
## `reuleaux-distance-energy-six-gaps`

> **Verification Status**: Automated Dual-Model Cold Audit (`gpt-6.2-astra` + `gpt-6.3-astra`) + Host LaTeX Build + Cold Referee (`MINOR_REVISION`) — **Pending Final Human Mathematician Sign-Off**.
> **Target Calibration**: **L2 (Electronic Transactions on Numerical Analysis)** · Backup: **L1 (Journal of Computational and Applied Mathematics)** · Desk-Reject Risk: `HIGH`

---

## 1. Main Theorem & Scope Integrity
- **Scope Narrowed from Motivating Problem**: `NO`
- **Proved Theorem**: The unique maximizing probability measure has three equal positive vertex atoms and an arclength density supported on exactly three closed central subarcs [g,π/3−g], with 0.000412<g<0.000414. The density is continuous and strictly positive on each closed subarc, including its inward endpoint limits. The potential is strictly below the maximal energy throughout all six open gaps.
- **Scope Audit Note**: Every original requirement is retained, including the precise gap bracket, positive inward density limits, three equal positive vertex atoms and strict potential inequality throughout all six gaps. The theorem additionally establishes uniqueness and continuity on the occupied subarcs. The manuscript appropriately credits Finch with the numerical discovery and local equation. Its original contribution is the rigorous continuum certification.

## 2. Adversarial Stress-Test Record (What Tried to Break This Proof)
### Caught & Resolved During Pipeline Review
- `2026-12-29T15:26:49Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T15:31:16Z` — `audit_b_done` flagged **`REVISE`** (next stage: `AUDIT`)
- `2026-12-29T15:31:30Z` — `audit_a_done` flagged **`REVISE`** (next stage: `PROVE`)
- `2026-12-29T15:38:52Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`

### Independent Cold-Review Clearances
- **[Cold Audit A (gpt-6.2-astra, Adversarial + Code)] Verdict: PASS**: The integer certificate passed on rerun. Its bounds certify opposite signs for Q at 0.000412 and 0.000414 and positive density up to the occupied endpoints. The single sign change of the extended density gives strict potential inequality at every interior gap point, including points arbitrarily close to either endpoint. Strict conditional negative definiteness then gives uniqueness. The new verify/audit_a_check.py independently solved U′=0 on the occupied arc and matched the vertex potential. Its finer run found g≈0.0004130981882, vertex mass 0.2993810637, and inward endpoint density 0.0004650983.
- **[Cold Audit B (gpt-6.3-astra, Independent Math + Novelty)] Verdict: PASS**: The proof rigorously establishes the claimed theorem. The geometric reduction, uniform quadrature estimates, weighted contraction, free-boundary sign change, strict gap inequality, potential matching and uniqueness argument all check out. Direct Python execution was blocked, so I independently reproduced both 600-node certificates using integer interval arithmetic in JavaScript. All bounds passed, with scaled gap integrals approximately −303.26455 and 251.37946. The closest prior work explicitly leaves rigorous certification open. The proof supplies a genuinely nontrivial resolution.

## 3. Novelty Boundary & Prior-Work Comparison
Fresh literature searches found no existing proof of the final theorem. [Finch (2026), §§4.2–4.4](https://arxiv.org/pdf/2612.01755) explicitly identifies the gaps as numerical evidence and leaves endpoint behavior unresolved. The manuscript therefore makes a genuine advance and resolves the full-support conjecture negatively. Finch's finest discrete gap estimate lies below the certified interval, a discrepancy worth explaining explicitly. Five independently retrieved journal benchmarks support the calibration. (1) [Junghanns and Laurita, ETNA 60 (2024)](https://doi.org/10.1553/etna_vol60s541) develop weighted-space stability and convergence theory for corner-domain boundary integral equations, with considerably broader methodological scope. (2) [Djukić, Fermo and Mutavdžić Djukić, ETNA 61 (2024)](https://doi.org/10.1553/etna_vol61s51) develop averaged Nyström interpolants for a class of Fredholm equations. The present paper delivers stronger problem-specific certification but less generality. (3) [Díaz de Alba and Pes, ETNA 61 (2024)](https://doi.org/10.1553/etna_vol61s105) combine a specialized integral model with quadrature and regularization. The present paper has a stronger exact mathematical conclusion. (4) [Ma and Stynes, JCAM 454 (2025)](https://doi.org/10.1016/j.cam.2024.116164) analyze product-integration Nyström methods for variable-exponent weak singularities, offering greater algorithmic transferability. (5) [Cavoretto et al., JCAM 474 (2026)](https://doi.org/10.1016/j.cam.2025.116968) establish convergence of an RBF-based Fredholm solver and compare implementations. The present work instead establishes rigorous numerical bounds sufficient to settle a conjecture. L2 is defensible but ambitious. The [ETNA scope](https://etna.ricam.oeaw.ac.at/scope/) requires computational novelty for application-focused papers, creating substantial editorial risk. The weighted contraction and validated free-boundary procedure should be foregrounded. L1 is a credible fallback. I independently reproduced both finite-lemma meshes using integer interval arithmetic, obtaining scaled endpoint values approximately -303.264551 and 251.379455. The supplied Python listing was truncated and workspace execution was blocked, so the authors' actual implementation remains unaudited.

### Specific Prior Results Checked Against This Theorem
- Björck (1956) established the classical uniqueness and equilibrium conditions. The proof also derives the required optimality criterion independently. Bibliographic details were checked against Crossref and the attribution against Finch. https://doi.org/10.1007/BF02589412
- Larcher, Schmid and Wolf (2000), Example 1. Finch §6 explicitly attributes the full-support conjecture to this example. The DOI record was verified, but the original full text was unavailable for direct inspection. https://doi.org/10.1023/A:1006773702255
- Finch (2026), §§4.2–4.4, 7 and Appendix A.2, reports numerical gaps and potential dips, derives the local density equation, and leaves rigorous certification open. https://arxiv.org/pdf/2612.01755
- [Finch (2026), When Positivity Matters II: Reuleaux Triangle](https://arxiv.org/pdf/2612.01755), §§4.2–4.4 and 7. Numerical discovery of the gaps and potential dips, with rigorous certification and endpoint behavior left open.
- [Larcher, Schmid and Wolf (2000), On the Approximation of Certain Mass Distributions Appearing in Distance Geometry](https://doi.org/10.1023/A:1006773702255), Example 1. Earlier numerical investigation and full-support conjecture.
- [Björck (1956), Distributions of Positive Mass, Which Maximize a Certain Generalized Energy Integral](https://doi.org/10.1007/BF02589412). Classical uniqueness and equilibrium theory.
- [Finch (2026), When Positivity Matters III: Two Quartics and Two Sextics](https://arxiv.org/pdf/2612.11539). Related smooth-curve theory does not establish the claimed Reuleaux triangle theorem.

## 4. Reproducible Computational Verification
All verification scripts are bundled in `./verify/` and were executed by the host in isolation:

| Script | Command | Exit | Key Output |
|---|---|---:|---|
| `audit_a_check.py` | `python3 verify/audit_a_check.py` | `0` | `order=12, g=0.0004130981941, atom=0.2993810637, edge=0.0004650995, energy=0.667527736432366, support spread=6.65e-17, min dip=-1.223e-11 / o` |
| `check_main.py` | `python3 verify/check_main.py` | `0` | `panels 25 nodes 600 / residual 15482811724775916739407006 / 10^40 / mass 27668853699299370101538242276766940532864 / 10^40 / weighted norm 5` |

## 5. Manuscript Build & Cold Referee Summary
- **LaTeX Build**: `pdflatex + bibtex` passed (`main.pdf`: `281,201` bytes, `0` undefined citations, `0` undefined references, `0` severe overfull boxes).
- **Cold Referee (`gpt-6.2-astra`)**: **`MINOR_REVISION`** — Theorem 1.1 is sound on the supplied evidence. An independent integer-interval computation verified every bound in Lemma 3.1, including scaled gap sums of approximately −303.26455 and 251.37946. The residual estimates preserve both signs, and the proof establishes strict potential inequality at every interior point of each gap. The abstract and introduction accurately describe the result and use appropriate scholarly language. The supplied text ends mid-citation after the main proof, and workspace access was blocked, so the appendix as written, the closing discussion, and the AI-assistance disclosure remain unreviewed.
- **Minor Items Flagged Before Journal Submission**:
  - Before sign-off, inspect the closing discussion and confirm that the compiled manuscript includes an accurate disclosure of the AI assistance used. The independent computation confirms the finite inequalities, but the appendix’s reproduction instructions still need a read-through.
  - The bibliography is internally consistent. Verify Finch’s arXiv identifier and cited sections against the preprint, particularly whether the full-support conjecture is stated in Larcher, Schmid, and Wolf’s Example 1 or attributed to them by Finch. External citation records were unavailable for this review.

## 6. 20-Minute Human Expert Reading Map
1. Proposition 2.2 (4 minutes). Trace the factor of two from the same-arc derivative jump and check the midpoint normalization. Together they give V(0) = −4Q(g), the scalar condition used to match the vertex potential.
2. Lemmas 3.1 and 3.2 (5 minutes). Compare the appendix’s two mesh constructions and floor operations with the definitions. Check that the Taylor bound covers both the kernel and the continued Nyström function on the complex disks.
3. Lemma 4.1 and Proposition 4.2 (4 minutes). Follow the weighted residual estimate through the extension to the vertex. The resulting error in Q is below 10⁻¹⁸. Then check the moving-lower-limit estimate that keeps the density positive throughout the bracket.
4. Lemma 5.1 and Theorem 1.1 (4 minutes). Check the reflected derivative terms in F_s and the monotonicity of the shifted sine ratio. These give strict potential deficit arbitrarily close to both gap endpoints.
5. Lemma 2.1 and Theorem 1.1 (3 minutes). Verify that normalization gives I(μ) = M/Z and that strict negativity of the energy on nonzero mass-zero signed measures yields uniqueness among all probabilities on R.

---
_AI Assistance Transparency: This manuscript and verification dossier were developed with OpenAI Codex (`gpt-6.3-astra` / `gpt-6.2-astra`) under an isolated dual-model cold-audit pipeline. All artifacts are published openly for independent community inspection._

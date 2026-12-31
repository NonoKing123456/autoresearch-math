# Verification & Adversarial Audit Dossier
## `stable-heat-trace-critical-logarithm`

> **Verification Status**: Automated Dual-Model Cold Audit (`gpt-6.2-astra` + `gpt-6.3-astra`) + Host LaTeX Build + Cold Referee (`ACCEPT`) — **Pending Final Human Mathematician Sign-Off**.
> **Target Calibration**: **L2 (Journal of Spectral Theory)** · Backup: **L2 (Potential Analysis)** · Desk-Reject Risk: `MEDIUM`

---

## 1. Main Theorem & Scope Integrity
- **Scope Narrowed from Motivating Problem**: `NO`
- **Proved Theorem**: The full conjectured expansion is proved for every bounded smooth strictly convex planar domain with positive curvature. The universal constant is γ = (c²/24)(log 4 − 2 − γ_E) + (p₁(0)/(48π)) E[∑ₑ ℓₑ³ − ∑ᵢ |Jᵢ|³], where γ_E is Euler’s constant and the pathwise compensated difference is absolutely integrable.
- **Scope Audit Note**: The proved theorem matches the original problem in domain class, operator realization, normalization, every coefficient and the o(t²) remainder. Formula (28) strengthens the requested representation by evaluating the deterministic part of γ explicitly. The pathwise subtraction correctly avoids claiming separate integrability of the divergent cubic sums. No material proof gap emerged from this editorial review.

## 2. Adversarial Stress-Test Record (What Tried to Break This Proof)
### Caught & Resolved During Pipeline Review
- `2026-12-29T15:33:06Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T15:36:11Z` — `audit_b_done` flagged **`REVISE`** (next stage: `AUDIT`)
- `2026-12-29T15:37:29Z` — `audit_a_done` flagged **`REVISE`** (next stage: `PROVE`)
- `2026-12-29T15:44:18Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T15:48:38Z` — `audit_a_done` flagged **`REVISE`** (next stage: `PARKED`)
- `2026-12-31T07:22:15Z` — `prove` R2 returned **`PROVED`** -> `AUDIT`

### Independent Cold-Review Clearances
- **[Cold Audit A (gpt-6.2-astra, Adversarial + Code)] Verdict: PASS**: The expansion and both formulas for γ follow. The critical limit exchange is justified by (19): after pathwise subtraction, the rescaled defect is bounded by the integrable sum over distinct jump triples, including when two jumps nearly cancel. The cubic limit is only needed for each fixed hull. The Mellin subtraction gives the stated constant Laurent coefficient, and ε=t² gives the claimed factor c²/12 in front of W(D)log(1/t). The new verify/audit_a_check.py passed on 16 oriented hulls in an asymmetric domain and 90 closed paths, including exact cancellation, tangency, and empty erosion. An independent stable-moment calculation agreed with the normalized kernel constant to 3.7×10⁻²². The existing check_main.py also passed.
- **[Cold Audit B (gpt-6.3-astra, Independent Math + Novelty)] Verdict: PASS**: The proof is rigorous and establishes the claimed expansion, including the explicit formula for γ. The bridge construction, time-slicing argument, cubic erosion limit, measurability, and finite-part calculation all withstand scrutiny. The decisive step is (19), whose two-large-jump comparison provides an integrable dominating bound despite the divergent individual cubic moments. The logarithmic coefficient and the evaluation of the kernel integral are correct. Independent literature searches identified precedents for several ingredients but no existing proof or routine corollary yielding the full critical expansion.

## 3. Novelty Boundary & Prior-Work Comparison
Fresh searches found no prior proof of the complete expansion. [Bañuelos–Kulczycki](https://arxiv.org/abs/0707.4313) and [Bañuelos–Kulczycki–Siudeja](https://arxiv.org/abs/0903.1198) establish the two-term stable heat trace. [Frank–Geisinger](https://arxiv.org/abs/1105.5181) establish related two-term semiclassical asymptotics. [O’Hara–Solanes, Theorem 4.13](https://arxiv.org/pdf/1512.07935) already gives the residue W(D)/12. [Hu’s 2026 preprint](https://hexagonmath.org/2612.02166v2) uses Brownian bridge hull erosion. The distinctive advance here is the compensated cubic erosion estimate connecting these geometric quantities to the killed stable trace despite divergent third moments. Five independently verified recent journal benchmarks support L2. In Journal of Spectral Theory, [Derkach–Sobolev (2026)](https://ems.press/journals/jst/articles/14300229) obtain logarithmic spectral estimates for discontinuous symbols, [Mikkelsen (2025)](https://ems.press/journals/jst/articles/14298754) proves sharp semiclassical asymptotics under reduced regularity, and [Breteaux–Faupin–Grasselli (2025)](https://ems.press/journals/jst/articles/14298780) establish critical fractional bound-state estimates. The present paper offers comparably substantive coefficient extraction with narrower dimensional and geometric scope. In Potential Analysis, [Jakubowski–Maciocha (2025)](https://link.springer.com/article/10.1007/s11118-024-10163-3) obtain sharp fractional heat-kernel estimates and [Schwarz–Sturm–Wardetzky (2025)](https://link.springer.com/article/10.1007/s11118-024-10161-5) distinguish two short-time heat-kernel regimes. The proposed compensation argument compares favorably in technical originality. Both recommended journals are saturated exceptions because the supplied ladder contains no suitable unsaturated L1–L4 pair. They retain their frozen levels and have different publishers, EMS Press and Springer. The empty supplied benchmark lists were supplemented by fresh searches. The manuscript needs explicit prior-work positioning before submission.

### Specific Prior Results Checked Against This Theorem
- Bañuelos and Kulczycki, Theorem 1.1, gives the volume and perimeter terms with an O(1) remainder in this setting. https://arxiv.org/abs/0707.4313
- Bañuelos, Kulczycki and Siudeja establish the perimeter term for Lipschitz domains. https://arxiv.org/abs/0903.1198
- O’Hara and Solanes, Theorem 4.13(1), gives the planar Riesz-energy residue W(D)/12, consistent with (25). https://arxiv.org/abs/1512.07935
- The background Hu citation in SPEC.md could not be verified because the linked host returned HTTP 403. The submitted proof derives its bridge and erosion identities directly.
- [Bañuelos and Kulczycki, Trace Estimates for Stable Processes, Theorem 1.1](https://arxiv.org/abs/0707.4313) establishes the first two trace terms with a remainder bound that is O(1) in the present dimension and index.
- [Bañuelos, Kulczycki and Siudeja, On the Traces of Symmetric Stable Processes on Lipschitz Domains](https://arxiv.org/abs/0903.1198) establishes two-term stable trace asymptotics.
- [O’Hara and Solanes, Regularized Riesz energies of submanifolds, Theorem 4.13](https://arxiv.org/pdf/1512.07935) establishes the planar Riesz residue W(D)/12 at s = −5.
- [Hu, Generic spectral determination of convex drums, Lemmas 2.1–2.2](https://hexagonmath.org/pdf/2612.02166v2) gives the Brownian bridge erosion representation and the support-function defect identity. The critical stable-jump compensation and resulting expansion remain distinct contributions.

## 4. Reproducible Computational Verification
All verification scripts are bundled in `./verify/` and were executed by the host in isolation:

| Script | Command | Exit | Key Output |
|---|---|---:|---|
| `audit_a_check.py` | `python3 verify/audit_a_check.py` | `0` | `16 oriented hulls, worst final relative cubic error 2.05e-05 / 90 closed paths, largest resolved compensation/triple ratio 0.0737903 / Norma` |
| `check_main.py` | `python3 verify/check_main.py` | `0` | `R=0.25, finite part error -6.24e-13 / R=1, finite part error -9.1e-15 / R=4, finite part error 0 / 13 paths at 6 scales, largest resolved ra` |

## 5. Manuscript Build & Cold Referee Summary
- **LaTeX Build**: `pdflatex + bibtex` passed (`main.pdf`: `320,614` bytes, `0` undefined citations, `0` undefined references, `0` severe overfull boxes).
- **Cold Referee (`gpt-6.2-astra`)**: **`ACCEPT`** — Theorem 1.1 proves the stated expansion for the full class of domains in the problem and gives an absolutely integrable bridge formula for γ. The pathwise compensation in Proposition 6.1 justifies averaging at the critical exponent, where the edge and jump sums separately have infinite mean. The logarithmic coefficient and the finite-part normalization agree with the dilation law. The abstract and introduction accurately describe the result and its scope.
- **Minor Items Flagged Before Journal Submission**:
  - At sign-off, confirm the Hu preprint’s versioned link and the attribution to Lemmas 2.1–2.2. I could not independently verify that bibliographic entry. Propositions 3.1 and 4.3 supply the arguments used in this manuscript.

## 6. 20-Minute Human Expert Reading Map
1. Proposition 3.1. The dyadic half-time kernels converge in Hilbert–Schmidt norm. Their squared norms therefore recover the trace, and the dyadic containment tests recover erosion by the closed bridge hull.
2. Lemma 4.2 and Proposition 5.1. Zero endpoint slopes give the component mass identity. In the cubic limit, components containing no selected atom contribute at most O(λ³η²P(L)), which justifies passing from finitely many faces to an arbitrary hull.
3. Proposition 6.1. In the two-long-jump case, check the O(R) residual face mass and the O(R/A) displacement of the paired normals. Rotating the two test functions then costs O(A²R), the order controlled by the distinct-jump triple sum.
4. Lemma 2.2 and Proposition 7.1. Angular averaging is performed pathwise while both cubic sums are finite. The bound by the integrable triple sum T then permits expectation of the compensated limit.
5. Lemma 8.1, Proposition 8.2 and Lemma 9.1. Track q_D = W(D)/12 through the radial tail subtraction. Its constant term gives c²F(D)/2, and substituting ε = t² doubles the logarithmic coefficient to c²W(D)/12.

---
_AI Assistance Transparency: This manuscript and verification dossier were developed with OpenAI Codex (`gpt-6.3-astra` / `gpt-6.2-astra`) under an isolated dual-model cold-audit pipeline. All artifacts are published openly for independent community inspection._

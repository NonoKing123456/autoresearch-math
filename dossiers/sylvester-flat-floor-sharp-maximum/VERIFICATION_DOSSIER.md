# Verification & Adversarial Audit Dossier
## `sylvester-flat-floor-sharp-maximum`

> **Verification Status**: Automated Dual-Model Cold Audit (`gpt-6.2-astra` + `gpt-6.3-astra`) + Host LaTeX Build + Cold Referee (`ACCEPT`) — **Pending Final Human Mathematician Sign-Off**.
> **Target Calibration**: **L4 (Journal of the European Mathematical Society)** · Backup: **L4 (Duke Mathematical Journal)** · Desk-Reject Risk: `HIGH`

---

## 1. Main Theorem & Scope Integrity
- **Scope Narrowed from Motivating Problem**: `NO`
- **Proved Theorem**: The sharp maximum satisfies 0.1417923157813867870 < C₃ < 0.1417923157813867872. The unique maximizer is f*(x)=u(|2x−1|)/∫₀¹u(s)ds, where u is determined by the unique shooting solution of equations (1)–(2) in PROOF_NOTE.md. It is positive, symmetric, smooth and strictly concave. Every admissible g satisfies Q₃(g) ≤ C₃ − ‖g−f*‖₂²/400.
- **Explicitly Remaining Open**: None for the original problem.
- **Scope Audit Note**: The theorem resolves the entire original optimization problem, including uniqueness, symmetry, strict concavity and smoothness. It additionally establishes global quadratic stability and a rigorous numerical enclosure, which I independently reproduced using exact rational arithmetic. The distinction between subprisms and unrestricted flat-floor convex sets is explicit and correct. The counterexample disproves the broader conjectured upper bound without claiming to optimize over that broader class.

## 2. Adversarial Stress-Test Record (What Tried to Break This Proof)
### Caught & Resolved During Pipeline Review
- `2026-12-29T14:14:04Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T14:16:39Z` — `audit_a_done` flagged **`REVISE`** (next stage: `AUDIT`)
- `2026-12-29T14:16:52Z` — `audit_b_done` flagged **`REVISE`** (next stage: `PROVE`)
- `2026-12-29T14:19:48Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T14:22:24Z` — `audit_a_done` flagged **`REVISE`** (next stage: `PARKED`)
- `2026-12-31T06:21:55Z` — `prove` R2 returned **`PROVED`** -> `AUDIT`

### Independent Cold-Review Clearances
- **[Cold Audit A (gpt-6.2-astra, Adversarial + Code)] Verdict: PASS**: The proof establishes the claimed enclosure 0.1417923157813867870 < C₃ < 0.1417923157813867872 and the unique positive, symmetric, smooth, strictly concave maximizer. The shooting argument proves existence. Every root in the stated interval yields a stationary roof, and the global 1/400 stability bound forces those roofs to coincide. The normalized roof then determines the shooting parameter uniquely. I wrote and ran a new independent verifier in verify/audit_a_check.py. Exact arithmetic confirmed the cubic formula on asymmetric polygonal roofs, the kernel identity including both endpoint tents, the shooting barriers, and the numerical enclosure via cap integration. Both verification scripts passed.
- **[Cold Audit B (gpt-6.3-astra, Independent Math + Novelty)] Verdict: PASS**: The proof is rigorous and establishes the claimed sharp maximum, uniqueness, regularity, and quantitative stability. I independently verified the probability functional, centered-kernel estimate, shooting bounds, stationarity identities, and rational certificate. Exact arithmetic reproduces the stated enclosure and the explicit improvement of 1/500 over the square. The literature search found no equivalent theorem or routine derivation from prior results. The global remainder estimate and its application to the shooting solution constitute a substantive novel contribution.

## 3. Novelty Boundary & Prior-Work Comparison
Fresh searches found no prior proof of the sharp maximum or optimizer. [Marckert–Morin, EJP 2026](https://doi.org/10.1214/26-EJP1563) establishes the two-point theory and explicitly conjectures the square upper bound for n≥3. This manuscript refutes it and solves the three-point subprism optimization. [Kabluchko–Panzo, DCG 2026](https://doi.org/10.1007/s00454-026-00820-2) treats combinatorial-type probabilities across several distributions and dimensions, offering greater breadth but a different extremal problem. Against L4 benchmarks, [Adamczak et al., JEMS 2024](https://ems.press/journals/jems/articles/14298440) develops a family of stochastic isoperimetric inequalities, [Milman, JEMS 2025](https://ems.press/journals/jems/articles/12753574) introduces a geometric framework for the log-Minkowski problem, and [Cossarini–Sabourau, JEMS 2024](https://ems.press/journals/jems/articles/10525921) proves a sharp geometric inequality through probabilistic discretization. [Nicola–Riccardi–Tilli, Duke 2026](https://doi.org/10.1215/00127094-2025-0070) is comparable in its equality and stability structure but resolves a more established conjecture with additional applications. [Deng–Sun–Wei, Duke 2025](https://doi.org/10.1215/00127094-2024-0026) delivers substantially deeper quantitative stability machinery. The present paper merits strong L2 to plausible L3 specialist placement. Its principal contribution is the global variational certificate for a previously unidentified extremizer. Both nominated journals are ambitious L4 choices forced by the supplied saturation exclusions and truncated ladder. Neither constitutes a realistic low-risk fallback. The closest realistic benchmarks are Discrete & Computational Geometry and Electronic Journal of Probability, both excluded by the saturation preference.

### Specific Prior Results Checked Against This Theorem
- Jean-François Marckert and Ludovic Morin, The Sylvester question in ℝᵈ: convex sets with a flat floor (2026). Theorem 1.5 gives the two-point subprism bounds, Proposition 3.4 gives Q₃(square) = 5/36, and Conjecture 1.8 proposes the square upper bound contradicted by the explicit roof in this proof. https://arxiv.org/pdf/2411.08456v2
- Marckert and Morin (2026), [The Sylvester question in ℝᵈ: convex sets with a flat floor](https://arxiv.org/pdf/2411.08456v2), Theorem 1.5, Conjecture 1.8, and Proposition 3.4. The paper establishes the two-point optimization and conjectures the square upper bound that the submitted proof disproves for three points.
- [Conditioning random points by the number of vertices of their convex hull: the bi-pointed case](https://arxiv.org/abs/2510.26330) studies conditioned convex chains and asymptotic limit shapes in triangles. Its optimization problem does not establish the submitted finite-sample extremal theorem.

## 4. Reproducible Computational Verification
All verification scripts are bundled in `./verify/` and were executed by the host in isolation:

| Script | Command | Exit | Key Output |
|---|---|---:|---|
| `audit_a_check.py` | `python3 verify/audit_a_check.py` | `0` | `Both geometric and cubic volumes agree on all polygon tests. / Independent cap certificate: Q(q) = 0.1417923157813867870955745066 variance =` |
| `check_main.py` | `python3 verify/check_main.py` | `0` | `m lower bound 0.362404970638406963406963406963 / Q(q) 0.141792315781386787095574506567 / variance 5.57701717054199027358415971626E-21 / uppe` |

## 5. Manuscript Build & Cold Referee Summary
- **LaTeX Build**: `pdflatex + bibtex` passed (`main.pdf`: `281,770` bytes, `0` undefined citations, `0` undefined references, `0` severe overfull boxes).
- **Cold Referee (`gpt-6.2-astra`)**: **`ACCEPT`** — The proof establishes the unique maximizer, the stated stability inequality with its equality case, and the strict enclosure of C₃. The global comparison applies to asymmetric competitors and roofs that vanish at an endpoint. I independently checked the rational certificate using the cubic formula directly for P(q) and obtained the claimed enclosure. The introduction correctly distinguishes the sharp result for subprisms from the counterexample to the conjecture for the larger class. The scholarly tone is appropriate.
- **Minor Items Flagged Before Journal Submission**:
  - Both citations are identifiable and relevant. I could not independently verify the numbered references against version 2 of the Marckert–Morin preprint. At sign-off, check Theorem 1.5, Conjecture 1.8, Theorem 3.1, and Proposition 3.4 against that version.

## 6. 20-Minute Human Expert Reading Map
1. Proposition 2.1 and Corollary 2.2. Check the factor of two from ordering the samples and the two chord inequalities used to integrate the positive parts. Substitution of t = 2/5 gives the explicit excess 1/500 over the square.
2. Lemma 3.2 and Proposition 3.1. Follow the reduction to triangular roofs, including the two endpoint tents. The centred kernel bound is strictly below 43/200. Applying it at the cubic remainder’s base point 2p+g explains both the stability coefficient and its strictness for g ≠ f*.
3. Lemma 4.1. Check the identity for (wv)′ and the resulting strict bounds on v(s)/s. They exclude first contact with either barrier, keep w positive through s = 1, and give opposite signs for the shooting residual at the two parameter endpoints.
4. Theorem 1.1. The shooting condition fixes the integration constant in 6m_F = w. After normalization, m_{f*} ≥ 13/40 makes the global comparison applicable. Uniqueness of the maximizing roof then determines b from its centre-normalized profile.
5. Theorem 1.1, numerical enclosure in Section 5. My exact arithmetic gives 5.577 × 10⁻²¹ ≤ V < 5.578 × 10⁻²¹. Using P(q) ≤ C₃ ≤ P(q)+15V puts both endpoints strictly inside the published interval.

---
_AI Assistance Transparency: This manuscript and verification dossier were developed with OpenAI Codex (`gpt-6.3-astra` / `gpt-6.2-astra`) under an isolated dual-model cold-audit pipeline. All artifacts are published openly for independent community inspection._

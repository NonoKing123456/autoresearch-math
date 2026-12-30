# Verification & Adversarial Audit Dossier
## `metric-tree-heat-content-equal-broom`

> **Verification Status**: Automated Dual-Model Cold Audit (`gpt-6.2-astra` + `gpt-6.3-astra`) + Host LaTeX Build + Cold Referee (`MINOR_REVISION`) — **Pending Final Human Mathematician Sign-Off**.
> **Target Calibration**: **L2 (Journal of Spectral Theory)** · Backup: **L2 (Potential Analysis)** · Desk-Reject Risk: `MEDIUM`

---

## 1. Main Theorem & Scope Integrity
- **Scope Narrowed from Motivating Problem**: `NO`
- **Proved Theorem**: For every admissible rooted metric tree T, Q_T(t) ≤ Q_B(t) for every t > 0. Equality at any positive time holds if and only if T is rooted-isometric to the equal broom B.
- **Scope Audit Note**: The final theorem exactly matches the original problem, including the full parameter range, at most n nonroot leaves, zero-length stems, every positive time and rigidity from equality at a single time. No scope reduction or overclaim is apparent. The supplied proof excerpt ends during Lemma 2 and local file access was blocked. I independently checked the central merging mechanism from the displayed identities, but this assessment does not certify the complete manuscript.

## 2. Adversarial Stress-Test Record (What Tried to Break This Proof)
### Caught & Resolved During Pipeline Review
- `2026-12-29T13:04:51Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T13:07:54Z` — `audit_a_done` flagged **`REVISE`** (next stage: `AUDIT`)
- `2026-12-29T13:08:18Z` — `audit_b_done` flagged **`REVISE`** (next stage: `PROVE`)
- `2026-12-29T13:11:07Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`

### Independent Cold-Review Clearances
- **[Cold Audit A (gpt-6.2-astra, Adversarial + Code)] Verdict: PASS**: The proof establishes strict inequality at every positive time for every tree other than the equal broom. When d<H, the second branch supplies a measure with a positive lower bound near each positive time, and convolution through the common stem preserves that bound. When d=H, equality in the path-length bound forces exactly n disjoint arms of length H beyond the stem. This covers a zero-length stem, tied branch heights, and unused leaf allowance. The new verify/audit_a_check.py independently computed six exact heat-content moments per tree and passed 46 equality cases and 768 strict cases, including all 4,608 Gram determinant checks. I also reproduced the original 588 time comparisons and 1,932 exact merger checks. The cited theorems have the stated scopes.
- **[Cold Audit B (gpt-6.3-astra, Independent Math + Novelty)] Verdict: PASS**: The proof is rigorous and establishes the claimed strict comparison at every positive time. The transform closure, semigroup arguments, flux identities, Taylor remainders, merging inequality and induction all check out, including unused leaves, zero-length stems and the equality case. The finite-broom merging inequality supplies a genuinely nontrivial positivity argument beyond the known resolvent comparison. Live literature searches and inspection of both cited preprints revealed no existing proof or routine corollary establishing the full theorem.

## 3. Novelty Boundary & Prior-Work Comparison
Fresh searches found no existing proof of the exact fixed-leaf heat-content theorem. Schubr's [length–inradius preprint](https://research.luminaryoddities.org/LO-2026-0163), Theorem 7.6, establishes the unrestricted supremum. His [bounded-complexity preprint](https://research.luminaryoddities.org/LO-2026-0639), Theorems 13.1 and 18.1, establishes asymptotic heat deficits and the exact resolvent optimizer. Neither implies the claimed pointwise comparison. The positive-measure merging argument is a substantive advance. Six published benchmarks support L2 calibration. (1) [Bifulco–Täufer, EJP 2025](https://doi.org/10.1214/25-EJP1414) establishes extremal-time heat comparisons on broader graph classes. The present theorem achieves all-time comparison under stronger geometric constraints. (2) [Kirilov, JST 2026](https://ems.press/journals/jst/articles/14300007) provides a focused spectral characterization on metric trees, comparable in specialization. (3) [Hofmann–Kennedy–Serio, JST 2023](https://ems.press/journals/jst/articles/12474483) develops substantially broader spectral optimization theory for unbounded metric graphs. (4) [Hua–Yadin, JST 2024](https://ems.press/journals/jst/articles/14297966) establishes universal eigenvalue inequalities across several graph families, with broader methodological reach. (5) [Camilli, Potential Analysis 2025](https://link.springer.com/article/10.1007/s11118-025-10192-6) proves heat-equation inequalities on metric stars, supporting the suitability of a focused graph-diffusion paper. (6) [Palmer–Sarrion-Pedralva, Potential Analysis](https://link.springer.com/article/10.1007/s11118-022-10058-1) establishes exit-time moment and eigenvalue comparisons on geodesic balls, providing a related potential-theoretic benchmark. The result merits specialist consideration, but its dependence on Schubr's recent framework and its single constrained extremal problem weaken the case for L3. The primary and backup publishers are EMS Press and Springer, respectively.

### Specific Prior Results Checked Against This Theorem
- Scott Schubr, Sharp length–inradius bounds and heat-content stability on compact metric graphs, edition 27. Lemmas 7.3–7.5 give the root-response and common-stem precedent. Theorem 7.6 gives the unrestricted heat-content supremum. https://research.luminaryoddities.org/LO-2026-0163/v/27
- Scott Schubr, Extremal torsion, resolvents and heat content on metric graphs with bounded edges, leaves and cycles, edition 5. Theorem 18.1 gives the exact finite-leaf resolvent optimizer. Theorem 13.1 gives a heat-content deficit as the complexity cap tends to infinity. Neither establishes the claimed pointwise finite-leaf comparison. https://research.luminaryoddities.org/LO-2026-0639/v/5
- [Schubr, Extremal torsion, resolvents and heat content on metric graphs with bounded edges, leaves and cycles, edition 5, Theorems 13.1 and 18.1](https://research.luminaryoddities.org/LO-2026-0639/v/5/files/extremal_torsion_resolvents_heat_content_metric_graphs_bounded_edges_leaves_cycles_ed5.pdf) establishes the asymptotic heat deficit and exact finite-leaf resolvent optimization.
- [Schubr, Sharp length–inradius bounds and heat-content stability on compact metric graphs, edition 27, Lemmas 7.3–7.5 and Theorem 7.6](https://research.luminaryoddities.org/LO-2026-0163/v/27/files/sharp_length_inradius_bounds_heat_content_stability_compact_metric_graphs_ed27.pdf) establishes the unrestricted heat envelope and common-stem comparison.
- [Bifulco and Täufer, Faber–Krahn inequality for the heat content on quantum graphs via random walk expansion](https://arxiv.org/abs/2501.09693) addresses the length-only interval comparison at extremal times.

## 4. Reproducible Computational Verification
All verification scripts are bundled in `./verify/` and were executed by the host in isolation:

| Script | Command | Exit | Key Output |
|---|---|---:|---|
| `audit_a_check.py` | `python3 verify/audit_a_check.py` | `0` | `Exact heat moments: 46 equality and 768 strict tree/allowance cases passed, including 4608 positive Gram determinants.` |
| `check_main.py` | `python3 verify/check_main.py` | `0` | `exp(k) = 101/100: 966 exact comparisons passed / exp(k) = 2: 966 exact comparisons passed` |

## 5. Manuscript Build & Cold Referee Summary
- **LaTeX Build**: `pdflatex + bibtex` passed (`main.pdf`: `250,303` bytes, `0` undefined citations, `0` undefined references, `0` severe overfull boxes).
- **Cold Referee (`gpt-6.2-astra`)**: **`MINOR_REVISION`** — The mathematical argument supports Theorem 1.1, including rigidity at a single positive time. The decisive step is Lemma 4.2, where the interval from a second branch gives strict positivity at every positive time. The supplied text ends midway through the induction in Section 5. The preceding results suffice to complete it as described below, but I could not inspect the compiled ending or its AI-assistance disclosure. The abstract and introduction state the scope accurately and use appropriate scholarly language.
- **Minor Items Flagged Before Journal Submission**:
  - Supply the final pages for sign-off and confirm that they include an accurate account of the AI assistance used. The review copy stops at “Write a=d(o,v)”.
  - The bibliography identifies both Schubr preprints by edition. I could not independently verify the cited texts. Check Theorem 7.6 in edition 27 and Theorems 13.1 and 18.1 in edition 5, especially the assertion that Theorem 18.1 uses precisely the same admissible class.

## 6. 20-Minute Human Expert Reading Map
1. Lemmas 3.1 and 3.2. Verify that the interval factor p_{I_x}/z has continuous, strictly positive density −Q′_{I_x}(t) for x>0. In the height comparison, check the separate c=0 argument, where cancellation of c would be invalid.
2. Lemmas 4.1 and 4.2. Check both Taylor signs and the identity for E_j. For the index with c_j=0, E_j=NG(d)/z has support reaching zero when 0<d<H. Its product with F(x_j)/k gives the required lower bound on every compact interval of positive times.
3. Proposition 4.3. After retaining one longest interval, verify that the remaining weights sum to n−1 and their weighted lengths sum to ℓ−H, including unused leaves. The interval from the second branch supplies the strict term even when the two greatest heights coincide.
4. Theorem 1.1 and Lemma 2.1(iv). At the first branch, remove the stem of length a and apply induction to each child tree with its actual leaf count. The residual height H=R−a and length ℓ=L−a give d=(ℓ−H)/(n−1)=b. If d<H, Proposition 4.3 gives strictness, which survives reattaching the stem and passes to heat content by Lemma 2.1(iv). If d=H, then ℓ=nH, so equality in the leaf-path length bound forces the residual tree to be an n-star. Reattaching the stem gives exactly B, including when a=0.

---
_AI Assistance Transparency: This manuscript and verification dossier were developed with OpenAI Codex (`gpt-6.3-astra` / `gpt-6.2-astra`) under an isolated dual-model cold-audit pipeline. All artifacts are published openly for independent community inspection._

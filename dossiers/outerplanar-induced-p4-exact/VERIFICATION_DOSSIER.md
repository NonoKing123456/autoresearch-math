# Verification & Adversarial Audit Dossier
## `outerplanar-induced-p4-exact`

> **Verification Status**: Automated Dual-Model Cold Audit (`gpt-6.2-astra` + `gpt-6.3-astra`) + Host LaTeX Build + Cold Referee (`MINOR_REVISION`) — **Pending Final Human Mathematician Sign-Off**.
> **Target Calibration**: **L2 (Journal of Graph Theory)** · Backup: **L2 (Electronic Journal of Combinatorics)** · Desk-Reject Risk: `MEDIUM`

---

## 1. Main Theorem & Scope Integrity
- **Scope Narrowed from Motivating Problem**: `NO`
- **Proved Theorem**: For every sufficiently large n, the maximum induced P₄ count among n-vertex outerplanar graphs is ⌊n²/2⌋ − 2n. In the word notation of PROOF_NOTE.md, the unique even-order extremizer is P^(r−1) for n=2r. For n=2r+1, the complete list up to isomorphism is 0P^(r−1), EP^(r−1), and P^i TET P^(r−3−i) for 0≤i≤⌊(r−3)/2⌋. Quantitative stability is also proved.
- **Scope Audit Note**: The stated theorem fully resolves the original sufficiently-large-n problem, including the conjectured unique even extremizer and a complete odd-order classification. Quantitative stability is an additional contribution. The supplied proof excerpt ends during Section 3, and workspace access was blocked. I independently checked the word optimization and equality cases, but could not verify the manuscript's final deletion argument or quantitative stability statement.

## 2. Adversarial Stress-Test Record (What Tried to Break This Proof)
### Caught & Resolved During Pipeline Review
- `2026-12-29T13:18:02Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T13:20:39Z` — `audit_b_done` flagged **`REVISE`** (next stage: `PROVE`)
- `2026-12-29T13:24:03Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`

### Independent Cold-Review Clearances
- **[Cold Audit A (gpt-6.2-astra, Adversarial + Code)] Verdict: PASS**: The proof establishes the exact maximum, the complete equality list up to reversal, and the stated stability bounds. The dominant-vertex argument takes the limit in n with k fixed, and summability then justifies sending k to infinity. The deletion estimate gives a strict deficit whenever q is positive. The new independent script in verify/audit_a_check.py verified the word equality classification for arbitrary lengths by exhausting all 120 reachable states. It also checked 244 single-vertex insertions and both parities at the deletion cutoff. Both supplied verification scripts passed on rerun.
- **[Cold Audit B (gpt-6.3-astra, Independent Math + Novelty)] Verdict: PASS**: The proof is rigorous and establishes the claimed exact maximum, complete equality classification, and quantitative stability. The dominant-vertex argument handles subsequence extraction and asymptotic uniformity correctly. The word optimization and exceptional-set estimates are sound. Independent computation verified all 64 transitions, all 349,520 words of lengths two through nine, and the deletion bounds for 259,675 noncrossing graphs through order eight. Live literature searches found no prior proof of the exact result or a theorem implying it routinely. The structural reduction and equality classification constitute substantial original contributions.

## 3. Novelty Boundary & Prior-Work Comparison
Fresh searches found no prior exact induced-P₄ theorem or matching classification. [Wang et al. (2026), Theorem 1.2](https://arxiv.org/pdf/2604.11525#page=2) obtain only n²/2+O(n log n). [Győri, Paulos and Xiao (2023)](https://doi.org/10.1016/j.disc.2022.113205) determine the ordinary outerplanar P₄ maximum, a substantially different problem. Six journal benchmarks support L2. In Journal of Graph Theory, [Grzesik et al.](https://doi.org/10.1002/jgt.22836) solve the ordinary planar P₄ problem exactly, a close methodological benchmark. [Győri et al. (2025)](https://doi.org/10.1002/jgt.23172) determine the planar pentagon maximum and extremizers, a stronger benchmark in historical significance. [Heath, Martin and Wells (2025)](https://doi.org/10.1002/jgt.23197) obtain broader asymptotic results for odd cycles, while [Cohen Antonir and Shapira (2024)](https://doi.org/10.1002/jgt.23120) improve bounds for an entire family of odd-order paths. In Electronic Journal of Combinatorics, [Savery (2023)](https://doi.org/10.37236/11944) determines the exact induced planar C₆ maximum and classifies extremizers, the closest precedent in theorem form. [Ma, Hou and Yin (2026)](https://doi.org/10.37236/13563) establish exact generalized Turán results for cliques and stars under matching constraints, with broader parameter coverage. The present paper earns L2 through its structural reduction, exact lower-order correction and nontrivial equality classification. Its concentration on one small pattern in a restricted host class limits the case for L3. The recommended journals have distinct publishers, Wiley and Electronic Journal of Combinatorics.

### Specific Prior Results Checked Against This Theorem
- Wang, Győri, Tompkins and Zhao, Theorem 1.2, gives the asymptotic upper bound n²/2 + O(n log n) for induced P₄ counts. https://arxiv.org/pdf/2604.11525#page=2
- Győri, Paulos and Xiao, Theorem 3, gives the exact maximum 2n² − 7n + 2 for ordinary P₄ subgraphs when n ≥ 8. https://arxiv.org/pdf/2110.06921#page=3
- Wang, Győri, Tompkins and Zhao, [The number of induced paths in outerplanar graphs](https://arxiv.org/pdf/2604.11525#page=2), Theorem 1.2 (2026). Establishes the asymptotic upper bound n²/2 + O(n log n).
- Győri, Paulos and Xiao, [Generalized outerplanar Turán number of short paths](https://arxiv.org/pdf/2110.06921#page=3), Theorem 3, Discrete Mathematics 346 (2023), 113205. Determines the exact maximum for ordinary P₄ subgraphs, which permit additional edges.

## 4. Reproducible Computational Verification
All verification scripts are bundled in `./verify/` and were executed by the host in isolation:

| Script | Command | Exit | Key Output |
|---|---|---:|---|
| `audit_a_check.py` | `python3 verify/audit_a_check.py` | `0` | `Word recurrence and equality language agree on all 120 reachable states. / All three deletion estimates hold for 244 single-vertex insertion` |
| `check_deletion.py` | `python3 verify/check_deletion.py` | `0` | `n=1: checked 1 graphs and 0 choices of center. / n=2: checked 2 graphs and 0 choices of center. / n=3: checked 8 graphs and 6 choices of cen` |
| `check_main.py` | `python3 verify/check_main.py` | `0` | `All 16 initial values and 64 transition values agree. / Length 2: 16 words checked, 11 equality words. / Length 3: 64 words checked, 6 equal` |

## 5. Manuscript Build & Cold Referee Summary
- **LaTeX Build**: `pdflatex + bibtex` passed (`main.pdf`: `233,727` bytes, `0` undefined citations, `0` undefined references, `0` severe overfull boxes).
- **Cold Referee (`gpt-6.2-astra`)**: **`MINOR_REVISION`** — I found no mathematical error in the supplied text. The concentration and deletion estimates hold with the stated constants. I independently checked all 64 entries of the transition table and verified Lemma 5.2 by direct induced-subgraph counts for all 5,440 words of lengths three through six. The abstract and introduction state the scope accurately and use appropriate scholarly language. The review copy ends during the proof of Proposition 5.1, and workspace reads were blocked, so the final proof text and AI-assistance disclosure still require inspection before sign-off.
- **Minor Items Flagged Before Journal Submission**:
  - Check the complete PDF from the interior case of Proposition 5.1 through the end matter. In particular, confirm that the AI-assistance disclosure describes the assistance actually used and that any statement of human verification is accurate at sign-off.
  - The WGTZ authors, title, arXiv identifier, and asymptotic subject are corroborated. The exact wording of its Theorem 1.2 and the GPX thresholds for the maximum and uniqueness remain to be checked against the primary sources.

## 6. 20-Minute Human Expert Reading Map
1. Lemma 3.1. Check the shared-witness case u=v in the distance-two overlap bound. The path h_i u h_j forces u into S_ij, which puts z in W_ij. Summability then gives kα_(k+1)→0 before the convexity argument.
2. Lemma 4.1 and Proposition 4.2. Check that the radius-three neighborhood in G−h has at most 64q vertices. Substituting q≤10⁻⁶n and n≥200 leaves a coefficient greater than 1/4 in the transfer inequality.
3. Lemma 5.2 and Proposition 5.1. For a unique interior letter Z in {0,E}, check why D=1 forces both neighbors of Z to be T, forces Z=E, and permits only P letters on either side of TET. This is the case where the review copy ends.
4. Theorem 1. Check the no-repetitions claim. In a TET extremizer the center is identifiable by degree. On its neighbors, joining pairs that are adjacent or share a neighbor outside N[h] recovers a path. Its order recovers the position of TET up to reversal.
5. Theorem 2. Combine Propositions 4.2 and 5.1 to obtain q≤4δn and ⌊t²/2⌋−t≤δn². Use 2m−n=t−q to verify the stated degree bound for every maximum-degree vertex.

---
_AI Assistance Transparency: This manuscript and verification dossier were developed with OpenAI Codex (`gpt-6.3-astra` / `gpt-6.2-astra`) under an isolated dual-model cold-audit pipeline. All artifacts are published openly for independent community inspection._

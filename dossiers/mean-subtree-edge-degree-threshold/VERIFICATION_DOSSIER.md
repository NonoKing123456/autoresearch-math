# Verification & Adversarial Audit Dossier
## `mean-subtree-edge-degree-threshold`

> **Verification Status**: Automated Dual-Model Cold Audit (`gpt-6.2-astra` + `gpt-6.3-astra`) + Host LaTeX Build + Cold Referee (`ACCEPT`) — **Pending Final Human Mathematician Sign-Off**.
> **Target Calibration**: **L2 (European Journal of Combinatorics)** · Backup: **L2 (Electronic Journal of Combinatorics)** · Desk-Reject Risk: `MEDIUM`

---

## 1. Main Theorem & Scope Integrity
- **Scope Narrowed from Motivating Problem**: `NO`
- **Proved Theorem**: For all sufficiently large n, D(n) = n/W(2e) + O(1), with 1/W(2e) ≈ 0.727366609.
- **Scope Audit Note**: The theorem answers the original problem exactly, preserving the graph class, uniform subtree distribution, universal quantifier over nonedges, strict inequality and additive O(1) precision. The sufficiently-large-n qualification is inherent in the asymptotic statement. The supplied proof ends during Section 3, and workspace access was blocked. I independently recovered the necessary extremal bound and matching construction, but could not inspect the manuscript's final sections.

## 2. Adversarial Stress-Test Record (What Tried to Break This Proof)
### Caught & Resolved During Pipeline Review
- `2026-12-29T14:12:05Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T14:14:26Z` — `audit_b_done` flagged **`REVISE`** (next stage: `AUDIT`)
- `2026-12-29T14:18:12Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`

### Independent Cold-Review Clearances
- **[Cold Audit A (gpt-6.2-astra, Adversarial + Code)] Verdict: PASS**: The proof establishes D(n)=n/W(2e)+O(1). The deletion estimates are uniform through the truncation boundary. The covariance calculation accounts for simultaneous omission of both endpoints and retains an O(n⁻³) error in the mean gain after summing over neighbors. Since g′(B)≤−1/e, a fixed additive shift in minimum degree suffices to determine the sign on either side. The even-degree circulant construction supplies a counterexample for every sufficiently large order, including odd orders. The new verify/audit_a_check.py passed 14 exact counting and covariance comparisons, 24 exact deletion checks, and 32 critical-window coefficient checks. verify/check_main.py also passed.
- **[Cold Audit B (gpt-6.3-astra, Independent Math + Novelty)] Verdict: PASS**: The proof is rigorous and establishes the claimed threshold. The Laplacian estimates, deletion identities, omission covariance, and tail bounds yield the required uniform O(n⁻³) error in the mean difference. Lemma 4 correctly bounds the coefficient, and the regular-graph construction attains the bound asymptotically for every sufficiently large order. The rounding and strict-sign arguments are valid. Independent literature searches found no existing proof or routine derivation of the sharp Lambert W threshold. The degree-dependent expansion and matching extremal construction constitute a substantive novel contribution.

## 3. Novelty Boundary & Prior-Work Comparison
Fresh searches found no prior proof of this threshold. [Cameron and Mol](https://arxiv.org/abs/1911.05794) disprove unrestricted monotonicity. [Cambie, Jooken and Wagner, Section 4.2](https://arxiv.org/pdf/2508.20593) give computational dense counterexamples. [Wagner and Wang](https://arxiv.org/pdf/2605.03583) establish aggregate Poisson asymptotics. [Schubr, edition 5, Theorem 4 and Remark 4.10](https://research.luminaryoddities.org/LO-2026-0204/v/5/files/cameron_mol_edge_addition_conjecture_complete_bipartite_near_complete_graphs_ed5.pdf) is the closest predecessor. Its resistance-covariance method establishes near-complete positivity, but its error does not resolve the sharp linear threshold. The new uniform degree-dependent coefficient and matching extremal examples constitute a substantial advance. Six independently retrieved journal benchmarks support L2. In European Journal of Combinatorics, [Cambie, Wagner and Wang (2021)](https://doi.org/10.1016/j.ejc.2021.103388) obtain comparable additive O(1) precision for maximum mean subtree order, [Aragão, Marciano and Mendonça (2025)](https://doi.org/10.1016/j.ejc.2024.104082) determine an exact Ramsey minimum-degree threshold, and [Tapp (2026)](https://doi.org/10.1016/j.ejc.2025.104325) bounds extremal spanning-tree probability decay on grids. In Electronic Journal of Combinatorics, [Luo and Xu (2023)](https://doi.org/10.37236/11280) resolve local and global sub-k-tree mean problems, [Cambie et al. (2024)](https://doi.org/10.37236/12426) settle further extremal mean-order questions, and [Sereni and Yilma (2024)](https://doi.org/10.37236/12576) determine a sharp asymptotic spanning-tree constant for 4-regular graphs. The present result compares favorably in precision and technical substance. Its specialized motivation and overlap with Schubr's framework make L3 ambitious. Both recommended journals have strong subject fit and different publishers.

### Specific Prior Results Checked Against This Theorem
- Cameron and Mol established counterexamples to unrestricted edge monotonicity. https://arxiv.org/abs/1911.05794
- Cambie, Jooken and Wagner, §4.2, verified dense split-graph counterexamples for specified finite parameter values. https://arxiv.org/pdf/2508.20593
- Wagner and Wang, Theorem 2, give a Poisson approximation for counts grouped by omission number. https://arxiv.org/pdf/2605.03583
- Schubr, edition 5, Theorem 4 and Remark 4.10, give the closest prior gain estimate. Its error has the same order as its leading term for complement degree proportional to n, leaving the sharp threshold open. https://research.luminaryoddities.org/LO-2026-0204/v/5/files/cameron_mol_edge_addition_conjecture_complete_bipartite_near_complete_graphs_ed5.pdf
- [Cameron and Mol, On the Mean Subtree Order of Graphs Under Edge Addition](https://arxiv.org/abs/1911.05794) establishes unrestricted counterexamples.
- [Cambie, Jooken and Wagner, Section 4.2](https://arxiv.org/pdf/2508.20593#page=14) gives computational dense counterexamples without establishing the sharp threshold.
- [Wagner and Wang, Theorem 2](https://arxiv.org/pdf/2605.03583#page=2) establishes an aggregate Poisson approximation with insufficient precision for the claimed edge-specific expansion.
- [Schubr, edition 5, Theorem 4 and Remark 4.10](https://research.luminaryoddities.org/LO-2026-0204/v/5/read) develops the closest resistance and covariance approach, with an error depending on complement maximum degree that leaves the sharp threshold unresolved.
- [Chen, Jin, Li and Ma, Theorem 5.1 and Section 7](https://arxiv.org/pdf/2609.14355) establishes global complete-graph extremality and explicitly distinguishes the local edge-addition problem.

## 4. Reproducible Computational Verification
All verification scripts are bundled in `./verify/` and were executed by the host in isolation:

| Script | Command | Exit | Key Output |
|---|---|---:|---|
| `audit_a_check.py` | `python3 verify/audit_a_check.py` | `0` | `Exact order counts and truncated covariance agree in 14 cases. / Largest sampled n*abs(n^2*gain-F): 2.499968 / 24 exact deletion checks, lar` |
| `check_main.py` | `python3 verify/check_main.py` | `0` | `irregular n= 10  n^2 gain= 1.0747373  F= 1.2385180 / irregular n= 11  n^2 gain= 0.9131274  F= 1.0647851 / irregular n= 12  n^2 gain= 0.96621` |

## 5. Manuscript Build & Cold Referee Summary
- **LaTeX Build**: `pdflatex + bibtex` passed (`main.pdf`: `259,481` bytes, `0` undefined citations, `0` undefined references, `0` severe overfull boxes).
- **Cold Referee (`gpt-6.2-astra`)**: **`ACCEPT`** — The proof establishes D(n) = n/W(2e) + O(1). The uniform O(n⁻³) error in the edge gain is precise enough to determine its sign a fixed number of degrees on either side of the threshold. The regular-graph construction gives the lower bound for every sufficiently large n, including odd n. The numerical constant and the degree bounds in the Discussion also check out. The abstract and introduction state the scope accurately, and the disclosure identifies Codex’s role in developing the proof as well as drafting the text.
- **Minor Items Flagged Before Journal Submission**:
  - I found no internal bibliographic inconsistency, but could not independently verify the cited source texts. Before sign-off, check in particular the unit-weight specialization attributed to Schubr’s Theorem 4 in edition 5 and the hypotheses of Wagner and Wang’s Theorem 2. The manuscript proves its threshold independently of both results.

## 6. 20-Minute Human Expert Reading Map
1. Lemma 4. In the Schur-complement tree-count ratio, taking cofactors on the same retained vertex set cancels the determinant normalization. The log-determinant remainder is O(n‖U‖²) = O(n⁻¹), which gives the stated additive deletion error.
2. Lemma 5. Check the resistance difference directly. Each potential away from the endpoints is O(n⁻²), so their squared contributions sum to O(n⁻³). The term (cᵀy)²/q is also O(n⁻³). This precision survives summation over successive deletions as O(k²/n³).
3. Lemma 6 and Proposition 2. Reindexing an omitted set containing i changes f(K) to f(K+1), producing the leading term a_i/n in the covariance. In the gain formula, the O(n⁻²) covariance error is summed over at most 2n neighbours and multiplied by n⁻², leaving O(n⁻³).
4. Lemma 3 and Theorem 1. Check the affine majorant on both sides of h_i = 1. Its slope term cancels because the h_i sum to n. This gives the average bound B/e and hence the sign function g(B) = 2e⁻ᴮ − B/e.
5. Theorem 1. Since g′(B) ≤ −1/e, a fixed degree offset C gives a margin of at least 2βC/(en) in the scaled gain. Choosing C to dominate the uniform error yields strict signs. Rounding the lower example’s degree down to an even integer costs less than two and permits the circulant construction for either parity of n.

---
_AI Assistance Transparency: This manuscript and verification dossier were developed with OpenAI Codex (`gpt-6.3-astra` / `gpt-6.2-astra`) under an isolated dual-model cold-audit pipeline. All artifacts are published openly for independent community inspection._

# Verification & Adversarial Audit Dossier
## Signed dumbbells and large-order attachments below the least-eigenvalue threshold $-2$

- **Preprint DOI**: https://doi.org/10.5281/zenodo.24596195
- **Calibrated Venue**: `L2` — Linear Algebra and its Applications (Preprint)
- **Audit Coverage**: Independent Code Verification (`PASS`) · **1** Isolated Cold Red-Team(s) · **2** Classical Reduction(s) Explicitly Checked

---

## 1. Strongest Adversarial Objections Tested & Clearances
### Independent Cold Red-Team #1 — Verdict: `PASS` · Confidence: `HIGH`
Most of the large-order existence argument is a short consequence of Jiang and Polyanskii, and the unsigned attachment argument already has the same proof structure. The exact checks reproduced all 15 classes, including an independent integer characteristic-polynomial check of all 150 candidates. The surviving contributions are the restricted signed enumeration and the proof that every exceptional tree in a sufficiently large graph has a unique joining edge at a tip.

## 2. Classical Reductions & Prior-Art Overlaps Explicitly Ruled Out
- **[CHECKED] The existence of an induced F in sufficiently large graphs follows directly from the source. For each minimal D_n obstruction H other than F, Lemma 3.12 gives a strict path-extension limit below −t for every signed attachment. Choose a common finite path length by finiteness and interlacing. Lemma 3.13 supplies a clique size that excludes the path-clique extensions, and Lemma 3.12 supplies the direct clique exclusion. Enlarge the clique size to cover all attachments and apply Lemma 3.5 with the five-leaf star and all-negative K4. Theorem 3.11 and 2I+A ⪰ 0 for D_n representations now force F. The same published lemma already singles out tips 3 and 4 as the only critical path attachments. [Jiang and Polyanskii, Lemmas 3.5, 3.12, and 3.13](https://doi.org/10.1017/fms.2025.10110)** (Cold Red-Team #1)
- **[CHECKED] The rooted converse is a standard Schur-complement calculation once the unique joining edge is known. Eliminating the positive definite F block preserves inertia and subtracts its tip inverse entry at v, namely R at t and 4/3 at 2. No comparably short reduction was found for the signed one- and two-neighbor exclusions or for the 15-class table.** (Cold Red-Team #1)

## 3. Independent Computational & Symbolic Verification
Used integer characteristic-polynomial coefficients for spectral tests, exact rational arithmetic for inverse quadratic forms, polynomial reduction for identities at the algebraic threshold, and exhaustive enumeration from the D_n Gram definition. Reconstructed all 49 minimal obstructions from scratch. The unbounded reductions are documented in [VERIFICATION.md](/D:/WorkSpace/Research/verify/VERIFICATION.md).

Runnable standalone scripts bundled in [`./verify/`](./verify/):
- `python3 verify/verify.py`

### Claims Independently Checked
- **`PASS`** The threshold bracket, exact path-load identity, and cycle and bridge inequalities hold.
- **`PASS`** All six excluded configurations fail, and the exact accepted tuple set and path counts agree with Theorem 1 and Corollary 1.
- **`PASS`** The independently reconstructed minimal D_n obstructions other than F all satisfy the large-order exclusion test.
- **`PASS`** The F tip loads equal R and 4/3 at the respective shifts, and the exact tests cover every forbidden one-neighbor or two-neighbor extension.

### Recorded Verification Boundaries / Caveats
- Global completeness of the obstruction list uses the published total of 49 stated in the proof note. The independent enumeration established minimality and distinctness for all 49 classes through order six. The published global count was taken as a premise.

## 4. Independent Referee, Scope & Transparency Notes
- **Venue Calibration Note**: A computer-assisted spectral graph theory note. It classifies 15 switching-isomorphism classes of nonbipartite signed dumbbells under the stated signing hypotheses, with maximum order 12. Its broader contribution is that every induced copy of the exceptional six-vertex tree in a sufficiently large graph in the interval attaches to its complement by exactly one edge at a specified tip. The independent verification and cold review both passed. Jiang and Polyanskii’s published lemmas already imply eventual occurrence of the tree and identify the critical tips for path extensions. The two rooted matrix tests follow by standard Schur complements, and the structural classification of admissible rooted complements remains open. [Jiang and Polyanskii, Problem 5.2 and Lemmas 3.5, 3.12, and 3.13](https://doi.org/10.1017/fms.2025.10110)
- **Caveat [MINOR] (`PROOF_NOTE.md §4, forbidden-list certificate`)**: The verification command also requires the adjacent forbidden_graphs.txt. The script validates the labels and edge syntax but would accept a well-formed transcription error. I compared all 49 records consumed by the script against Appendix A, Table 1, and found an exact match after normalizing the order of undirected endpoints. [Published Table 1](https://doi.org/10.1017/fms.2025.10110)

---
_Published openly for peer scrutiny under AutoResearch 2.0 (Yiheng Fang, New York University). All code and audit records are archived alongside the Zenodo preprint._

# Verification & Adversarial Audit Dossier
## Young tableau reconstruction from minors: Refuting Conjecture 7.1 and establishing four sharp thresholds

- **Preprint DOI**: https://doi.org/10.5281/zenodo.24519849
- **Calibrated Venue**: `L1` — Discrete Mathematics (Submitted)
- **Audit Coverage**: Independent Code Verification (`PASS`) · **1** Isolated Cold Red-Team(s) · **2** Classical Reduction(s) Explicitly Checked

---

## 1. Strongest Adversarial Objections Tested & Clearances
### Independent Cold Red-Team #1 — Verdict: `PASS` · Confidence: `HIGH`
The critical risk was that the sibling projection could discard lower-label fillings whose decks behave differently. Every path through lower labels exits at a removable corner, and deleting that corner directly realizes the same upper-label transition. Absorbing the smallest surviving upper label preserves the state description, and every projection tie is refined over all possible corners for the next label. The packed code stays within its integer widths and compares full bitsets within fingerprint buckets. I audited the C++ source against the Director’s full run and independently matched the sibling shape-pair and initial suffix counts at all 69 checked sizes, including the four cutoffs. Fresh Python exact-deck scans reproduced the k=3 and k=4 bases. For k=5 they found 30 repeated classes among 2,390,480 size-14 tableaux, then separated all 172 extensions within those classes and all 126,126 size-15 sibling pairs whose card-shape sets agree.

## 2. Classical Reductions & Prior-Art Overlaps Explicitly Ruled Out
- **[CHECKED] The large-size induction has a short reduction to prior work. For equal k-decks, Lemma 3.4 gives equal k-decks after removing the maximum. Apply injectivity at size n−1 to identify the common parent. For n ≥ k²+2k, Monks’s Theorem 2.5 identifies the common shape from the card shapes, and its difference from the parent shape locates the maximum. The journal’s Theorem 5.1 gives the same last step directly. This reduction leaves the finite bases, the sibling checks below the cutoff, and the collision constructions to prove. [Monks](https://www.mathematicalgemstones.com/maria/papers/Partitions.pdf), [Erickson et al., preprint](https://arxiv.org/html/2307.13161), [journal version](https://www.sciencedirect.com/science/article/abs/pii/S009731652400089X).** (Cold Red-Team #1)
- **[CHECKED] Ordinary binary subsequence reconstruction does not give the two-row result. Deleting a top-row entry can move a surviving bottom-row entry into the top row, so equality of ordinary subsequence decks and equality of tableau minor decks require different arguments.** (Cold Red-Team #1)

## 3. Independent Computational & Symbolic Verification
Exhaustive integer enumeration and exact set comparison verified every finite claim in Theorems 1 and 2. Literal grid slides checked the optimized deletion rules and collision seeds. Complete deck scans used exact bitsets, and the extension checks enumerated deletion histories directly. The sibling verifier retained the surviving labels above a fixed cutoff and exhausted every unresolved corner placement. The independent derivations in verify/DERIVATIONS.md cover the collision families for arbitrary k and the rectangle bound beyond the finite sibling scans. The verification confirmed thresholds 11, 13, 15, and 18 for k=3, 4, 5, and 6 respectively.

Runnable standalone scripts bundled in [`./verify/`](./verify/):
- `python3 verify/verify_families.py`

### Claims Independently Checked
- **`PASS`** Both ballot seeds are universal at the required lengths, and literal grid deletion confirms the collision constructions, including the same-shape counterexample at k=6 and n=17.
- **`PASS`** All 3-decks at n=11 are distinct.
- **`PASS`** All 4-decks at n=13 are distinct.
- **`PASS`** For k=5, no repeated deck class survives the extension from size 14 to 15.
- **`PASS`** For k=6, the repeated deck classes at size 15 yield 82 classes at size 16, 12 at size 17, and zero at size 18.
- **`PASS`** For k=3, all sibling pairs requiring comparison at sizes 12 through 14 have distinct decks.
- **`PASS`** For k=4, all sibling pairs requiring comparison at sizes 14 through 23 have distinct decks.
- **`PASS`** For k=5, all sibling pairs requiring comparison at sizes 15 through 34 separate by projection depth 3.
- **`PASS`** For k=6, all sibling pairs requiring comparison at sizes 16 through 47 separate by projection depth 4, and only size 16 reaches depth 4.

## 4. Independent Referee, Scope & Transparency Notes
- **Venue Calibration Note**: A short combinatorics research note with a uniform refutation of the published JCTA Conjecture 7.1 and four computer-assisted sharp thresholds. Explicit same-shape two-row tableaux have equal sets of k-minors at n = 2k+5 for every k ≥ 6. The constructions give noninjectivity through max(2k+4, 3k−1), and exact C++ enumeration with an induction proves thresholds 11, 13, 15, and 18 for k = 3, 4, 5, and 6. The sharp threshold remains open for k ≥ 7. The ballot-word deletion argument and the reduction to finite comparisons between extensions of a common tableau give the note mathematical substance. The recorded independent verification and cold red-team review both passed.
- **Caveat [MINOR] (`PROOF_NOTE.md §3, same-shape collisions`)**: In the two-deletion simulation, specify that either input can produce either three-letter prefix. Choose 112 when the target begins with P and 121 when it begins with Q. The current use of “respectively” can suggest that this choice depends on the input.

---
_Published openly for peer scrutiny under AutoResearch 2.0 (Yiheng Fang, New York University). All code and audit records are archived alongside the Zenodo preprint._

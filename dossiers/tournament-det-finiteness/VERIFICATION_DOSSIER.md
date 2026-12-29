# Verification & Adversarial Audit Dossier
## Bounded switching quotients in the determinant hierarchy of tournaments

- **Preprint DOI**: https://doi.org/10.5281/zenodo.24519871
- **Calibrated Venue**: `L1` — Discrete Mathematics (Preprint)
- **Audit Coverage**: Independent Code Verification (`PASS`) · **1** Isolated Cold Red-Team(s) · **1** Classical Reduction(s) Explicitly Checked

---

## 1. Strongest Adversarial Objections Tested & Clearances
### Independent Cold Red-Team #1 — Verdict: `PASS` · Confidence: `HIGH`
The exceptional Type 2 pattern a=b=−1, c=+1 defeats any unrooted proof of the obstruction claim. Switching all witnesses makes the entire pattern transitive, so arbitrarily large copies already lie in D_1. The submitted proof keeps the source, whose arcs then alternate on the selected transitive chain. The constructive proof also survives independently: the extremal witness has nonzero Pfaffian, the skew Schur correction has the stated plus sign, and the interval refinement preserves homogeneity without exceeding the claimed bound.

## 2. Classical Reductions & Prior-Art Overlaps Explicitly Ruled Out
- **[CHECKED] The Ramsey proof compresses to a short corollary of Balogh–Bollobás–Morris, whose Lemma 10 already performs the canonicalization in RESULT.md step 4. An explicit reduction follows.
1. Normalize a root to a source and let P_k consist of tournaments whose source extension is in D_k. This class is hereditary.
2. An odd alternating chain of length ℓ with its witness has absolute Pfaffian ℓ, so large Type 1 structures are excluded.
3. If the homogeneous block count is unbounded, Lemmas 6 and 10 give arbitrarily large canonical Type 2 families with signs (a,b,c).
4. In each triangle, add the first two basis vectors to the witness vector and eliminate their unit pivot. For even t triples the absolute Pfaffian is |4+2a+2b+c|^(t/2), which grows unless a=b=−1.
5. For a=b=−1, select alternating chain vertices and witnesses from successive triples and switch the witnesses. If c=+1 the retained source alternates against a transitive chain. If c=−1 the alternating-position correction gives Pfaffian ∑ⱼ binom(h,2j)2^j ≥ 1+h(h−1) on 2h vertices.
6. Thus the block count is bounded. Quotient by transitive blocks, contract any remaining CR pairs, and use preservation of the exact level under switching and blow-ups for both directions. [Balogh–Bollobás–Morris, Lemmas 6 and 10](https://arxiv.org/pdf/math/0702371)** (Cold Red-Team #1)

## 3. Independent Computational & Symbolic Verification
Fraction-free integer Pfaffian and Bareiss determinant checks on matrices built from the definitions. Exhaustive one- and two-vertex extension enumeration with exact switching-isomorphism matching, cross-checked against all 2,131,016 source-normalized labelled tournaments of orders 4 through 8. The all-order Pfaffian derivations and the proof that the search is exhaustive are in verify/justification.md. The reconstructed classes are in verify/representatives.tsv.

Runnable standalone scripts bundled in [`./verify/`](./verify/):
- `python3 verify/check_pfaffians.py`

### Claims Independently Checked
- **`PASS`** The Pfaffian identities in steps 3, 5 and 6 hold, including the exceptional case that retains the universal source.
- **`PASS`** The independent enumeration compiles with compiler warnings enabled.
- **`PASS`** Exact level 7 has eight basic switching classes with maximum order 9 and recognition order 10. Exact level 9 has 58 classes with maximum order 12 and recognition order 12.
- **`PASS`** The supplied 12-vertex tournament is a minimal obstruction to D_9.

## 4. Independent Referee, Scope & Transparency Notes
- **Venue Calibration Note**: Full specialist paper in structural and algorithmic tournament theory. It answers Question 6.5 of Zeng–You–Zhao–Lai for every odd k ≥ 7. The constructive Pfaffian proof gives a computable bound on basic tournament order, the recognition algorithm has optimal quadratic dependence on the number of vertices for fixed k, and the exact level-nine census identifies 58 switching-isomorphism classes and a sharp recognition order of 12. The Ramsey proof alone is short-note material because existing hereditary-tournament theory supplies much of its structure. The full-paper verdict assumes the constructive proof, recognition theorem, and certified census are presented together. Published priority remains unconfirmed. [Question 6.5](https://arxiv.org/html/2508.07332v2#S6)
- **Caveat [MINOR] (`RESULT.md step 1 and RECOGNITION.md quotient argument`)**: Preservation of every determinant value needs the empty principal minor convention. A two-vertex transitive tournament has a nonempty principal minor of determinant 1, while its one-vertex quotient has none. Pair elimination can end at the empty minor of determinant 1. This leaves D_k membership and all exact levels k ≥ 3 unchanged.
- **Caveat [MINOR] (`RESULT.md finite recognition bound and LEVEL9.md closure argument`)**: The one/two-vertex extension argument needs an explicit quantifier over the embedded base. Replace a vertex of a basic tournament by a source over a directed triangle and choose that source in the base copy. The larger tournament is basic, yet every extension of that fixed copy by one or two vertices is nonbasic. The version needed for closure holds because a vertex of the triangle can replace the source in the base copy before the other two are added.
- **Caveat [MINOR] (`check_next_level.py, verify_next_level.py, and test_order.py`)**: The supplied scripts import level-seven helpers and data outside the allowed audit inputs, so their imported routines were not inspected. Independent exact enumeration reproduced all 68 basic classes through level nine, including the 58 listed at level nine, and direct Bareiss elimination checked 20,966 even principal minors of those 58 representatives. An exhaustive check of all 600 two-step extensions of the unique order-12 base whose proper minors pass found no order-14 obstruction. The supplied order-12 witness has determinant 121 and maximum proper principal determinant 81. In the visible NumPy filter each dot product has absolute value at most 13 × 9 = 117.

---
_Published openly for peer scrutiny under AutoResearch 2.0 (Yiheng Fang, New York University). All code and audit records are archived alongside the Zenodo preprint._

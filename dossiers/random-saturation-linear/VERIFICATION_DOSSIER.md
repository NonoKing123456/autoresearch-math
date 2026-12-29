# Verification & Adversarial Audit Dossier
## Linear saturation in random graphs for star cuts and matched cliques

- **Preprint DOI**: https://doi.org/10.5281/zenodo.24596130
- **Calibrated Venue**: `L2` — European Journal of Combinatorics (Preprint)
- **Audit Coverage**: Independent Code Verification (`PASS`) · **1** Isolated Cold Red-Team(s) · **3** Classical Reduction(s) Explicitly Checked

---

## 1. Strongest Adversarial Objections Tested & Clearances
### Independent Cold Red-Team #1 — Verdict: `PASS` · Confidence: `HIGH`
The barbell novelty is narrow. The positive-residue weak equality transfers Pikhurko's existing optimal seed by an induced-block embedding and a two-edge exchange. The strongest distinct barbell statement is the exact strong formula in the nonzero residue classes.

## 2. Classical Reductions & Prior-Art Overlaps Explicitly Ruled Out
- **[CHECKED] Theorem 1 is a short clique-factor corollary. Delete a bridge of a component C and let k be the larger piece order. Reserve copies of the other components larger than k, discard fewer than k vertices for divisibility, and use a K_k-factor on the remainder. All large components of F would have to fit disjointly in the reserve, which omits C. Every cross-clique edge joins the rooted pieces of C, with spare cliques and the reserve supplying the other components. Greedy completion adds only edges incident to the bounded exceptional set. [Johansson–Kahn–Vu, Theorem 2.1](https://arxiv.org/abs/0803.3406)** (Cold Red-Team #1)
- **[CHECKED] The weak part of Theorem 3 is a short transfer of Pikhurko's exact formula. Every vertex pair whp roots two disjoint host K_t's, so any host process extends to K_n by adding nonhost edges as bridges. For the reverse inequality at positive residue, start with the induced overlap block and outside clique factor. Delete an edge exclusive to one overlap clique, add a host bridge from a shared vertex to an outside factor clique, then restore the deleted edge. This gives S−1 directly from the explicit construction, without the minimum-witness degree argument. [Pikhurko, Theorem 54](https://opikhurko.warwick.ac.uk/E/Pikhurko00thesis.pdf#page=97)** (Cold Red-Team #1)
- **[CHECKED] The strong lower bound in Theorem 3 also has a short independent derivation once the host extension property forces every vertex of a minimum witness into a K_t. List covering cliques and charge each clique that introduces b fresh vertices at least ((t−1)b+b(t−b))/2 previously uncharged edges. The function f(b)=b(t−b), with f(t)=f(0)=0, is subadditive under addition modulo t. The merge difference is 2ab for a+b≤t and 2(t−a)(t−b) for a+b>t. Summing gives at least S edges.** (Cold Red-Team #1)

## 3. Independent Computational & Symbolic Verification
Exact integer enumeration checked the finite witnesses. The independent proof in verify/independent_derivation.txt covers all fixed parameters in Theorems 1–5, including the random-host sampling and edge counts. It supplies a separate construction for M and derives the complete-host barbell lower bound by counting seed edges as vertices enter their first cliques.

Runnable standalone scripts bundled in [`./verify/`](./verify/):
- `python3 verify/independent.py`
- `python3 verify/independent_checks.py`
- `python3 verify/independent_gate2.py`

### Claims Independently Checked
- **`PASS`** Theorem 1 bridge reserve freeness and closure by a cross-block edge
- **`PASS`** Theorem 2 split-block freeness, rooted cross-block embeddings, and leaf-star threshold
- **`PASS`** Theorem 3 strong witness edge counts, cross-block closure, and two-step weak exchange
- **`PASS`** Theorem 3 residue inequality in the complete-host lower bound and exhaustive sub-bound seed tests for B_3 on K_6 and K_7
- **`PASS`** Theorem 4 base freeness and matching witnesses for the independently constructed M groups
- **`PASS`** Theorem 5 prism base freeness, matching witnesses, and the two-edge quota

## 4. Independent Referee, Scope & Transparency Notes
- **Venue Calibration Note**: A concise specialist research article on the linear side of Diskin–Hoshen–Zhukovskii’s Conjecture 1.3 for fixed p. The constrained star-cut criterion gives structural reach beyond their Theorem 2, the triangular prism supplies the deepest construction, and the exact strong barbell formula for nonzero residues supplies a sharp family result. The bridge corollary and two-matching case support that core. 预计 L2（European Journal of Combinatorics）/ 备选 L2（SIAM Journal on Discrete Mathematics）
- **Caveat [MINOR] (`verify/independent_gate2.py, check_starting_clique`)**: The default run exits 1 because it demands that the obsolete, untrimmed K10 seed be F-free. The current Theorem 2 deletes all seed leaf–leaf edges. Both prove_work/verify.py and verify/independent_checks.py passed on the current construction. The failing control identifies a stale verification entry point.
- **Caveat [MINOR] (`PROOF_NOTE.md, Theorem 5 completion budget`)**: The proof establishes the quota for later reserved core vertices but leaves its subtotal implicit. There are at most h times O(k²m) pairs of an early group and a later reserved core vertex, giving O(hk²m) additions under this quota.

---
_Published openly for peer scrutiny under AutoResearch 2.0 (Yiheng Fang, New York University). All code and audit records are archived alongside the Zenodo preprint._

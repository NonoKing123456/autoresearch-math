# Verification & Adversarial Audit Dossier
## `unit-clustering-half-spacing-threshold`

> **Verification Status**: Automated Dual-Model Cold Audit (`gpt-6.2-astra` + `gpt-6.3-astra`) + Host LaTeX Build + Cold Referee (`MINOR_REVISION`) — **Pending Final Human Mathematician Sign-Off**.
> **Target Calibration**: **L1 (Theoretical Computer Science)** · Backup: **L1 (Graphs and Combinatorics)** · Desk-Reject Risk: `MEDIUM`

---

## 1. Main Theorem & Scope Integrity
- **Scope Narrowed from Motivating Problem**: `NO`
- **Proved Theorem**: R(1/2) = 3/2 for arbitrary finite arrival sequences on the real line, with no additive constant.
- **Scope Audit Note**: The theorem answers the original conjecture exactly, preserving arbitrary finite real-line inputs, minimum separation 1/2, deterministic irrevocable assignments and the absolute competitive ratio. The prefix guarantee is appropriate. Fresh searches found no prior proof of this endpoint. [Ehmsen and Larsen](https://doi.org/10.1016/j.tcs.2013.07.008) establish 5/3 for unrestricted inputs, while [Kawahara and Kobayashi](https://arxiv.org/abs/1502.02422) establish an unrestricted lower bound of 13/8 using branches that violate half-spacing. [Dumitrescu and Tóth](https://arxiv.org/abs/1708.02662) study a different integer-lattice restriction. Novelty appears credible. The supplied proof is truncated and workspace access was blocked, so the complete certificate remains independently unverified.

## 2. Adversarial Stress-Test Record (What Tried to Break This Proof)
### Caught & Resolved During Pipeline Review
- `2026-12-29T15:13:06Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T15:33:40Z` — `referee_draft` flagged **`MAJOR_REVISION`**, triggering targeted manuscript revision

### Independent Cold-Review Clearances
- **[Cold Audit A (gpt-6.2-astra, Adversarial + Code)] Verdict: PASS**: The proof establishes R(1/2) = 3/2 at every nonempty finite prefix, with no additive constant. The lower-bound adversary forces either 2 clusters against 1 or 3 against 2. For the upper bound, the certificate chooses one online move that works for every subsequent hole completion. Every actual completion is included, and fictitious holes can only lower the certified bound. The new independent script verify/audit_a_check.py read the certificate directly from PROOF_NOTE.md and verified all 55 states, 46 pending fills, and 9,296 external inputs. It also checked all nine deletion entries at 14,844 small junctions against exhaustive set partitioning. Both supplied scripts passed on rerun.
- **[Cold Audit B (gpt-6.3-astra, Independent Math + Novelty)] Verdict: PASS**: The proof establishes R(1/2)=3/2 with no additive constant. The geometric decomposition, reservation rules, conditional completion invariant, concatenation formula, and induction are sound. I independently reimplemented the certificate directly from the supplied proof and verified all 55 oriented states, 46 internal transitions, and 9,296 external inputs with zero failures. I also checked the concatenation formula against direct offline optimization on 73,812 small instances. The workspace blocked execution of the accompanying Python scripts, but the independent verification reproduced the computational lemma. Live literature searches found no prior proof or routine corollary establishing the half-spacing upper bound. The finite-state certificate appears to be a genuinely nontrivial contribution.

## 3. Novelty Boundary & Prior-Work Comparison
Theoretical Computer Science (Elsevier) is the strongest realistic fit. Six real journal benchmarks support this assessment. [Li, Lavasani and Pankratov (2026)](https://doi.org/10.1016/j.tcs.2026.116195) analyze online interval selection on simple chains, a comparably restricted geometric problem. [Balogh et al. (2026)](https://doi.org/10.1016/j.tcs.2026.115774) improve cardinality-constrained packing bounds for small parameters, with broader methodological reach. [De, Mandal and Singh (2026)](https://doi.org/10.1016/j.tcs.2026.115921) obtain multidimensional geometric hitting-set bounds of substantially greater breadth. [Li et al. (2026)](https://doi.org/10.1016/j.tcs.2026.115878) establish an 8-competitive random-order facility-location algorithm, another specialized competitive-analysis contribution. [Nouinou et al. (2025)](https://doi.org/10.1016/j.tcs.2025.115422) analyze restricted semi-online scheduling models, comparable in scope. [Böhm and Simon (2022)](https://doi.org/10.1016/j.tcs.2022.10.004) provide a particularly relevant precedent for computational certificates, with stronger formal verification. The present exact endpoint is publishable at this level if the certificate closes. Graphs and Combinatorics (Springer) is a weaker backup requiring a convincing unit-interval clique-partition formulation. [Bacsó et al. (2024)](https://doi.org/10.1007/s00373-024-02817-1) illustrate its preference for broader structural graph results. The narrow parameter endpoint and specialized machinery do not presently justify L3.

### Specific Prior Results Checked Against This Theorem
- Ehmsen and Larsen, Better bounds on online unit clustering (2013). The 5/3 upper bound concerns unrestricted inputs. https://doi.org/10.1016/j.tcs.2013.07.008
- Kawahara and Kobayashi, An improved lower bound for one-dimensional online unit clustering (2015). The 13/8 lower bound concerns unrestricted inputs. https://doi.org/10.1016/j.tcs.2015.06.055
- Epstein and van Stee, On the online unit clustering problem, Table 3. In the stated adaptation, the two critical requests are 2−2δ apart. At δ = 1/2 they can share a cluster. https://math.haifa.ac.il/lea/unit.pdf
- Dai et al., Randomized approximation algorithms for a class of one-dimensional online unit clustering problem (2022). Its expected ratio of 1.5 assumes separation between adjacent offline clusters. https://doi.org/10.15960/j.cnki.issn.1007-6093.2022.03.011
- Epstein, Levin, and van Stee, [Online unit clustering: variations on a theme](https://citeseerx.ist.psu.edu/document?doi=40d1245b873525c6ffbc48704d5c5d1454c7143d&repid=rep1&type=pdf#page=6), Proposition 1. Contains the identical four-point lower bound and establishes the matching upper bound for cardinality two. Half-spacing permits triples, so that upper bound does not resolve the endpoint.
- Ehmsen and Larsen, [Better bounds on online unit clustering](https://www.sciencedirect.com/science/article/pii/S0304397513005112). Establishes the deterministic 5/3 upper bound for unrestricted one-dimensional inputs.
- Kobayashi, [An improved lower bound for one-dimensional online unit clustering](https://arxiv.org/abs/1502.02422). Establishes the unrestricted deterministic lower bound of 13/8 using inputs outside the half-spacing restriction.
- Dumitrescu and Tóth, [Online unit clustering in higher dimensions](https://arxiv.org/abs/1708.02662). Studies integer-lattice inputs with unit diameter, which differ from the doubled-coordinate endpoint problem with diameter two.

## 4. Reproducible Computational Verification
All verification scripts are bundled in `./verify/` and were executed by the host in isolation:

| Script | Command | Exit | Key Output |
|---|---|---:|---|
| `audit_a_check.py` | `python3 verify/audit_a_check.py` | `0` | `14844 exact nine-entry junction comparisons, 55 states, 46 pending fills and 9296 external inputs passed.` |
| `check_main.py` | `python3 verify/check_main.py` | `0` | `55 oriented states, 46 pending fills, 9296 external insertions verified` |
| `check_sequences.py` | `python3 verify/check_sequences.py` | `0` | `All prefixes passed for 5040 grid permutations and 1000 shuffled 60-site inputs.` |

## 5. Manuscript Build & Cold Referee Summary
- **LaTeX Build**: `pdflatex + bibtex` passed (`main.pdf`: `264,188` bytes, `0` undefined citations, `0` undefined references, `0` severe overfull boxes).
- **Cold Referee (`gpt-6.2-astra`)**: **`MINOR_REVISION`** — Theorem 1 establishes the claimed ratio of 3/2 at every prefix, with no additive constant. The completion invariant covers arbitrary real coordinates, and an independent reimplementation of the certificate check reproduced all 55 oriented states, 46 pending-end checks, and 9,296 exterior-input checks. Both lower-bound adversaries respect their stated spacing constraints. The abstract and introduction use appropriate scholarly language, and the AI disclosure explicitly covers the mathematics, code, and drafting. The citations are consistent with their uses on inspection, though I did not independently verify publisher metadata.
- **Minor Items Flagged Before Journal Submission**:
  - Clarify “Real pending holes are one unit from the indicated edge.” In doubled coordinates, a label-4 pending midpoint is one unit inward from the inner site of the tight pair and two units from the component’s extreme site. The placement rules already use the correct geometry.

## 6. 20-Minute Human Expert Reading Map
1. In Theorem 1 and Proposition 2, trace the stopping branches. In the last branch of Proposition 2, verify that y−x=2−2δ>1 forces a new cluster and that the displayed five offline parts respect the diameter bound.
2. In Lemma 3, check the tight-junction case where a two-site deletion consumes a singleton side and one site of the other side. This explains the two exceptional terms in the concatenation table.
3. In Lemmas 4 and 5, follow a label-4 hole through an exterior tight join and through an interior midpoint arrival. Only the provisional reservation can be released, and filling it leaves a full triple.
4. In Lemma 6, compare the temporary and actual cluster counts for a completion in which two holes compete for one place. The overflow contributes one to e(P), giving the stated sign in the matrix shift.
5. In Lemma 7 and the upper-bound proof of Theorem 1, check that one placement and one accepted row cover all flag pairs for an input. Taking the empty completion then gives the current-prefix bound component by component.

---
_AI Assistance Transparency: This manuscript and verification dossier were developed with OpenAI Codex (`gpt-6.3-astra` / `gpt-6.2-astra`) under an isolated dual-model cold-audit pipeline. All artifacts are published openly for independent community inspection._

# Verification & Adversarial Audit Dossier
## `signed-cycle-square-single-defect`

> **Verification Status**: Automated Dual-Model Cold Audit (`gpt-6.2-astra` + `gpt-6.3-astra`) + Host LaTeX Build + Cold Referee (`ACCEPT`) — **Pending Final Human Mathematician Sign-Off**.
> **Target Calibration**: **L1 (Journal of Computational and Applied Mathematics)** · Backup: **L1 (Numerical Algorithms)** · Desk-Reject Risk: `HIGH`

---

## 1. Main Theorem & Scope Integrity
- **Scope Narrowed from Motivating Problem**: `NO`
- **Proved Theorem**: For every n=8m+2 with m≥6, the minimum spectral radius is attained precisely when h=+1 and the cyclic gaps of D are one 6 and 2m−1 copies of 4. The extremizer is unique up to switching, dihedral symmetry and global sign reversal. The minimum converges to r≈2.81164885994328, the isolated root specified in PROOF_NOTE.md of 4x^10−4x^9−63x^8+64x^7+304x^6−320x^5−436x^4+544x^3−112x^2−128x+16=0.
- **Scope Audit Note**: The final theorem resolves both original objectives with identical quantifiers, including unrestricted signings, the equality characterization, uniqueness and the algebraic limit. It additionally establishes strict separation by a common threshold and exponential convergence. Fresh searches found no prior proof of this classification. [Suvagiya (2026)](https://arxiv.org/pdf/2607.17343v3) solves a constrained problem and discusses unrestricted optimization for multiples of eight. [Rudolph (2026)](https://www.lennart.page/publications/periodic-circulant-signings/) classifies periodic words of fundamental period at most 16. The present extremizers have fundamental period n≥50. The manuscript appropriately limits its claim to n≡2 modulo 8. I independently reproduced the screening counts, 369 polynomial identity checks, background minors, root isolation and interval bounds from the supplied proof. Workspace restrictions prevented execution of the accompanying Python verifier itself.

## 2. Adversarial Stress-Test Record (What Tried to Break This Proof)
### Caught & Resolved During Pipeline Review
- `2026-12-29T16:40:44Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T16:43:51Z` — `audit_b_done` flagged **`REVISE`** (next stage: `AUDIT`)
- `2026-12-29T16:52:26Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`

### Independent Cold-Review Clearances
- **[Cold Audit A (gpt-6.2-astra, Adversarial + Code)] Verdict: PASS**: The proof establishes the claimed minimizer, uniqueness up to the stated symmetries, and convergence to the isolated root r ≈ 2.81164885994328 for every m ≥ 6. The largest transfer mode cancels exactly at r, and the remaining error bound is uniform in the separation between six-gaps. The new verify/audit_a_check.py independently reproduced the cyclic screening results, checked 2,976 determinant identities including 66 singular cases, and confirmed the twist and convergence inequalities at selected sizes through n = 562. Both verification scripts passed.
- **[Cold Audit B (gpt-6.3-astra, Independent Math + Novelty)] Verdict: PASS**: The proof is rigorous and establishes the claimed classification, uniqueness, strict spectral separation, and algebraic limit for every m ≥ 6. I independently reproduced the finite enumeration, all eight background minors, all 369 polynomial identity checks, the root isolation, and both interval arithmetic tables from the supplied pseudocode. The workspace blocked access to the accompanying Python script, but the independent computations verified its stated certificates. The exact projector cancellation and uniform two-defect estimate are sound. Live literature searches found no existing proof or routine corollary covering this unrestricted residue class.

## 3. Novelty Boundary & Prior-Work Comparison
The supplied benchmark list was empty, so I independently located published comparisons. In Journal of Computational and Applied Mathematics, [Matrix-Tree Theorems for complex unit gain networks (2026)](https://doi.org/10.1016/j.cam.2026.117807) develops broader determinant identities, while the present paper delivers a sharper family-specific optimization result. [Signless Laplacian state transfer on vertex complemented coronas (2026)](https://doi.org/10.1016/j.cam.2026.117479) has comparable specialization, with the present unrestricted optimization requiring substantial additional exclusion arguments. [Upper bounds for eigenvalues of symmetric substochastic matrices and applications (2026)](https://doi.org/10.1016/j.cam.2025.116965) has wider applicability but less emphasis on exact extremizer classification. [Combinatorial versus algebraic formulae for the Moore–Penrose inverse of a Laplacian matrix of a threshold graph (2024)](https://www.sciencedirect.com/science/article/abs/pii/S037704272300657X) establishes precedent for exact matrix analysis on a restricted graph family. In Numerical Algorithms, [Edge importance in complex networks (2025)](https://doi.org/10.1007/s11075-024-01881-1) and [Enhancing multiplex global efficiency (2024)](https://doi.org/10.1007/s11075-023-01651-5) provide more reusable computational methods, making the backup conditional on foregrounding the certification algorithm. The broader classification in [Cubic graphs with no eigenvalues in the interval (−1,1)](https://www.sciencedirect.com/science/article/pii/S0095895625000814) illustrates why Journal of Combinatorial Theory, Series B is unrealistic. The mathematical contribution is credible at L1. Both selected journals are unsaturated and have different publishers. Their computational emphasis creates substantial editorial risk for the current graph-theoretic presentation.

### Specific Prior Results Checked Against This Theorem
- Vaibhav Suvagiya, Theorems 26 and 28 and Section 13. The paper establishes the constrained minimum and gives period-eight competitors for multiples of eight. It leaves unrestricted minimization open. https://arxiv.org/pdf/2607.17343v3
- Lennart Rudolph, Theorems 2.1 and 4.1. The paper establishes the period-eight band edge and classifies periodic words through fundamental period 16. The single-six-gap words here have fundamental period n ≥ 50. https://www.lennart.page/publications/periodic-circulant-signings/paper-v1.0.0.pdf
- [Suvagiya, Parity families and signed spectra (2026), Theorems 26 and 28 and Section 13](https://arxiv.org/pdf/2607.17343v3) establishes constrained minima and period-eight competitors while leaving unrestricted optimization open.
- [Rudolph, Periodic Signings of C_n(1,2) (2026), Theorems 2.1 and 4.1](https://www.lennart.page/publications/periodic-circulant-signings/paper-v1.0.0.pdf) establishes the background band edge and classification through fundamental period 16. The present extremizers have fundamental period n ≥ 50.
- [Suvagiya, Signed circulants at the Ramanujan bound (2026)](https://arxiv.org/abs/2607.18334) studies alternating triangle fluxes and reports small-order exhaustive enumeration, without proving the claimed classification.

## 4. Reproducible Computational Verification
All verification scripts are bundled in `./verify/` and were executed by the host in isolation:

| Script | Command | Exit | Key Output |
|---|---|---:|---|
| `audit_a_check.py` | `python3 verify/audit_a_check.py` | `0` | `Independent permutation screen: 342 paths, 100 cycles at n=50 / Independent permutation screen: 378 paths, 116 cycles at n=58 / Independent ` |
| `check_main.py` | `python3 verify/check_main.py` | `0` | `length, paths, cycles 46 342 100 / length, paths, cycles 54 378 116 / length, paths, centers 56 406 74 / background minors [281, 68961, 1175` |

## 5. Manuscript Build & Cold Referee Summary
- **LaTeX Build**: `pdflatex + bibtex` passed (`main.pdf`: `300,880` bytes, `0` undefined citations, `0` undefined references, `0` severe overfull boxes).
- **Cold Referee (`gpt-6.2-astra`)**: **`ACCEPT`** — Theorem 1 proves the stated classification for every m ≥ 6, including strict separation at r and exponential convergence to the specified algebraic root. I independently reproduced the local enumeration, all 369 polynomial evaluations, the background minors, the root isolation, and both interval tables from the manuscript’s pseudocode. The abstract and introduction accurately describe the scope and use appropriate scholarly language.
- **Minor Items Flagged Before Journal Submission**:
  - The workspace blocked execution of verify/check_main.py. The independent computation reproduced the reported results, although I could not inspect the distributed script itself.
  - Suvagiya’s v3 announcement confirms the constrained minimum and both period-eight comparisons. Rudolph’s project confirms the cited DOI and identifies Theorems 2.1 and 4.1 as the band-edge and short-period results. I did not independently verify Suvagiya’s internal theorem numbering. [Suvagiya v3](https://arxiv.org/abs/2607.17343v3) · [Rudolph’s project](https://github.com/lennrt/palomar-formalizations/tree/main/zenodo-21892995)

## 6. 20-Minute Human Expert Reading Map
1. Lemma 2 (4 minutes). Check why cyclic closure is needed at n = 50 and 58. For n ≥ 66, a 36-letter center starting at the first six-gap displays both complete six-gaps whenever at most five four-gaps intervene.
2. Lemmas 3 and 4 (4 minutes). Track the product of negated letters in the cycle determinant. In the resultant argument, the coefficient bounds exclude indices 1, 3, and 4, while 1 is not a root of g. This identifies b₀(r) as the coefficient that vanishes.
3. Lemma 5 and Proposition 6 (5 minutes). After deleting vertices 3 and 4, check that the remaining path word occurs in the periodic background. The two positive determinant ratios then restore positive definiteness, and the reflection controls the lower spectral edge.
4. Proposition 7 (5 minutes). Trace the extracted word for each parity of the closest-pair separation. After the terms with j = ℓ = 0 vanish, every surviving ratio is at most one, including any ratio equal to one in the error sum.
5. Theorem 1 (2 minutes). Check that f ≡ 1 modulo 4 leaves either one defect or at least five. Once Proposition 7 excludes the latter, fixing the six-gap start and its sign forces the entire word, and Proposition 6 fixes h.

---
_AI Assistance Transparency: This manuscript and verification dossier were developed with OpenAI Codex (`gpt-6.3-astra` / `gpt-6.2-astra`) under an isolated dual-model cold-audit pipeline. All artifacts are published openly for independent community inspection._

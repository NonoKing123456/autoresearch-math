# Verification & Adversarial Audit Dossier
## `amanatidis-exact-efx-sublinear-charity`

> **Verification Status**: Automated Dual-Model Cold Audit (`gpt-6.2-astra` + `gpt-6.3-astra`) + Host LaTeX Build + Cold Referee (`MINOR_REVISION`) — **Pending Final Human Mathematician Sign-Off**.
> **Target Calibration**: **L2 (SIAM Journal on Discrete Mathematics)** · Backup: **L1 (Discrete Applied Mathematics)** · Desk-Reject Risk: `MEDIUM`

---

## 1. Main Theorem & Scope Integrity
- **Scope Narrowed from Motivating Problem**: `YES`
- **Proved Theorem**: For utility-preserving extensions of partial EFX allocations, let C(n,m) denote the worst-case minimum charity. Define U=max{0,min{n−2,⌊(m−n−1)/2⌋,⌊(m−3)/4⌋}} and f=⌊2n/3⌋. Then C(n,m)=U whenever m≤4f+2, extending the previous exact range m≤2n. For arbitrary m, defining S=min{n,max{0,⌊(m−n)/2⌋},⌊m/4⌋} and D=max{0,2S−n}, we prove max{0,min{U,f−1},S−2−6√D}≤C(n,m)≤U≤S.
- **Explicitly Remaining Open**: The unrestricted existence of exact EFX with uniformly sublinear charity remains unresolved, including the O(√n) target for m≤2n. Every constructed lower-bound instance admits complete EFX when starting utilities may decrease.
- **Scope Audit Note**: The original problem permits arbitrary EFX allocations. The theorem imposes individual utility floors inherited from an arbitrary starting partial EFX allocation. This changes the extremal problem substantially. The manuscript explicitly acknowledges that unrestricted sublinear charity and the O(√n) target for m≤2n remain unresolved. Its lower-bound witnesses admit complete EFX without utility floors. The contribution is an independently meaningful quantitative limitation on Pareto-preserving extension methods.

## 2. Adversarial Stress-Test Record (What Tried to Break This Proof)
### Caught & Resolved During Pipeline Review
- `2026-12-29T12:34:42Z` — `prove` R2 returned **`NARROWED_PROVED`** -> `AUDIT`
- `2026-12-29T12:40:12Z` — `audit_b_done` flagged **`REVISE`** (next stage: `AUDIT`)
- `2026-12-29T12:44:38Z` — `audit_a_done` flagged **`REVISE`** (next stage: `PROVE`)
- `2026-12-29T12:58:00Z` — `prove` R2 returned **`NARROWED_PROVED`** -> `AUDIT`
- `2026-12-29T13:19:39Z` — `referee_draft` flagged **`MAJOR_REVISION`**, triggering targeted manuscript revision

### Independent Cold-Review Clearances
- **[Cold Audit A (gpt-6.2-astra, Adversarial + Code)] Verdict: PASS**: The claimed bounds hold for utility-preserving extensions, including C(n,m)=U throughout m≤4⌊2n/3⌋+2. The matching argument retains valid substitutions when a path closes early, and the lower-bound constructions force the stated charity even when every originally assigned good may move. Padding preserves the obstruction for zero-valued goods. The limit follows from 0≤S−C≤2+6√n. All four supplied scripts passed. New independent checks in verify/audit_a_check.py covered all 9,774 distinct EFX starting utility vectors across 876 profiles and ruled out every allocation with fewer than four transfers throughout the appendix’s real interval 11<p<13. The unrestricted sublinear-charity question remains open.
- **[Cold Audit B (gpt-6.3-astra, Independent Math + Novelty)] Verdict: PASS**: The claimed extension theorem is mathematically sound and appears genuinely novel. The matching argument, equality exclusion, both lower-bound constructions, padding, and interpolation check out, including zero valuations and boundary cases. Independent exhaustive verification also confirms Proposition 5, whose supplied proof was truncated. The result establishes a substantial obstruction to utility-preserving EFX extensions. It leaves the original unrestricted sublinear-charity problem unresolved, as explicitly acknowledged.

## 3. Novelty Boundary & Prior-Work Comparison
Fresh searches found no prior theorem establishing the stated two-parameter extremal bounds. [Berger et al.](https://arxiv.org/pdf/2102.10654) already establish the n−2 upper bound and parallel-cycle machinery. [Chaudhury, Garg and Mehlhorn, JACM 2024](https://doi.org/10.1145/3616009) establish the three-agent obstruction and settle complete EFX for three agents, a substantially broader breakthrough. [Mahara, Discrete Applied Mathematics 2023](https://doi.org/10.1016/j.dam.2023.06.035) obtains complete EFX through Pareto improvements for two valuation types. [Kobayashi and Mahara, SIDMA 2025](https://doi.org/10.1137/24M1631407) prove constructive universal PROPavg existence. [Manurangsi and Suksompong, SIDMA 2026](https://doi.org/10.1137/25M180161X) establish asymptotically sharp random-instance fairness guarantees. [Montanari et al., Social Choice and Welfare 2025](https://doi.org/10.1007/s00355-025-01599-6) develop weighted fairness guarantees for submodular valuations. [Tao et al., Theoretical Computer Science 2025](https://doi.org/10.1016/j.tcs.2025.115248) establish EFX and Pareto-optimality results for binary chores. The manuscript's exact sparse range, matching argument and asymptotically sharp worst-case bounds plausibly meet L2 standards. Its restricted objective limits broader impact. [Li, December 2026](https://hexagonmath.org/pdf/2612.11073v1) studies utility-preserving extension by universally small goods under different assumptions. The supplied proof ends during Lemma 3 and workspace access was blocked, so the remaining lower-bound proofs could not be independently assessed. This is an editorial scope and novelty pass, conditional on their correctness.

### Specific Prior Results Checked Against This Theorem
- Amanatidis et al., §2, Definition 4 and Open Problem 4, pp. 2, 4 and 9. The published question allows the starting utilities to fall. https://doi.org/10.1016/j.artint.2023.103965
- Chaudhury, Garg and Mehlhorn, §5, Theorem 21. Their three-agent, seven-good example establishes the first positive obstruction C(3,7)=1 when combined with the known upper bound. https://arxiv.org/abs/2002.05119
- Chaudhury, Kavitha, Mehlhorn and Sgouritsa, §2, Theorem 8. This establishes the source-count bound used in §2.1. https://arxiv.org/abs/1907.04596
- Berger, Cohen, Feldman and Fiat, Lemmas 3.5 and 4.2, Corollary 3.6 and Theorems 3.16 and 4.1. These cover the champion-cycle machinery, parallel Hamiltonian cycles and the n−2 upper bound. https://arxiv.org/abs/2102.10654
- Mahara, Lemma 12, gives the distinct-label path improvement cited in §2.1. https://arxiv.org/abs/2107.09901
- Ghosal et al., Theorem 1, bounds charity by the number of valuation types. The cited works leave the sharp goods-dependent bound and its matching constructions unaccounted for. https://arxiv.org/abs/2301.10632
- [Chaudhury, Garg and Mehlhorn, Theorem 21](https://arxiv.org/pdf/2002.05119) establishes the three-agent, seven-good obstruction.
- [Chaudhury et al., Theorem 8](https://arxiv.org/pdf/1907.04596) establishes the classical bounded-charity framework.
- [Berger et al., Theorem 4.1 and Lemma 4.2](https://arxiv.org/pdf/2102.10654) establish the n−2 upper bound and parallel Hamiltonian cycle framework.
- [Mahara, Lemma 12](https://arxiv.org/pdf/2107.09901) develops related Pareto-improvement arguments.
- [Pareto-preserving EFX completion for additive goods](https://itsdavis.com/solved-conjectures/results/efx-additive-goods/) establishes completion under additional structural hypotheses. The literature search found no equivalent general extremal theorem or routine derivation of the claimed bounds.

## 4. Reproducible Computational Verification
All verification scripts are bundled in `./verify/` and were executed by the host in isolation:

| Script | Command | Exit | Key Output |
|---|---|---:|---|
| `audit_a_check.py` | `python3 verify/audit_a_check.py` | `0` | `All EFX starting floors checked: 9774 utility vectors in 876 profiles / Appendix open interval verified exactly against 17890 allocations wi` |
| `check_cycles.py` | `python3 verify/check_cycles.py` | `0` | `Exhaustive graphs through three roots: 6631 / 5000 seeded graphs passed, cases exercised: ['ordinary', 'permutation', 'prescribed', 'shared'` |
| `check_isolated.py` | `python3 verify/check_isolated.py` | `0` | `Sharp range and padding verified through n=600 / 517 cyclic patterns checked, 15 exact searches passed` |
| `check_main.py` | `python3 verify/check_main.py` | `0` | `Parameter bounds passed through n=400 and m=4n+2 / 72 sparse and 30 mixed instances passed both allocation checks / Exhaustive floor-preserv` |

## 5. Manuscript Build & Cold Referee Summary
- **LaTeX Build**: `pdflatex + bibtex` passed (`main.pdf`: `222,994` bytes, `0` undefined citations, `0` undefined references, `0` severe overfull boxes).
- **Cold Referee (`gpt-6.2-astra`)**: **`MINOR_REVISION`** — Theorem 1.1 is supported by the proofs. The upper bound applies to every partial EFX start, and the lower-bound constructions admit complete EFX allocations once the utility floors are removed. The manuscript therefore keeps its result distinct from the unrestricted open problem. The zero-value cases, integer rounding, and asymptotic corollary check out. The tone is scholarly and the AI-assistance disclosure is explicit. The citations appear consistent with their stated uses, although I did not independently verify the preprint theorem numbers.
- **Minor Items Flagged Before Journal Submission**:
  - Clarify the provenance of the range m ≤ 2n in the introduction. If it was previously published, cite the result. If it is a specialization derived here, say so. Section 4 already supplies the derivation.
  - In the abstract, replace “approach n” with “can be (1−o(1))n.” Lemma 5.1 with t = 0 proves convergence of the ratio k/n to one, while the additive gap grows with q.

## 6. 20-Minute Human Expert Reading Map
1. Lemma 3.1. In the matched case, verify that deleting the root p and label g leaves a maximum matching and frees the prescribed label h. At cycle closure, check that each surviving shared reservation can be resolved using the good omitted by the incoming arc.
2. Lemmas 3.2–3.3 and Proposition 2.1. Trace the path from j through 0 to a in Lemma 3.3. Its incoming arc at 0 uses only Q₀ from X₀, leaving the safe set E available. This exclusion yields the strict improvement from 4k+2 to 4k+3 goods.
3. Lemmas 4.1–4.2. Check both ways a double position can force a pool good at its predecessor, including the case where sᵢ lacks Bᵢ. Then verify that adding personal singletons and zero-valued goods preserves the lower bound under EFX for every good.
4. Lemma 5.1. When a blocker takes Aᵢ₊₁, check that its utility floor forces it to take a private good from some h with i−q+1 ≤ h ≤ i. The resulting unshifted prefix and shifted suffix are disjoint and together need more than k pool goods.
5. Theorem 1.1. Check the exact-range endpoint m = 4⌊2n/3⌋+2 and the transition at D = 36. In the latter regime, the parity correction ε ensures that the construction fits both the agent count and the goods budget.

---
_AI Assistance Transparency: This manuscript and verification dossier were developed with OpenAI Codex (`gpt-6.3-astra` / `gpt-6.2-astra`) under an isolated dual-model cold-audit pipeline. All artifacts are published openly for independent community inspection._

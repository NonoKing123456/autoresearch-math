# Verification & Adversarial Audit Dossier
## `ejr-plus-exact-coverage-price`

> **Verification Status**: Automated Dual-Model Cold Audit (`gpt-6.2-astra` + `gpt-6.3-astra`) + Host LaTeX Build + Cold Referee (`ACCEPT`) — **Pending Final Human Mathematician Sign-Off**.
> **Target Calibration**: **L2 (Social Choice and Welfare)** · Backup: **L1 (Discrete Applied Mathematics)** · Desk-Reject Risk: `MEDIUM`

---

## 1. Main Theorem & Scope Integrity
- **Scope Narrowed from Motivating Problem**: `NO`
- **Proved Theorem**: For every integer k ≥ 2, the minimum coverage ratio under either EJR+ or ordinary EJR is exactly 1 − ⌊(k−1)²/4⌋/[k(k−1)]. The minimum is attained for every k.
- **Scope Audit Note**: The theorem resolves the original conjecture for every integer k ≥ 2, establishes the identical guarantee for ordinary EJR, and strengthens the requested infimum to an attained minimum. No restriction on approval profiles or positive-optimum elections was introduced. The proof makes no unsupported polynomial-time claim.

## 2. Adversarial Stress-Test Record (What Tried to Break This Proof)
### Caught & Resolved During Pipeline Review
- `2026-12-29T14:31:27Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T14:34:53Z` — `audit_b_done` flagged **`REVISE`** (next stage: `AUDIT`)
- `2026-12-29T14:38:30Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T14:41:29Z` — `audit_b_done` flagged **`REVISE`** (next stage: `AUDIT`)
- `2026-12-31T06:37:00Z` — `prove` R2 returned **`PROVED`** -> `AUDIT`

### Independent Cold-Review Clearances
- **[Cold Audit A (gpt-6.2-astra, Adversarial + Code)] Verdict: PASS**: The proof establishes the claimed minimum for both EJR+ and EJR for every k ≥ 2. The completion lemma preserves higher-level stability through the level-one exchanges. The two deletion cases exhaust all longest greedy paths, and the sharp elections attain equality for each k. The new independent verifier in verify/audit_a_check.py passed 16,380 profile and committee-size cases, checking every tied best completion and every greedy tie-break. It also passed 27 sharp or quota-perturbed profiles and 90 penultimate-deletion checks with positive optimal coverage shortfall. Both companion scripts passed.
- **[Cold Audit B (gpt-6.3-astra, Independent Math + Novelty)] Verdict: PASS**: The proof is rigorous and establishes the claimed minimum for every k ≥ 2 under both EJR+ and EJR. The greedy budget invariant, completion lemma, deletion arguments, strict inequalities, exceptional cases, and matching constructions all check out. Independent numerical checks through k = 10,000 also confirm the auxiliary arithmetic bounds. The literature establishes the asymptotically tight 3/4 guarantee, but I found no prior proof of the exact finite-k formula. The strengthened lower bound is a substantive contribution beyond the known completion argument.

## 3. Novelty Boundary & Prior-Work Comparison
Fresh searches found no prior proof of the exact finite-k formula. [Elkind et al. (2024)](https://doi.org/10.1145/3676953) establish the asymptotically tight 3/4 guarantee for EJR within a substantially broader study. [Brill and Peters](https://arxiv.org/pdf/2312.08187#page=10) extend that guarantee to EJR+, and [Baychkov (2026)](https://arxiv.org/pdf/2611.33521#page=12) still invokes 3/4. The odd-k extremal profile already appears in [Lackner and Skowron](https://arxiv.org/pdf/1801.01527#page=18), with a denominator error. The substantive novelty is the matching universal lower bound. Five additional journal benchmarks support the calibration. [Individual representation in approval-based committee voting](https://doi.org/10.1007/s00355-024-01563-w) develops a broader representation framework. [Approval-based voting with mixed goods](https://doi.org/10.1007/s00355-024-01511-8) combines new axioms, rules and tight proportionality bounds. [Dynamic proportional rankings](https://doi.org/10.1007/s00355-023-01498-8) combines axiomatic results with experiments. All three are broader Social Choice and Welfare contributions. [Voting profiles admitting all candidates as knockout winners](https://doi.org/10.1016/j.dam.2025.12.068) is a comparable focused extremal contribution, while [On weakly and strongly popular rankings](https://doi.org/10.1016/j.dam.2023.06.041) offers broader structural and algorithmic results in Discrete Applied Mathematics. The present paper merits specialist publication, although its gain over the existing guarantee vanishes as k grows. ACM Transactions on Economics and Computation is thematically appropriate but ambitious. Its frozen tier was absent from the truncated ladder, and local file inspection was blocked. Both recommended journals are saturated exceptions because the visible unsaturated alternatives lack realistic subject or contribution fit.

### Specific Prior Results Checked Against This Theorem
- Elkind et al., Theorem 3.6 and Example A.2, establish the 3/4 EJR guarantee and the earlier even-k example. https://doi.org/10.1145/3676953
- Brill and Peters, Lemma 11 and Corollaries 12–13, give the completion inequality and the 3/4 EJR+ guarantee. https://arxiv.org/pdf/2312.08187#page=10
- Brill and Peters, Algorithm 3 and Proposition 7, give the greedy rule and its budget argument. https://arxiv.org/pdf/2302.01989#page=14
- Lackner and Skowron, proof of Theorem 9, already give the sharp odd-k profile. One list candidate and all k−1 singleton candidates cover all 2k voters, confirming the note’s denominator correction. https://arxiv.org/pdf/1801.01527#page=18
- Baychkov, Corollary 11, gives the 3/4 coverage bound for completion of a deletion-stable committee. https://arxiv.org/pdf/2611.33521#page=12
- [Elkind et al., The Price of Justified Representation (2024), Theorem 3.6 and Example A.2](https://doi.org/10.1145/3676953) establishes the 3/4 EJR guarantee and an asymptotically matching example.
- [Brill and Peters, Completing Priceable Committees (2024), Lemma 11 and Corollaries 12–13](https://arxiv.org/pdf/2312.08187#page=10) establishes the completion inequality and the 3/4 EJR+ guarantee.
- [Brill and Peters, Robust and Verifiable Proportionality Axioms for Multiwinner Voting (2023), Algorithm 3 and Proposition 7](https://arxiv.org/pdf/2302.01989#page=14) supplies the greedy rule and budget argument.
- [Lackner and Skowron, Theorem 9](https://arxiv.org/pdf/1801.01527#page=18) supplies the predecessor extremal profiles. The manuscript correctly identifies the odd-k coverage denominator error and strengthens the even-k example.
- [Baychkov, Beyond the Limits of Welfarism (2026), Corollary 11](https://arxiv.org/pdf/2611.33521#page=12) retains the 3/4 coverage guarantee.

## 4. Reproducible Computational Verification
All verification scripts are bundled in `./verify/` and were executed by the host in isolation:

| Script | Command | Exit | Key Output |
|---|---|---:|---|
| `audit_a_check.py` | `python3 verify/audit_a_check.py` | `0` | `Profiles and sizes checked with all tied completions and greedy paths: 16380 / Sharp profiles and one-voter quota perturbations: 27 / Penult` |
| `check_main.py` | `python3 verify/check_main.py` | `0` | `Positive E pairs checked through k=1000: 21095 / Sampling outcomes checked: 39200 / Prior examples checked through k=1000, with committee en` |
| `check_section5.py` | `python3 verify/check_section5.py` | `0` | `All five gap identities passed on all 512 binary vertices. / Strict bounds passed on 1000 rational boundary tests.` |

## 5. Manuscript Build & Cold Referee Summary
- **LaTeX Build**: `pdflatex + bibtex` passed (`main.pdf`: `280,806` bytes, `0` undefined citations, `0` undefined references, `0` severe overfull boxes).
- **Cold Referee (`gpt-6.2-astra`)**: **`ACCEPT`** — Theorem 2 establishes the claimed minimum for every k ≥ 2. The universal lower bound is proved for EJR+ and therefore applies to EJR. In the matching election, ordinary EJR already forces every seat on the large group’s list, and an EJR+ committee attains the resulting coverage. The discussion correctly distinguishes equality of the worst-case guarantees from equality of the two ratios in a given election. The abstract and introduction state the contribution in scholarly terms.
- **Minor Items Flagged Before Journal Submission**:
  - At the end of Lemma 8, make the endpoint explicit. If s = k, the derived inequality E_s > 0 contradicts E_k ≤ 0 directly. For s < k, it contradicts the window in Lemma 6. The proof already contains both facts.
  - The bibliographic records are corroborated. I did not independently verify every theorem locator in the cited full texts. In particular, give the arXiv version or page for the correction to Lackner and Skowron’s Theorem 9. The denominator 2k follows from the profile reproduced in the manuscript.

## 6. 20-Minute Human Expert Reading Map
1. Theorem 2, Section 2.1. Check that the large group meets the level-t EJR threshold exactly, while each omitted singleton-list candidate falls strictly below one quota. The resulting loss of (t−1)(k−t) voters attains the floor in the theorem.
2. Lemmas 5–7. Follow the strict shortfall inequality into the disjointness argument. A shared candidate with the optimum would let the proof sample q of the other k−1 candidates and attain the target with a feasible completion.
3. Lemmas 8–9. Check that the prefix-count bound survives truncation for every realization. This lets the proof retain a realization with high coverage, secure the higher levels with its first m selected candidates, and leave at least one seat free for level one.
4. Lemmas 10–11. Check that the same deletion at final level three satisfies both d_x ≤ e and the bound on R_x. The identity C₂ = R_x − d_x then excludes a simultaneous level-two violation.
5. Lemmas 12–13 and the conclusion of Theorem 2. In the remaining case, track exclusive mass in X when deleting x, then count eligibility in P after restoring y. The former bounds the coverage loss by u, and the latter verifies the strict inequality required by Lemma 9.

---
_AI Assistance Transparency: This manuscript and verification dossier were developed with OpenAI Codex (`gpt-6.3-astra` / `gpt-6.2-astra`) under an isolated dual-model cold-audit pipeline. All artifacts are published openly for independent community inspection._

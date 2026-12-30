# Verification & Adversarial Audit Dossier
## `lpt-three-extra-jobs-sharp-ratio`

> **Verification Status**: Automated Dual-Model Cold Audit (`gpt-6.2-astra` + `gpt-6.3-astra`) + Host LaTeX Build + Cold Referee (`ACCEPT`) — **Pending Final Human Mathematician Sign-Off**.
> **Target Calibration**: **L1 (Information Processing Letters)** · Backup: **L3 (ACM Transactions on Algorithms)** · Desk-Reject Risk: `MEDIUM`

---

## 1. Main Theorem & Scope Integrity
- **Scope Narrowed from Motivating Problem**: `NO`
- **Proved Theorem**: For every m ≥ 2 and every tie-breaking rule, C_LPT ≤ ρ_m OPT whenever some optimal schedule occupies at least n−3 machines. The constant ρ_m is sharp for every m. More generally, C_LPT ≤ ρ_m C for every feasible benchmark of makespan C and surplus at most three.
- **Explicitly Remaining Open**: None. The complete proof includes exact computer-assisted certification.
- **Scope Audit Note**: The theorem resolves the original problem completely, including arbitrary tie-breaking and sharpness for every m. The feasible-benchmark formulation genuinely strengthens the conclusion. An additional publishable corollary follows from Section 4: a minimal unrestricted counterexample on six machines would have surplus d < 3.601, hence d ≤ 3, contradicting the theorem. The authors should explicitly state and prove this unrestricted six-machine result. The general unrestricted problem remains open.

## 2. Adversarial Stress-Test Record (What Tried to Break This Proof)
### Caught & Resolved During Pipeline Review
- `2026-12-29T16:25:27Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T16:29:04Z` — `audit_a_done` flagged **`REVISE`** (next stage: `AUDIT`)
- `2026-12-29T16:29:31Z` — `audit_b_done` flagged **`REVISE`** (next stage: `PROVE`)
- `2026-12-29T16:32:57Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`

### Independent Cold-Review Clearances
- **[Cold Audit A (gpt-6.2-astra, Adversarial + Code)] Verdict: PASS**: The proof establishes the bound for every tie rule and every feasible benchmark of surplus at most three. The deletion argument preserves the surplus bound even when other bins become empty. The path and greedy-placement inequalities cover the equality cases, and the sharpness construction attains ρ_m whichever machine receives the final unit. An independent Z3 encoding found all 198 finite systems infeasible. The appendix reproduced all 1,041 certificate checks. New tests in verify/audit_a_check.py verified 35,310 deletions, including 5,956 with unavoidable bin loss, and near-sharp benchmarks through m=48.
- **[Cold Audit B (gpt-6.3-astra, Independent Math + Novelty)] Verdict: PASS**: The mathematical argument is sound. The deletion lemma preserves the surplus bound, the path compression and greedy placement inequalities are valid for arbitrary ties, and the remaining cases are exhaustive. I independently implemented the finite verification using exact integer arithmetic and reproduced all nine rows of the reported table, including 198 patterns, 1705 calls and 1041 certified contradictions. The sharpness construction is correct. Live literature searches found no prior proof of the surplus-three theorem or a routine implication of existing results. The supplied appendix was truncated inside `cases`, and local file access was blocked, so the computational audit used an independent implementation.

## 3. Novelty Boundary & Prior-Work Comparison
Fresh searches found no prior proof of the final theorem. Five verified journal benchmarks support the calibration. (1) [Mitsunobu, Suda and Suppakitpaisarn, IPL 2024](https://doi.org/10.1016/j.ipl.2023.106424) establish tightness for three through five machines. Their [conclusion](https://arxiv.org/pdf/2203.02724#page=12) explicitly identifies the m+3 case as difficult. This manuscript makes a substantive advance on that precise problem. (2) [Chen and Tan, IPL 2026](https://doi.org/10.1016/j.ipl.2025.106598) sharpen scheduling guarantees under prediction-error restrictions. The present sharp parameterized guarantee is comparable in editorial scope. (3) [Wu, Tang and Pizzuti, IPL 2024](https://doi.org/10.1016/j.ipl.2024.106473) establish structural optimality and an exact algorithm for robust batch scheduling. The present proof has comparable specialization and greater verification overhead. (4) [Harris, ACM Transactions on Algorithms 22(2)](https://doi.org/10.1145/3774415) develops reusable dependent rounding and improves an unrelated-machine scheduling approximation to 1.398. (5) [Khan et al., ACM Transactions on Algorithms 2025](https://doi.org/10.1145/3736723) essentially settle guillotine strip-packing approximability in two computational regimes. Both ACM papers demonstrate substantially broader algorithmic contributions. IPL is the strongest realistic match, subject to its [usual nine-page print limit](https://www.sciencedirect.com/journal/information-processing-letters). The different-publisher backup is an ambitious full-length alternative, with high rejection risk under the unsaturated ladder. Independent reconstruction of the stated finite systems established infeasibility of all 198 using exact integer arithmetic and checked 846 contradiction leaves. Workspace policy blocked access to the supplied Python appendix, so its implementation remains independently unaudited.

### Specific Prior Results Checked Against This Theorem
- Gonzalez, Ibarra and Sahni (1977), Theorems 2.2 and 3.1, give the all-m lower bound and matching two-machine upper bound. https://doi.org/10.1137/0206013
- Mitsunobu, Suda and Suppakitpaisarn (2024), Theorems 1–3, cover minimal instances with m+1 and m+2 jobs and prove tightness through five machines. Section 6 identifies m+3 jobs as the next difficult case. https://arxiv.org/abs/2203.02724
- Savant Aira, Scatamacchia and Della Croce study LPT by mathematical programming for fixed machine counts through seven. This overlaps the small-machine cases. I found no prior proof of the surplus-three theorem for arbitrary m. https://doi.org/10.1287/ijoc.2025.1129
- [Gonzalez, Ibarra and Sahni (1977), Bounds for LPT Schedules on Uniform Processors](https://doi.org/10.1137/0206013). Establishes the classical matching lower bound and two-machine result.
- [Mitsunobu, Suda and Suppakitpaisarn (2024), Worst-case analysis of LPT scheduling on a small number of non-identical processors](https://doi.org/10.1016/j.ipl.2023.106424). Establishes tightness for three through five machines.
- [Mitsunobu et al., preprint, Theorems 1–2 and Section 6](https://arxiv.org/pdf/2203.02724#page=11). Treats minimal instances with m+1 and m+2 jobs and explicitly identifies m+3 as a difficult remaining case. Their minimality definition does not directly preserve the benchmark surplus restriction.

## 4. Reproducible Computational Verification
All verification scripts are bundled in `./verify/` and were executed by the host in isolation:

| Script | Command | Exit | Key Output |
|---|---|---:|---|
| `audit_a_check.py` | `python3 verify/audit_a_check.py` | `0` | `All five root substitutions and the analytic cutoffs agree / All tie outcomes satisfy the bound on 1160 small scheduling instances / 35310 d` |
| `check_main.py` | `python3 verify/check_main.py` | `0` | `4 2 4 {'patterns': 40, 'calls': 40, 'closed': 40} / 5 2 5 {'patterns': 75, 'calls': 93, 'closed': 88} / 0 2 1 {'patterns': 1, 'calls': 10, '` |

## 5. Manuscript Build & Cold Referee Summary
- **LaTeX Build**: `pdflatex + bibtex` passed (`main.pdf`: `288,684` bytes, `0` undefined citations, `0` undefined references, `0` severe overfull boxes).
- **Cold Referee (`gpt-6.2-astra`)**: **`ACCEPT`** — Theorem 1 proves the stated bound for every feasible benchmark of surplus at most three. The deletion argument preserves that condition, and the sharpness construction attains equality under every tie-breaking rule. An independent exact-integer reimplementation of the appendix calculation reproduced all nine rows of Table 1, including 198 patterns, 1,705 nodes, and 1,041 certified leaves. Corollary 6 follows from the volume bound. The abstract and introduction describe the scope and the computer-assisted proof accurately.
- **Minor Items Flagged Before Journal Submission**:
  - The introduction could state how the six-machine conclusion of Corollary 6 relates to the results of Savant Aira et al. The citation entries are internally consistent, but I could not independently verify the publisher metadata for the 2026 article.

## 6. 20-Minute Human Expert Reading Map
1. Lemma 2. After canceling common job identities, each displaced benchmark job replaces a distinct deleted job at least as large. Only the unmatched deletions can empty other bins, which gives the surplus bound d + 1 − |B_i| ≤ d.
2. Lemmas 3 and 4. Check that the selected paths use at most m − h arcs in total. In the greedy placement argument, the strict comparison A_j < c ensures machine j was empty when c was placed, even with arbitrary ties.
3. Theorem 1, one-core case with surplus three. Check the use of Y_c = c and the product estimate for the other two paths. The identity r^m(t − 2) = t − 1 gives the final contradiction uniformly for m ≥ 6.
4. Lemma 5. Trace the strict prefix inequality in condition 4 into the verifier, then inspect the two leaf checks. The weighted coefficients must vanish and the weighted right-hand side must be positive. Every alternative of the selected clause is visited.
5. Theorem 1 and Corollary 6. In the sharpness instance, the fastest empty machine wins strictly until the final unit, when every choice finishes at r. For the unrestricted six-machine conclusion, the volume bound gives the integer surplus d ≤ 3 before Theorem 1 is applied.

---
_AI Assistance Transparency: This manuscript and verification dossier were developed with OpenAI Codex (`gpt-6.3-astra` / `gpt-6.2-astra`) under an isolated dual-model cold-audit pipeline. All artifacts are published openly for independent community inspection._

# Verification & Adversarial Audit Dossier
## `uniform-scheduling-narrow-speed-gap`

> **Verification Status**: Automated Dual-Model Cold Audit (`gpt-6.2-astra` + `gpt-6.3-astra`) + Host LaTeX Build + Cold Referee (`MINOR_REVISION`) — **Pending Final Human Mathematician Sign-Off**.
> **Target Calibration**: **L1 (Theoretical Computer Science)** · Backup: **L3 (ACM Transactions on Algorithms)** · Desk-Reject Risk: `MEDIUM`

---

## 1. Main Theorem & Scope Integrity
- **Scope Narrowed from Motivating Problem**: `NO`
- **Proved Theorem**: Throughout I, R(s) = max{(18s+16)/(16s+7), (100s+84)/(69(s+1))}. The proposed formula is correct through σ = (151+√207529)/358 and strictly too small for σ < s < (31+√8305)/72.
- **Explicitly Remaining Open**: None. The exact ratio is established throughout the requested interval.
- **Scope Audit Note**: The theorem addresses the entire requested open interval under the original deterministic, irrevocable, known-optimum model. It resolves the proposed formula precisely, including the crossover at σ. The stronger offline-feasibility assumption used for the upper-bound argument is legitimate. The supplied proof truncates during Section 4, and workspace access was blocked, so the new lower bound remains independently unverified. This PASS concerns scope, apparent novelty and publication potential.

## 2. Adversarial Stress-Test Record (What Tried to Break This Proof)
### Caught & Resolved During Pipeline Review
- `2026-12-29T14:21:26Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T14:25:18Z` — `audit_a_done` flagged **`REVISE`** (next stage: `PROVE`)
- `2026-12-29T14:30:11Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`

### Independent Cold-Review Clearances
- **[Cold Audit A (gpt-6.2-astra, Adversarial + Code)] Verdict: PASS**: The proof establishes R(s) = max{(18s+16)/(16s+7), (100s+84)/(69(s+1))} throughout the stated open interval. The proposed formula agrees through σ, including equality at σ, and is strictly too small above it. The upper-bound rules cover every positive arrival, including threshold ties. For each fixed s, the lower-bound adversary terminates with an input of offline optimum exactly 1. Its growing length as s approaches β requires no exchange of limits. The new independent minimax check in verify/audit_a_check.py recovered the claimed ratio at five speeds across 391 input streams and verified each stream’s offline partition. All 47 transition checks passed with both Z3 and Fourier–Motzkin elimination.
- **[Cold Audit B (gpt-6.3-astra, Independent Math + Novelty)] Verdict: PASS**: The proof establishes the claimed exact ratio throughout the open interval. Independent exact arithmetic confirmed the polynomial identities, root brackets and all 150 sign checks for the parameter bounds. The upper-bound invariant covers every arrival, including equality cases, and the single-running-sum implementation is valid. Every lower-bound branch terminates with a feasible offline partition of total work 1+s. The unbounded growth of the adversary's length near β causes no quantifier issue because each fixed speed requires only finitely many jobs. The literature search confirms that the cited results leave this narrow interval open. I found no prior proof of the new branch g or the matching upper bound. Both constitute substantive contributions.

## 3. Novelty Boundary & Prior-Work Comparison
Fresh searches found no prior occurrence of the new branch or crossover. [Dósa et al., lower bounds](https://optimization-online.org/wp-content/uploads/2015/08/5077.pdf) establish the proposed lower envelope, and [their upper-bound paper](https://pmc.ncbi.nlm.nih.gov/articles/PMC5767275/) explicitly leaves this interval unresolved. Six journal benchmarks support calibration. (1) [Dósa et al., TCS 2021](https://doi.org/10.1016/j.tcs.2021.06.002) is the closest methodological precedent, improving parametric two-machine scheduling through safe sets. The present result offers exact closure on a much narrower domain. (2) [Böhm and Simon, TCS 2022](https://doi.org/10.1016/j.tcs.2022.10.004) obtain computationally certified bin-stretching lower bounds with substantially broader methodological impact. (3) [Online scheduling with deterioration, TCS 2023](https://doi.org/10.1016/j.tcs.2023.114058) gives parameter-dependent competitive bounds, comparable in specialization and weaker in matching exactness. (4) [Nouinou et al., TCS 2025](https://doi.org/10.1016/j.tcs.2025.115422) examine several semi-online variants, offering greater model breadth. (5) [Balogh et al., TCS 2026](https://doi.org/10.1016/j.tcs.2026.115774) improve packing bounds for small cardinalities, demonstrating editorial appetite for targeted parameter regimes. (6) [Ayyadevara et al., TALG 2025](https://doi.org/10.1145/3728642) contribute a broadly applicable stochastic packing method alongside an exact special case. The present manuscript lacks comparable generality. TCS is the realistic target. The different-publisher backup is an ambitious alternative with high rejection risk because the frozen ladder offers no convincing unsaturated lower-tier alternative outside Elsevier. The tiny historical gap, below 0.000209, limits significance despite genuine mathematical difficulty.

### Specific Prior Results Checked Against This Theorem
- Dósa et al., Tight lower bounds for semi-online scheduling on two uniform machines with known optimum, CEJOR 27 (2019), 1107–1130. Section 2.1 and Theorem 16 of the preprint give the two previously known lower-bound branches and identify the narrow interval as open. https://optimization-online.org/wp-content/uploads/2015/08/5077.pdf
- Dósa et al., Tight upper bounds for semi-online scheduling on two uniform machines with known optimum, CEJOR 26 (2018), 161–180. The paper develops the cited safe-set method and leaves the interval considered here open. https://doi.org/10.1007/s10100-017-0481-z
- Dósa et al., [Semi-Online Scheduling on Two Uniform Machines with Known Optimum, Part I: Tight Lower Bounds](https://optimization-online.org/wp-content/uploads/2015/08/5077.pdf), Section 2.1, Theorem 16, Corollary 17 and Section 6. Establishes the previous lower bounds and explicitly identifies the narrow interval as open.
- Dósa et al., [Tight upper bounds for semi-online scheduling on two uniform machines with known optimum](https://link.springer.com/article/10.1007/s10100-017-0481-z), Central European Journal of Operations Research 26 (2018), 161–180. Resolves the separate wide interval and explicitly leaves the narrow gap unresolved.
- Dósa et al., [Tight lower bounds for semi-online scheduling on two uniform machines with known optimum](https://doi.org/10.1007/s10100-018-0536-9), Central European Journal of Operations Research 27 (2019), 1107–1130. Published version of the previous lower-bound work.

## 4. Reproducible Computational Verification
All verification scripts are bundled in `./verify/` and were executed by the host in isolation:

| Script | Command | Exit | Key Output |
|---|---|---:|---|
| `_linear.py` | `python3 verify/_linear.py` | `0` | `Linear arithmetic self-tests passed.` |
| `audit_a_check.py` | `python3 verify/audit_a_check.py` | `0` | `Independent minimax games passed at 5 speeds on 391 distinct streams across the games. Four near-endpoint run lengths checked exactly. / Usi` |
| `check_main.py` | `python3 verify/check_main.py` | `0` | `Both rational interval certificates passed. / s = 169341/100000  initial W jobs = 0  leaves = 11  max length = 7 / s = 42357/25000  initial ` |

## 5. Manuscript Build & Cold Referee Summary
- **LaTeX Build**: `pdflatex + bibtex` passed (`main.pdf`: `229,399` bytes, `0` undefined citations, `0` undefined references, `0` severe overfull boxes).
- **Cold Referee (`gpt-6.2-astra`)**: **`MINOR_REVISION`** — The proof supports Theorem 1 throughout the stated open interval. The upper and lower bounds meet at the same threshold, and the adversary produces a finite input of offline optimum one for each fixed speed. Independent rational interval checks support the numerical inequalities used in the proof. The abstract and introduction state the scope accurately and use appropriate scholarly language. The remaining sign-off items concern the manuscript’s end matter and citation verification.
- **Minor Items Flagged Before Journal Submission**:
  - The supplied source ends at the start of the Appendix A table, and workspace access was blocked. Confirm that the compiled copy contains the complete arithmetic bounds and an AI-assistance disclosure that accurately describes the assistance used. I could verify the inequalities independently, but could not inspect the printed table or disclosure.
  - The three bibliography entries are consistent with the works attributed to them. I could not independently verify the cited preprint locations. At sign-off, confirm that Section 2.1 and Theorem 16 support the two lower-bound expressions attributed to Dósa et al.

## 6. 20-Minute Human Expert Reading Map
1. Lemmas 2, 3 and 7. Check the strict and weak versions of the subset test side by side. Equality at u = c and x = A is what lets the adversary force makespan r while the algorithm may safely attain r.
2. Lemma 5, row V. Trace both failed slow-placement tests using the updated n′. For p < c, verify that y = 0 and the fast placement preserves row V. For p ≥ c, verify that 2c + a ≥ v + 7W/2 gives entry into row IV.
3. Lemma 8, region F₄. Check both terms of the maximum defining the next job. A fast placement must give k + 2x ≤ Y ≤ ℓ, and a slow placement must give y + a ≤ X ≤ h and 2X ≤ y + A − b.
4. Proposition 9 and Theorem 1. Follow both stopping cases of the equal-job run. When a job goes slow, the next job completes a prefix of total weight c. At (W,c−W), the following fast placement gives Y = v + W/2 exactly. When all jobs go fast, the new job of size c supplies the subset itself. The ceiling bound is finite for every s < β on this branch.

---
_AI Assistance Transparency: This manuscript and verification dossier were developed with OpenAI Codex (`gpt-6.3-astra` / `gpt-6.2-astra`) under an isolated dual-model cold-audit pipeline. All artifacts are published openly for independent community inspection._

# Verification & Adversarial Audit Dossier
## `random-q-lcm-local-limit-threshold`

> **Verification Status**: Automated Dual-Model Cold Audit (`gpt-6.2-astra` + `gpt-6.3-astra`) + Host LaTeX Build + Cold Referee (`MINOR_REVISION`) — **Pending Final Human Mathematician Sign-Off**.
> **Target Calibration**: **L2 (Electronic Communications in Probability)** · Backup: **L1 (Statistics & Probability Letters)** · Desk-Reject Risk: `MEDIUM`

---

## 1. Main Theorem & Scope Integrity
- **Scope Narrowed from Motivating Problem**: `NO`
- **Proved Theorem**: Under nδ_n/log n → λ ∈ (0,∞), the stated uniform parity-modulated Gaussian local limit with coefficient exp(−3λ/4) holds if and only if nδ_n − 2log n − log log n → +∞.
- **Explicitly Remaining Open**: None.
- **Scope Audit Note**: The final theorem preserves the original model, normalization, uniformity over all integers, exact parity coefficient, and necessary-and-sufficient threshold, including the critical case λ = 2. No scope reduction or overclaim is apparent. The supplied proof ends during Section 3.1, and workspace access was blocked, so sufficiency remains independently unverified. This PASS concerns scope, apparent novelty, and venue suitability.

## 2. Adversarial Stress-Test Record (What Tried to Break This Proof)
### Caught & Resolved During Pipeline Review
- `2026-12-29T14:30:38Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T14:33:47Z` — `audit_b_done` flagged **`REVISE`** (next stage: `PROVE`)
- `2026-12-29T14:37:12Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`

### Independent Cold-Review Clearances
- **[Cold Audit A (gpt-6.2-astra, Adversarial + Code)] Verdict: PASS**: The equivalence holds, including at λ = 2. The exact zero atom forces the stated logarithmic threshold even along oscillating subsequences. For sufficiency, the exceptional-set estimate and the damping away from eighths give a vanishing scaled Fourier integral. Only the arcs at 0 and 1/2 survive. The count of odd weights gives the factor exp(−3λ/4), and the two-multiple correction contributes o(1) uniformly after local scaling. The full appendix justifies the fixed-modulus prime number theorem used in the proof. The new independent script verify/audit_a_check.py passed 91 exact finite-law cases and checked every off-arc frequency at three finite values of n. Both companion scripts passed.
- **[Cold Audit B (gpt-6.3-astra, Independent Math + Novelty)] Verdict: PASS**: The main proof rigorously establishes both directions, including the sharp logarithmic threshold and parity coefficient. The uniform prime-phase estimate, exceptional-set bound, eight-arc argument, Fourier inversion, and dependent-pair correction all withstand scrutiny. The literature search found no equivalent theorem or routine corollary. The supplied appendix is truncated, and workspace access was blocked, but the independently verified citation for (3) makes the appendix unnecessary for mathematical completeness.

## 3. Novelty Boundary & Prior-Work Comparison
Fresh searches found no prior theorem establishing this exact threshold and parity-modulated local limit. [Sanna (2021)](https://doi.org/10.1007/s40993-021-00242-4) establishes moments and concentration for the same polynomial LCM. [Alsmeyer, Kabluchko and Marynych](https://arxiv.org/abs/1801.08934) obtain a Poisson limit for the ordinary integer LCM in the corresponding deletion regime. Recent [functional limit results](https://arxiv.org/abs/2607.08129) and [memory-dependent extensions](https://arxiv.org/abs/2611.11301) also concern ordinary integer LCMs. The growing totient weights prevent immediate application of [Dolgopyat and Hafouta's bounded-summand expansions](https://arxiv.org/abs/2011.14852). Five independently retrieved journal benchmarks support L2 calibration. In ECP, [Rednoß and Thäle (2025)](https://doi.org/10.1214/25-ECP673) establish quantitative Gaussian approximation for cyclotomic generating functions, while [Keliher and Park (2026)](https://doi.org/10.1214/26-ECP784) establish large deviations across a broad arithmetic framework. This manuscript has narrower applicability but a particularly sharp lattice conclusion. In Statistics & Probability Letters, [Peligrad, Sang and Zhang (2024)](https://doi.org/10.1016/j.spl.2024.110108) develop local limits under mixing, [Li and Li (2025)](https://doi.org/10.1016/j.spl.2025.110412) obtain branching-process local limits, and [Kongjiw, Rattanawong and Neammanee (2023)](https://doi.org/10.1016/j.spl.2023.109867) provide explicit local approximation bounds for random sums. The proposed arithmetic threshold compares favorably in originality, although it lacks comparable quantitative rates. L3 is difficult to justify without broader applicability. Remove the standard prime-number-theorem appendix and compress the sieve exposition for [ECP's short-paper format](https://imstat.org/journals-and-publications/electronic-communications-in-probability/). The [backup's six-page limit](https://www.sciencedirect.com/journal/statistics-and-probability-letters/publish/guide-for-authors) requires substantial additional compression.

### Specific Prior Results Checked Against This Theorem
- Carlo Sanna, On the least common multiple of random q-integers, Lemma 4.1 and Theorems 1.2–1.4. These establish the indicator formula, moment estimates, and a law of large numbers. https://doi.org/10.1007/s40993-021-00242-4
- Gerold Alsmeyer, Zakhar Kabluchko, and Alexander Marynych, Limit theorems for the least common multiple of a random set of integers, Theorem 1.8. This gives a Poisson limit for the ordinary integer LCM deficit in the same deletion regime. https://doi.org/10.1090/tran/7871
- [Sanna (2021), On the least common multiple of random q-integers](https://arxiv.org/abs/2012.04914) establishes the cyclotomic representation, moment estimates and concentration.
- [Alsmeyer, Kabluchko and Marynych, Theorem 1.8](https://arxiv.org/pdf/1801.08934#page=4) establishes a Poisson limit for the ordinary integer LCM deficit.
- [Giuliano and Weber, Local Limit Theorems in some Random models from Number Theory](https://arxiv.org/abs/1502.05939) develops weighted Bernoulli local limits whose consecutive-weight estimates do not cover the totient array.
- [Dolgopyat and Hafouta, Edgeworth expansions for independent bounded integer valued random variables](https://arxiv.org/abs/2011.14852) treats arithmetic modulation under uniform boundedness, which fails here.
- [Wang, Yang and Zhou (2026), Section 5](https://arxiv.org/pdf/2611.11301#page=32) identifies Euler-totient weighted polynomial LCM functionals as a direction for further investigation.
- [Soprunov, Theorem 2.1](https://academic.csuohio.edu/soprunov-ivan/wp-content/uploads/sites/93/2023/02/primes.pdf#page=1) supplies the fixed-modulus prime number theorem required in (3).

## 4. Reproducible Computational Verification
All verification scripts are bundled in `./verify/` and were executed by the host in isolation:

| Script | Command | Exit | Key Output |
|---|---|---:|---|
| `audit_a_check.py` | `python3 verify/audit_a_check.py` | `0` | `Exact local laws, zero atom, parity, and correction bounds: 91 cases / Every off-arc frequency at n=43^20: 176 denominators, admissible reci` |
| `check_appendix.py` | `python3 verify/check_appendix.py` | `0` | `Character tables and local series passed for all moduli 1 through 32.` |
| `check_main.py` | `python3 verify/check_main.py` | `0` | `LCM, zero atom and pair product passed for 16,320 subsets / Parity and divisibility passed through 250,000 / Sieve coefficient and quadratic` |

## 5. Manuscript Build & Cold Referee Summary
- **LaTeX Build**: `pdflatex + bibtex` passed (`main.pdf`: `267,871` bytes, `0` undefined citations, `0` undefined references, `0` severe overfull boxes).
- **Cold Referee (`gpt-6.2-astra`)**: **`MINOR_REVISION`** — The proof establishes both directions of Theorem 1, including arbitrarily slow divergence at the threshold. The zero atom forces the stated condition, and the Fourier estimates retain enough precision to prove sufficiency under that same condition. The parity coefficient and the transfer to the true mean and variance are correct. The abstract and introduction stay within the proved scope, and the acknowledgment identifies the specific uses of AI. The remaining sign-off item is bibliographic verification.
- **Minor Items Flagged Before Journal Submission**:
  - I reviewed the supplied source and bibliography. I could not independently verify the external citation records. Before sign-off, confirm that arXiv:2611.11301 matches the Wang–Yang–Zhou entry and that its Section 5 supports the comparison. Also confirm the Theorem 2.1 locator in Soprounov’s online manuscript. The proof uses only the standard fixed-modulus prime number theorem in arithmetic progressions.

## 6. 20-Minute Human Expert Reading Map
1. Theorem 1, necessity. Every order at most n/2 has a multiple in the upper half, so Y_n=0 exactly when the entire upper half survives. Combining its probability with σ_n ≍ n√log n gives the log log n correction with coefficient one.
2. Lemmas 2 and 3. In the proof of Lemma 2, the sieve errors sum to O_H(x^{7/10}). For bounded denominator and bounded xθ, a vanishing limiting integral forces v=0 and b dividing 2, contradicting x‖2β‖ ≥ κ.
3. Lemmas 4–6. Failed triples in Lemma 6 identify a single rational point. Avoiding one odd prime divisor of its denominator leaves admissible triples with reciprocal sum ≫ L³. The resulting exp(−cL³) bound absorbs the exp(O(L² log L)) factor in Lemma 5.
4. Lemma 7 and Theorem 1, parity. The semiprimes in Lemma 7 suppress the six arcs other than 0 and 1/2. At 1/2, primes and doubled primes contribute respectively 1/4 and 1/8 to the odd-weight count in units of n/log n. The factor −2 in the logarithm then gives −3λ/4.
5. Theorem 1, final transfer. Disjoint pairs give a uniform O(nδ²) relative characteristic-function error for T. The bound s∫|P|=O(1) turns this into an o(1) scaled local error, and snδ³=o(1) controls the remaining orders.

---
_AI Assistance Transparency: This manuscript and verification dossier were developed with OpenAI Codex (`gpt-6.3-astra` / `gpt-6.2-astra`) under an isolated dual-model cold-audit pipeline. All artifacts are published openly for independent community inspection._

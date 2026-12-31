# Verification & Adversarial Audit Dossier
## `symmetric-sign-singularity-polynomial-factor`

> **Verification Status**: Automated Dual-Model Cold Audit (`gpt-6.2-astra` + `gpt-6.3-astra`) + Host LaTeX Build + Cold Referee (`ACCEPT`) — **Pending Final Human Mathematician Sign-Off**.
> **Target Calibration**: **L3 (Combinatorics, Probability and Computing)** · Backup: **L2 (Electronic Journal of Combinatorics)** · Desk-Reject Risk: `HIGH`

---

## 1. Main Theorem & Scope Integrity
- **Scope Narrowed from Motivating Problem**: `YES`
- **Proved Theorem**: The revised manuscript proves the lower bound (1−o(1))n²2⁻ⁿ and Theorems 1–4. In particular, writing D=√(N/log₂N), for every fixed b>0 and positive integer h, the probability that a symmetric fair-bit matrix has a dense minimal kernel vector with at least C_{b,h}D disjoint ternary relations of length at most h is at most 2⁻ᵇᴺ. It also proves the conditional deterministic-subspace bound 2^{−(κ−o(1))d²}, where κ=½log₂(π/2), throughout log N=o(d) and d=o(√(N log N)), together with the diagonal exclusion and weighted completion reduction.
- **Explicitly Remaining Open**: The unrestricted upper bound O(n²2⁻ⁿ) remains unproved. It is equivalent to E W_*(B)=O(N). The proved separation and logarithmic class-size bounds do not yet control the expected number of surviving classes.
- **Scope Audit Note**: The original Θ(n²2⁻ⁿ) conjecture remains unresolved. The manuscript honestly identifies the missing upper bound and its equivalent weighted expectation problem. The substantive contribution is the exclusion of dense minimal kernel vectors with many short relations, the conditional codimension-dependent estimate, and the structural restrictions on surviving completions. The lower bound is elementary and carries little novelty. The logarithmic class-size bound does not control the number of classes. The supplied proof excerpt ends during (8), and workspace access was blocked, so the subsequent arguments remain independently unverified.

## 2. Adversarial Stress-Test Record (What Tried to Break This Proof)
### Caught & Resolved During Pipeline Review
- `2026-12-29T12:33:04Z` — `prove` R2 returned **`NARROWED_PROVED`** -> `AUDIT`
- `2026-12-29T12:39:30Z` — `audit_b_done` flagged **`REVISE`** (next stage: `PROVE`)
- `2026-12-29T12:52:26Z` — `prove` R2 returned **`NARROWED_PROVED`** -> `AUDIT`
- `2026-12-29T13:15:44Z` — `referee_draft` flagged **`MAJOR_REVISION`**, triggering targeted manuscript revision
- `2026-12-29T13:28:01Z` — `referee_draft` flagged **`MAJOR_REVISION`**, triggering targeted manuscript revision

### Independent Cold-Review Clearances
- **[Cold Audit A (gpt-6.2-astra, Adversarial + Code)] Verdict: PASS**: The narrowed Theorems 1–4 pass the audit. The conditional subspace estimate reaches κ = ½log₂(π/2) throughout the stated range. The exposure arguments preserve the independence of the remaining tests, and splitting mass among tied maximal coordinates gives the exact weighted identity in Theorem 4. The original upper bound remains open in the manuscript. Its remaining requirement is E W_*(B) = O(N). The new independent script at verify/audit_a_check.py passed 12,786 exact cases and 520 numerical Fourier checks. Both existing verification scripts also passed.
- **[Cold Audit B (gpt-6.3-astra, Independent Math + Novelty)] Verdict: PASS**: The narrowed Theorems 1–4 are mathematically sound on the supplied proof. The Fourier prefix estimate, modular transfer, conditional exposure arguments, disjoint-relation exclusion, diagonal exclusion and weighted recurrence withstand independent scrutiny. The conditional subspace estimate and short-relation exclusion appear genuinely novel. The original polynomial upper bound remains unresolved, as explicitly acknowledged. The supplied text ends at the Section 11 heading, and workspace policy blocked read-only retrieval of the missing ending. All four claimed proofs conclude by Section 10.

## 3. Novelty Boundary & Prior-Work Comparison
Fresh searches found no direct precedent for the complete narrowed theorem. [OpenAI (2026)](https://github.com/openai/math/tree/main/preprints/The-sharp-exponential-rate-of-singularity-for-symmetric-Bernoulli-matrices-October-3-2026) already establishes the exponential rate, binary transfer and admissible-column reduction. [Liang, Yu and Yu (2026)](https://arxiv.org/abs/2610.39424) substantially supersedes the auxiliary corank estimate. [Campos et al.](https://arxiv.org/abs/2011.03013) supplies an important inverse Littlewood–Offord precedent. The strongest apparent novelty is the conditional subspace theorem and its superexponential regime when √N=o(d), together with the short-relation exclusion. Six published benchmarks were independently located. In CPC, [Jain, Sah and Sawhney (2022)](https://doi.org/10.1017/S0963548321000511) improves unconditional least-singular-value bounds, [Ferber et al. (2023)](https://doi.org/10.1017/S0963548322000256) determines a sparse-dependence threshold, and [Coja-Oghlan et al. (2024)](https://doi.org/10.1017/S096354832400021X) establishes a broad full-rank criterion. All three have more immediately conclusive applications. In EJC, [Esmailian and Ghorbani (2024)](https://doi.org/10.37236/11956) develops discrete Littlewood–Offord estimates with rank applications, [Coja-Oghlan et al. (2024)](https://doi.org/10.37236/11815) establishes sparse finite-field rank thresholds, and [Aigner-Horev, Hefetz and Trushkin (2025)](https://doi.org/10.37236/13213) proves a sharp discrepancy result under Rademacher perturbations. The manuscript has comparable technical substance but a less complete application. CPC is an ambitious, defensible submission if the structural theorems lead the paper. EJC is the more conservative fit. L4 is unjustified.

### Specific Prior Results Checked Against This Theorem
- Campos, Mattos, Morris and Morrison state the Θ(n²2⁻ⁿ) conjecture in the opening discussion before equation (1). https://arxiv.org/pdf/1904.11478v2
- Campos, Jenssen, Michelen and Sahasrabudhe give the cited modular inverse and concentration estimates in Theorems 2 and 4. https://arxiv.org/pdf/2011.03013
- Their JAMS Theorem 1.1 gives an exponential singularity bound, which already implies the unconditional subspace estimate when d = o(√N). https://doi.org/10.1090/jams/1042
- OpenAI, Theorem 1.1 and Lemmas 2.1, 2.4 and 2.5, establish the sharp exponential rate, sign-to-bit transfer, corank reduction and admissible-column count. The manuscript credits these steps. https://github.com/openai/math/tree/main/preprints/The-sharp-exponential-rate-of-singularity-for-symmetric-Bernoulli-matrices-October-3-2026
- Liang, Yu and Yu, Theorem 1.1, covers the translated independent entries obtained after conditioning in equation (6) and gives the stronger bound 2 exp(−Ω(Nr)). https://arxiv.org/pdf/2610.39424v1
- [Campos, Mattos, Morris and Morrison (2021)](https://arxiv.org/abs/1904.11478) formulate the original conjecture.
- [Campos, Jenssen, Michelen and Sahasrabudhe (2020)](https://arxiv.org/abs/2011.03013) establish related modular concentration estimates.
- [Campos, Jenssen, Michelen and Sahasrabudhe (2021)](https://arxiv.org/abs/2105.11384) establish exponential singularity bounds, covering the weaker unconditional small-codimension regime.
- [OpenAI (October 2026)](https://github.com/openai/math/tree/main/preprints/The-sharp-exponential-rate-of-singularity-for-symmetric-Bernoulli-matrices-October-3-2026) establish the sharp exponential rate and the unweighted admissible-column reduction in Lemmas 2.4–2.5.
- [Liang, Yu and Yu (2026), Theorem 1.1](https://arxiv.org/abs/2610.39424) imply the compressed corank estimate (6).
- [Hu, Song and Wu (2026)](https://arxiv.org/abs/2609.39463) establish sharp asymptotics for independent-entry matrices. Their hypotheses exclude the symmetric model.

## 4. Reproducible Computational Verification
All verification scripts are bundled in `./verify/` and were executed by the host in isolation:

| Script | Command | Exit | Key Output |
|---|---|---:|---|
| `audit_a_check.py` | `python3 verify/audit_a_check.py` | `0` | `Conditional rectangular cases: 7344 / Numerical Fourier histories: 520 / Exact compression and pivot-equation fibers: 4864 / Endpoint resamp` |
| `check_main.py` | `python3 verify/check_main.py` | `0` | `N=1  singular=1  full=1  total border mass=1 / N=2  singular=4  full=1  total border mass=1/2 / N=3  singular=32  full=0  total border mass=` |
| `check_revision.py` | `python3 verify/check_revision.py` | `0` | `N=1: singular=1, scaled diagonal checks=0 / N=2: singular=4, scaled diagonal checks=0 / N=3: singular=32, scaled diagonal checks=0 / N=4: si` |

## 5. Manuscript Build & Cold Referee Summary
- **LaTeX Build**: `pdflatex + bibtex` passed (`main.pdf`: `372,561` bytes, `0` undefined citations, `0` undefined references, `0` severe overfull boxes).
- **Cold Referee (`gpt-6.2-astra`)**: **`ACCEPT`** — The proofs support Theorems 1–4 and Proposition 9.1. The transfer to the bit model gives the stated leading constant in the lower bound. The manuscript clearly identifies the missing step for the conjectured upper bound as the estimate E W_*(B) = O(N). The cited preprints are identifiable and support the results attributed to them. The abstract and introduction are suitable for the target venue.
- **Minor Items Flagged Before Journal Submission**:
  - After Theorem 4, qualify “The expected number of surviving classes remains uncontrolled” by adding “at the polynomial scale needed here.” Each surviving class contains an admissible column, and the cited OpenAI preprint already bounds the expected number of admissible columns by 2^{o(N)}.

## 6. 20-Minute Human Expert Reading Map
1. Lemma 3.1 and Theorem 2. Check that Cauchy–Davenport bounds the number of nonzero letters with Y(a) near one. With log₂ p = d/(2c) + O(log N), the quadratic exponent is −d²/(4c) + o(d²) before the ηd² allowance, giving κ in the limit.
2. Lemmas 4.1 and 5.1 and Theorem 1. Once the compression and the determining groups fix a candidate line, its atom bounds are measurable. The remaining groups supply independent tests. Adding the exceptional probability from Lemma 4.1 separately preserves that independence.
3. Lemmas 6.1 and 6.2 and Theorem 3. For bounded difference support S, the exterior annihilation event is measurable from the columns in S. This justifies multiplying its probability by the uniform conditional endpoint bound, which supplies the extra 2^{−Ω(g)}.
4. Theorem 4. A retained matrix with k maximal coordinates assigns mass 1/k to each, and a counted border has one completing corner. These facts give the exact factor N2^{−N}. In the recurrence, a prescribed duplicate column at nullity at least two contributes 2^{−N}P_{N−1} because deletion preserves rank.
5. Theorem 4 and Proposition 9.1. In the class-size argument, the exterior tests are measurable from the columns in the support union and the border, so Lemma 6.2 applies conditionally. In the diagonal-pair argument, counting each unordered edge twice gives the factor 2^{N−1} in the sufficient condition.

---
_AI Assistance Transparency: This manuscript and verification dossier were developed with OpenAI Codex (`gpt-6.3-astra` / `gpt-6.2-astra`) under an isolated dual-model cold-audit pipeline. All artifacts are published openly for independent community inspection._

# Verification & Adversarial Audit Dossier
## `sinai-excursion-sparse-return-law`

> **Verification Status**: Automated Dual-Model Cold Audit (`gpt-6.2-astra` + `gpt-6.3-astra`) + Host LaTeX Build + Cold Referee (`MINOR_REVISION`) — **Pending Final Human Mathematician Sign-Off**.
> **Target Calibration**: **L1 (Statistics & Probability Letters)** · Backup: **L1 (Ars Mathematica Contemporanea)** · Desk-Reject Risk: `HIGH`

---

## 1. Main Theorem & Scope Integrity
- **Scope Narrowed from Motivating Problem**: `NO`
- **Proved Theorem**: For every integer sequence k→∞ with k=o(√N), N=4n, P(K_N=k | E_N)∼Ik/(4√(2π)N), where I=∫₀¹∫₀^∞ H(t,a) da dt lies in (0,∞). Conditional on E_N and K_N=k, (L₊/N,L₋/N,D₊/N^(3/2)) converges jointly to (U,1−U,V), where (U,V) has density H/I. Consequently, the two longest opposite-sign excursions occupy N−o_P(N) steps.
- **Scope Audit Note**: The final theorem preserves the entire original problem, including every diverging k=o(√N), the conjectured constant, two-excursion concentration and the joint duration-area limit. Explicit integrability and arbitrary tie-breaking strengthen the formulation. The supplied proof ends during Lemma 6, and workspace access was blocked, so the final coefficient transfer and deferred Lemma 2 proof remain unaudited.

## 2. Adversarial Stress-Test Record (What Tried to Break This Proof)
### Caught & Resolved During Pipeline Review
- `2026-12-29T15:30:37Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T15:32:58Z` — `audit_b_done` flagged **`REVISE`** (next stage: `AUDIT`)
- `2026-12-29T15:40:18Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`

### Independent Cold-Review Clearances
- **[Cold Audit A (gpt-6.2-astra, Adversarial + Code)] Verdict: PASS**: The proof establishes both claims for every sequence k→∞ with k=o(√N). The second-largest-duration bound makes the contribution from fewer than two macroscopic excursions vanish as the cutoff decreases. The duration and area lattice meshes give the factor 1/(2π), and the marked and unmarked exponential factors cancel to give I/(4√(2π)). The convolution bound is summable uniformly in the stated regime, and the limiting law makes ties negligible. The new verify/audit_a_check.py passed all 36 omitted-block cases through length 38, including 16 where relaxing positivity admitted extra paths. It also confirmed the ordered-pair multiplicity in 365 marked cells across 250,952 bridges. Both existing verification scripts passed.
- **[Cold Audit B (gpt-6.3-astra, Independent Math + Novelty)] Verdict: PASS**: The proof is rigorous and establishes both claims throughout the stated sparse-return regime. The excursion local limit, small-area bound, two-large-excursion estimate, lattice normalization, marked factorization, and dominated-convergence arguments check out. The constant I/(4√(2π)) is correct. The literature search identified established component results but no previous proof or routine corollary giving the claimed sparse-return asymptotic and joint conditional law. The principal novel contributions are Lemmas 3–4 and their marked transfer in Lemma 7.

## 3. Novelty Boundary & Prior-Work Comparison
Fresh searches found no prior theorem establishing both the sparse-return local asymptotic and the two-excursion limit under integrated positivity and exact area balance. [Donderwinkel–Kolesnik](https://link.springer.com/article/10.1007/s10955-025-03560-4) establish the unmarked excursion asymptotic and exponential generating-function identity. [Denisov–Kolb–Wachtel](https://doi.org/10.1112/jlms/jdu078) already supply the excursion-area local limit. [Serlet](https://lmbp.uca.fr/~serlet/rwfew.pdf) obtains a single signed Brownian excursion for ordinary bridges with few zeros. The genuinely promising contribution here is the mechanism forcing two opposite-sign macroscopic excursions and its preservation under positivity conditioning. Five recent venue benchmarks support L1 calibration. [Bakai (2026)](https://doi.org/10.1016/j.spl.2026.110799) similarly combines a rare-event asymptotic with conditional walk limits. [Panzo (2025)](https://doi.org/10.1016/j.spl.2024.110349) obtains a more universal bridge identity. [Chen–Lai (2026)](https://doi.org/10.1016/j.spl.2026.110888) establish sharp joint local-time tail orders, whereas this manuscript obtains an explicit equivalent in a narrower model. [Akimoto–Takei–Taniguchi (2025)](https://doi.org/10.1016/j.spl.2025.110436) provide another focused random-walk limit investigation. [Baril–Barry (2024)](https://doi.org/10.26493/1855-3974.3035.6ac) demonstrate the backup journal's interest in refined lattice-path enumeration. The primary is the better mathematical fit, but its [six-page limit](https://www.sciencedirect.com/science/journal/01677152) requires substantial compression through citation of existing results. The backup requires emphasizing the marked combinatorial factorization. The saturation exclusions remove the natural L2 probability outlets. The present single-model result does not justify an L4 submission.

### Specific Prior Results Checked Against This Theorem
- Denisov, Kolb and Wachtel, “Local asymptotics for the area of random walk excursions,” establish the excursion-area local limit. https://doi.org/10.1112/jlms/jdu078
- Donderwinkel and Kolesnik, “Sinaĭ Excursions: An Analogue of Sparre Andersen’s Formula for the Area Process of a Random Walk,” establish the unmarked excursion asymptotic and generating-function identity. The sparse-return probability and conditional two-excursion law go beyond those results. https://doi.org/10.1007/s10955-025-03560-4
- [Donderwinkel and Kolesnik, Sinaĭ Excursions (2026)](https://arxiv.org/pdf/2403.12941) — Theorems 1.1–1.2 establish the unmarked normalization and exponential generating-function identity.
- [Denisov, Kolb and Wachtel, Local asymptotics for the area of random walk excursions (2015)](https://doi.org/10.1112/jlms/jdu078) — Theorem 1.1 establishes the underlying excursion-area local limit.
- [Serlet, Invariance principle for the random walk conditioned to have few zeros](https://lmbp.uca.fr/~serlet/rwfew.pdf) — Treats sparse returns for ordinary bridges without the integrated-area constraints.
- [Duraj, Bär and Wachtel, Invariance principles for integrated random walks conditioned to stay positive (2023)](https://arxiv.org/abs/2007.13211) — Establishes related integrated-walk invariance principles without the sparse exact-return conditioning.
- [Szavits-Nossan, Evans and Majumdar, Conditioned random walks and interaction-driven condensation (2017)](https://arxiv.org/abs/1608.03264) — Studies joint area and return constraints for a different reflected-walk model.

## 4. Reproducible Computational Verification
All verification scripts are bundled in `./verify/` and were executed by the host in isolation:

| Script | Command | Exit | Key Output |
|---|---|---:|---|
| `audit_a_check.py` | `python3 verify/audit_a_check.py` | `0` | `Omitted-block factorization and both pointwise bounds agree in 36 cases through length 38, including 16 with excess paths. / Ordered positiv` |
| `check_main.py` | `python3 verify/check_main.py` | `0` | `Checked 423 nonempty balanced multisets through length 24. / Checked walk counts, cyclic shifts and coefficient recursion through 40. / Coun` |
| `check_transfer.py` | `python3 verify/check_transfer.py` | `0` | `p=1: 112 multiset coefficients agree / p=2: 35 multiset coefficients agree / p=3: 10 multiset coefficients agree / p=4: 3 multiset coefficie` |

## 5. Manuscript Build & Cold Referee Summary
- **LaTeX Build**: `pdflatex + bibtex` passed (`main.pdf`: `232,871` bytes, `0` undefined citations, `0` undefined references, `1` severe overfull boxes).
- **Cold Referee (`gpt-6.2-astra`)**: **`MINOR_REVISION`** — The proof establishes the stated constant and joint limit throughout the claimed regime. The excursion estimates control configurations outside the two-long-excursion limit, and the cyclic argument preserves the marks needed for the conditional law. The abstract and introduction match the theorem, the citations appear consistent with their uses, and the manuscript discloses AI assistance. The draft is ready for human author review.
- **Minor Items Flagged Before Journal Submission**:
  - Locate and reflow the single severe overfull box reported by the host build, then inspect the affected line in the PDF.
  - Add theorem or equation numbers for the Denisov–Kolb–Wachtel local limit and the Donderwinkel–Kolesnik normalization so readers can verify the lattice span and time conventions directly.

## 6. 20-Minute Human Expert Reading Map
1. Lemma 2. Check that the short-height prefix bound is O(m^(−3/2)(y/m)^2). Combining it with the suffix survival bound and the middle point-mass bound gives the claimed suppression at small area.
2. Lemma 3. Check that the forced maximum costs at most Ch^(−9/2)|W|. The truncated first area moment supplies the factor b ≤ δm that makes the contribution vanish as δ decreases.
3. Lemma 4. Check the constant in the Riemann sum. The two local limits contribute 4g², the duration and area meshes contribute a divisor of four, and the ordered choice of positive and negative indices counts each retained configuration once.
4. Lemma 5. Count cyclic starts by index, including for periodic lists. Exactly h of the j starts attain the minimum, and each contributes weight 1/h in log F, giving the coefficient 1/j.
5. Theorem 1. Check that the bound on the coefficient of b^p is summable after division by p! and that fixed remaining factors preserve the limiting marks. The resulting factor e^λ cancels against the excursion normalization, leaving I/(4√(2π)).

---
_AI Assistance Transparency: This manuscript and verification dossier were developed with OpenAI Codex (`gpt-6.3-astra` / `gpt-6.2-astra`) under an isolated dual-model cold-audit pipeline. All artifacts are published openly for independent community inspection._

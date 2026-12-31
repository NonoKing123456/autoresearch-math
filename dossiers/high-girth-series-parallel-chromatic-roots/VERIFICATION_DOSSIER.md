# Verification & Adversarial Audit Dossier
## `high-girth-series-parallel-chromatic-roots`

> **Verification Status**: Automated Dual-Model Cold Audit (`gpt-6.2-astra` + `gpt-6.3-astra`) + Host LaTeX Build + Cold Referee (`ACCEPT`) — **Pending Final Human Mathematician Sign-Off**.
> **Target Calibration**: **L3 (Combinatorics, Probability and Computing)** · Backup: **L2 (Electronic Journal of Combinatorics)** · Desk-Reject Risk: `MEDIUM`

---

## 1. Main Theorem & Scope Integrity
- **Scope Narrowed from Motivating Problem**: `NO`
- **Proved Theorem**: For every fixed integer Δ ≥ 3, with k = Δ−1, there exist constants c_Δ,C_Δ > 0 such that for all sufficiently large real g, √k + c_Δ k^(−g/8) ≤ R_Δ(g) ≤ √k + C_Δ k^(−g/8).
- **Scope Audit Note**: Exact match. The theorem preserves the graph class, every fixed Δ≥3, the supremum centred at 1, the exponent −g/8 and a strictly positive lower constant. Rounding g up to a multiple of four preserves the claimed order. No substantive proof gap emerged from this editorial review.

## 2. Adversarial Stress-Test Record (What Tried to Break This Proof)
### Caught & Resolved During Pipeline Review
- `2026-12-29T13:57:35Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T13:59:56Z` — `audit_b_done` flagged **`REVISE`** (next stage: `AUDIT`)
- `2026-12-29T14:06:08Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T14:08:11Z` — `audit_b_done` flagged **`REVISE`** (next stage: `AUDIT`)
- `2026-12-29T14:11:13Z` — `audit_a_done` flagged **`REVISE`** (next stage: `PARKED`)
- `2026-12-31T06:21:43Z` — `prove` R2 returned **`PROVED`** -> `AUDIT`

### Independent Cold-Review Clearances
- **[Cold Audit A (gpt-6.2-astra, Adversarial + Code)] Verdict: PASS**: The proof establishes both bounds for every fixed Δ ≥ 3 and all sufficiently large real g. At the upper-bound cutoff d = g/2, the discarded path contribution is O_k(δ²), which the induction absorbs. For the lower bound, the final parallel composition gives a strictly positive quadratic gain even at k = 2. The continuity contradiction is valid because m is fixed before taking n → ∞, and the two closures give a derivative bound uniform in n. Rounding g up to the next multiple of four costs at most a factor √k in the lower-bound constant. The new verify/audit_a_check.py passed 18 graph constructions, 128 exact closure polynomial identities, 39,010 outward-rounded induction comparisons, and 84 real-iteration checks. verify/check_main.py also passed.
- **[Cold Audit B (gpt-6.3-astra, Independent Math + Novelty)] Verdict: PASS**: The proof is rigorous and establishes both bounds, including the strictly positive lower-bound constant. The graph reduction, colouring identities, degree-sensitive induction, girth-preserving construction, quadratic fixed-point estimate and omitted-value argument all check out. The estimates remain valid for k=2, and the asymptotic thresholds depend only on k. The extension to real girth is correct. Independent literature searches found no previous proof or routine derivation of the claimed asymptotic. The distance-sensitive induction and matching recursive lower-bound construction constitute a substantial original contribution.

## 3. Novelty Boundary & Prior-Work Comparison
Fresh searches found no prior proof of the claimed asymptotic. [Le (2026)](https://hexagonmath.org/pdf/2612.06838v2) supplies the terminal-degree method and settles the unrestricted-girth large-degree problem, leaving this fixed-degree regime open in that work. Five published benchmarks support the calibration. (1) [Jenssen–Patel–Regts, JCTB 2024](https://doi.org/10.1016/j.jctb.2024.06.005) obtain general high-girth bounds approaching 3.86Δ. Their scope is substantially broader. (2) [Bencs–Regts, Combinatorial Theory 2026](https://doi.org/10.5070/C6.69940) improve the general high-girth bound to 3.60Δ. The present paper achieves considerably sharper two-sided control on a restricted class. (3) [Bencs–Huijben–Regts, EJC 2023](https://doi.org/10.37236/11204) establish density and zero-free results for series-parallel graphs. Their analytic machinery is closely related, while the present degree-and-girth-preserving construction adds substantial content. (4) [Galvin et al., CPC 2024](https://doi.org/10.1017/S0963548323000330) obtain nearly optimal bounded-degree hypergraph independence-polynomial zero-free discs, a comparable methodological benchmark with broader applicability. (5) [Zhang, CPC 2025](https://doi.org/10.1017/S0963548324000464) constructs extremal hypergraph zeros disproving a conjecture. The present matching upper and lower bounds provide comparable technical interest, although the motivating problem has less established visibility. CPC is a defensible L3 submission, with EJC a strong L2 fallback. Both are saturation exceptions because every realistic combinatorics journal in the supplied ladder is marked saturated. Their publishers differ.

### Specific Prior Results Checked Against This Theorem
- Royle and Sokal, Theorem 3.3, Corollary 3.4, and equation (2.28), support the graph reduction and transmissivity attribution. https://arxiv.org/abs/1307.1721
- Le, §1, Definition 2.4, and Lemma 2.5, give the normalization and terminal-degree method. The sharp asymptotic there concerns growing degree with unrestricted girth. https://hexagonmath.org/2612.06838v2
- Bencs, Huijben, and Regts, §4.1, Lemma 9, give the omitted-value precedent. The present proof verifies that its two closures preserve both degree and girth. https://arxiv.org/abs/2204.10038v3
- Bencs and Regts, Theorem 1.2, implies the quoted 3.60Δ bound for sufficiently large girth. None of the four cited works gives the claimed two-sided rate. https://doi.org/10.5070/c6.69940
- [Royle and Sokal (2015)](https://arxiv.org/abs/1307.1721) establish the two-terminal framework and a maxmaxflow bound.
- [Bencs, Huijben and Regts (2023)](https://arxiv.org/abs/2204.10038v3) establish the related normal-family method for locating chromatic zeros.
- [Bencs and Regts (2026), Theorem 1.2](https://arxiv.org/pdf/2505.04366v2) give a general high-girth bound of order Δ.
- [Le (2026), Definition 2.4 and Lemma 2.5](https://hexagonmath.org/pdf/2612.06838v2) introduce geometric-mean terminal-degree bounds and establish the unrestricted large-degree asymptotic. The preprint contains no girth-dependent result.

## 4. Reproducible Computational Verification
All verification scripts are bundled in `./verify/` and were executed by the host in isolation:

| Script | Command | Exit | Key Output |
|---|---|---:|---|
| `audit_a_check.py` | `python3 verify/audit_a_check.py` | `0` | `18 leaf-pair constructions and closures at exact girth / 128 exact closure polynomial identities / 39010 outward-rounded upper induction com` |
| `check_main.py` | `python3 verify/check_main.py` | `0` | `54 explicit graphs passed simplicity, degree, distance and girth checks / k=2, g=800: 1740 series and parallel bounds passed / k=2, g=801: 1` |

## 5. Manuscript Build & Cold Referee Summary
- **LaTeX Build**: `pdflatex + bibtex` passed (`main.pdf`: `286,516` bytes, `0` undefined citations, `0` undefined references, `0` severe overfull boxes).
- **Cold Referee (`gpt-6.2-astra`)**: **`ACCEPT`** — Theorem 1.1 proves the stated two-sided bound for every fixed Δ ≥ 3 and all sufficiently large real g. The upper-bound induction closes at the distance cutoff, and the lower-bound construction gives a strictly positive constant even for Δ = 3. The abstract accurately describes accumulation by nonreal roots. The introduction has an appropriate scholarly tone.
- **Minor Items Flagged Before Journal Submission**:
  - In the introduction, “The upper bound forces a small fixed point” could identify Proposition 3.1 explicitly. Its uniform bound on the transmissivities of all iterates is what gives the small fixed point.
  - I found no internal citation inconsistency. I could not independently verify the external bibliographic records. At sign-off, confirm in particular the version and pinpoint citations for Le’s December 2026 preprint and the final publication details for Bencs and Regts.

## 6. 20-Minute Human Expert Reading Map
1. Lemma 2.1 and Proposition 3.1. After deleting the closing edge, both terminal degrees are at most k. At each subsequent series split, the two positive degrees at the joint sum to at most k+1, so each factor still satisfies the induction hypothesis.
2. Proposition 3.1. Check the series split with d₁ ≤ 3 and d₁+d₂ ≥ g/2. Here d₂ ≥ g/2−3 gives S₂ ≤ 2k²δ², and the slack (1−h⁻²)E ≥ Lδ² covers the discarded path product and both remaining error terms.
3. Lemmas 4.1 and 5.1. The distinguished branch has distance 2j and each other branch has distance 4m−2j+2. In the final parallel composition, the first two replacement inputs give a positive quadratic gain even when k=2, with a coefficient independent of m.
4. Proposition 5.2. The endpoint estimates give Y(x₋)>η and a uniform bound Y(x₊)<η. The strict inequality hₘ(η)>η throughout the interval prevents any fixed point from taking the intervening value η.
5. Proposition 6.1 and Theorem 1.1. The two even path closures give distinct omitted values on Re x>1, so Montel’s theorem contradicts discontinuity even at a relative endpoint. Real positivity makes the accumulating roots nonreal, and rounding m up to ⌈g/4⌉ retains the positive constant c/√k.

---
_AI Assistance Transparency: This manuscript and verification dossier were developed with OpenAI Codex (`gpt-6.3-astra` / `gpt-6.2-astra`) under an isolated dual-model cold-audit pipeline. All artifacts are published openly for independent community inspection._

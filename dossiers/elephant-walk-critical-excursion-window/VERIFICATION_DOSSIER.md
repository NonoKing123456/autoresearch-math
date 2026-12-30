# Verification & Adversarial Audit Dossier
## `elephant-walk-critical-excursion-window`

> **Verification Status**: Automated Dual-Model Cold Audit (`gpt-6.2-astra` + `gpt-6.3-astra`) + Host LaTeX Build + Cold Referee (`MINOR_REVISION`) — **Pending Final Human Mathematician Sign-Off**.
> **Target Calibration**: **L4 (Annals of Probability)** · Backup: **L1 (Applied Mathematics Letters)** · Desk-Reject Risk: `HIGH`

---

## 1. Main Theorem & Scope Integrity
- **Scope Narrowed from Motivating Problem**: `YES`
- **Proved Theorem**: For the Markov elephant walk, locally uniformly in λ, N(log N)^{3/2}P(τ=N) → (2√2/π)e^{−λ}Gλ(1)^{−3/2}. Conditional on τ=N, the specified interpolated process converges in C[0,1] to e^{λt/2}√Gλ(1) e(Gλ(t)/Gλ(1)), locally uniformly in bounded Lipschitz distance.
- **Explicitly Remaining Open**: None under the standard Markov interpretation. Section 8 gives a counterexample if only adjacent two-time conditional distributions are prescribed.
- **Scope Audit Note**: The full asymptotic constant, critical window, conditional functional limit and compact-parameter uniformity are preserved. The sole qualification is the explicit Markov assumption. This is conventional for the elephant walk but logically stronger than prescribing adjacent conditional distributions alone. Section 8 honestly resolves that ambiguity with a counterexample changing the return constant by a factor of 172/175.

## 2. Adversarial Stress-Test Record (What Tried to Break This Proof)
### Caught & Resolved During Pipeline Review
- `2026-12-29T16:41:04Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T16:44:48Z` — `audit_b_done` flagged **`REVISE`** (next stage: `PROVE`)
- `2026-12-29T16:55:41Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`

### Independent Cold-Review Clearances
- **[Cold Audit A (gpt-6.2-astra, Adversarial + Code)] Verdict: PASS**: Both conclusions hold for the stated Markov walk. The reverse boundary estimate controls the discarded paths, and log-concavity controls the inverse-square weight at small split heights. The parity lattice contributes the factor of two in the return constant. Tightness of both path segments covers the endpoints, and the argument along every convergent parameter sequence proves local uniformity. The new verify/audit_a_check.py independently reproduced the weighted excursion mass at every split height for nine rational parameters and six even horizons. All three scripts passed. The cited results were verified directly. The broader literature search was inconclusive.
- **[Cold Audit B (gpt-6.3-astra, Independent Math + Novelty)] Verdict: PASS**: The proof is rigorous for the stated Markov model. I independently checked both transforms, reverse boundary control, stopped-process convergence, lattice log-concavity, local profile estimates, parity normalization, conditional tightness, bridge identification and compact-parameter uniformity. The return constant is correct. Section 8 also correctly establishes why the Markov assumption matters. The literature search found related survival and Bessel-limit results, but no existing proof or routine corollary covering the exact-return asymptotic and conditioned excursion limit throughout the critical window. The backward transform and combination of two lattice profiles constitute a substantive contribution.

## 3. Novelty Boundary & Prior-Work Comparison
Fresh searches found no prior proof of the combined theorem. [Bertoin (2022)](https://doi.org/10.1090/tran/8622) studies diffusive zeros and return tails. [Fang (2024)](https://doi.org/10.1214/24-ECP636) establishes the critical survival tail, which cannot simply be differenced to establish this local asymptotic. [Iba and Tokumitsu (2026)](https://arxiv.org/abs/2607.28728) obtain the forward conditioned Bessel limit at fixed parameters. [Murahara and Tokumitsu (2026)](https://arxiv.org/abs/2610.35019) obtain unrestricted local expansions. [Trinas (2026)](https://arxiv.org/abs/2611.01279) treats superdiffusive last returns. The new contribution is the two-sided critical-window analysis under exact first-return conditioning. Five candidate-journal benchmarks inform calibration. In Annals of Probability, [Qin (2025)](https://doi.org/10.1214/24-AOP1728) resolves a broader multidimensional recurrence problem, [Disertori, Merkl and Rolles (2025)](https://doi.org/10.1214/24-AOP1739) establish transience through substantial reinforced-process machinery, and [Kosenko (2026)](https://doi.org/10.1214/25-AOP1773) connects sharp passage estimates to singularity of hitting measures. [Cygan et al. (accepted 2026)](https://research.manchester.ac.uk/en/publications/stable-random-walks-in-cones/) provide an especially relevant comparison through harmonic functions, exit tails and conditional functional convergence across a broader class. In Applied Mathematics Letters, [Zhu and Feng (2024)](https://doi.org/10.1016/j.aml.2024.109064) study survival-conditioned diffusion laws and [Wei, Wang and Nane (2025)](https://doi.org/10.1016/j.aml.2025.109573) develop a probabilistic representation for general switching diffusions. This manuscript has a compelling exact result and an elegant proof, but its demonstrated generality falls below the typical L4 benchmark. My intrinsic assessment is strong L2 to borderline L3. The supplied unsaturated ladder contains no suitable specialist journal at those levels. The IMS primary is therefore a high-risk stretch, and the Elsevier backup is viable only after substantial compression to its [six-page limit](https://www.sciencedirect.com/journal/applied-mathematics-letters). Neither is an ideal submission target under the imposed restrictions.

### Specific Prior Results Checked Against This Theorem
- Fang, Theorem 1.2, gives the critical first-return survival tail. Its leading asymptotic alone does not determine individual return probabilities. https://arxiv.org/abs/2406.02399
- Iba and Tokumitsu, Theorems 1.4 and 1.9, give the forward transform and its fixed-critical Bessel limit under avoidance of zero. The present theorem conditions on an exact return time and varies the parameter with N. https://arxiv.org/abs/2607.28728
- Pitman and Yor, §7.1, printed p. 47, following equation (92), identify the normalized Brownian excursion with the three-dimensional Bessel bridge from zero to zero. https://arxiv.org/abs/1802.09679
- [Fang, How often does a critical elephant random walk return to origin, Theorem 1.2](https://arxiv.org/pdf/2406.02399) establishes the critical survival tail. That asymptotic alone does not justify taking discrete differences.
- [Iba and Tokumitsu, Elephant Random Walk Conditioned to Avoid Zero, Theorems 1.4 and 1.9](https://arxiv.org/pdf/2607.28728) establish the forward transform and fixed-parameter Bessel scaling limit under indefinite avoidance conditioning.
- [Bertoin, Counting the zeros of an elephant random walk](https://arxiv.org/pdf/2105.09569) establishes related first-return tail estimates in the diffusive regime.
- [Caravenna and Chaumont, An invariance principle for random walk bridges conditioned to stay positive, Hypothesis 2.1 and Theorem 2.4](https://arxiv.org/pdf/1204.6148) require independent identically distributed increments, excluding this elephant walk.
- [Murahara and Tokumitsu, Optimal Rates in Local and Central Limit Theorems for the Elephant Random Walk](https://arxiv.org/pdf/2610.35019) study unrestricted endpoint probabilities for fixed parameters. Their results do not directly supply the killed-path profiles required here.
- [Pitman and Yor, A guide to Brownian motion and related stochastic processes, §7.1](https://arxiv.org/pdf/1802.09679) confirms the standard excursion and three-dimensional Bessel bridge identity used in Section 7.

## 4. Reproducible Computational Verification
All verification scripts are bundled in `./verify/` and were executed by the host in isolation:

| Script | Command | Exit | Key Output |
|---|---|---:|---|
| `audit_a_check.py` | `python3 verify/audit_a_check.py` | `0` | `Signed reflection agrees at every split height for 9 parameters and six horizons. / Both square-increment moments agree exactly, including a` |
| `check_bridge.py` | `python3 verify/check_bridge.py` | `0` | `Both bridge weightings, total mass and mixed fourth moments passed. / Grid identities and interpolation bounds passed.` |
| `check_main.py` | `python3 verify/check_main.py` | `0` | `a=2/5: all exact checks passed / a=1/2: all exact checks passed / a=3/5: all exact checks passed` |

## 5. Manuscript Build & Cold Referee Summary
- **LaTeX Build**: `pdflatex + bibtex` passed (`main.pdf`: `317,355` bytes, `0` undefined citations, `0` undefined references, `1` severe overfull boxes).
- **Cold Referee (`gpt-6.2-astra`)**: **`MINOR_REVISION`** — Theorem 1.1 is sound for the stated Markov walk. The parity factor and the normalization of the two transformed chains give the claimed return constant. The path proof establishes tightness at both endpoints and identifies the full excursion law. The compact-uniform conclusions follow from the sequential argument. Section 8 correctly resolves the ambiguity in the original problem by showing that adjacent two-time laws alone do not determine the return constant. The abstract and introduction accurately describe the results in scholarly language.
- **Minor Items Flagged Before Journal Submission**:
  - The host build reports one severe overfull box. Inspect the affected line in the PDF and adjust the break before sign-off.
  - The cited results are consistent with their uses in the text. I could not independently verify the two 2026 arXiv records. Check their identifiers and titles, and confirm the references to Theorems 1.4 and 1.9 of Iba and Tokumitsu.

## 6. 20-Minute Human Expert Reading Map
1. In Lemma 3.1, check the backward drift with departure index j and kernel index j−1. The first-order drift cancels after scaling, and a visit to the moving boundary forces the scaled square above cm/log N, giving freezing probability O((log N)/m).
2. In Lemmas 4.1 and 4.2, check that log-concavity applies to the killed arrays after the height factor is removed. The positive and negative logarithmic secants then give the bounds near zero and at infinity used in Proposition 4.3.
3. For the mass assertion of Theorem 1.1, follow the parity mesh h=2/d through the join. The sum is exactly 2I_N/d³. Combining the last-step probability, Γ(3/2), and I=√(2/π)T^(−3/2) gives the stated constant.
4. For the path assertion of Theorem 1.1, check the two distinct uses of the split. One split at θ=1/2 gives tightness of the entire path. Identification uses the forward prefix at every θ<1, with the normalized weight equal to the three-dimensional Brownian bridge density ratio.

---
_AI Assistance Transparency: This manuscript and verification dossier were developed with OpenAI Codex (`gpt-6.3-astra` / `gpt-6.2-astra`) under an isolated dual-model cold-audit pipeline. All artifacts are published openly for independent community inspection._

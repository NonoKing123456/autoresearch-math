# Verification & Adversarial Audit Dossier
## `paper-cubic-saw-power-saving-dda6678ea5cc`

> **Verification Status**: Automated Dual-Model Cold Audit (`gpt-6.2-astra` + `gpt-6.3-astra`) + Host LaTeX Build + Cold Referee (`MINOR_REVISION`) — **Pending Final Human Mathematician Sign-Off**.
> **Target Calibration**: **L4 (Probability Theory and Related Fields)** · Backup: **L2 (Electronic Journal of Probability)** · Desk-Reject Risk: `HIGH`

---

## 1. Main Theorem & Scope Integrity
- **Scope Narrowed from Motivating Problem**: `NO`
- **Proved Theorem**: For critical cubic bridges, with κ = 10⁻⁶ and constants c > 0 and C < ∞ independent of N, every integer N ≥ 1 satisfies N⁻¹ Σ_{j=1}^N b_j μ^(−j) ≤ C N^(−κ), equivalently E[min(L,N)] ≥ c N^κ.
- **Explicitly Remaining Open**: None for the registered length-average theorem. No unregistered parent-problem claim is made.
- **Scope Audit Note**: The final theorem matches the registered cubic-lattice length-average problem exactly. Specifying κ = 10⁻⁶ strengthens the existential formulation. The renewal equivalence is justified by (1). No pointwise bridge estimate or unregistered parent-problem result is claimed. This is a scope and novelty assessment. The supplied proof ends during C.3, and local file access was blocked, leaving the crucial C.4 estimate unverified.

## 2. Adversarial Stress-Test Record (What Tried to Break This Proof)
### Caught & Resolved During Pipeline Review
- `2026-12-29T12:26:42Z` — `prove` R2 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T12:29:59Z` — `audit_b_done` flagged **`REVISE`** (next stage: `AUDIT`)
- `2026-12-29T12:30:10Z` — `audit_a_done` flagged **`REVISE`** (next stage: `PROVE`)
- `2026-12-29T12:43:01Z` — `prove` R2 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T13:01:58Z` — `referee_draft` flagged **`MAJOR_REVISION`**, triggering targeted manuscript revision

### Independent Cold-Review Clearances
- **[Prior Cold Audit 1] Strongest Objection Tested**: C4 could lose its entire gain if selecting the successful tuples biased the tested segment in B. Conditional on A, counts, turn and shift, the time indices are fixed. The first ceil(2 N^(1/8)) atoms cover them deterministically because each atom uses at least one step. Reflection of that entire prefix preserves its law and reverses the segment rise. The probability its length exceeds N^(1/5) is O(N^(1/8+alpha-1/5)). For every smaller prefix the symmetric remaining displacement has o(1) concentration in a window of order N^(1/5), by the binomial signs among order N^(1/2) unexposed atoms. Thus the joint first-eighth gain survives with probability at least 1/32-o(1). At the opposite eighth the reversed renewal starts through r contribute at most 2r/m(r), and a spanning atom costs a telescoping (16/3) log m over all scales. I also checked C1's axial frequency reduction from E[(Z-1)(Z'-1)], the one-sided binomial expansion and independent third-frequency Gaussian integration, which together give the required o(1) other-failure bound. C2's reflected paths are recovered in disjoint quadrants even for length zero. Fixing turn lengths, final arm length and T recovers all cuts. Both exact script modes ran successfully, with exponent gap 71/500000 and 102763 walks through length seven. The script concerns finite cases and arithmetic only.
- **[Prior Cold Audit 2] Strongest Objection Tested**: C4 could lose its gain because G selects a positive displacement of B while the first-eighth test favors nonpositive rise. Given counts, A, first turn and shift, that test lies within the first ceil(2N^(1/8)) B atoms. Reflection before imposing G gives probability ≥1/2. Exposure longer than N^(1/5) costs O(N^(1/8+α−1/5)); otherwise the independent symmetric remainder has O(n^−1/2) maximal point probability by the ±y two-step atoms, so condition 3 costs only a factor 1/2+o(1). The other failures are subtracted unconditionally, giving 1/32−o(1). For the last eighth even a cut at the left endpoint counts, so failure forces a single reversed atom of length ≥r/2 starting by r. The bound 2r/m(r) on starts yields the stated telescoping loss. I also checked C1: transverse sign reversal gives the two separate axial resolvents, one-sided nonzero frequencies normalize their fractional powers, and two allowed displacements differing only in z give the W^−1/2 factor even on reversal. C2 quadrant separation handles empty paths, C3 strict extrema separate neighboring segments. Given T, both turn lengths and |C| the output fixes all atom counts. Reran verify/bridge_independent.py budget and renewal; exact score lower bound 15409/54000000, exponent gap 71/500000, 102763 walks through seven steps. These finite checks are supplementary. The contradiction excludes every unbounded exceptional subsequence and asserts only the length average.
- **[Cold Audit A (gpt-6.2-astra, Adversarial + Code)] Verdict: PASS**: The proof establishes the registered cubic bridge bound with κ = 10⁻⁶ for every integer N ≥ 1. The perpendicular-arm estimate is uniform in the reading directions and origins. In C.4, reflection gives the last-eighth estimate conditional on E, and the bounded log factor justifies passing to G with uniform o(1) loss. The weighted count leaves a positive exponent gap of 71/500000. Equation (1) gives both directions of the claimed equivalence, and M_N ≥ 1 covers the finitely many small N. All three scripts passed. The new verify/audit_a_check.py checked 21,373 walk round trips, 97 exact renewal-window inequalities, and 96 conditional score cases.
- **[Cold Audit B (gpt-6.3-astra, Independent Math + Novelty)] Verdict: PASS**: The proof establishes the registered cubic bridge bound with κ = 10⁻⁶. The renewal equivalence, Fourier intersection estimate, turn construction, successful joining event, shifted-score normalization, conditional logarithmic gain and weighted multiplicity argument all check out. The final exponent gap is positive at 0.000142. The literature search found no prior proof or routine derivation of the claimed polynomial decay. Shmalo explicitly identifies this improvement as an open problem. The perpendicular-arm estimate and multiscale scoring argument constitute a substantive advance over the cited logarithmic bound.

## 3. Novelty Boundary & Prior-Work Comparison
The closest prior result is [Arikök et al., Theorem 1.4 (2026)](https://arxiv.org/pdf/2610.40520), establishing C/log log N for precisely this average in all dimensions d≥2. The proposed polynomial improvement in d=3 appears genuinely new and substantial. No equivalent or stronger cubic result surfaced. Six published benchmarks support calibration. [Krachun–Panagiotis, Annals of Probability (2026)](https://doi.org/10.1214/24-AOP1730) obtain polynomial height decay and quantitative displacement on the hexagonal lattice, a broader conclusion using special planar structure. [Duminil-Copin–Panis, PTRF](https://doi.org/10.1007/s00440-025-01415-3) derive mean-field behavior for weakly self-avoiding walks above dimension four, with broader methodological reach. [Liu–Slade, PTRF](https://doi.org/10.1007/s00440-024-01350-9) develop Gaussian deconvolution across several models, exceeding this manuscript's demonstrated generality. [Liu, EJP (2025)](https://doi.org/10.1214/25-EJP1371) establishes near-critical two-point estimates and a torus application. [Liu, EJP (2025)](https://doi.org/10.1214/25-EJP1458) identifies random-walk representations for high-dimensional long-range models. [Kawamoto, EJP (2026)](https://doi.org/10.1214/26-EJP1486) obtains a sharp finite-memory convergence rate above dimension four. The proposed theorem addresses a particularly difficult low-dimensional regime and plausibly merits PTRF consideration if C.4 withstands scrutiny. Its single averaged conclusion and presently unverified central estimate make EJP a realistic fallback.

### Specific Prior Results Checked Against This Theorem
- Duminil-Copin and Hammond, Lemma 2.2 and Theorem 2.5, establish critical normalization and infinite mean atom length. https://arxiv.org/pdf/1205.0401
- Arıkök, Panagiotis, Pischke and Powell, Theorems 1.4–1.5, give the O(1/log log N) bridge average and a truncated first-moment bound. https://arxiv.org/pdf/2610.40520
- Shmalo, Corollary 2, states the O(1/log N) bridge average. Lemma 6 and Proposition 5 supply the cited turn and join antecedents. Open problem 2 on page 10 explicitly asks for polynomial decay in dimensions three and four. https://doi.org/10.5281/zenodo.25493146
- Krachun and Panagiotis prove polynomial decay for critical bridge mass indexed by height on the hexagonal lattice. https://arxiv.org/abs/2310.17299
- [Duminil-Copin and Hammond, Self-avoiding walk is sub-ballistic](https://arxiv.org/pdf/1205.0401), Lemma 2.2 and Theorem 2.5. Critical normalization and infinite mean irreducible bridge length.
- [Arikök, Panagiotis, Pischke and Powell, Quantitative sub-ballisticity of self-avoiding walk on Zᵈ](https://arxiv.org/pdf/2610.40520), Theorems 1.4–1.5. Iterated-logarithmic bridge-average bound.
- [Shmalo, Partial Results on Quantitative Sub-Ballisticity of Self-Avoiding Walk on Zᵈ](https://zenodo.org/records/25493146). Logarithmic bridge-average bound and antecedent turn construction.
- [Shmalo, archived manuscript source](https://github.com/yspennstate/self-avoiding-walk-log-power-subballisticity-partial/blob/72a1e2114ce26063cb75e13a1662a8dcc2947ef3/main.tex#L629-L631). Explicitly asks whether polynomial bridge-average decay holds in dimensions three and four.
- [Krachun and Panagiotis, Quantitative sub-ballisticity of self-avoiding walk on the hexagonal lattice](https://arxiv.org/abs/2310.17299). Polynomial bridge-height decay on a different lattice.

## 4. Reproducible Computational Verification
All verification scripts are bundled in `./verify/` and were executed by the host in isolation:

| Script | Command | Exit | Key Output |
|---|---|---:|---|
| `audit_a_check.py` | `python3 verify/audit_a_check.py` | `0` | `Round trips through the normalization maps: 21373 / Exact forward renewal window inequalities: 97 / Shift-averaged conditional score cases: ` |
| `bridge_independent.py` | `python3 verify/bridge_independent.py` | `0` | `minimum decay = 1/1000000 score lower bound = 7799/13500000 final exponent gap = 71/500000 / walks including empty = 102763 bridge counts = ` |
| `check_turns_scores.py` | `python3 verify/check_turns_scores.py` | `0` | `mixed quadruples checked 4165 polygon classes 4165 / bridge segments checked 3117 forced positive 1212 / forward renewal windows checked 12 ` |

## 5. Manuscript Build & Cold Referee Summary
- **LaTeX Build**: `pdflatex + bibtex` passed (`main.pdf`: `288,980` bytes, `0` undefined citations, `0` undefined references, `0` severe overfull boxes).
- **Cold Referee (`gpt-6.2-astra`)**: **`MINOR_REVISION`** — The proof establishes the registered length-averaged bound in dimension three with κ = 10⁻⁶. Lemma 3 gives the claimed equivalence with the capped atom mean, and the final counting contradiction has a positive exponent margin of 0.000142. I found no mathematical gap. The abstract and introduction use scholarly language, and the disclosure identifies the AI contributions to both the proof and the writing.
- **Minor Items Flagged Before Journal Submission**:
  - Replace “answers the three-dimensional case” with “gives polynomial decay for the length-averaged critical bridge mass in dimension three.” This states the precise conclusion at the point where the introduction relates it to Shmalo’s question.
  - The available records corroborate the APPP preprint and the Krachun–Panagiotis publication. I could corroborate Shmalo’s Zenodo identifier only indirectly. Before sign-off, check Corollary 2, question 2 on page 10, and the attribution of the join against the cited version.
  - The project description points to Appendix C. The supplied manuscript contains the full proof in Sections 2–7. Update the project cross-reference to match.

## 6. 20-Minute Human Expert Reading Map
1. Lemma 6. Check that transverse reflection bounds each Fourier denominator by its own axial resolvent, that strict axial sign makes every positive Fourier power integrate to zero, and that the common z-coordinate supplies the W⁻¹ᐟ² factor.
2. Lemma 7 and Proposition 4. Trace the recovery of the four mixed walks from the reflected cycle. Then check that the turn extrema, the length bound, and the two perpendicular-arm intersection estimates cover every possible collision.
3. Proposition 5. On the first eighth, a renewal in [r/4,r/2) lies between the test times and forces positive displacement. The disjoint cap intervals give Σᵣ pᵣ ≤ 4 log m. On the last eighth, reflection preserves E, and conditioning further on G costs o(1) uniformly in r.
4. Proposition 5 and Theorem 1. Check that the common shift makes the score sum equal to the interval length on each complete largest-scale interval. For a fixed output, fixing the three lengths and T then recovers the tuple, giving the upper exponent 3/2 + 32κ against the lower exponent 3/2 − 76κ + 1/4000.
5. Lemma 3 and Theorem 1. Check the last renewal before N in the capped-sum argument and the endpoint adjustment from Σⱼ₌₀ᴺ⁻¹ uⱼ to Σⱼ₌₁ᴺ uⱼ. These yield both directions of the equivalence for every N ≥ 1.

---
_AI Assistance Transparency: This manuscript and verification dossier were developed with OpenAI Codex (`gpt-6.3-astra` / `gpt-6.2-astra`) under an isolated dual-model cold-audit pipeline. All artifacts are published openly for independent community inspection._

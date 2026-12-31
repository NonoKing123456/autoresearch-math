# Verification & Adversarial Audit Dossier
## `renyi-parking-joint-extremes-poisson`

> **Verification Status**: Automated Dual-Model Cold Audit (`gpt-6.2-astra` + `gpt-6.3-astra`) + Host LaTeX Build + Cold Referee (`ACCEPT`) — **Pending Final Human Mathematician Sign-Off**.
> **Target Calibration**: **L3 (Theory of Computing)** · Backup: **L3 (SIAM Journal on Computing)** · Desk-Reject Risk: `HIGH`

---

## 1. Main Theorem & Scope Integrity
- **Scope Narrowed from Motivating Problem**: `NO`
- **Proved Theorem**: For every fixed A,B>0, the total variation distance between the restricted joint marked process and the homogeneous Poisson process of intensity e^(−2γ) is Θ_{A,B}(L^(−1)). Consequently, L(1−M_L) and L/T_L converge jointly to independent exponential variables of rate e^(−2γ).
- **Scope Audit Note**: The proved theorem matches the original problem exactly, including both mark types, spatial locations, every fixed positive A and B, the sharp total variation order, and joint convergence to independent exponentials. No additional hypotheses or substantive narrowing were introduced. The supplement provides a useful count-normalized extension.

## 2. Adversarial Stress-Test Record (What Tried to Break This Proof)
### Caught & Resolved During Pipeline Review
- `2026-12-29T14:40:33Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T14:43:20Z` — `audit_b_done` flagged **`REVISE`** (next stage: `AUDIT`)
- `2026-12-29T14:48:07Z` — `prove` R1 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T14:51:08Z` — `audit_b_done` flagged **`REVISE`** (next stage: `AUDIT`)
- `2026-12-31T06:51:15Z` — `prove` R2 returned **`PROVED`** -> `AUDIT`

### Independent Cold-Review Clearances
- **[Cold Audit A (gpt-6.2-astra, Adversarial + Code)] Verdict: PASS**: The proof establishes the claimed total variation rate for every fixed A,B>0. Shared endpoints and finite walls preserve both distance integrals in the two-object bound. The random search radii remain summable after accounting for dependence, giving the O(1/L) upper bound. The forbidden right-edge strip gives the matching lower bound. Joint vacancy probabilities then yield independent exponential limits with rate e^(−2γ). All four verification scripts passed. The new verify/audit_a_check.py checked 20,358 overlapping-void inequalities and independently computed finite-interval gap means by conditioning on the first car.
- **[Cold Audit B (gpt-6.3-astra, Independent Math + Novelty)] Verdict: PASS**: The proof is rigorous and establishes the claimed sharp total variation rate and joint exponential limit. The local candidate estimates correctly handle shared endpoints, mixed object types and boundary walls. The random localization argument preserves the O(L^{-1}) rate, and the mean-measure calculation and matching lower bound are valid. The supplement is also correct. Live literature searches found substantial related work, including a conditional largest-gap limit, but no prior proof of the joint marked-process theorem or its sharp rate. The contribution appears genuinely nontrivial and novel.

## 3. Novelty Boundary & Prior-Work Comparison
Novelty appears genuine. [Dong and Mani (ECP, 2023)](https://doi.org/10.1214/23-ECP552) establish largest-gap thresholds. [Kumar (2026), Theorem 7.7](https://arxiv.org/pdf/2608.22671#page=84) explicitly assumes the crucial nearby-pair estimate and treats the largest-gap marginal. [Coffman et al.](https://www.ee.columbia.edu/~predrag/mypub/packingAlgorithmica.pdf) establish fixed-length absorption-time tails. The fresh search found no equivalent unconditional joint marked-process theorem with the sharp rate. Five further published benchmarks support an intrinsic L2 assessment. [Otto (EJP, 2023)](https://doi.org/10.1214/23-EJP1049) develops marked geometric extreme-value approximation in higher dimensions. [Dörr and Heiny (JTP, 2025)](https://doi.org/10.1007/s10959-025-01407-y) establish asymptotic independence of dependent permutation extremes. [Kolliopoulos, Larsson and Zhang (JTP, 2025)](https://doi.org/10.1007/s10959-024-01397-3) establish weak extreme-process convergence under interaction. [Pianoforte and Schulte (EJP, 2021)](https://doi.org/10.1214/21-EJP723) provide more general Poisson approximation machinery. [Fulman and Röllin (ECP, 2026)](https://doi.org/10.1214/26-ECP797) give focused quantitative approximation results. This manuscript has an unusually clean model-specific rate, although its lower bound follows immediately from boundary exclusion. The supplied ladder ends mid-entry and excludes every visible probability journal. The two listed unsaturated venues, published respectively by the University of Chicago and SIAM, are high-risk alternatives. [Tran and Vu (ToC, 2023)](https://theoryofcomputing.org/articles/v019a006/) provide a precedent for probabilistic dynamics, while [Miracle et al. (ToC, 2025)](https://theoryofcomputing.org/articles/v021a003/) develop reusable Markov-chain machinery and [Bansal and Feldheim (SICOMP, 2024)](https://doi.org/10.1137/22M1541800) derive algorithmic allocation guarantees. The present paper lacks comparable computational implications. Neither available L3 choice is a genuinely comfortable fit. Electronic Communications in Probability and Journal of Theoretical Probability would be the realistic L2 calibration if saturation restrictions were relaxed.

### Specific Prior Results Checked Against This Theorem
- Dong and Mani, Theorem 1.3, gives threshold bounds for the largest gap. https://arxiv.org/pdf/2210.10088#page=2
- Kumar, Theorem 7.7, addresses the count-normalized largest gap. Page 84 explicitly identifies the nearby-pair estimate as a hypothesis. https://arxiv.org/pdf/2608.22671#page=84
- Coffman, Flatto and Jelenković study the vacant interval distribution. https://doi.org/10.1214/aoap/1019737671
- Talbot et al., equations (6)–(10), give the gap kinetics and the late-time constant e^(−2γ). https://www.lptmc.jussieu.fr/user/viot/ARTICLES/41.pdf#page=3
- Coffman et al., Theorem 1, gives inverse-time absorption-tail bounds for each fixed interval length greater than two. https://www.ee.columbia.edu/~predrag/mypub/packingAlgorithmica.pdf#page=4
- [Dong and Mani, Maximum gaps in one-dimensional hard-core models, Theorem 1.3](https://arxiv.org/pdf/2210.10088#page=2) establishes largest-gap threshold bounds.
- [Kumar, Exact Finite-Length Theory of Uniform Car Parking, Theorem 7.7](https://arxiv.org/pdf/2608.22671#page=84) states the count-normalized largest-gap limit and explicitly assumes the nearby-pair estimate in its proof.
- [Coffman, Flatto, Jelenković and Poonen, Packing Random Intervals On-Line](https://www.ee.columbia.edu/~predrag/mypub/packingAlgorithmica.pdf#page=4) establishes fixed-length absorption-time tail bounds.
- [Coffman et al., Interval packing: the vacant interval distribution](https://doi.org/10.1214/aoap/1019737671) develops the classical vacant-interval distribution theory.
- [Talbot et al., From car parking to protein adsorption](https://www.lptmc.jussieu.fr/user/viot/ARTICLES/41.pdf#page=3) records the classical kinetic formulas and late-time asymptotics.
- [Barbour and Brown, Stein’s method and point process approximation](https://user.math.uzh.ch/barbour/pub/Barbour/BBrown_PointProcess.pdf) provides the general Poisson-process approximation framework underlying Lemma 2.

## 4. Reproducible Computational Verification
All verification scripts are bundled in `./verify/` and were executed by the host in isolation:

| Script | Command | Exit | Key Output |
|---|---|---:|---|
| `audit_a_check.py` | `python3 verify/audit_a_check.py` | `0` | `Exact void-area inequalities: 20358; minimum observed V/cost: 0.257272 (required 0.1) / L=  8 finite mean=0.377242726, L*(mean-exp(-2 gamma)` |
| `check_main.py` | `python3 verify/check_main.py` | `0` | `Geometry checks passed {'prefixes': 45540, 'wide': 32015, 'right wall': 5678, 'interior': 15268, 'shared +-': 1836, 'shared --': 1044, 'shar` |
| `check_mark_densities.py` | `python3 verify/check_mark_densities.py` | `0` | `L=12 A=3 B=12 gap error 0.1300579296, car error 0.4687615841 / L=16 A=2 B=8 gap error 0.04018010826, car error 0.05568150352 / L=64 A=2 B=8 ` |
| `check_revision.py` | `python3 verify/check_revision.py` | `0` | `Jacobian checks by (vertices, walls) {(3, 0): 6, (3, 1): 12, (4, 0): 6, (4, 1): 12, (4, 2): 4} / Exact joint vacancy checks 239643` |

## 5. Manuscript Build & Cold Referee Summary
- **LaTeX Build**: `pdflatex + bibtex` passed (`main.pdf`: `330,917` bytes, `0` undefined citations, `0` undefined references, `0` severe overfull boxes).
- **Cold Referee (`gpt-6.2-astra`)**: **`ACCEPT`** — The manuscript proves the stated sharp total variation bound for the full marked process on every fixed rectangle. The shared-endpoint estimate retains both factors of L⁻¹, and the stabilization argument preserves enough geometric decay to sum the dependence errors. The joint exponential limit, interior sharpness result, and car-count normalization follow as stated. The abstract and introduction accurately describe the results and use an appropriate scholarly tone.
- **Minor Items Flagged Before Journal Submission**:
  - The bibliography is internally consistent. I could not independently verify the version-specific attribution to Kumar. At sign-off, check Theorem 7.7 on p. 84 of arXiv:2608.22671v1 for the normalization and the precise hypothesis on nearby gaps. The manuscript proves its own count-normalized result in Corollary 7.1.

## 6. 20-Minute Human Expert Reading Map
1. Lemmas 3.1 and 3.2. Check the identity F′(t) = 2t e⁻ᵗ f(t). Its integral gives h(1) = lim F(t) = e⁻²ᵞ, which explains why the intensities agree across mark zero.
2. Lemma 4.1. Trace two defining pairs that share a real endpoint and have one wall. Rooting the path at the wall leaves two independent integration coordinates with unit absolute Jacobian. The union-area bound controls both distance integrals even when the required empty rectangles overlap.
3. Lemma 5.1. In the longer of the two searches, discard the bounded number of steps meeting the other cell’s fixed neighborhood. The remaining failures are independent of the two-candidate event. This preserves the geometric factor used in the Poisson bound.
4. Lemma 6.1 and Proposition 6.2. Check that each marked summand is independent of the entire family outside its neighborhood. For fixed search lengths r and s, only O(1+r+s) cells have intersecting input intervals, so the double sum gives O(L⁻¹).
5. Theorem 1.1. The rightmost strip of width 1/L excludes every positive parking mark and gives the matching lower bound. For the limiting law, vacancy of the closed mark interval [−a,b] is exactly the event that both scaled extremes exceed their respective thresholds.

---
_AI Assistance Transparency: This manuscript and verification dossier were developed with OpenAI Codex (`gpt-6.3-astra` / `gpt-6.2-astra`) under an isolated dual-model cold-audit pipeline. All artifacts are published openly for independent community inspection._

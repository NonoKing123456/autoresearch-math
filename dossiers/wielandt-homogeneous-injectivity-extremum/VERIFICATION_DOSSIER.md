# Verification & Adversarial Audit Dossier
## `wielandt-homogeneous-injectivity-extremum`

> **Verification Status**: Automated Dual-Model Cold Audit (`gpt-6.2-astra` + `gpt-6.3-astra`) + Host LaTeX Build + Cold Referee (`MINOR_REVISION`) — **Pending Final Human Mathematician Sign-Off**.
> **Target Calibration**: **L4 (Advances in Mathematics)** · Backup: **L3 (Geometric and Functional Analysis)** · Desk-Reject Risk: `UNKNOWN`

---

## 1. Main Theorem & Scope Integrity
- **Scope Narrowed from Motivating Problem**: `NO`
- **Proved Theorem**: For every complex matrix subspace S of size D whose words of some fixed positive length span the full matrix algebra, the first such length is at most D²−D+1. This bound is sharp in every dimension. For D≥3 exactly two similarity classes of pencils attain equality. Among spaces of dimension at least three, the sharp maximum is D²−D, with exactly two maximizing classes. Among spaces of dimension at least four, the sharp maximum is D²−D−1 for D≥3.

## 2. Adversarial Stress-Test Record (What Tried to Break This Proof)
### Independent Cold-Review Clearances
- **[Cold Audit A (gpt-6.2-astra, Adversarial + Code)] Verdict: PASS**: I found no gap in the manuscript’s all-dimensional upper bound or equality classifications. The decisive steps are the first-excess word-rank argument in §9.2, which closes the remaining two-singular-direction case, and the recovery identity S^j=P^(j+1)C^(-1) in §11.5, which forces a maximizing pencil inside every three-dimensional equality case. All four verification scripts pass. An independent exhaustive check in size three found maximum indices seven and six among 1,953 independent pairs and 39,603 independent triples of partial-map matrices, respectively. Yu already established the lower bound and Type I witness, and the size-three universal value was known. The all-dimensional upper bound and rigidity results support the L4 assessment.
- **[Cold Audit B (gpt-6.3-astra, Independent Math + Novelty)] Verdict: PASS**: I audited all thirteen sections of the supplied proof and found no fatal mathematical gap. The flag estimates, singular-space analysis, commutator bounds, spectral rigidity, exclusion of the remaining singular pencils, circular counting argument and three-dimensional recovery argument withstand scrutiny. I independently reproduced the §3.5 pivot table and §10.4 determinant example using exact integer arithmetic, checked both extremal profiles and nested examples through size nine, and tested the rank-restricted constructions through size ten. Live literature confirms that [Cirac et al., Question 3](https://arxiv.org/pdf/1903.09439#page=12) asks precisely for this optimum. [Shitov's Theorem 3](https://vixra.org/pdf/2308.0028v1.pdf) gives a weaker general threshold. [Yu's recorded construction](https://aixiv.online/problems/quantum-wielandt-inequality) establishes the matching lower bound, and the [Omega Institute formalization](https://the-omega-institute.github.io/trureturing-mdbook/Blueprint/D5/S3/Quantum/Matrix/WordSpans/ShitovSizeThree.html) establishes w(3)=7. I found no prior proof of the general sharp upper bound, either extremizer classification, or the dimension-dependent sharp gaps. The original Zenodo PDF and Springer article were inaccessible directly, so their bibliographic details were cross-checked through independent indexed records. The novelty assessment remains subject to ordinary literature-search limitations. The general resolution and rigidity results justify L4 consideration.

## 4. Reproducible Computational Verification
All verification scripts are bundled in `./verify/` and were executed by the host in isolation:

| Script | Command | Exit | Key Output |
|---|---|---:|---|
| `languages.py` | `python3 verify/languages.py` | `0` | `cycle sum <= 42, stages checked: 230 / cycle sum <= 12, nonempty supports: 59508 qualifying supports (all singleton): 48 / ALL CHECKS PASSED` |
| `layers.py` | `python3 verify/layers.py` | `0` | `first full lengths for n=1..16: [1, 3, 7, 13, 21, 31, 43, 57, 73, 91, 111, 133, 157, 183, 211, 241] / codimension one at n(n-1) for every n=` |
| `periods.py` | `python3 verify/periods.py` | `0` | `n=1 ordered pairs=3 positive tight entries=0 entries beyond e=0 / n=2 ordered pairs=64 positive tight entries=38 entries beyond e=6 / n=3 or` |
| `top_audit_a.py` | `python3 verify/top_audit_a.py` | `0` | `n=3 type I: minor = -1*z^2; exactly two strict index-6 extensions / n=3 type II: minor = 1*z^5; exactly two strict index-6 extensions / n=4 ` |

## 5. Manuscript Build & Cold Referee Summary
- **LaTeX Build**: `pdflatex + bibtex` passed (`main.pdf`: `527,501` bytes, `0` undefined citations, `0` undefined references, `0` severe overfull boxes).
- **Cold Referee (`gpt-6.2-astra`)**: **`MINOR_REVISION`** — The sharp upper bound in all complex dimensions and the classification of every maximizing space merit Advances in Mathematics. The manuscript credits Yu for the sharp lower example and identifies the earlier numerical results in sizes two and three. The dimension-constrained maxima and incidence theorem add structural information beyond the numerical bound. The exposition keeps exact word length distinct from transfer-map primitivity and leaves the higher-dimensional equality cases open where appropriate. I found no substantive gap in the main proof. The requested revisions concern a missing local hypothesis and completion of the submission declarations.

## 6. 20-Minute Human Expert Reading Map
1. The exclusion of entirely singular spaces is needed at index N as well as at N+1. The proof obtains the stronger gap from growth on specified restrictions. The distinction from unrestricted layer growth is consequential. Exact integer row reduction reproduces the nilpotent example’s dimensions 18, 18, 20 at lengths 10, 11, 12 and first fullness at 22.
2. The commutator count handles the case in which the normalized layer exhausts [C,M]. Genericity then forces the deficient layer to be the traceless hyperplane, and the perfect pairing with M/Z(C) gives the complementary-length estimate. Evaluation at an eigenline subsequently gives dim S=2. These steps justify the reduction from arbitrary normal spaces to pencils.
3. In the two-full-cycle argument, directness of the row spaces at length k−1 is what makes the larger of the two circular counts equal the rank of each length-k word. The equal margins then force one circle to contain both AuA and BuB. Their complements give k≤n−2, precisely the range in which the dimension contradiction applies.
4. For three independent letters, the identities PC⁻¹P=P and P²C⁻¹=S justify the shift of every homogeneous layer. The explicit normal-form calculation separately establishes incidence for every invertible C. Exact integer row reduction reproduced both complete pencil profiles, both shifted profiles, and the claimed indices of the nested examples for sizes three through six.
5. The cited Lean theorem at revision 9a52e14 does state that seven is the least universal positive exact length in size three. Link the bibliography directly to that revision. I corroborated the Yu and Shitov version locators through the repository’s source notes and did not independently inspect those two primary texts. [Pinned size-three theorem](https://github.com/the-omega-institute/trureturing/blob/9a52e14e7845080f54ab06f03e886bb66d053de5/Blueprint/D5/S3/Quantum/Matrix/WordSpans/ShitovSizeThree.md)

---
_AI Assistance Transparency: This manuscript and verification dossier were developed with OpenAI Codex (`gpt-6.3-astra` / `gpt-6.2-astra`) under an isolated dual-model cold-audit pipeline. All artifacts are published openly for independent community inspection._

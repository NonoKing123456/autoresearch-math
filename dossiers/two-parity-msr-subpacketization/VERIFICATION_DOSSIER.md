# Verification & Adversarial Audit Dossier
## An improved subpacketization lower bound for two-parity linear MSR codes

- **Preprint DOI**: https://doi.org/10.5281/zenodo.24596449
- **Calibrated Venue**: `L2` — Designs, Codes and Cryptography (Preprint)
- **Audit Coverage**: Independent Code Verification (`PASS`) · **2** Isolated Cold Red-Team(s) · **4** Classical Reduction(s) Explicitly Checked · Mock Referee (`MINOR_REVISION`)

---

## 1. Strongest Adversarial Objections Tested & Clearances
### Independent Cold Red-Team #1 — Verdict: `PASS` · Confidence: `HIGH`
Both proof ingredients have close precedents. The contribution that survives is the use of products over all nonzero-intersection supports in each complementary stabilizer, together with the weighted cancellation that raises the exponential base from 4/3 to (√17−1)/2. Sharpness remains open.

### Independent Cold Red-Team #2 (Cross-Model) — Verdict: `PASS` · Confidence: `HIGH`
The strongest objection concerns novelty and sharpness. A restriction-space dimension argument recovers the entire complementary support count in a few lines, so the improved constant does not depend on the product-independence lemma. The defensible contribution is the quantitative improvement obtained by keeping the intersection terms and matching their weights. The submitted proof also works as written: at each stripping step the suffix preserves H_j, and the final scalar acts on the nonzero intersection indexed by the selected term.

## 2. Classical Reductions & Prior-Art Overlaps Explicitly Ruled Out
- **[CHECKED] The theorem has a short derivation from one published recurrence and an adaptation of a published independence proof. Unroll Balaji–Vajha–Kumar Lemma II.8 to get 2^|S| dim R(S) ≤ L Σ_{J⊆S} dim U_J. Adapt Goparaju–Tamo–Calderbank's factor stripping by choosing the lexicographically greatest support in a relation. At each included index j, restrict to H_j and project onto A_jH_j along H_j to extract the terms containing j. At each omitted index, lexicographic maximality excludes any surviving term containing it. The final coefficient acts on a nonzero intersection, so the products are independent. Products avoiding S lie in R(S). Write f(t) = Σ_{J∈𝒞} t^|J|. Combining the two counts with intersection halving and averaging over Bernoulli subsets gives (1+p)^n f((1−p)/(1+p)) ≤ L² f(p/2). Set p = (√17−3)/2 and cancel the positive common factor. The published transversal theorem supplies the stripping argument for a restricted class of supports. [Balaji–Vajha–Kumar, Lemma II.8](https://arxiv.org/pdf/1710.05876v3#page=10), [Goparaju–Tamo–Calderbank, Theorem 9](https://arxiv.org/pdf/1305.3498v1#page=11).** (Cold Red-Team #1)
- **[CHECKED] Corollary 2 follows by applying the family bound to k−1 subspaces through the existing code reduction. The supplied direct proof verifies that repair of the k systematic blocks suffices. [Alrabiah–Guruswami, Proposition 2](https://arxiv.org/html/1901.05112v3#S4.SS2).** (Cold Red-Team #1)
- **[CHECKED] There is a short proof of Theorem 1 that bypasses witness-product independence. Let E(K,S) be the space of restrictions to U_K of maps in R(S), and write e(K,S) for its dimension. For j outside S and K contained in S, put X=E(K,S∪{j}). Both X and A_j X lie in E(K,S). Every map in their intersection vanishes on U_{K∪{j}}, since its values there lie in both H_j and A_jH_j. Rank-nullity for restriction on X and the dimension formula for X+A_j X give e(K,S) ≥ e(K,S∪{j}) + e(K∪{j},S∪{j}). Iterate over Sᶜ starting with K empty. The identity contributes one dimension at every leaf with U_K nonzero, giving dim R(S) ≥ |𝒞(Sᶜ)|.** (Cold Red-Team #2)
- **[CHECKED] For the other side, iterating Balaji–Vajha–Kumar Lemma II.8 and applying intersection halving gives 2^{|S|} dim R(S) ≤ L² Σ_{J∈𝒞(S)} 2^{−|J|}. Set P(t)=Σ_{J∈𝒞} t^{|J|}. Bernoulli averaging now gives (1+p)^n P((1−p)/(1+p)) ≤ L² P(p/2). Taking p=(√17−3)/2 makes the polynomial arguments equal, and the empty support gives P(p/2)≥1. This proves the claimed constant using the published upper recurrence, rank-nullity, and one choice of weight. [Balaji–Vajha–Kumar, Lemma II.8](https://arxiv.org/pdf/1710.05876v3#page=10)** (Cold Red-Team #2)

## 3. Independent Computational & Symbolic Verification
Independently re-derived the general proof using ranks of linear constraints, induction on restricted witness products, and the effect of varying a helper input within its download kernel. Those arguments cover arbitrary finite fields and dimensions. Exact modular elimination checked the appendix families and exhaustively tested the specified small repair codes by solving for decoders directly. Integer arithmetic in Z[sqrt(17)] certified the averaging identity for both possible coordinate contributions, and rational intervals certified the printed constants.

Runnable standalone scripts bundled in [`./verify/`](./verify/):
- `python3 verify/check_theorem.py`
- `python3 verify/track_a_independent.py`
- `python3 verify/verify_bound.py`

### Claims Independently Checked
- **`PASS`** The averaging identity holds for every support. The bound gives n <= 6 at L = 4, and the stated coefficients round correctly.
- **`PASS`** The appendix families satisfy the witness axioms, stabilizer recurrence, intersection halving, witness-product independence in every order, inequalities (2) through (4), and the exact averaging formulas.
- **`PASS`** The two abstract profiles have the claimed comparison margins and defect behavior. The L = 1022 profile has the properties needed for the tensor-power argument.
- **`PASS`** For the normalized GF(3) codes with L = 2 and k = 2 or 3, direct decoder existence agrees with the alignment criterion, and the omitted-index reduction yields valid witness families.

## 4. Independent Referee, Scope & Transparency Notes
- **Mock Referee (`MINOR_REVISION`)**: Theorem 1 and Corollary 2 are correct. In §3, precomposition gives the two equally sized constraint spaces, and their intersection is exactly the image-constrained term in (1). The lexicographic proof keeps the chosen coefficient through each restriction because the suffix products preserve the current repair subspace and the witness maps it to a complement. The Bernoulli average then matches the two support weights, and the empty support makes cancellation valid. In the code reduction, invertibility of the stacked parity downloads forces the interference row spaces to coincide and gives the required family of k−1 members. Both current-bound checkers I ran passed. The improvement merits a short paper in the named journal, which the workspace classifies as L2.
- **Venue Calibration Note**: A short theoretical coding paper with one universal lower bound and a corollary via the standard code-to-subspace reduction. The cold red team passed the proof. For two-parity linear MSR codes with exact linear repair of the systematic nodes from all surviving nodes, the exponent of the subpacketization lower bound rises from 0.20752 to 0.32149, close to the construction exponent of 1/3. The new argument combines witness-product independence over all supports with nonzero common intersection and a weighted cancellation. 预计 L2（Designs Codes and Cryptography）/ 备选 L1（Advances in Mathematics of Communications）. The fallback has a direct short-paper precedent in Ihringer’s classification at L = 4 and a second MSR precedent in Gao, Holzbaur, and Wachter-Zeh’s locality constructions. Its recent MDS/NMDS, multilevel-linkage, and Sidon-space papers provide additional benchmarks for concise theoretical coding contributions. [Ihringer](https://doi.org/10.3934/amc.2023052), [Gao et al.](https://doi.org/10.3934/amc.2023002), [Yin and Yan](https://doi.org/10.3934/amc.2024051), [Lao and Chen](https://doi.org/10.3934/amc.2022039), [Niu et al.](https://doi.org/10.3934/amc.2022074).
- **Caveat [MINOR] (`Project title and PROOF_NOTE.md §6`)**: The project title claims sharpness. The proof establishes an upper coefficient of about 3.11051 for family size, while the cited construction achieves 3 at powers of two over fields with more than two elements. The proof note's title and theorem statement accurately describe an improved bound.

---
_Published openly for peer scrutiny under AutoResearch 2.0 (Yiheng Fang, New York University). All code and audit records are archived alongside the Zenodo preprint._

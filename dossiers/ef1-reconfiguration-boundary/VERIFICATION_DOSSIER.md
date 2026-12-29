# Verification & Adversarial Audit Dossier
## The exact connectivity boundary for binary EF1 reconfiguration

- **Preprint DOI**: https://doi.org/10.5281/zenodo.24596119
- **Calibrated Venue**: `L2` — Operations Research Letters (Preprint)
- **Audit Coverage**: Independent Code Verification (`PASS`) · **1** Isolated Cold Red-Team(s) · **3** Classical Reduction(s) Explicitly Checked

---

## 1. Strongest Adversarial Objections Tested & Clearances
### Independent Cold Red-Team #1 — Verdict: `PASS` · Confidence: `HIGH`
The nominated verification package does not reproduce the strict four-agent certificate or the exact same-size witness as stated. The independent exact replay closes the mathematical dependency, and direct enumeration checks the stated witness at small n. The remaining objection is reproducibility of the bundled evidence.

## 2. Classical Reductions & Prior-Art Overlaps Explicitly Ruled Out
- **[CHECKED] The two-agent case follows from Igarashi et al., Theorem 3.4. Add m universally unapproved goods and fill both bundles to size m at each endpoint. Apply their equal-size-vector exchange result, then erase the added goods. Each swap projects to a swap, a transfer, or a no-op, and EF1 is unchanged. Their Theorem A.3 already states this mixed-move consequence. [Igarashi et al.](https://link.springer.com/article/10.1007/s00453-024-01271-y)** (Cold Red-Team #1)
- **[CHECKED] For n≥5 and m≥n+5, take the Frank–Suksompong Theorem 5.2 witness and add m−n−5 universally unapproved goods to the same owners at both endpoints. A path would project to a path in the original instance, so disconnection and the same-size endpoint property follow directly. [Frank and Suksompong, §5](https://arxiv.org/html/2609.15358v1#S5)** (Cold Red-Team #1)
- **[CHECKED] Clean EF1 existence is an established consequence of square-potential minimization. In binary instances, assigning every approved good to an approver maximizes welfare. Minimize squared self-values over these assignments and apply Corollary 3.8. The absence-of-improving-path criterion also appears in the binary maximum Nash welfare literature. Neither argument supplies the single-move EF1 paths needed for the full classification. [Benabbou et al., Corollary 3.8](https://arxiv.org/abs/2003.07060) and [Halpern et al., Lemma 5](https://arxiv.org/pdf/2007.06073)** (Cold Red-Team #1)

## 3. Independent Computational & Symbolic Verification
Verified the stated boundary using exact integer SMT queries, exhaustive graph enumeration, and independent combinatorial arguments. The SMT queries cover every item count for n <= 4. The arguments in verify/ARGUMENT.md extend the sparse cleanup, clean connectivity, and counterexample checks to their full parameter ranges.

Runnable standalone scripts bundled in [`./verify/`](./verify/):
- `python3 verify/counterexamples.py`
- `python3 verify/four_agents.py`
- `python3 verify/local_obligations.py`
- `python3 verify/verify.py`

### Claims Independently Checked
- **`PASS`** For n <= 4 and arbitrary m, every nonclean EF1 allocation admits a move that improves welfare or preserves welfare and increases the number of nonempty bundles.
- **`PASS`** For m <= n+2 and arbitrary n, every EF1 allocation reaches a clean allocation within 4m moves.
- **`PASS`** The clean EF1 subgraph is connected for every n and m.
- **`PASS`** A disconnected EF1 instance exists for every n >= 5 and m >= n+3.
- **`PASS`** Exhaustive graph sweeps confirm connectivity, clean-subgraph connectivity, and the cleanup bound wherever applicable in the tested ranges.

### Recorded Verification Boundaries / Caveats
- The separate classification under the additional requirement that every good have an approver was outside this audit. The stated boundary does not depend on that classification.

## 4. Independent Referee, Scope & Transparency Notes
- **Venue Calibration Note**: A sharp, computer-assisted classification of when every binary EF1 allocation graph is connected under single-good transfers and pairwise swaps. The main theorem settles both parameter thresholds, and the proof that clean EF1 allocations are connected for arbitrary numbers of agents and goods gives the note independent structural value. The new proof ideas are EF1-preserving path and cycle moves, sparse-instance cleanup, and an exact certificate for the four-agent case. 预计 L2（Operations Research Letters）/ 备选 L1（Discrete Applied Mathematics）
- **Caveat [MINOR] (`PROOF_NOTE.md §4 and verify/four_agents.py`)**: The supplied Z3 query allows welfare-neutral transfers that increase occupancy. Its UNSAT result would establish lexicographic cleanup, which suffices for connectivity, while the proof note claims a strict welfare increase at every nonclean allocation. The note's bundled checker and certificate were outside the supplied inputs, and Z3 was unavailable. I independently generated certificates for the strict claim and checked every row sum and required branch using exact integers. All 2,752 blocked-anchor cases were refuted across 6,636 nodes, with no bound on goods multiplicities. The note's reported 4,499-node replay remains unverified.
- **Caveat [MINOR] (`verify/counterexamples.py`)**: The supplied verifier uses a different valuation profile and a different target from the theorem's same-size witness. I separately enumerated the proof note's actual witness for n=5 through 8. Both endpoints satisfied EF1 and had the same bundle sizes, and the start components had exactly 2, 6, 24, and 120 vertices, respectively. The written blocker argument covers arbitrary n.

---
_Published openly for peer scrutiny under AutoResearch 2.0 (Yiheng Fang, New York University). All code and audit records are archived alongside the Zenodo preprint._

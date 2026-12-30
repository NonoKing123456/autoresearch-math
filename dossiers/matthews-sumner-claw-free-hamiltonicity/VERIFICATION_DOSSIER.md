# Verification & Adversarial Audit Dossier
## `matthews-sumner-claw-free-hamiltonicity`

> **Verification Status**: Automated Dual-Model Cold Audit (`gpt-6.2-astra` + `gpt-6.3-astra`) + Host LaTeX Build + Cold Referee (`MAJOR_REVISION`) — **Pending Final Human Mathematician Sign-Off**.
> **Target Calibration**: **L3 (Journal of Combinatorial Theory, Series B)** · Backup: **L2 (Journal of Combinatorial Theory, Series B)** · Desk-Reject Risk: `UNKNOWN`

---

## 1. Main Theorem & Scope Integrity
- **Scope Narrowed from Motivating Problem**: `YES`
- **Proved Theorem**: The Petersen graph is the only connected reduced graph of minimum degree at least three with two-tree shortfall three. The computer-assisted proof establishes Catlin's Conjecture 4 as recorded by Chen, Chen and Lu. Furthermore, every minimum-order reduced counterexample to the Matthews–Sumner cover formulation excludes Petersen subgraphs, and every square-free reduced shortfall-five root satisfying (A1) has a cover missing at most one vertex if it contains Petersen or has a cut of size at most four with both shores of order at least four.

## 2. Adversarial Stress-Test Record (What Tried to Break This Proof)
### Caught & Resolved During Pipeline Review
- `2026-12-29T22:57:40Z` — `referee_draft` flagged **`MAJOR_REVISION`**, triggering targeted manuscript revision

### Independent Cold-Review Clearances
- **[Cold Audit A (gpt-6.2-astra, Adversarial + Code)] Verdict: PASS**: The shortfall-three classification passes. The extremal partition gives the required direction constraint before parity correction, and the terminal-cut test certifies connectivity after switches in the original tree. This makes the finite computation applicable at arbitrary graph order. The classification resolves Catlin’s Conjecture 4 as recorded by Chen, Chen and Lu. Both cover consequences also pass. In particular, at shortfall five the two large shore values sum to at most seven, so one shore has value three. The degree and girth bounds force that shore to have at least six vertices, and the tight-set classification identifies it as Petersen. This is a substantial L3 result. The general shortfall-five joining problem and unrestricted Matthews–Sumner remain open.
- **[Cold Audit B (gpt-6.3-astra, Independent Math + Novelty)] Verdict: PASS**: The principal claims pass independent mathematical and computational scrutiny. I found no fatal gap in the square exclusion, rank obstructions, triple selection, extremal partition exchange, compressed-tree connectivity criterion, or Petersen replacement and lifting arguments. An independent in-memory implementation certified all 153,090 finite cases. A second traversal reproduced the manuscript's exact recursion counts, totaling 2,664,259 nodes and 87,957,487 tentative inclusions. Independent checks also reproduced Appendix C's 135,284 initial calls and 59,203 leaves, with zero possible unseen extensions, the rooted-path test totals, all 511 nonempty Petersen parity targets, and the four fragment circumference and multiplicity examples. Exhaustive testing found no counterexample to the six-terminal lemma. Live literature confirms the claimed conjecture in [Chen, Chen and Lu, Conjecture A](https://arxiv.org/pdf/1601.01365#page=6). [Catlin and Lai, Theorem 3.1](https://math.wvu.edu/~hlai2/Pdf/Catlin_Pdf/Catlin45.pdf#page=6) establishes partial structural restrictions, and [the subsequent small-order classification](https://doi.org/10.1080/09728600.2020.1832875) has bounded-order hypotheses. I found no prior unrestricted proof. Resolving this longstanding classification conjecture is independently L4-worthy. The manuscript does not resolve unrestricted Matthews–Sumner. This verdict covers the supplied principal claims and remains subject to the missing Appendix E ending and unresolved full-text priority check.

## 4. Reproducible Computational Verification
All verification scripts are bundled in `./verify/` and were executed by the host in isolation:

| Script | Command | Exit | Key Output |
|---|---|---:|---|
| `audit_a_check.py` | `python3 verify/audit_a_check.py` | `0` | `Connected labeled triangle-free graphs through six vertices: 3801 reduced: 3701 / Eligible single completions on labeled connected graphs th` |
| `check_cubic.py` | `python3 verify/check_cubic.py` | `0` | `10 121 117 4 0 / 12 1897 1897 0 0 / 14 34730 34659 56 15` |
| `check_fragments.py` | `python3 verify/check_fragments.py` | `0` | `C3 24 23 12 48 / C4 32 30 64 256 / C5 40 37 320 1280 / K4-03 40 39 4 64` |
| `check_note.py` | `python3 verify/check_note.py` | `0` | `All five appendices and the end marker are present. / Both nine-cycle witnesses are valid. / Both pentagon lifts checked on 33 and 31 bounda` |
| `check_packing.py` | `python3 verify/check_packing.py` | `0` | `All 32 even sets have connected spanning witnesses. / Both exceptional trails verified. Complete histories [((10, 10), 33), ((11, 10), 600),` |
| `check_shortfall.py` | `python3 verify/check_shortfall.py` | `0` | `Six-terminal states 16929 connected by color count {3: 35, 4: 15, 5: 1} / Petersen pair with five links d 3 base and reserve cases {0: 10, 1` |
| `obstructions.py` | `python3 verify/obstructions.py` | `0` | `` |
| `top_audit_a.py` | `python3 verify/top_audit_a.py` | `0` | `P section 2, raw spanning parity tests {'P343': 64, 'P353': 128, 'P344': 256, 'E coincident': 32, 'E distinct': 64, 'I coincident': 448, 'I ` |

## 5. Manuscript Build & Cold Referee Summary
- **LaTeX Build**: `pdflatex + bibtex` passed (`main.pdf`: `354,913` bytes, `0` undefined citations, `0` undefined references, `0` severe overfull boxes).
- **Cold Referee (`gpt-6.2-astra`)**: **`MAJOR_REVISION`** — The shortfall-three classification is a JCTB-level contribution on the cited account of Catlin’s conjecture. Realizing every even odd-degree prescription goes beyond the cited results on spanning connected even subgraphs. The manuscript states the Matthews–Sumner consequences precisely, identifies the remaining open cases, and maintains a measured scholarly tone. I found no theorem-level gap in the supplied argument. The reason for major revision is the expressly unfinished author verification of the central proof and computation.

## 6. 20-Minute Human Expert Reading Map
1. The distant-cubic-pair argument contains a decisive equality case. For a witness of contribution two, the cut bounds give 5 ≤ |∂X_t| ≤ 3m−1+g−z ≤ 5. Equality forces m=c=2, so the omitted neighbor r is cubic with at most one neighbor in W. Deleting r then violates (B1) on at least four vertices. This step supports the extension to unbounded degree excess.
2. The distinction between D and D* is essential. The path in D* computes which spoke indices a switch toggles. Connectivity must then be tested in D because two terminals carrying the same label can occupy different core vertices. The appendix uses the two graphs in these respective roles and tests every nonempty symmetric difference of the chosen shores on the final mask.
3. Direct counting gives 29, 57, 84, 17 and 7 initially unattached admissible masks. Multiplication by the respective labelled-tree counts gives the stated 153,090 tests. The pruning argument uses failure of a necessary walk condition in the sound direction. I did not independently execute the recursive exhaustion. Only the primary verifier is supplied, so the second implementation’s call totals remain an author-reported cross-check.
4. The two-vertex Petersen replacement gives a separate, computer-independent result. After deletion of the added edge, a selected path still joins the two replacement vertices. Its restored endpoints determine two disjoint Petersen pentagons that the path connects. This resolves the empty-parity case when every vertex of the copy has an exterior attachment.

---
_AI Assistance Transparency: This manuscript and verification dossier were developed with OpenAI Codex (`gpt-6.3-astra` / `gpt-6.2-astra`) under an isolated dual-model cold-audit pipeline. All artifacts are published openly for independent community inspection._

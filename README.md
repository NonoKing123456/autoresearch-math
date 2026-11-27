# AutoResearch 2.0 — Evidence-Gated Autonomous Mathematical Research

**Live Monograph & Interactive Corpus (GitHub Pages):** https://nonoking123456.github.io/autoresearch-math/  
**Author:** Yiheng Fang, New York University ([ORCID 0009-0002-0607-1355](https://orcid.org/0009-0002-0607-1355))

AutoResearch 2.0 is a deterministic five-gate orchestration system for autonomous mathematical research, verification, benchmark-anchored journal calibration, and publication-ready LaTeX production. Every stage advances strictly on machine-checkable artifacts rather than model self-assessment.

---

## 1. Empirical Summary (2026-11-19 — 2026-11-27)

All figures below are aggregated directly from the append-only worker ledger (`usage_log.jsonl`), project state machine (`registry.json`), and verified Zenodo publication receipts (`docs/data.json`).

| Metric | Observed Value | Notes |
|---|---:|---|
| Tracked Research Projects | **97** | 60 High Track (L3+ aim) · 37 Standard Track (L1–L2) |
| Completed Manuscripts (G4 Drafted) | **67** | Including 46 `READY_FOR_AUTHOR`, 11 `SUBMITTED`, 10 `AWAITING_AUTHOR` |
| Published Zenodo Preprints (DOI) | **21** | **8 L3** · **9 L2** · **4 L1** (all bound to ORCID `0009-0002-0607-1355`) |
| HAL Open Archive Mirrors | **7** | Deposited via SWORD API (`hal.science`) |
| Journal Submissions | **11** | **11 distinct journals (zero venue collision)** |
| Audited Worker Invocations | **1,998** | **1,984** succeeded (**99.3%** reliability); `1,774` `gpt-6.2-sol` + `224` `gpt-6.2-astra` |
| Total Worker Compute Time | **368.3 h** | Executed across **5 active calendar days** (peak **876 runs/day**, up to **16×** parallel) |
| Total Input Tokens / Cache Hit Rate | **6.27B / 95.7%** | **6.01B** cached input · **267.2M** uncached input · **38.8M** output (**15.8M** reasoning) |

---

## 2. Five-Gate Pipeline & Dual-Track Architecture

The orchestrator (`ar.py` + `autopilot.py`) separates **orchestration & gate enforcement** (Director) from **isolated, schema-validated worker roles** (`gpt-6.2-sol` and `gpt-6.2-astra`). No LaTeX manuscript may exist until independent verification, cold red-teaming, and benchmark-anchored venue calibration all pass.

```text
[G0: SCOUT] ──► [G1: PROVE] ──► [G2: VERIFY + REDTEAM] ──► [G3: CALIBRATE + REFEREE] ──► [G4: DRAFT + RE-REFEREE + BUNDLE]
   │                │                     │                             │                              │
   ├─ Crossref      ├─ PROOF_NOTE.md      ├─ Track A: fresh code        ├─ >=2 publishers              ├─ Journal LaTeX + verified DOIs
   ├─ Open catalog  ├─ Kill rule (2x)     ├─ Track B: cold redteam      ├─ >=5 real Crossref papers    ├─ TinyTeX: 0 overfull / 0 undef
   └─ High track:   └─ High track:        └─ High track:                └─ High track:                 ├─ High track: post-draft
      1h speedtest     <=8 rounds + weigh    2nd redteam (astra)           mock referee (no REJECT)       referee_draft (0 major)
                                                                                                       └─ Author 20-Min Review Guide
```

### Hard Engineering Invariants
1. **Single Source of Truth**: Every project state, gate verdict, and transition is recorded in `registry.json` and `history.jsonl`.
2. **No Premature LaTeX**: Any `.tex` file created before Gate 2 and Gate 3 pass is rejected by `ar.py lint`.
3. **Dual-Model Adversarial Verification**: High-track claims require independent code re-implementation (forbidden to read author scripts) plus two isolated cold adversarial red-teams on distinct models (`gpt-6.2-sol` and `gpt-6.2-astra`).
4. **Benchmark-Anchored Venues**: Venues are never selected from generic Aims & Scope; Gate 3 fetches ≥5 recent published papers (2024–2026) per candidate journal across ≥2 publishers from Crossref and enforces a ≤2 in-flight cap per primary journal.
5. **Closed-Loop Post-Draft Referee**: Whenever Gate 3's mock referee raises any `major_concern`, Gate 4 injects every required change into drafting and blocks bundling until `referee_draft` confirms `major_concerns == 0` on the finished `main.tex`.
6. **Human Sign-Off**: Every paper ships with a 20-minute `AUTHOR_REVIEW_GUIDE.md` highlighting the 3–5 hardest proof steps and exact verification commands. All journal submissions and Zenodo releases require explicit author authorization.

Full architectural specification: [`ARCHITECTURE.md`](ARCHITECTURE.md).

---

## 3. Throughput & Per-Paper Unit Economics

Measured directly from the **21 published Zenodo papers** (13 Standard Track L1–L2, 8 High Track L3). Reference API-equivalent USD figures below use **$2.50 / 1M uncached input, $0.25 / 1M cached input, $15.00 / 1M output** (interactive rate calculator available on the [GitHub Pages site](https://nonoking123456.github.io/autoresearch-math/#economics)):

| Cohort | Runs | Worker Time | Uncached In | Cached In | Output | Est. Cost (Cached) | No-Cache Equiv. |
|---|---:|---:|---:|---:|---:|---:|---:|
| **Standard Track (L1–L2, n=13) · Median** | 6 | 43.1 min | 561K | 8.95M | 78K | **$4.80** | $24.95 |
| **Standard Track (L1–L2, n=13) · Mean** | 5.7 | 49.3 min | 598K | 9.56M | 94K | **$5.30** | $26.82 |
| **High Track (L3 Flagship, n=8) · Median** | 14 | 135.4 min | 1.75M | 26.48M | 260K | **$14.90** | $74.47 |
| **High Track (L3 Flagship, n=8) · Mean** | 16.5 | 186.4 min | 2.06M | 49.53M | 336K | **$22.58** | $134.01 |

**Why unit costs stay low:** Long-context multi-turn proving, verification, and drafting sessions achieve a **95.7% prompt cache hit rate** (`6.01B` cached vs. `267M` uncached input tokens), reducing effective per-paper API cost by **5×–6×**.

---

## 4. Published Zenodo Preprint Corpus (21 Papers)

All 21 published preprints are archived with permanent DOIs on Zenodo (full abstracts, HAL mirrors, and per-paper compute ledgers in [`CATALOG.md`](CATALOG.md) and the [interactive web catalog](https://nonoking123456.github.io/autoresearch-math/#corpus)):

### L3 Flagship Preprints (8 Papers)
1. **Largest hyperplane sections of a regular simplex at a prescribed distance from its centroid** — *Advances in Mathematics* · [10.5281/zenodo.24591315](https://zenodo.org/record/24591315)
2. **Determining convex bodies from directly congruent planar shadows** — *Transactions of the AMS* · [10.5281/zenodo.24591325](https://zenodo.org/record/24591325)
3. **Dimension-free spectral norm bound for weighted Rademacher matrices** *(Submitted, Trans. AMS)* · [10.5281/zenodo.24548153](https://zenodo.org/record/24548153) · [hal-05882481](https://hal.science/hal-05882481)
4. **Revenue optimality of the straight-jacket auction for independent uniform goods** *(Submitted, Mathematics of Operations Research)* · [10.5281/zenodo.24549555](https://zenodo.org/record/24549555) · [hal-05882488](https://hal.science/hal-05882488)
5. **Sharp deterministic cubature rates for Sobolev spaces of small mixed smoothness** *(Submitted, SIAM J. Numerical Analysis)* · [10.5281/zenodo.24557248](https://zenodo.org/record/24557248) · [hal-05882946](https://hal.science/hal-05882946)
6. **An exact recurrence for extremal binary deletion-ball intersections** — *J. Combinatorial Theory, Series A* · [10.5281/zenodo.24591331](https://zenodo.org/record/24591331)
7. **Sharp list sizes for random linear codes under list recovery from errors** — *IEEE Trans. Information Theory* · [10.5281/zenodo.24591337](https://zenodo.org/record/24591337)
8. **Sharp spectral-spread bounds for changes in Ritz values** — *SIAM J. Matrix Analysis and Applications* · [10.5281/zenodo.24591352](https://zenodo.org/record/24591352)

### L2 Specialist & L1 Preprints (13 Papers)
See [`CATALOG.md`](CATALOG.md) for all 9 L2 and 4 L1 Zenodo preprints (including 8 additional journal submissions across *BIT Numerical Mathematics*, *European J. Combinatorics*, *Electronic J. Combinatorics*, *Proceedings of the AMS*, *J. Theoretical Probability*, *Linear Algebra and its Applications*, *Operations Research Letters*, and *Discrete Mathematics*).

---

## Repository Contents

- `docs/` — GitHub Pages static site (Editorial Monograph UI, interactive 5-gate explorer, SVG throughput charts, live unit-cost calculator, searchable 21-paper Zenodo ledger) + machine-readable `docs/data.json`
- [`ARCHITECTURE.md`](ARCHITECTURE.md) — Detailed state machine, evidence contracts, and dual-track orchestration rules
- [`CATALOG.md`](CATALOG.md) — Complete annotated Zenodo corpus with DOIs, HAL links, and per-paper compute metrics
- [`LICENSE`](LICENSE) — MIT License

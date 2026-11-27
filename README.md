<div align="center">

# AutoResearch 2.0

**Evidence-Gated Autonomous Mathematical Research**

[Live Site (EN / 中文)](https://nonoking123456.github.io/autoresearch-math/) &nbsp;·&nbsp; **English** | [简体中文](README.zh-CN.md) &nbsp;·&nbsp; [Tier Ladder](VENUE_TIERS.md) &nbsp;·&nbsp; [Architecture](ARCHITECTURE.md) &nbsp;·&nbsp; [Catalog (21)](CATALOG.md)

Yiheng Fang · New York University · [ORCID 0009-0002-0607-1355](https://orcid.org/0009-0002-0607-1355)

</div>

<details>
<summary><strong>简体中文（点击原地展开，无需跳转）</strong></summary>

<br>

**AutoResearch 2.0** 是一套确定性的**五关状态机编排系统**，将公开数学问题从文献查重推进至独立代码验算、双模型冷红队审查、真实期刊基准校准、LaTeX 成稿、稿后严审闭环与 Zenodo 预印本归档。每一关均凭落盘证据放行，不采信模型口头自评。

### 核心实测数据（2026-11-19 — 2026-11-27）
* **立项与成稿**：累计立项 **97** 篇（冲击档 60 / 标准档 37）→ 已完成全套成稿 **67** 篇 → 已发布 Zenodo 预印本 **21** 篇（**8 L3 · 9 L2 · 4 L1**，永久 DOI）→ 已投 **11 本互不撞车期刊**（另 7 篇同步 HAL）。
* **吞吐与缓存**：实测 **1,998** 次 Worker 调用（成功率 **99.3%**，累计 **368.3 核时**，最高 **16 路并发**，单日峰值 **876 次**）；62.7 亿输入 Token 中前缀缓存命中率 **95.7%**。
* **单篇等价成本**（按 \$2.50 / \$0.25 / \$15.00 每百万 Token 测算）：
  * **标准档（L1–L2，n=13）**：中位 **6 次调用 · 43.1 分钟 · \$4.80**（无缓存等价 \$24.95）
  * **冲击档（L3 顶刊，n=8）**：中位 **14 次调用 · 135.4 分钟 · \$14.90** / 均值 **\$22.58**（无缓存等价 \$74.47 / \$134.01）

### L0–L5 等级定位与主流学术指标对照（详见 [`VENUE_TIERS.md`](VENUE_TIERS.md)）

| 等级 | 定位 | 代表期刊（冻结表） | 主流学术指标大致对应 | OpenAlex 2年均引 | 本库已发 |
|---|---|---|---|---:|---:|
| **L5** | 全数学最顶尖 | *Annals of Math.*, *Acta Math.*, *JAMS*, *Inventiones*, *IHÉS* | 数学四大/五大 · JCR Q1(前1%) · 中科院 1 区 Top | 7.9 – 15.4 | 0 |
| **L4** | 顶尖综合/专业顶刊 | *Duke*, *CPAM*, *JEMS*, *GAFA*, *JCTB*, *Ann. Probab.*, *J. ACM* | 数学一流 · JCR Q1(前3–5%) · 中科院 1 区 Top · CCF-A | 3.0 – 7.6 | 0 |
| **L3** | **强综合/学科旗舰** *（冲击档）* | *Adv. Math.*, *Trans. AMS*, *JCTA*, *SINUM*, *SIMAX*, *MOR*, *IEEE TIT*, *DCG* | 强 Q1 / 学科旗舰 · 中科院 1–2 区 Top · CCF-A · UTD24 | 1.7 – 6.0 | **8** *(3已投)* |
| **L2** | **主流受尊重专刊** *（标准档）* | *PAMS*, *BIT*, *Eur. J. Combin.*, *E-JC*, *JTP*, *LAA*, *ORL*, *DCC* | 扎实 SCI 专刊 · JCR Q1–Q2 · 中科院 2–3 区 · CCF-B | 1.0 – 3.4 | **9** *(7已投)* |
| **L1** | 正规宽口专刊/短文 | *Discrete Math.*, *SPL*, *JMAA*, *TCS*, *JCAM*, *AML* | 正规 SCI/SCIE · JCR Q2–Q3 · 中科院 3–4 区 · CCF-B/C | 0.6 – 3.0 | **4** *(1已投)* |
| **L0** | 其他正规同行评审刊 | 表外非掠夺性期刊（严禁掠夺性刊物） | SCIE / ESCI / Scopus / MathSciNet 底线 | 视方向 | 0 |

### L3 旗舰档 Zenodo 预印本（8 篇，全部 21 篇见 [`CATALOG.md`](CATALOG.md)）
1. *Advances in Mathematics* — [Largest hyperplane sections of a regular simplex at a prescribed distance from its centroid](https://zenodo.org/record/24591315)
2. *Transactions of the AMS* — [Determining convex bodies from directly congruent planar shadows](https://zenodo.org/record/24591325)
3. *Transactions of the AMS* *(已投)* — [Dimension-free spectral norm bound for weighted Rademacher matrices](https://zenodo.org/record/24548153)
4. *Mathematics of Operations Research* *(已投)* — [Revenue optimality of the straight-jacket auction for independent uniform goods](https://zenodo.org/record/24549555)
5. *SIAM J. Numerical Analysis* *(已投)* — [Sharp deterministic cubature rates for Sobolev spaces of small mixed smoothness](https://zenodo.org/record/24557248)
6. *J. Combinatorial Theory, Series A* — [An exact recurrence for extremal binary deletion-ball intersections](https://zenodo.org/record/24591331)
7. *IEEE Trans. Information Theory* — [Sharp list sizes for random linear codes under list recovery from errors](https://zenodo.org/record/24591337)
8. *SIAM J. Matrix Analysis and Applications* — [Sharp spectral-spread bounds for changes in Ritz values](https://zenodo.org/record/24591352)

完整独立中文文档见 [`README.zh-CN.md`](README.zh-CN.md)，交互式单篇成本计算器与全集检索见 [GitHub Pages 官网](https://nonoking123456.github.io/autoresearch-math/)。

</details>

---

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

## 2. Journal Tier Ladder (L0–L5) & Standard Academic Metrics

To prevent LLM venue inflation, all projects are calibrated against a **frozen L0–L5 ladder** of 100+ peer-reviewed mathematics journals across 12 fields (see [`VENUE_TIERS.md`](VENUE_TIERS.md) for the full methodology). Each paper's reported `Lx` is strictly the fixed tier of its Gate-3 calibrated primary journal (anchored to >=5 real 2024–2026 Crossref papers).

| Tier | Definition | Representative Journals | Approximate Academic Benchmark Mapping | OpenAlex 2yr-Citedness | Corpus Count |
|---|---|---|---|---:|---:|
| **L5** | Apex of mathematics (field-defining breakthroughs) | *Annals of Math.*, *Acta Math.*, *JAMS*, *Inventiones*, *IHÉS* | **Math Top 4/5** · JCR Q1 (Top ~1%) · CAS 1区 Top · MathSciNet MCQ Top 1% | 7.9 – 15.4 | 0 |
| **L4** | Top general & apex subfield flagships | *Duke Math. J.*, *CPAM*, *JEMS*, *GAFA*, *JCTB*, *Ann. Probab.*, *PTRF*, *J. ACM* | **Math Tier-1** · JCR Q1 (Top ~3–5%) · CAS 1区 Top · CCF-A (*J. ACM*) | 3.0 – 7.6 | 0 |
| **L3** | Strong general & premier subfield flagships *(High Track target)* | *Adv. Math.*, *Trans. AMS*, *Math. Ann.*, *JCTA*, *Combinatorica*, *SINUM*, *SIMAX*, *Math. Comp.*, *MOR*, *Math. Program.*, *IEEE TIT*, *SICOMP*, *DCG*, *GEB* | **Strong Q1 / Subfield Flagship** · JCR Q1 (Top ~5–15%) · CAS 1区–2区 Top · CCF-A (*IEEE TIT*, *SICOMP*) · UTD24 (*OR*) | 1.7 – 6.0 | **8** *(3 submitted)* |
| **L2** | Mainstream respected specialist journals *(Standard Track core)* | *PAMS*, *BIT Numer. Math.*, *Eur. J. Combin.*, *E-JC*, *J. Theor. Probab.*, *LAA*, *ORL*, *SIDMA*, *Algorithmica*, *DCC*, *BLMS* | **Solid SCI Specialist** · JCR Q1–Q2 (occasional Q3 in low-citation pure math) · CAS 2区–3区 · CCF-B (*JCSS*, *I&C*, *Algorithmica*) | 1.0 – 3.4 | **9** *(7 submitted)* |
| **L1** | Reputable broad-scope & short-note journals | *Discrete Math.*, *Stat. Probab. Lett.*, *JMAA*, *TCS*, *JCAM*, *Appl. Math. Lett.*, *Arch. Math.* | **Reputable SCI/SCIE** · JCR Q2–Q3 (Q1 in applied niches like *JCAM*/*AML*) · CAS 3区–4区 · CCF-B/C (*TCS*, *IPL*) | 0.6 – 3.0 | **4** *(1 submitted)* |
| **L0** | Baseline legitimate peer-reviewed journals | Unlisted non-predatory peer-reviewed journals (predatory venues banned) | SCIE / ESCI / Scopus / MathSciNet baseline | varies | 0 |

*Note on raw Impact Factor in mathematics:* Pure math venues have long citation half-lives (10–30 years) and concise bibliographies; **L3** flagships such as *Transactions of the AMS* (`2.49`, `h=296`) and *JCTA* (`2.34`) have lower 2-year citedness than **L1** applied venues such as *JCAM* (`2.95`), which is why community standing and paper-to-paper benchmarking take precedence over raw IF.

---

## 3. Five-Gate Pipeline & Dual-Track Architecture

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

## 4. Throughput & Per-Paper Unit Economics

Measured directly from the **21 published Zenodo papers** (13 Standard Track L1–L2, 8 High Track L3). Reference API-equivalent USD figures below use **$2.50 / 1M uncached input, $0.25 / 1M cached input, $15.00 / 1M output** (interactive rate calculator available on the [GitHub Pages site](https://nonoking123456.github.io/autoresearch-math/#economics)):

| Cohort | Runs | Worker Time | Uncached In | Cached In | Output | Est. Cost (Cached) | No-Cache Equiv. |
|---|---:|---:|---:|---:|---:|---:|---:|
| **Standard Track (L1–L2, n=13) · Median** | 6 | 43.1 min | 561K | 8.95M | 78K | **$4.80** | $24.95 |
| **Standard Track (L1–L2, n=13) · Mean** | 5.7 | 49.3 min | 598K | 9.56M | 94K | **$5.30** | $26.82 |
| **High Track (L3 Flagship, n=8) · Median** | 14 | 135.4 min | 1.75M | 26.48M | 260K | **$14.90** | $74.47 |
| **High Track (L3 Flagship, n=8) · Mean** | 16.5 | 186.4 min | 2.06M | 49.53M | 336K | **$22.58** | $134.01 |

**Why unit costs stay low:** Long-context multi-turn proving, verification, and drafting sessions achieve a **95.7% prompt cache hit rate** (`6.01B` cached vs. `267M` uncached input tokens), reducing effective per-paper API cost by **5×–6×**.

---

## 5. Published Zenodo Preprint Corpus (21 Papers)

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

- `docs/` — GitHub Pages static site (Editorial Monograph UI, interactive 5-gate explorer, SVG throughput charts, live unit-cost calculator, L0–L5 benchmark ladder, searchable 21-paper Zenodo ledger) + machine-readable `docs/data.json`
- [`README.zh-CN.md`](README.zh-CN.md) — Simplified Chinese README
- [`VENUE_TIERS.md`](VENUE_TIERS.md) — Frozen L0–L5 journal tier ladder and mapping to JCR / CAS / CCF / MathSciNet / OpenAlex
- [`ARCHITECTURE.md`](ARCHITECTURE.md) — Detailed state machine, evidence contracts, and dual-track orchestration rules
- [`CATALOG.md`](CATALOG.md) — Complete annotated Zenodo corpus with DOIs, HAL links, and per-paper compute metrics
- [`LICENSE`](LICENSE) — MIT License

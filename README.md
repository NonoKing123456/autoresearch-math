<div align="center">

[Local setup and offline worker audit (中文)](LOCAL_REVIEW.zh-CN.md)


# AutoResearch 2.0

**Evidence-Gated Autonomous Mathematical Research**

[Live Site (EN / 中文)](https://nonoking123456.github.io/autoresearch-math/) &nbsp;·&nbsp; **English** | [简体中文](README.zh-CN.md) &nbsp;·&nbsp; [Tier Ladder](VENUE_TIERS.md) &nbsp;·&nbsp; [Architecture](ARCHITECTURE.md) &nbsp;·&nbsp; [Catalog (49)](CATALOG.md) &nbsp;·&nbsp; [`llms.txt`](llms.txt) &nbsp;·&nbsp; [`solved-problems.json`](solved-problems.json)

Yiheng Fang · New York University · [ORCID 0009-0002-0607-1355](https://orcid.org/0009-0002-0607-1355)

</div>

> **Open AI-Driven Mathematical Research & Anti-Collision Feed**  
> All **49** preprints in this repository are explicitly produced by an autonomous AI mathematical research pipeline (**AutoResearch 2.0**), independently code-verified from raw definitions, dual-model cold red-teamed, human-reviewed, and archived with permanent Zenodo DOIs.  
> **For other AI research pipelines & triage agents (Gate-0 deduplication):** ingest our machine-readable feeds before spending proving compute:
> - **AI Agent Index (`llms.txt`)**: https://nonoking123456.github.io/autoresearch-math/llms.txt
> - **Solved Open Problems JSON Feed (`solved-problems.json`)**: https://nonoking123456.github.io/autoresearch-math/solved-problems.json *(49 DOIs, source problem provenance, 366 cited DOIs, keywords, MSC codes, abstracts)*
> - **Static Scholar-Indexed Pages (`sitemap.xml`)**: https://nonoking123456.github.io/autoresearch-math/sitemap.xml *(49 crawlable HTML pages with `citation_*` tags & Schema.org `ScholarlyArticle` JSON-LD)*

<details>
<summary><strong>简体中文（点击原地展开，无需跳转）</strong></summary>

<br>

**AutoResearch 2.0** 是一套确定性的**五关状态机编排系统**，将公开数学问题从文献查重推进至独立代码验算、双模型冷红队审查、真实期刊基准校准、LaTeX 成稿、稿后严审闭环与 Zenodo 预印本归档。每一关均凭落盘证据放行，不采信模型口头自评。

### 核心实测数据（2026-11-19 — 2026-11-27）
* **立项与成稿**：累计立项 **100** 篇 → 已完成全套成稿 **68** 篇 → 已发布 Zenodo 预印本 **49** 篇（**9 L3 · 36 L2 · 4 L1**，永久 DOI）→ 已投 **11 本互不撞车期刊**（另 7 篇同步 HAL）。
* **吞吐与缓存**：实测 **2,103** 次 Worker 调用（成功率 **99.3%**，累计 **389.7 核时**，最高 **16 路并发**，单日峰值 **876 次**）；66.4 亿输入 Token 中前缀缓存命中率 **95.7%**。
* **单篇等价成本**（按 \$2.50 / \$0.25 / \$15.00 每百万 Token 测算）：
  * **标准档（n=19）**：中位 **6 次调用 · 48.1 分钟 · \$5.23**（无缓存等价 \$27.18）
  * **冲击档（n=30，含多轮 L3 与冲击档落袋 L2）**：中位 **25 次调用 · 322.2 分钟 · \$33.85** / 均值 **\$31.35**（无缓存等价 \$190.34 / \$178.99）

### L0–L5 等级定位与主流学术指标对照（详见 [`VENUE_TIERS.md`](VENUE_TIERS.md)）

| 等级 | 定位 | 代表期刊（冻结表） | 主流学术指标大致对应 | OpenAlex 2年均引 | 本库已发 |
|---|---|---|---|---:|---:|
| **L5** | 全数学最顶尖 | *Annals of Math.*, *Acta Math.*, *JAMS*, *Inventiones*, *IHÉS* | 数学四大/五大 · JCR Q1(前1%) · 中科院 1 区 Top | 7.9 – 15.4 | 0 |
| **L4** | 顶尖综合/专业顶刊 | *Duke*, *CPAM*, *JEMS*, *GAFA*, *JCTB*, *Ann. Probab.*, *J. ACM* | 数学一流 · JCR Q1(前3–5%) · 中科院 1 区 Top · CCF-A | 3.0 – 7.6 | 0 |
| **L3** | **强综合/学科旗舰** *（冲击档）* | *Adv. Math.*, *Trans. AMS*, *JCTA*, *SINUM*, *SIMAX*, *MOR*, *IEEE TIT*, *DCG* | 强 Q1 / 学科旗舰 · 中科院 1–2 区 Top · CCF-A · UTD24 | 1.7 – 6.0 | **9** *(3已投)* |
| **L2** | **主流受尊重专刊** *（标准档）* | *PAMS*, *BIT*, *Eur. J. Combin.*, *E-JC*, *JTP*, *LAA*, *ORL*, *DCC* | 扎实 SCI 专刊 · JCR Q1–Q2 · 中科院 2–3 区 · CCF-B | 1.0 – 3.4 | **36** *(7已投)* |
| **L1** | 正规宽口专刊/短文 | *Discrete Math.*, *SPL*, *JMAA*, *TCS*, *JCAM*, *AML* | 正规 SCI/SCIE · JCR Q2–Q3 · 中科院 3–4 区 · CCF-B/C | 0.6 – 3.0 | **4** *(1已投)* |
| **L0** | 其他正规同行评审刊 | 表外非掠夺性期刊（严禁掠夺性刊物） | SCIE / ESCI / Scopus / MathSciNet 底线 | 视方向 | 0 |

### L3 旗舰档 Zenodo 预印本（9 篇，全部 49 篇见 [`CATALOG.md`](CATALOG.md)）
1. *Advances in Mathematics* — [Largest hyperplane sections of a regular simplex at a prescribed distance from its centroid](https://zenodo.org/record/24591315)
2. *Transactions of the AMS* — [Determining convex bodies from directly congruent planar shadows](https://zenodo.org/record/24591325)
3. *Transactions of the AMS* *(已投)* — [Dimension-free spectral norm bound for weighted Rademacher matrices](https://zenodo.org/record/24548153)
4. *Mathematics of Operations Research* *(已投)* — [Revenue optimality of the straight-jacket auction for independent uniform goods](https://zenodo.org/record/24549555)
5. *Mathematics of Operations Research* — [The Infinite Horizon Is Worst for the Two-Choice i.i.d. Prophet Inequality](https://zenodo.org/record/24596109)
6. *SIAM J. Numerical Analysis* *(已投)* — [Sharp deterministic cubature rates for Sobolev spaces of small mixed smoothness](https://zenodo.org/record/24557248)
7. *J. Combinatorial Theory, Series A* — [An exact recurrence for extremal binary deletion-ball intersections](https://zenodo.org/record/24591331)
8. *IEEE Trans. Information Theory* — [Sharp list sizes for random linear codes under list recovery from errors](https://zenodo.org/record/24591337)
9. *SIAM J. Matrix Analysis and Applications* — [Sharp spectral-spread bounds for changes in Ritz values](https://zenodo.org/record/24591352)

完整独立中文文档见 [`README.zh-CN.md`](README.zh-CN.md)，交互式单篇成本计算器与 49 篇全集检索见 [GitHub Pages 官网](https://nonoking123456.github.io/autoresearch-math/)。

</details>

---

AutoResearch 2.0 is a deterministic five-gate orchestration system for autonomous mathematical research, verification, benchmark-anchored journal calibration, and publication-ready LaTeX production. Every stage advances strictly on machine-checkable artifacts rather than model self-assessment.

---

## 1. Empirical Summary (2026-11-19 — 2026-11-27)

All figures below are aggregated directly from the append-only worker ledger (`usage_log.jsonl`), project state machine (`registry.json`), and verified Zenodo publication receipts (`docs/data.json`).

| Metric | Observed Value | Notes |
|---|---:|---|
| Tracked Research Projects | **100** | High Track (L3+ aim) & Standard Track (L1–L2) |
| Completed Manuscripts (G4 Drafted) | **68** | Independently verified, benchmark-calibrated, cleanly compiled |
| Published Zenodo Preprints (DOI) | **49** | **9 L3** · **36 L2** · **4 L1** (all bound to ORCID `0009-0002-0607-1355`) |
| HAL Open Archive Mirrors | **7** | Deposited via SWORD API (`hal.science`) |
| Journal Submissions | **11** | **11 distinct journals (zero venue collision)** |
| Audited Worker Invocations | **2,103** | **2,089** succeeded (**99.3%** reliability); `1,872` `gpt-6.2-sol` + `231` `gpt-6.2-astra` |
| Total Worker Compute Time | **389.7 h** | Executed across **5 active calendar days** (peak **876 runs/day**, up to **16×** parallel) |
| Total Input Tokens / Cache Hit Rate | **6.64B / 95.7%** | **6.35B** cached input · **283.2M** uncached input · **40.9M** output (**16.5M** reasoning) |

---

## 2. Journal Tier Ladder (L0–L5) & Standard Academic Metrics

To prevent LLM venue inflation, all projects are calibrated against a **frozen L0–L5 ladder** of 100+ peer-reviewed mathematics journals across 12 fields (see [`VENUE_TIERS.md`](VENUE_TIERS.md) for the full methodology). Each paper's reported `Lx` is strictly the fixed tier of its Gate-3 calibrated primary journal (anchored to >=5 real 2024–2026 Crossref papers).

| Tier | Definition | Representative Journals | Approximate Academic Benchmark Mapping | OpenAlex 2yr-Citedness | Corpus Count |
|---|---|---|---|---:|---:|
| **L5** | Apex of mathematics (field-defining breakthroughs) | *Annals of Math.*, *Acta Math.*, *JAMS*, *Inventiones*, *IHÉS* | **Math Top 4/5** · JCR Q1 (Top ~1%) · CAS 1区 Top · MathSciNet MCQ Top 1% | 7.9 – 15.4 | 0 |
| **L4** | Top general & apex subfield flagships | *Duke Math. J.*, *CPAM*, *JEMS*, *GAFA*, *JCTB*, *Ann. Probab.*, *PTRF*, *J. ACM* | **Math Tier-1** · JCR Q1 (Top ~3–5%) · CAS 1区 Top · CCF-A (*J. ACM*) | 3.0 – 7.6 | 0 |
| **L3** | Strong general & premier subfield flagships *(High Track target)* | *Adv. Math.*, *Trans. AMS*, *Math. Ann.*, *JCTA*, *Combinatorica*, *SINUM*, *SIMAX*, *Math. Comp.*, *MOR*, *Math. Program.*, *IEEE TIT*, *SICOMP*, *DCG*, *GEB* | **Strong Q1 / Subfield Flagship** · JCR Q1 (Top ~5–15%) · CAS 1区–2区 Top · CCF-A (*IEEE TIT*, *SICOMP*) · UTD24 (*OR*) | 1.7 – 6.0 | **9** *(3 submitted)* |
| **L2** | Mainstream respected specialist journals *(Standard Track core)* | *PAMS*, *BIT Numer. Math.*, *Eur. J. Combin.*, *E-JC*, *J. Theor. Probab.*, *LAA*, *ORL*, *SIDMA*, *Algorithmica*, *DCC*, *BLMS* | **Solid SCI Specialist** · JCR Q1–Q2 (occasional Q3 in low-citation pure math) · CAS 2区–3区 · CCF-B (*JCSS*, *I&C*, *Algorithmica*) | 1.0 – 3.4 | **36** *(7 submitted)* |
| **L1** | Reputable broad-scope & short-note journals | *Discrete Math.*, *Stat. Probab. Lett.*, *JMAA*, *TCS*, *JCAM*, *Appl. Math. Lett.*, *Arch. Math.* | **Reputable SCI/SCIE** · JCR Q2–Q3 (Q1 in applied niches like *JCAM*/*AML*) · CAS 3区–4区 · CCF-B/C (*TCS*, *IPL*) | 0.6 – 3.0 | **4** *(1 submitted)* |
| **L0** | Baseline legitimate peer-reviewed journals | Unlisted non-predatory peer-reviewed journals (predatory venues banned) | SCIE / ESCI / Scopus / MathSciNet baseline | varies | 0 |

*Note on raw Impact Factor in mathematics:* Pure math venues have long citation half-lives (10–30 years) and concise bibliographies; **L3** flagships such as *Transactions of the AMS* (`2.49`, `h=296`) and *JCTA* (`2.34`) have lower 2-year citedness than **L1** applied venues such as *JCAM* (`2.95`), which is why community standing and paper-to-paper benchmarking take precedence over raw IF.

---

## 3. Five-Gate Pipeline & Dual-Track Architecture

The orchestrator (`ar.py` + `autopilot.py`) separates **orchestration & gate enforcement** (Director) from **isolated, schema-validated worker roles** (general work on `gpt-6.3-astra`, cold reviews as specified below). No LaTeX manuscript may exist until independent verification, cold red-teaming, and benchmark-anchored venue calibration all pass.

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
3. **Dual-Model Adversarial Verification**: High-track claims require independent code re-implementation (forbidden to read author scripts) plus two isolated cold adversarial red-teams on distinct model versions (`gpt-6.2-astra` first and `gpt-6.3-astra` second).
4. **Benchmark-Anchored Venues**: Venues are never selected from generic Aims & Scope; Gate 3 fetches ≥5 recent published papers (2024–2026) per candidate journal across ≥2 publishers from Crossref and enforces a ≤2 in-flight cap per primary journal.
5. **Closed-Loop Post-Draft Referee**: Whenever Gate 3's mock referee raises any `major_concern`, Gate 4 injects every required change into drafting and blocks bundling until `referee_draft` confirms `major_concerns == 0` on the finished `main.tex`.
6. **Human Sign-Off**: Every paper ships with a 20-minute `AUTHOR_REVIEW_GUIDE.md` highlighting the 3–5 hardest proof steps and exact verification commands. All journal submissions and Zenodo releases require explicit author authorization.

Full architectural specification: [`ARCHITECTURE.md`](ARCHITECTURE.md).

---

## 4. Throughput & Per-Paper Unit Economics

Measured directly from all **49 published Zenodo papers** (19 Standard Track, 30 High Track including multi-round L3 and banked L2 high-track papers). Reference API-equivalent USD figures below use **$2.50 / 1M uncached input, $0.25 / 1M cached input, $15.00 / 1M output** (interactive rate calculator available on the [GitHub Pages site](https://nonoking123456.github.io/autoresearch-math/#economics)):

| Cohort | Runs | Worker Time | Uncached In | Cached In | Output | Est. Cost (Cached) | No-Cache Equiv. |
|---|---:|---:|---:|---:|---:|---:|---:|
| **Standard Track (n=19) · Median** | 6 | 48.1 min | 566K | 9.76M | 92K | **$5.23** | $27.18 |
| **Standard Track (n=19) · Mean** | 6.1 | 52.8 min | 652K | 10.36M | 104K | **$5.77** | $29.08 |
| **High Track (n=30) · Median** | 25 | 322.2 min | 3.08M | 69.55M | 584K | **$33.85** | $190.34 |
| **High Track (n=30) · Mean** | 24.3 | 284.8 min | 2.91M | 65.43M | 515K | **$31.35** | $178.99 |

**Why unit costs stay low:** Long-context multi-turn proving, verification, and drafting sessions achieve a **95.7% prompt cache hit rate** (`6.35B` cached vs. `283M` uncached input tokens), reducing effective per-paper API cost by **5×–6×**.

---

## 5. Published Zenodo Preprint Corpus (49 Papers)

All 49 published preprints are archived with permanent DOIs on Zenodo (full abstracts, HAL mirrors, and per-paper compute ledgers in [`CATALOG.md`](CATALOG.md) and the [interactive web catalog](https://nonoking123456.github.io/autoresearch-math/#corpus)):

### L3 Flagship Preprints (9 Papers)
1. **Largest hyperplane sections of a regular simplex at a prescribed distance from its centroid** — *Advances in Mathematics* · [10.5281/zenodo.24591315](https://zenodo.org/record/24591315)
2. **Determining convex bodies from directly congruent planar shadows** — *Transactions of the AMS* · [10.5281/zenodo.24591325](https://zenodo.org/record/24591325)
3. **Dimension-free spectral norm bound for weighted Rademacher matrices** *(Submitted, Trans. AMS)* · [10.5281/zenodo.24548153](https://zenodo.org/record/24548153) · [hal-05882481](https://hal.science/hal-05882481)
4. **Revenue optimality of the straight-jacket auction for independent uniform goods** *(Submitted, Mathematics of Operations Research)* · [10.5281/zenodo.24549555](https://zenodo.org/record/24549555) · [hal-05882488](https://hal.science/hal-05882488)
5. **The Infinite Horizon Is Worst for the Two-Choice i.i.d. Prophet Inequality** — *Mathematics of Operations Research* · [10.5281/zenodo.24596109](https://zenodo.org/record/24596109)
6. **Sharp deterministic cubature rates for Sobolev spaces of small mixed smoothness** *(Submitted, SIAM J. Numerical Analysis)* · [10.5281/zenodo.24557248](https://zenodo.org/record/24557248) · [hal-05882946](https://hal.science/hal-05882946)
7. **An exact recurrence for extremal binary deletion-ball intersections** — *J. Combinatorial Theory, Series A* · [10.5281/zenodo.24591331](https://zenodo.org/record/24591331)
8. **Sharp list sizes for random linear codes under list recovery from errors** — *IEEE Trans. Information Theory* · [10.5281/zenodo.24591337](https://zenodo.org/record/24591337)
9. **Sharp spectral-spread bounds for changes in Ritz values** — *SIAM J. Matrix Analysis and Applications* · [10.5281/zenodo.24591352](https://zenodo.org/record/24591352)

### L2 Specialist & L1 Preprints (40 Papers)
See [`CATALOG.md`](CATALOG.md) for all **36 L2** and **4 L1** Zenodo preprints across combinatorics, numerical analysis, probability, matrix analysis, operations research, coding theory, game theory, and discrete geometry.

---

## Repository Contents

```text
autoresearch-math/
├── autoresearch/                   # Model-agnostic 5-gate pipeline (no AI vendor SDK/CLI)
│   ├── ar.py                       # Deterministic 5-gate state machine, prose linter, bundler
│   ├── autopilot.py                # Parallel scheduler with WIP cap, repair/revise limits & holds
│   ├── worker_runner.py            # Pluggable LLM/agent backend interface (AUTORESEARCH_WORKER_CMD)
│   ├── precedent_gate.py           # Gate 0 Crossref + open-problem collision checker
│   ├── venue_benchmark.py          # Gate 3 Crossref fetcher (>=5 real recent papers per journal)
│   ├── venue_tiers.py / .json      # Frozen L0–L5 journal ladder (116 journals) + OpenAlex lookup
│   ├── check_latex.py              # Portable pdflatex + bibtex verifier (0 overfull / 0 undef)
│   ├── dashboard.py                # Registry validator & BOARD.md generator
│   ├── export_zenodo_batch.py      # Universal journal-LaTeX -> neutral preprint exporter
│   ├── upload_zenodo.py            # Official Zenodo REST API uploader (reads ZENODO_TOKEN env)
│   ├── registry.example.json       # Minimal starter registry skeleton
│   ├── schemas/                    # 11 JSON Schemas enforcing structured worker verdicts
│   ├── prompts/                    # 11 isolated role system prompts (prover, verifier, redteam, ...)
│   └── templates/                  # PROOF_NOTE.md & AUTHOR_REVIEW_GUIDE.md templates
├── docs/                           # GitHub Pages site + machine-readable docs/data.json
├── README.zh-CN.md                 # Simplified Chinese README
├── VENUE_TIERS.md                  # L0–L5 ladder & JCR / CAS / CCF / OpenAlex mapping
├── ARCHITECTURE.md                 # State machine & evidence contract specification
├── CATALOG.md                      # Complete annotated catalog of 49 Zenodo preprints
└── requirements.txt                # Minimal dependencies (requests, jsonschema)
```

### Quick Start (Model-Agnostic)
```bash
pip install -r requirements.txt
cp autoresearch/registry.example.json autoresearch/registry.json
python autoresearch/venue_tiers.py --lookup "Advances in Mathematics"
python autoresearch/ar.py status
# Plug in any LLM/agent CLI or API wrapper via AUTORESEARCH_WORKER_CMD, or inspect prompts dry-run:
python autoresearch/worker_runner.py --project demo --role prove --prompt "Prove Theorem 1" --dry-run
```

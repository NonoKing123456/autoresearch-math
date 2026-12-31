<div align="center">

# AutoResearch

**Evidence-Gated Autonomous Mathematical Research**

[Live Site (EN / 中文)](https://nonoking123456.github.io/autoresearch-math/) &nbsp;·&nbsp; **English** | [简体中文](README.zh-CN.md) &nbsp;·&nbsp; [Tier Ladder](VENUE_TIERS.md) &nbsp;·&nbsp; [Architecture](ARCHITECTURE.md) &nbsp;·&nbsp; [Catalog (228)](CATALOG.md) &nbsp;·&nbsp; [`llms.txt`](llms.txt) &nbsp;·&nbsp; [`solved-problems.json`](solved-problems.json)

Yiheng Fang · New York University · [ORCID 0009-0002-0607-1355](https://orcid.org/0009-0002-0607-1355)

</div>

> **Open AI-Driven Mathematical Research, Public Audit Dossiers & Anti-Collision Feed**  
> All **228** unique preprints (**22 L4 · 70 L3 · 106 L2 · 30 L1**) in this repository are produced by an autonomous, evidence-gated mathematical research pipeline (**AutoResearch 2.0 + AutoResearch-Slim + Top-Tier Sprint**), independently code-verified from raw definitions, audited by isolated dual-model cold red-teams (**360 `REVISE` bounces across 172 initial proofs · 18 permanently killed · 48 post-draft major revisions**), and archived with **228/228 permanent Zenodo DOIs**, **48 Hexagon preprints**, plus **228 public verification dossiers & 641 runnable scripts** (`dossiers/`).  
> **For other AI research pipelines & triage agents (Gate-0 deduplication):**
> - **AI Agent Index (`llms.txt`)**: https://nonoking123456.github.io/autoresearch-math/llms.txt
> - **Solved Open Problems JSON Feed (`solved-problems.json`)**: https://nonoking123456.github.io/autoresearch-math/solved-problems.json *(228 entries, DOIs, keywords, verification dossiers, abstracts)*
> - **Static Scholar-Indexed Pages (`sitemap.xml`)**: https://nonoking123456.github.io/autoresearch-math/sitemap.xml *(228 crawlable HTML pages with `citation_*` tags & Schema.org `ScholarlyArticle` JSON-LD)*

---

## Flagship Breakthroughs (L4 & Top-Tier Sprint)

<!-- FLAGSHIP_EN_START -->
| Tier | Breakthrough Paper & Headline Result | Target Venue | Zenodo DOI | Audit Dossier |
|:---:|---|---|---|---|
| **L4 · Top-Tier** | [**The Harary–Kainen–Schwenk conjecture on the crossing number of toroidal grids**](https://nonoking123456.github.io/autoresearch-math/papers/harary-kainen-schwenk-toroidal-grid-crossing.html)<br>Proves cr(C_m × C_n) = (m−2)n for all 3 ≤ m ≤ n (1973 HKS conjecture) | *Advances in Mathematics* | [10.5281/zenodo.25822146](https://zenodo.org/record/25822146) | [Dossier (1 script)](dossiers/harary-kainen-schwenk-toroidal-grid-crossing/VERIFICATION_DOSSIER.md) |
| **L4 · Top-Tier** | [**The optimal homogeneous Wielandt injectivity exponent $D^2-D+1$ and its extremizers**](https://nonoking123456.github.io/autoresearch-math/papers/wielandt-homogeneous-injectivity-extremum.html)<br>Proves optimal homogeneous Wielandt injectivity exponent D²−D+1 & extremizers | *Advances in Mathematics* | [10.5281/zenodo.25822406](https://zenodo.org/record/25822406) | [Dossier (4 scripts)](dossiers/wielandt-homogeneous-injectivity-extremum/VERIFICATION_DOSSIER.md) |
| **L4 · Top-Tier** | [**Critical percolation on tori in dimensions $d>6$ and the multiplicative coalescent scaling limit**](https://nonoking123456.github.io/autoresearch-math/papers/torus-nearest-neighbor-coalescent-above-six.html)<br>High-dimensional torus critical percolation (d > 6) & multiplicative coalescent scaling limit | *Probability Theory and Related Fields* | [10.5281/zenodo.25828182](https://zenodo.org/record/25828182) | [Dossier (6 scripts)](dossiers/torus-nearest-neighbor-coalescent-above-six/VERIFICATION_DOSSIER.md) |
| **L4** | [**The sharp asymptotic constant in the planar Saint-Venant inequality**](https://nonoking123456.github.io/autoresearch-math/papers/saint-venant-sharp-planar-asymptotics.html)<br>Sharp planar Saint-Venant constant π²/(4π+8 log 2−π²) near the disk | *Communications on Pure and Applied Mathematics* | [10.5281/zenodo.25823575](https://zenodo.org/record/25823575) | [Dossier (2 scripts)](dossiers/saint-venant-sharp-planar-asymptotics/VERIFICATION_DOSSIER.md) |
| **L4** | [**Polynomial decay of the length-averaged critical bridge mass on the cubic lattice**](https://nonoking123456.github.io/autoresearch-math/papers/paper-cubic-saw-power-saving-dda6678ea5cc.html)<br>Polynomial decay O(N^{−κ}) of length-averaged critical 3D SAW bridge mass | *Probability Theory and Related Fields* | [10.5281/zenodo.25823316](https://zenodo.org/record/25823316) | [Dossier (3 scripts)](dossiers/paper-cubic-saw-power-saving-dda6678ea5cc/VERIFICATION_DOSSIER.md) |
| **L3 · Audit B: L4** | [**Two-tree shortfall and the Matthews–Sumner conjecture on Hamiltonicity of 4-connected claw-free graphs**](https://nonoking123456.github.io/autoresearch-math/papers/matthews-sumner-claw-free-hamiltonicity.html)<br>Establishes Catlin's Conjecture 4 (unique shortfall-3 reduced graph is Petersen; 153,090 cases) | *Journal of Combinatorial Theory, Series B* | [10.5281/zenodo.25822437](https://zenodo.org/record/25822437) | [Dossier (8 scripts)](dossiers/matthews-sumner-claw-free-hamiltonicity/VERIFICATION_DOSSIER.md) |
| **L3 · Audit B: L4** | [**Sharp Schatten-Norm Hlawka Inequalities and Extremal Defect Characterization**](https://nonoking123456.github.io/autoresearch-math/papers/schatten-hlawka-sharp-defects.html)<br>Sharp large-p Schatten-norm Hlawka constant for two-column matrices & extremizers | *Journal of Functional Analysis* | [10.5281/zenodo.25822736](https://zenodo.org/record/25822736) | [Dossier (9 scripts)](dossiers/schatten-hlawka-sharp-defects/VERIFICATION_DOSSIER.md) |
| **L3 · Audit B: L4** | [**Stationary planar Poisson matching: Surviving displacement laws, escape under local optimality and the cost of near-full coverage**](https://nonoking123456.github.io/autoresearch-math/papers/peres-stationary-planar-poisson-matching.html)<br>Surviving displacement laws & escape for stationary noncrossing planar Poisson matchings | *Annals of Applied Probability* | [10.5281/zenodo.25822632](https://zenodo.org/record/25822632) | [Dossier (6 scripts)](dossiers/peres-stationary-planar-poisson-matching/VERIFICATION_DOSSIER.md) |
| **L4** | [**The cutoff profile from alternating spins on the Ising cycle**](https://nonoking123456.github.io/autoresearch-math/papers/alternating-ising-cutoff-profile.html)<br>Exact cutoff profile for heat-bath Glauber dynamics on even Ising cycle from alternating spins | *Annals of Probability* | [10.5281/zenodo.25780572](https://zenodo.org/record/25780572) | [Dossier (2 scripts)](dossiers/alternating-ising-cutoff-profile/VERIFICATION_DOSSIER.md) |
| **L4** | [**Exact first returns and excursions of the elephant random walk in the critical window**](https://nonoking123456.github.io/autoresearch-math/papers/elephant-walk-critical-excursion-window.html)<br>Exact first-return & excursion asymptotics of the elephant random walk in the critical window | *Annals of Probability* | [10.5281/zenodo.25822853](https://zenodo.org/record/25822853) | [Dossier (3 scripts)](dossiers/elephant-walk-critical-excursion-window/VERIFICATION_DOSSIER.md) |
| **L4** | [**Sharp spatial covariance of long parking times on the line**](https://nonoking123456.github.io/autoresearch-math/papers/subcritical-parking-survival-covariance.html)<br>Sharp t^{1/3} spatial covariance asymptotics for synchronous parking on the line | *Probability Theory and Related Fields* | [10.5281/zenodo.25823897](https://zenodo.org/record/25823897) | [Dossier (3 scripts)](dossiers/subcritical-parking-survival-covariance/VERIFICATION_DOSSIER.md) |
| **L4** | [**The inducibility of the five-leaf tree $A_5$**](https://nonoking123456.github.io/autoresearch-math/papers/five-leaf-inducibility-infinite-spine.html)<br>Exact inducibility of the five-leaf binary tree A_5 & unique extremal infinite spine | *Journal of Combinatorial Theory, Series B* | [10.5281/zenodo.25823131](https://zenodo.org/record/25823131) | [Dossier (3 scripts)](dossiers/five-leaf-inducibility-infinite-spine/VERIFICATION_DOSSIER.md) |
<!-- FLAGSHIP_EN_END -->

<details>
<summary><strong>简体中文（点击原地展开，无需跳转）</strong></summary>

<br>

**AutoResearch** 是一套确定性的**五关证据门控编排系统**（含 2.0 状态机、Slim 精简高并发线与 Top-Tier 高刊冲刺线），将公开数学问题从文献查重推进至独立代码验算、双模型冷审、真实期刊基准校准、LaTeX 成稿、稿后终审与 Zenodo 预印本归档。每一关均凭落盘证据放行，不采信模型口头自评。

### 全站累计实测数据（2026-11-19 — 2026-12-31）
* **立项、对抗打回与成稿**：累计立项 **293** 题 → 推理端主动诚实收窄 **18** 题 → 第二关独立冷审累计给出 **360 次 `REVISE` 打回**（波及 **172** 篇初稿返工修补）并彻底淘汰 **18** 篇 → 稿后盲审拦截 **48** 次大修 → 全套门控成稿 **246** 篇 → 现公开去重预印本 **228** 篇（**22 L4 · 70 L3 · 106 L2 · 30 L1**，**228/228** 在线 Zenodo DOI、**48** 篇同步 Hexagon、附 **228 份公开审验档案与 641 份可运行代码**），其中 **11** 篇已投互不撞车期刊（另 7 篇同步 HAL）。
* **吞吐与并发**：累计 **8 个活跃日**，实测 **4,491** 次 Worker 调用（成功率 **95.1%**，累计 **624.2 机时**，最高 **30 路并发**，单日峰值 **1,447 次调用**）；Token 计量批次前缀缓存命中率 **95.7%**。
* **单篇等价成本**（按 \$2.50 / \$0.25 / \$15.00 每百万 Token 测算）：
  * **标准档（n=19）**：中位 **6 次调用 · 48.1 分钟 · \$5.23**（无缓存等价 \$27.18）
  * **冲击档（n=30，含多轮 L3 与冲击档落袋 L2）**：中位 **25 次调用 · 322.2 分钟 · \$33.85** / 均值 **\$31.35**（无缓存等价 \$190.34 / \$178.99）

### L0–L5 等级定位与主流学术指标对照（详见 [`VENUE_TIERS.md`](VENUE_TIERS.md)）

| 等级 | 定位 | 代表期刊（冻结表） | 主流学术指标大致对应 | OpenAlex 2年均引 | 本库已发 |
|---|---|---|---|---:|---:|
| **L5** | 全数学最顶尖 | *Annals of Math.*, *Acta Math.*, *JAMS*, *Inventiones*, *IHÉS* | 数学四大/五大 · JCR Q1(前1%) · 中科院 1 区 Top | 7.9 – 15.4 | 0 |
| **L4** | 顶尖综合/专业顶刊 | *Duke*, *CPAM*, *JEMS*, *GAFA*, *JCTB*, *Ann. Probab.*, *J. ACM* | 数学一流 · JCR Q1(前3–5%) · 中科院 1 区 Top · CCF-A | 3.0 – 7.6 | **22** |
| **L3** | **强综合/学科旗舰** *（冲击档）* | *Adv. Math.*, *Trans. AMS*, *JCTA*, *SINUM*, *SIMAX*, *MOR*, *IEEE TIT*, *DCG* | 强 Q1 / 学科旗舰 · 中科院 1–2 区 Top · CCF-A · UTD24 | 1.7 – 6.0 | **70** *(3已投)* |
| **L2** | **主流受尊重专刊** *（标准档）* | *PAMS*, *BIT*, *Eur. J. Combin.*, *E-JC*, *JTP*, *LAA*, *ORL*, *DCC* | 扎实 SCI 专刊 · JCR Q1–Q2 · 中科院 2–3 区 · CCF-B | 1.0 – 3.4 | **106** *(7已投)* |
| **L1** | 正规宽口专刊/短文 | *Discrete Math.*, *SPL*, *JMAA*, *TCS*, *JCAM*, *AML* | 正规 SCI/SCIE · JCR Q2–Q3 · 中科院 3–4 区 · CCF-B/C | 0.6 – 3.0 | **30** *(1已投)* |
| **L0** | 其他正规同行评审刊 | 表外非掠夺性期刊（严禁掠夺性刊物） | SCIE / ESCI / Scopus / MathSciNet 底线 | 视方向 | 0 |

### 第一批 L3 代表作（9 篇，全部 228 篇见 [`CATALOG.md`](CATALOG.md)）
1. *Advances in Mathematics* — [Largest hyperplane sections of a regular simplex at a prescribed distance from its centroid](https://zenodo.org/record/24591315)
2. *Transactions of the AMS* — [Determining convex bodies from directly congruent planar shadows](https://zenodo.org/record/24591325)
3. *Transactions of the AMS* *(已投)* — [Dimension-free spectral norm bound for weighted Rademacher matrices](https://zenodo.org/record/24548153)
4. *Mathematics of Operations Research* *(已投)* — [Revenue optimality of the straight-jacket auction for independent uniform goods](https://zenodo.org/record/24549555)
5. *Mathematics of Operations Research* — [The Infinite Horizon Is Worst for the Two-Choice i.i.d. Prophet Inequality](https://zenodo.org/record/24596109)
6. *SIAM J. Numerical Analysis* *(已投)* — [Sharp deterministic cubature rates for Sobolev spaces of small mixed smoothness](https://zenodo.org/record/24557248)
7. *J. Combinatorial Theory, Series A* — [An exact recurrence for extremal binary deletion-ball intersections](https://zenodo.org/record/24591331)
8. *IEEE Trans. Information Theory* — [Sharp list sizes for random linear codes under list recovery from errors](https://zenodo.org/record/24591337)
9. *SIAM J. Matrix Analysis and Applications* — [Sharp spectral-spread bounds for changes in Ritz values](https://zenodo.org/record/24591352)

完整独立中文文档见 [`README.zh-CN.md`](README.zh-CN.md)，228 篇全集检索与公开审验档案见 [GitHub Pages 官网](https://nonoking123456.github.io/autoresearch-math/)。

</details>

---

AutoResearch is a deterministic evidence-gated orchestration system (combining the 5-gate state machine, high-throughput AutoResearch-Slim, and 3-specialist parallel Top-Tier Sprint) for autonomous mathematical research, independent code verification, benchmark-anchored journal calibration, and publication-ready LaTeX production. Every stage advances strictly on machine-checkable artifacts rather than model self-assessment.

---

## 1. Cumulative Empirical Summary (2026-11-19 — 2026-12-31)

All figures below are aggregated directly from our append-only worker ledgers (`usage_log.jsonl`, `worker_logs/`, `TopTier/logs/`), project registries, and verified Zenodo / Hexagon publication receipts (`docs/data.json`).

| Metric | Observed Value | Notes |
|---|---:|---|
| Tracked Research Projects | **293** | Deduplicated across Standard, High, Slim & Top-Tier Sprint tracks |
| Honest Scope Narrowings (Gate 1) | **18** | Provers narrowed stalled conjectures instead of bluffing (`NARROWED_PROVED`) |
| Cold-Audit `REVISE` Bounces (Gate 2) | **360** | **172** initial proofs forced back for mandatory repair; **18** permanently killed at Gate 2 |
| Post-Draft Major-Revision Bounces | **48** | Intercepted by independent cold mock referees before release |
| Completed Manuscripts (G4 Drafted) | **246** | Independently verified, benchmark-calibrated, cleanly compiled (0 undef refs) |
| Public Unique Preprints & Dossiers | **228** | **22 L4 · 70 L3 · 106 L2 · 30 L1** (`228/228` Zenodo DOIs · **641** runnable scripts · ORCID `0009-0002-0607-1355`) |
| Hexagon & HAL Open Archive Mirrors | **48 / 7** | **48** deposited on `hexagonmath.org` (`0` returned/rejected) · **7** on `hal.science` |
| Journal Submissions | **11** | **11 distinct journals (zero venue collision)** |
| Audited Worker Invocations | **4,491** | **4,272** succeeded (**95.1%** reliability) across **8 active days** |
| Total Worker Compute Time | **624.2 h** | Peak **1,447 runs/day** (`2026-12-29`), up to **30×** parallel workers |
| Token-Metered Cache Hit Rate | **95.7%** | Measured on 6.64B input tokens (6.35B cached · 283.2M uncached · 40.9M output) |

---

## 2. Journal Tier Ladder (L0–L5) & Standard Academic Metrics

To prevent LLM venue inflation, all projects are calibrated against a **frozen L0–L5 ladder** of 100+ peer-reviewed mathematics journals across 12 fields (see [`VENUE_TIERS.md`](VENUE_TIERS.md) for the full methodology). Each paper's reported `Lx` is strictly the fixed tier of its Gate-3 calibrated primary journal (anchored to >=5 real 2024–2026 Crossref papers).

| Tier | Definition | Representative Journals | Approximate Academic Benchmark Mapping | OpenAlex 2yr-Citedness | Corpus Count |
|---|---|---|---|---:|---:|
| **L5** | Apex of mathematics (field-defining breakthroughs) | *Annals of Math.*, *Acta Math.*, *JAMS*, *Inventiones*, *IHÉS* | **Math Top 4/5** · JCR Q1 (Top ~1%) · CAS 1区 Top · MathSciNet MCQ Top 1% | 7.9 – 15.4 | 0 |
| **L4** | Top general & apex subfield flagships | *Duke Math. J.*, *CPAM*, *JEMS*, *GAFA*, *JCTB*, *Ann. Probab.*, *PTRF*, *J. ACM* | **Math Tier-1** · JCR Q1 (Top ~3–5%) · CAS 1区 Top · CCF-A (*J. ACM*) | 3.0 – 7.6 | **22** |
| **L3** | Strong general & premier subfield flagships *(High Track target)* | *Adv. Math.*, *Trans. AMS*, *Math. Ann.*, *JCTA*, *Combinatorica*, *SINUM*, *SIMAX*, *Math. Comp.*, *MOR*, *Math. Program.*, *IEEE TIT*, *SICOMP*, *DCG*, *GEB* | **Strong Q1 / Subfield Flagship** · JCR Q1 (Top ~5–15%) · CAS 1区–2区 Top · CCF-A (*IEEE TIT*, *SICOMP*) · UTD24 (*OR*) | 1.7 – 6.0 | **70** *(3 submitted)* |
| **L2** | Mainstream respected specialist journals *(Standard Track core)* | *PAMS*, *BIT Numer. Math.*, *Eur. J. Combin.*, *E-JC*, *J. Theor. Probab.*, *LAA*, *ORL*, *SIDMA*, *Algorithmica*, *DCC*, *BLMS* | **Solid SCI Specialist** · JCR Q1–Q2 (occasional Q3 in low-citation pure math) · CAS 2区–3区 · CCF-B (*JCSS*, *I&C*, *Algorithmica*) | 1.0 – 3.4 | **106** *(7 submitted)* |
| **L1** | Reputable broad-scope & short-note journals | *Discrete Math.*, *Stat. Probab. Lett.*, *JMAA*, *TCS*, *JCAM*, *Appl. Math. Lett.*, *Arch. Math.* | **Reputable SCI/SCIE** · JCR Q2–Q3 (Q1 in applied niches like *JCAM*/*AML*) · CAS 3区–4区 · CCF-B/C (*TCS*, *IPL*) | 0.6 – 3.0 | **30** *(1 submitted)* |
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

Measured directly from all **49 Wave-1 published Zenodo papers** (19 Standard Track, 30 High Track including multi-round L3 and banked L2 high-track papers). Reference API-equivalent USD figures below use **$2.50 / 1M uncached input, $0.25 / 1M cached input, $15.00 / 1M output** (see the [audited compute breakdown on GitHub Pages](https://nonoking123456.github.io/autoresearch-math/#cost)):

| Cohort | Runs | Worker Time | Uncached In | Cached In | Output | Est. Cost (Cached) | No-Cache Equiv. |
|---|---:|---:|---:|---:|---:|---:|---:|
| **Standard Track (n=19) · Median** | 6 | 48.1 min | 566K | 9.76M | 92K | **$5.23** | $27.18 |
| **Standard Track (n=19) · Mean** | 6.1 | 52.8 min | 652K | 10.36M | 104K | **$5.77** | $29.08 |
| **High Track (n=30) · Median** | 25 | 322.2 min | 3.08M | 69.55M | 584K | **$33.85** | $190.34 |
| **High Track (n=30) · Mean** | 24.3 | 284.8 min | 2.91M | 65.43M | 515K | **$31.35** | $178.99 |

**Why unit costs stay low:** Long-context multi-turn proving, verification, and drafting sessions achieve a **95.7% prompt cache hit rate** (`6.35B` cached vs. `283M` uncached input tokens), reducing effective per-paper API cost by **5×–6×**.

---

## 5. Complete Preprint Corpus (228 Unique Papers)

All **228** unique preprints (**22 L4 · 70 L3 · 106 L2 · 30 L1**) and their public verification dossiers are indexed in [`CATALOG.md`](CATALOG.md) and the [interactive web catalog](https://nonoking123456.github.io/autoresearch-math/#papers). See the Flagship Breakthroughs table at the top of this page for the Wave-2 L4 & Top-Tier Sprint breakthroughs; below are the original 9 Wave-1 L3 preprints:

### Wave-1 L3 Preprints (9 Papers)
1. **Largest hyperplane sections of a regular simplex at a prescribed distance from its centroid** — *Advances in Mathematics* · [10.5281/zenodo.24591315](https://zenodo.org/record/24591315)
2. **Determining convex bodies from directly congruent planar shadows** — *Transactions of the AMS* · [10.5281/zenodo.24591325](https://zenodo.org/record/24591325)
3. **Dimension-free spectral norm bound for weighted Rademacher matrices** *(Submitted, Trans. AMS)* · [10.5281/zenodo.24548153](https://zenodo.org/record/24548153) · [hal-05882481](https://hal.science/hal-05882481)
4. **Revenue optimality of the straight-jacket auction for independent uniform goods** *(Submitted, Mathematics of Operations Research)* · [10.5281/zenodo.24549555](https://zenodo.org/record/24549555) · [hal-05882488](https://hal.science/hal-05882488)
5. **The Infinite Horizon Is Worst for the Two-Choice i.i.d. Prophet Inequality** — *Mathematics of Operations Research* · [10.5281/zenodo.24596109](https://zenodo.org/record/24596109)
6. **Sharp deterministic cubature rates for Sobolev spaces of small mixed smoothness** *(Submitted, SIAM J. Numerical Analysis)* · [10.5281/zenodo.24557248](https://zenodo.org/record/24557248) · [hal-05882946](https://hal.science/hal-05882946)
7. **An exact recurrence for extremal binary deletion-ball intersections** — *J. Combinatorial Theory, Series A* · [10.5281/zenodo.24591331](https://zenodo.org/record/24591331)
8. **Sharp list sizes for random linear codes under list recovery from errors** — *IEEE Trans. Information Theory* · [10.5281/zenodo.24591337](https://zenodo.org/record/24591337)
9. **Sharp spectral-spread bounds for changes in Ritz values** — *SIAM J. Matrix Analysis and Applications* · [10.5281/zenodo.24591352](https://zenodo.org/record/24591352)

### Complete Catalog (228 Papers)
See [`CATALOG.md`](CATALOG.md) for all **22 L4, 70 L3, 106 L2, and 30 L1** preprints and their public verification dossiers (`dossiers/`).

---

## Repository Contents

```text
autoresearch-math/
├── slim/                           # Latest AutoResearch-Slim (30-worker reverse-priority engine)
│   ├── engine.py                   # Single-loop scheduler: DRAFT > CALIBRATE > AUDIT > PROVE > SCOUT (--no-scout)
│   ├── config.py                   # Concurrency caps, dual-model routing, publisher AI policies, venue lookup
│   ├── codex.py                    # Portable isolated ephemeral CLI runner with schema validation & early reap
│   ├── prompts.py                  # Full untruncated prompts & JSON schemas (PROVE / AUDIT A&B / CALIBRATE / DRAFT / REFEREE)
│   ├── tools.py                    # OpenAlex+arXiv+Crossref+DataCite search, isolated verify runner, strict 0-undef pdflatex gate
│   ├── dossier.py                  # Automated VERIFICATION_DOSSIER.md + dossier.json + verify/ bundler
│   ├── clean_preprints.py          # Zero-damage preprint sanitizer with strict structural & math-env invariants
│   └── zenodo_batch.py             # Official Zenodo v1 + /actions/newversion v2 publisher with MD5 & submitted verification
├── toptier/                        # Latest AutoResearch-TopTier (3-specialist parallel L4 Sprint engine)
│   ├── sprint.py                   # 3 parallel xhigh specialists (Route A + Route B + Attack -> Consolidator -> Dual Audit -> Draft)
│   └── sprint_w2.py                # Isolated Wave-2 L4 sprint launcher seeded from Slim audit objections
├── autoresearch/                   # Wave-1 5-gate state machine + hardened Hexagon publisher
│   ├── ar.py / autopilot.py        # Deterministic 5-gate state machine, prose linter, bundler & parallel scheduler
│   ├── worker_runner.py            # Model-agnostic LLM/agent backend interface (AUTORESEARCH_WORKER_CMD)
│   ├── precedent_gate.py           # Gate 0 Crossref + open-problem collision checker
│   ├── venue_benchmark.py          # Gate 3 Crossref fetcher (>=5 real recent papers per journal)
│   ├── venue_tiers.py / .json      # Frozen L0–L5 journal ladder (116 journals) + OpenAlex lookup
│   ├── check_latex.py              # Portable pdflatex + bibtex verifier (0 overfull / 0 undef)
│   ├── upload_hexagon.py           # Hardened Hexagon (hexagonmath.org) uploader with preview+gate & /corrections + /revise
│   ├── hexagon_daily.py            # Daily Hexagon scheduler (25/UTC-day cap, file lock, strict HTTP 429 stop)
│   ├── upload_zenodo.py / export_zenodo_batch.py
│   └── schemas/ · prompts/ · templates/
├── scripts/                        # Site & telemetry builders (sync_new_corpus.py, telemetry.py, build_discovery_assets.py)
├── dossiers/                       # 228 public verification dossiers + 641 runnable verify scripts
├── docs/                           # GitHub Pages site + machine-readable data.json / solved-problems.json / 228 paper pages
├── README.zh-CN.md                 # Simplified Chinese README
├── VENUE_TIERS.md                  # L0–L5 ladder & JCR / CAS / CCF / OpenAlex mapping
├── ARCHITECTURE.md                 # Full 3-engine state machine & evidence contract specification
├── CATALOG.md                      # Complete annotated catalog of 228 preprints & dossiers
└── requirements.txt                # Minimal dependencies (requests, jsonschema)
```

### Quick Start
```bash
pip install -r requirements.txt

# 1. Latest AutoResearch-Slim (reverse-priority engine; set SLIM_CODEX_EXE to your CLI binary):
python -m slim.engine status
python -m slim.engine run --max-workers 16 --no-scout

# 2. Top-Tier 3-specialist L4 Sprint:
python toptier/sprint.py status

# 3. Wave-1 Model-Agnostic 5-Gate State Machine (no AI key needed for dry-run):
cp autoresearch/registry.example.json autoresearch/registry.json
python autoresearch/venue_tiers.py --lookup "Advances in Mathematics"
python autoresearch/ar.py status
python autoresearch/worker_runner.py --project demo --role prove --prompt "Prove Theorem 1" --dry-run
```

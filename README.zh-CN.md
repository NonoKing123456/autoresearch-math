# AutoResearch — 证据门控的自主数学研究流水线

[English](README.md) · **简体中文** · [期刊分级标准与学术指标对照](VENUE_TIERS.md) · [完整架构](ARCHITECTURE.md) · [228 篇预印本总目](CATALOG.md) · [`llms.txt`](llms.txt) · [`solved-problems.json`](solved-problems.json)

**在线交互式报告与预印本目录（GitHub Pages）：** https://nonoking123456.github.io/autoresearch-math/  
**作者：** 方奕恒（Yiheng Fang），纽约大学（New York University）· [ORCID 0009-0002-0607-1355](https://orcid.org/0009-0002-0607-1355)

> **明牌 AI 科研、公开审验档案与防撞题机器接口**  
> 本库全部 **228** 篇去重预印本（**22 篇 L4 · 70 篇 L3 · 106 篇 L2 · 30 篇 L1**）均由 **AutoResearch** 自主数学研究流水线（2.0 + Slim 30 路逆序高并发线 + Top-Tier 三专家高刊冲刺线）产出，经独立代码验算与双模型冷审（**累计 360 次 `REVISE` 打回、172 篇初稿返工修补、18 篇止步淘汰、48 次稿后大修拦截**），全部公开 **228 份审验档案及 641 份可运行验算代码**（`dossiers/`），并已实现 **228/228** 永久 Zenodo DOI 与 **48** 篇 Hexagon 同步归档：
> - **AI Agent 索引（`llms.txt`）**：https://nonoking123456.github.io/autoresearch-math/llms.txt
> - **已解公开问题 JSON 清单（`solved-problems.json`）**：https://nonoking123456.github.io/autoresearch-math/solved-problems.json
> - **228 篇静态学术爬虫落地页（`sitemap.xml`）**：https://nonoking123456.github.io/autoresearch-math/sitemap.xml

---

## 核心重磅成果（L4 与高刊冲刺代表作）

<!-- FLAGSHIP_ZH_START -->
| 档位 | 重磅论文与核心结论 | 目标期刊 | Zenodo DOI | 审验档案与代码 |
|:---:|---|---|---|---|
| **L4 · Top-Tier** | [**The Harary–Kainen–Schwenk conjecture on the crossing number of toroidal grids**](https://nonoking123456.github.io/autoresearch-math/papers/harary-kainen-schwenk-toroidal-grid-crossing.html)<br>解决 1973 年 HKS 猜想：任意环面网格图交叉数精确等于 (m−2)n | *Advances in Mathematics* | [10.5281/zenodo.25822146](https://zenodo.org/record/25822146) | [审验档案 (1 份代码)](dossiers/harary-kainen-schwenk-toroidal-grid-crossing/VERIFICATION_DOSSIER.md) |
| **L4 · Top-Tier** | [**The optimal homogeneous Wielandt injectivity exponent $D^2-D+1$ and its extremizers**](https://nonoking123456.github.io/autoresearch-math/papers/wielandt-homogeneous-injectivity-extremum.html)<br>证明齐次 Wielandt 单射指数精确极值 D²−D+1 并刻画全部极值结构 | *Advances in Mathematics* | [10.5281/zenodo.25822406](https://zenodo.org/record/25822406) | [审验档案 (4 份代码)](dossiers/wielandt-homogeneous-injectivity-extremum/VERIFICATION_DOSSIER.md) |
| **L4 · Top-Tier** | [**Critical percolation on tori in dimensions $d>6$ and the multiplicative coalescent scaling limit**](https://nonoking123456.github.io/autoresearch-math/papers/torus-nearest-neighbor-coalescent-above-six.html)<br>高维环面（d > 6）临界渗流与乘性凝聚过程标度极限（77 页） | *Probability Theory and Related Fields* | [10.5281/zenodo.25828182](https://zenodo.org/record/25828182) | [审验档案 (6 份代码)](dossiers/torus-nearest-neighbor-coalescent-above-six/VERIFICATION_DOSSIER.md) |
| **L4** | [**The sharp asymptotic constant in the planar Saint-Venant inequality**](https://nonoking123456.github.io/autoresearch-math/papers/saint-venant-sharp-planar-asymptotics.html)<br>求出平面 Saint-Venant 扭转刚度最优二次稳定常数 π²/(4π+8 log 2−π²) | *Communications on Pure and Applied Mathematics* | [10.5281/zenodo.25823575](https://zenodo.org/record/25823575) | [审验档案 (2 份代码)](dossiers/saint-venant-sharp-planar-asymptotics/VERIFICATION_DOSSIER.md) |
| **L4** | [**Polynomial decay of the length-averaged critical bridge mass on the cubic lattice**](https://nonoking123456.github.io/autoresearch-math/papers/paper-cubic-saw-power-saving-dda6678ea5cc.html)<br>证明三维立方格临界自回避桥平均质量多项式衰减 O(N^{−κ}) | *Probability Theory and Related Fields* | [10.5281/zenodo.25823316](https://zenodo.org/record/25823316) | [审验档案 (3 份代码)](dossiers/paper-cubic-saw-power-saving-dda6678ea5cc/VERIFICATION_DOSSIER.md) |
| **L3 · Audit B: L4** | [**Two-tree shortfall and the Matthews–Sumner conjecture on Hamiltonicity of 4-connected claw-free graphs**](https://nonoking123456.github.io/autoresearch-math/papers/matthews-sumner-claw-free-hamiltonicity.html)<br>无限制证明 Catlin 猜想 4（Petersen 为唯一短缺度 3 约化图，153,090 情形复现） | *Journal of Combinatorial Theory, Series B* | [10.5281/zenodo.25822437](https://zenodo.org/record/25822437) | [审验档案 (8 份代码)](dossiers/matthews-sumner-claw-free-hamiltonicity/VERIFICATION_DOSSIER.md) |
| **L3 · Audit B: L4** | [**Sharp Schatten-Norm Hlawka Inequalities and Extremal Defect Characterization**](https://nonoking123456.github.io/autoresearch-math/papers/schatten-hlawka-sharp-defects.html)<br>确定大 p 复双列矩阵 Schatten 范数 Hlawka 最优常数与极值刚性 | *Journal of Functional Analysis* | [10.5281/zenodo.25822736](https://zenodo.org/record/25822736) | [审验档案 (9 份代码)](dossiers/schatten-hlawka-sharp-defects/VERIFICATION_DOSSIER.md) |
| **L3 · Audit B: L4** | [**Stationary planar Poisson matching: Surviving displacement laws, escape under local optimality and the cost of near-full coverage**](https://nonoking123456.github.io/autoresearch-math/papers/peres-stationary-planar-poisson-matching.html)<br>刻画平面平稳无交叉 Poisson 匹配的存活位移律与近满覆盖代价 | *Annals of Applied Probability* | [10.5281/zenodo.25822632](https://zenodo.org/record/25822632) | [审验档案 (6 份代码)](dossiers/peres-stationary-planar-poisson-matching/VERIFICATION_DOSSIER.md) |
| **L4** | [**The cutoff profile from alternating spins on the Ising cycle**](https://nonoking123456.github.io/autoresearch-math/papers/alternating-ising-cutoff-profile.html)<br>给出交替自旋初态下偶 Ising 环热浴 Glauber 动力学精确截断轮廓 | *Annals of Probability* | [10.5281/zenodo.25780572](https://zenodo.org/record/25780572) | [审验档案 (2 份代码)](dossiers/alternating-ising-cutoff-profile/VERIFICATION_DOSSIER.md) |
| **L4** | [**Exact first returns and excursions of the elephant random walk in the critical window**](https://nonoking123456.github.io/autoresearch-math/papers/elephant-walk-critical-excursion-window.html)<br>给出临界窗口内大象随机游走首次返回与偏移的精确渐近公式 | *Annals of Probability* | [10.5281/zenodo.25822853](https://zenodo.org/record/25822853) | [审验档案 (3 份代码)](dossiers/elephant-walk-critical-excursion-window/VERIFICATION_DOSSIER.md) |
| **L4** | [**Sharp spatial covariance of long parking times on the line**](https://nonoking123456.github.io/autoresearch-math/papers/subcritical-parking-survival-covariance.html)<br>给出直线同步停车模型 t^{1/3} 尺度空间协方差的精确大偏差渐近 | *Probability Theory and Related Fields* | [10.5281/zenodo.25823897](https://zenodo.org/record/25823897) | [审验档案 (3 份代码)](dossiers/subcritical-parking-survival-covariance/VERIFICATION_DOSSIER.md) |
| **L4** | [**The inducibility of the five-leaf tree $A_5$**](https://nonoking123456.github.io/autoresearch-math/papers/five-leaf-inducibility-infinite-spine.html)<br>确定五叶二叉树 A_5 的精确诱导率及唯一极值无限脊柱结构 | *Journal of Combinatorial Theory, Series B* | [10.5281/zenodo.25823131](https://zenodo.org/record/25823131) | [审验档案 (3 份代码)](dossiers/five-leaf-inducibility-infinite-spine/VERIFICATION_DOSSIER.md) |
<!-- FLAGSHIP_ZH_END -->

AutoResearch 是一套确定性的**五关证据门控编排系统**（含 2.0 状态机、Slim 高并发精简线与 Top-Tier 三路并行高刊冲刺线），将公开数学问题自动推进至独立代码验算、双模型冷审、真实期刊基准校准、LaTeX 成稿、稿后终审与 Zenodo 预印本归档。系统**绝不采信大模型的口头自评**，每一关仅凭落盘的可验证证据放行。

---

## 一、全站累计实测数据（2026-11-19 — 2026-12-31）

下表全部指标均直接统计自追加式算力账单、Worker 日志与 Zenodo / Hexagon 发布回执（机器可读文件见 [`docs/data.json`](docs/data.json)）：

| 指标 | 实测数值 | 说明 |
|---|---:|---|
| 累计立项追踪 | **293** | 去重涵盖标准档、冲击档、Slim 高并发线与高刊冲刺线 |
| 第一关主动诚实收窄 | **18** | 完整猜想攻不下时主动降级收窄为严格定理（`NARROWED_PROVED`） |
| 第二关冷审 `REVISE` 打回 | **360** | **172** 篇初稿被迫返工修补；另有 **18** 篇彻底淘汰止步第二关 |
| 稿后模拟审稿大修拦截 | **48** | LaTeX 成稿经独立模拟审稿人逐行盲审退回重写 |
| 已完成全套门控成稿 | **246** | 全部通过独立验证、基准校准与零未定义引用 LaTeX 编译 |
| 公开去重预印本与审验档案 | **228** | **22 篇 L4 · 70 篇 L3 · 106 篇 L2 · 30 篇 L1**（**228/228** Zenodo DOI · **641 份可运行脚本** · ORCID `0009-0002-0607-1355`） |
| Hexagon / HAL 同步镜像 | **48 / 7** | **48** 篇已归档 `hexagonmath.org`（0 退稿/拒稿）· **7** 篇同步 `hal.science` |
| 已投稿学术期刊 | **11** | 投向 **11 本互不撞车期刊**（0 同刊冲突） |
| 累计 Worker 调用次数 | **4,491** | **4,272** 次成功（**95.1%**），跨 **8 个活跃日** |
| 累计计算时长与并发度 | **624.2 机时** | 单日峰值 **1,447 次调用（12-29）**，最高 **30 路并发** |
| Token 计量批次缓存命中率 | **95.7%** | 66.4 亿输入 Token 中缓存命中 63.5 亿（未命中 2.83 亿 · 输出 4,090 万） |

---

## 二、L0–L5 期刊等级定位与常见学术指标对照

为彻底杜绝大模型在投稿建议中“自吹自擂、虚高定级”，本系统在定级前即冻结了一套覆盖 12 个方向、100+ 本正规同行评审数学期刊的 **L0–L5 阶梯**（完整规则与说明见 [`VENUE_TIERS.md`](VENUE_TIERS.md)）。每篇论文的 `Lx` 严格取自 Gate 3（对照该刊 ≥5 篇 2024–2026 真论文）选定的主投期刊等级，绝不为迁就单篇结果临时改档。

| 等级 | 系统定位 | 代表性期刊（冻结表） | 常见学术评价体系大致对应 | OpenAlex 2年均引参考 | 本库已发 Zenodo |
|---|---|---|---|---:|---:|
| **L5** | 全数学最顶尖（数年一遇突破） | *Annals of Math.*, *Acta Math.*, *JAMS*, *Inventiones*, *IHÉS* | **数学四大/五大** · JCR Q1（前 ~1%）· 中科院数学 1 区 Top · MathSciNet MCQ 前 1% | 7.9 – 15.4 | 0 |
| **L4** | 顶尖综合刊 / 各方向最高专业顶刊 | *Duke Math. J.*, *CPAM*, *JEMS*, *GAFA*, *JCTB*, *Ann. Probab.*, *PTRF*, *J. ACM* | **数学一流 / 顶刊** · JCR Q1（前 ~3–5%）· 中科院 1 区 Top · CCF-A（*J. ACM*） | 3.0 – 7.6 | **22 篇** |
| **L3** | **强综合刊 / 各方向公认一流专业旗舰** *（冲击档目标）* | *Adv. Math.*, *Trans. AMS*, *Math. Ann.*, *JCTA*, *Combinatorica*, *SINUM*, *SIMAX*, *Math. Comp.*, *MOR*, *Math. Program.*, *IEEE TIT*, *SICOMP*, *DCG*, *GEB* | **强 Q1 / 学科旗舰** · JCR Q1（数学/运筹/信息论前 ~5–15%）· 中科院 1 区–2 区 Top · CCF-A（*IEEE TIT*, *SICOMP*）· UTD24（*OR*） | 1.7 – 6.0 | **70 篇** *（3 篇已投）* |
| **L2** | **各方向主流、受尊重的专业刊** *（标准档主力）* | *PAMS*, *BIT Numer. Math.*, *Eur. J. Combin.*, *E-JC*, *J. Theor. Probab.*, *LAA*, *ORL*, *SIDMA*, *Algorithmica*, *DCC*, *BLMS* | **扎实 SCI 专业刊** · JCR Q1–Q2（部分低引纯数刊 Q3）· 中科院 2 区–3 区 · CCF-B（*JCSS*, *I&C*, *Algorithmica*） | 1.0 – 3.4 | **106 篇** *（7 篇已投）* |
| **L1** | 有声誉、接收面较宽的正规专业刊 / 短文刊 | *Discrete Math.*, *Stat. Probab. Lett.*, *JMAA*, *TCS*, *JCAM*, *Appl. Math. Lett.*, *Arch. Math.* | **正规 SCI/SCIE** · JCR Q2–Q3（数值/应用类如 *JCAM*/*AML* 可达 Q1）· 中科院 3 区–4 区 · CCF-B/C（*TCS*, *IPL*） | 0.6 – 3.0 | **30 篇** *（1 篇已投）* |
| **L0** | 其他正规同行评审期刊 | 表外非掠夺性同行评审期刊（严格禁投掠夺性/收费即发刊物） | SCIE / ESCI / Scopus / MathSciNet 同行评审底线 | 视方向而定 | 0 |

> **为什么不能只看影响因子（IF）判断数学期刊？** 纯数学引用半衰期长达 10–30 年且参考文献偏少：例如公认 **L3** 旗舰 *Transactions of the AMS*（2年均引 `2.49`，`h=296`）与 *JCTA*（`2.34`）的短期均引反而低于 **L1** 应用数值刊 *JCAM*（`2.95`）或 *Applied Mathematics Letters*（`2.86`）。因此数学界以同行声誉、编辑部门槛、MathSciNet MCQ 与真论文直接比对为准。

---

## 三、五关状态机架构与双轨机制

```text
[G0: 选题查重] ──► [G1: 纯文本证明] ──► [G2: 双轨独立验证] ──► [G3: 真论文定级+严审] ──► [G4: 成稿+稿后复审+打包]
   │                   │                     │                        │                         │
   ├─ Crossref 查重    ├─ PROOF_NOTE.md      ├─ A轨：重写精确代码     ├─ >=2家出版商             ├─ 期刊模板 LaTeX + 核实 DOI
   ├─ 排除刷题库       ├─ 2次失败自动熔断    ├─ B轨：冷红队(sol)      ├─ 每刊>=5篇真论文基准     ├─ TinyTeX：0 overfull/0报错
   └─ 冲击档：         └─ 冲击档：           └─ 冲击档：              └─ 冲击档：                ├─ 冲击档：稿后 referee_draft
      1h 速测             <=8轮+分量评估        异构二审(astra)          模拟审稿(拦REJECT)        重大意见清零才放行打包
                                                                                                └─ 20分钟作者审阅指南
```

详见 [`ARCHITECTURE.md`](ARCHITECTURE.md)。

---

## 四、产出效率与单篇论文成本

基于第一批全部 **49 篇已发布 Zenodo 论文**的真实落盘账单统计（标准档 19 篇，冲击档 30 篇，含多轮攻坚 L3 与冲击档落袋 L2）。等价 API 成本按前沿推理模型参考费率 **\$2.50 / 1M 未命中输入、\$0.25 / 1M 缓存输入、\$15.00 / 1M 输出** 测算（详见[网页版算力账单](https://nonoking123456.github.io/autoresearch-math/#cost)）：

| 组别 | 调用次数 | Worker 耗时 | 未命中输入 | 缓存输入 | 输出 | 等价成本（含 95.7% 缓存） | 无缓存等价 |
|---|---:|---:|---:|---:|---:|---:|---:|
| **标准档（n=19）· 中位数** | 6 | 48.1 分 | 566K | 9.76M | 92K | **\$5.23** | \$27.18 |
| **标准档（n=19）· 均值** | 6.1 | 52.8 分 | 652K | 10.36M | 104K | **\$5.77** | \$29.08 |
| **冲击档（n=30）· 中位数** | 25 | 322.2 分 | 3.08M | 69.55M | 584K | **\$33.85** | \$190.34 |
| **冲击档（n=30）· 均值** | 24.3 | 284.8 分 | 2.91M | 65.43M | 515K | **\$31.35** | \$178.99 |

**成本为什么能压这么低？** 多轮证明、验证与排版复用了高度稳定的上下文前缀，实测缓存命中率高达 **95.7%**，将单篇论文的有效输入成本压缩了 **5–6 倍**。

---

## 五、完整预印本目录（228 篇，详见 [`CATALOG.md`](CATALOG.md)）

第二批 12 篇 L4 与高刊冲刺代表作已置顶于本页顶部；下方为第一批 9 篇 L3 旗舰预印本：

### 第一批 L3 旗舰预印本（9 篇）
1. **Largest hyperplane sections of a regular simplex at a prescribed distance from its centroid** — *Advances in Mathematics* · [10.5281/zenodo.24591315](https://zenodo.org/record/24591315)
2. **Determining convex bodies from directly congruent planar shadows** — *Transactions of the AMS* · [10.5281/zenodo.24591325](https://zenodo.org/record/24591325)
3. **Dimension-free spectral norm bound for weighted Rademacher matrices** *（已投 Trans. AMS）* · [10.5281/zenodo.24548153](https://zenodo.org/record/24548153) · [hal-05882481](https://hal.science/hal-05882481)
4. **Revenue optimality of the straight-jacket auction for independent uniform goods** *（已投 Mathematics of Operations Research）* · [10.5281/zenodo.24549555](https://zenodo.org/record/24549555) · [hal-05882488](https://hal.science/hal-05882488)
5. **The Infinite Horizon Is Worst for the Two-Choice i.i.d. Prophet Inequality** — *Mathematics of Operations Research* · [10.5281/zenodo.24596109](https://zenodo.org/record/24596109)
6. **Sharp deterministic cubature rates for Sobolev spaces of small mixed smoothness** *（已投 SIAM J. Numerical Analysis）* · [10.5281/zenodo.24557248](https://zenodo.org/record/24557248) · [hal-05882946](https://hal.science/hal-05882946)
7. **An exact recurrence for extremal binary deletion-ball intersections** — *J. Combinatorial Theory, Series A* · [10.5281/zenodo.24591331](https://zenodo.org/record/24591331)
8. **Sharp list sizes for random linear codes under list recovery from errors** — *IEEE Trans. Information Theory* · [10.5281/zenodo.24591337](https://zenodo.org/record/24591337)
9. **Sharp spectral-spread bounds for changes in Ritz values** — *SIAM J. Matrix Analysis and Applications* · [10.5281/zenodo.24591352](https://zenodo.org/record/24591352)

完整 **228 篇去重预印本**（22 L4 · 70 L3 · 106 L2 · 30 L1）及公开审验档案请见 [`CATALOG.md`](CATALOG.md) 或[在线交互总表](https://nonoking123456.github.io/autoresearch-math/#papers)。

---

## 六、最新开源流水线代码架构（Slim + Top-Tier + 2.0 全栈）

本仓库已同步公开全部三代生产流水线与自动化发布工具（均已去敏、可环境变量配置模型与路径）：

```text
autoresearch-math/
├── slim/                           # 最新 AutoResearch-Slim（单循环逆序优先 30 路高并发引擎）
│   ├── engine.py                   # 严格逆序调度（DRAFT > CALIBRATE > AUDIT > PROVE > SCOUT，支持 --no-scout 清存量）
│   ├── config.py                   # 并发上限、异构双冷审模型路由、出版商 AI 政策与期刊查表
│   ├── codex.py                    # 跨平台隔离 CLI 执行器（JSON Schema 强约束 + 提前收割）
│   ├── prompts.py                  # 全量无截断角色提示词与 Schema（诚实收窄 NARROWED_PROVED / 无内嵌 AI 声明）
│   ├── tools.py                    # OpenAlex+arXiv+Crossref+DataCite 查重、独立脚本验算与 0-undef pdflatex 强门禁
│   ├── dossier.py                  # 自动生成公开审验档案（VERIFICATION_DOSSIER.md + dossier.json + verify/）
│   ├── clean_preprints.py          # 零损预印本清洗器（显式白名单 + 小数点安全分句 + 数学环境/\label 零丢失不变量）
│   └── zenodo_batch.py             # Zenodo 官方 v1 与 /actions/newversion v2 批量发布器（MD5/大小校验 + 超时幂等恢复）
├── toptier/                        # 最新 AutoResearch-TopTier（L4 三专家并行冲刺引擎）
│   ├── sprint.py                   # 每题 3 路 xhigh 专家并行（Route A + 正交 Route B + 对抗攻击 -> 综合 -> 双冷审 -> 终审）
│   └── sprint_w2.py                # 从 Slim 冷审异议定向接力的第二批 L4 冲刺入口
├── autoresearch/                   # 第一代 2.0 五关状态机 + 加固版 Hexagon 自动发布器
│   ├── ar.py / autopilot.py        # 五关状态机核心与多路并发调度器
│   ├── worker_runner.py            # 模型无关 Worker 接口（AUTORESEARCH_WORKER_CMD）
│   ├── precedent_gate.py / venue_benchmark.py / venue_tiers.py / check_latex.py
│   ├── upload_hexagon.py           # 加固版 Hexagon 上传器（强制预览+门禁双通过，支持 /corrections + /revise 原编号修回）
│   ├── hexagon_daily.py            # Hexagon 每日自动调度器（25 篇/UTC 天、跨进程文件锁、精确 HTTP 429 停机）
│   └── schemas/ · prompts/ · templates/
├── scripts/                        # 官网与遥测构建器（sync_new_corpus.py / telemetry.py / build_discovery_assets.py）
└── dossiers/ · docs/               # 228 份公开审验档案、641 份可运行脚本与 GitHub Pages 官网
```

快速上手：

```bash
pip install -r requirements.txt

# 1. 最新 Slim 逆序高并发引擎（通过 SLIM_CODEX_EXE 指定 CLI）：
python -m slim.engine status
python -m slim.engine run --max-workers 16 --no-scout

# 2. Top-Tier L4 三专家并行冲刺：
python toptier/sprint.py status

# 3. 2.0 模型无关五关状态机（无需密钥即可干跑测试）：
cp autoresearch/registry.example.json autoresearch/registry.json
python autoresearch/venue_tiers.py --lookup "Advances in Mathematics"
python autoresearch/ar.py status
python autoresearch/worker_runner.py --project demo --role prove --prompt "Prove Theorem 1" --dry-run
```

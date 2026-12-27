# AutoResearch 2.0 — 证据门控的自主数学研究流水线

[本地安装与离线审核](LOCAL_REVIEW.zh-CN.md)


[English](README.md) · **简体中文** · [期刊分级标准与学术指标对照](VENUE_TIERS.md) · [完整架构](ARCHITECTURE.md) · [49 篇 Zenodo 预印本总目](CATALOG.md) · [`llms.txt`](llms.txt) · [`solved-problems.json`](solved-problems.json)

**在线交互式报告与预印本目录（GitHub Pages）：** https://nonoking123456.github.io/autoresearch-math/  
**作者：** 方奕恒（Yiheng Fang），纽约大学（New York University）· [ORCID 0009-0002-0607-1355](https://orcid.org/0009-0002-0607-1355)

> **明牌 AI 科研与防撞题机器接口（欢迎其他 AI 科研流水线接入查重）**  
> 本库全部 **49** 篇预印本均明牌由 **AutoResearch 2.0** 自主 AI 数学研究流水线产出，经独立代码验算、双模型冷红队审查、人类作者审阅并发布永久 Zenodo DOI。为帮助其他 AI 科研团队在选题/查重阶段（Gate 0）避免重复投入算力撞题，我们提供以下全量机器可读接口：
> - **AI Agent 索引（`llms.txt`）**：https://nonoking123456.github.io/autoresearch-math/llms.txt
> - **已解公开问题 JSON 清单（`solved-problems.json`）**：https://nonoking123456.github.io/autoresearch-math/solved-problems.json（含 49 篇 DOI、原问题出处、366 条引用文献 DOI、关键词、MSC 分类与完整摘要）
> - **49 篇静态学术爬虫落地页（`sitemap.xml`）**：https://nonoking123456.github.io/autoresearch-math/sitemap.xml（每页内置 Google Scholar `citation_*` 元标签与 Schema.org `ScholarlyArticle` JSON-LD）

AutoResearch 2.0 是一套确定性的**五关状态机编排系统**，将已发表文献中的公开数学问题自动推进至独立代码验算、双模型冷红队审查、真实期刊基准校准、LaTeX 成稿、稿后严审闭环与 Zenodo 预印本归档。系统**绝不采信大模型的口头自评**，每一关仅凭落盘的可验证证据放行。

---

## 一、核心实测数据（2026-11-19 — 2026-11-27）

下表全部指标均直接统计自追加式算力账单（`usage_log.jsonl`）、项目状态机（`registry.json`）与 Zenodo 发布回执（机器可读文件见 [`docs/data.json`](docs/data.json)）：

| 指标 | 实测数值 | 说明 |
|---|---:|---|
| 累计立项追踪 | **100** | 冲击档（瞄准 L3+）与标准档（L1–L2） |
| 已完成全套 LaTeX 成稿 | **68** | 全部通过独立验证与基准校准 |
| 已发布 Zenodo 预印本（永久 DOI） | **49** | **9 篇 L3** · **36 篇 L2** · **4 篇 L1**（全部绑定 ORCID `0009-0002-0607-1355`） |
| HAL 开放档案馆同步镜像 | **7** | 通过 SWORD API 推送至 `hal.science` |
| 已投稿学术期刊 | **11** | 投向 **11 本互不撞车期刊**（0 同刊冲突） |
| 实测 Worker 调用次数 | **2,103** | **2,089** 次成功（**99.3%**）；主推节点 1,872 次 + 异构第二模型核验 231 次 |
| 累计计算时长与并发度 | **389.7 核时** | 分布在 **5 个活跃日**（单日峰值 **876 次调用**，最高 **16 路并发**） |
| 输入 Token 与前缀缓存命中率 | **66.4 亿 / 95.7%** | 缓存命中 **63.5 亿** · 未命中 **2.83 亿** · 输出 **4,090 万**（含推理 **1,650 万**） |

---

## 二、L0–L5 期刊等级定位与常见学术指标对照

为彻底杜绝大模型在投稿建议中“自吹自擂、虚高定级”，本系统在定级前即冻结了一套覆盖 12 个方向、100+ 本正规同行评审数学期刊的 **L0–L5 阶梯**（完整规则与说明见 [`VENUE_TIERS.md`](VENUE_TIERS.md)）。每篇论文的 `Lx` 严格取自 Gate 3（对照该刊 ≥5 篇 2024–2026 真论文）选定的主投期刊等级，绝不为迁就单篇结果临时改档。

| 等级 | 系统定位 | 代表性期刊（冻结表） | 常见学术评价体系大致对应 | OpenAlex 2年均引参考 | 本库已发 Zenodo |
|---|---|---|---|---:|---:|
| **L5** | 全数学最顶尖（数年一遇突破） | *Annals of Math.*, *Acta Math.*, *JAMS*, *Inventiones*, *IHÉS* | **数学四大/五大** · JCR Q1（前 ~1%）· 中科院数学 1 区 Top · MathSciNet MCQ 前 1% | 7.9 – 15.4 | 0 |
| **L4** | 顶尖综合刊 / 各方向最高专业顶刊 | *Duke Math. J.*, *CPAM*, *JEMS*, *GAFA*, *JCTB*, *Ann. Probab.*, *PTRF*, *J. ACM* | **数学一流 / 顶刊** · JCR Q1（前 ~3–5%）· 中科院 1 区 Top · CCF-A（*J. ACM*） | 3.0 – 7.6 | 0 |
| **L3** | **强综合刊 / 各方向公认一流专业旗舰** *（冲击档目标）* | *Adv. Math.*, *Trans. AMS*, *Math. Ann.*, *JCTA*, *Combinatorica*, *SINUM*, *SIMAX*, *Math. Comp.*, *MOR*, *Math. Program.*, *IEEE TIT*, *SICOMP*, *DCG*, *GEB* | **强 Q1 / 学科旗舰** · JCR Q1（数学/运筹/信息论前 ~5–15%）· 中科院 1 区–2 区 Top · CCF-A（*IEEE TIT*, *SICOMP*）· UTD24（*OR*） | 1.7 – 6.0 | **9 篇** *（3 篇已投）* |
| **L2** | **各方向主流、受尊重的专业刊** *（标准档主力）* | *PAMS*, *BIT Numer. Math.*, *Eur. J. Combin.*, *E-JC*, *J. Theor. Probab.*, *LAA*, *ORL*, *SIDMA*, *Algorithmica*, *DCC*, *BLMS* | **扎实 SCI 专业刊** · JCR Q1–Q2（部分低引纯数刊 Q3）· 中科院 2 区–3 区 · CCF-B（*JCSS*, *I&C*, *Algorithmica*） | 1.0 – 3.4 | **36 篇** *（7 篇已投）* |
| **L1** | 有声誉、接收面较宽的正规专业刊 / 短文刊 | *Discrete Math.*, *Stat. Probab. Lett.*, *JMAA*, *TCS*, *JCAM*, *Appl. Math. Lett.*, *Arch. Math.* | **正规 SCI/SCIE** · JCR Q2–Q3（数值/应用类如 *JCAM*/*AML* 可达 Q1）· 中科院 3 区–4 区 · CCF-B/C（*TCS*, *IPL*） | 0.6 – 3.0 | **4 篇** *（1 篇已投）* |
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

基于全部 **49 篇已发布 Zenodo 论文**的真实落盘账单统计（标准档 19 篇，冲击档 30 篇，含多轮攻坚 L3 与冲击档落袋 L2）。等价 API 成本按前沿推理模型参考费率 **\$2.50 / 1M 未命中输入、\$0.25 / 1M 缓存输入、\$15.00 / 1M 输出** 测算（可在[网页版成本计算器](https://nonoking123456.github.io/autoresearch-math/#economics)中自由调节费率）：

| 组别 | 调用次数 | Worker 耗时 | 未命中输入 | 缓存输入 | 输出 | 等价成本（含 95.7% 缓存） | 无缓存等价 |
|---|---:|---:|---:|---:|---:|---:|---:|
| **标准档（n=19）· 中位数** | 6 | 48.1 分 | 566K | 9.76M | 92K | **\$5.23** | \$27.18 |
| **标准档（n=19）· 均值** | 6.1 | 52.8 分 | 652K | 10.36M | 104K | **\$5.77** | \$29.08 |
| **冲击档（n=30）· 中位数** | 25 | 322.2 分 | 3.08M | 69.55M | 584K | **\$33.85** | \$190.34 |
| **冲击档（n=30）· 均值** | 24.3 | 284.8 分 | 2.91M | 65.43M | 515K | **\$31.35** | \$178.99 |

**成本为什么能压这么低？** 多轮证明、验证与排版复用了高度稳定的上下文前缀，实测缓存命中率高达 **95.7%**，将单篇论文的有效输入成本压缩了 **5–6 倍**。

---

## 五、已发布 Zenodo 预印本精选（全部 49 篇见 [`CATALOG.md`](CATALOG.md)）

### L3 旗舰档预印本（9 篇）
1. **Largest hyperplane sections of a regular simplex at a prescribed distance from its centroid** — *Advances in Mathematics* · [10.5281/zenodo.24591315](https://zenodo.org/record/24591315)
2. **Determining convex bodies from directly congruent planar shadows** — *Transactions of the AMS* · [10.5281/zenodo.24591325](https://zenodo.org/record/24591325)
3. **Dimension-free spectral norm bound for weighted Rademacher matrices** *（已投 Trans. AMS）* · [10.5281/zenodo.24548153](https://zenodo.org/record/24548153) · [hal-05882481](https://hal.science/hal-05882481)
4. **Revenue optimality of the straight-jacket auction for independent uniform goods** *（已投 Mathematics of Operations Research）* · [10.5281/zenodo.24549555](https://zenodo.org/record/24549555) · [hal-05882488](https://hal.science/hal-05882488)
5. **The Infinite Horizon Is Worst for the Two-Choice i.i.d. Prophet Inequality** — *Mathematics of Operations Research* · [10.5281/zenodo.24596109](https://zenodo.org/record/24596109)
6. **Sharp deterministic cubature rates for Sobolev spaces of small mixed smoothness** *（已投 SIAM J. Numerical Analysis）* · [10.5281/zenodo.24557248](https://zenodo.org/record/24557248) · [hal-05882946](https://hal.science/hal-05882946)
7. **An exact recurrence for extremal binary deletion-ball intersections** — *J. Combinatorial Theory, Series A* · [10.5281/zenodo.24591331](https://zenodo.org/record/24591331)
8. **Sharp list sizes for random linear codes under list recovery from errors** — *IEEE Trans. Information Theory* · [10.5281/zenodo.24591337](https://zenodo.org/record/24591337)
9. **Sharp spectral-spread bounds for changes in Ritz values** — *SIAM J. Matrix Analysis and Applications* · [10.5281/zenodo.24591352](https://zenodo.org/record/24591352)

其余 **36 篇 L2 专刊预印本**与 **4 篇 L1 预印本**请见 [`CATALOG.md`](CATALOG.md) 或[在线交互总表](https://nonoking123456.github.io/autoresearch-math/#corpus)。

---

## 六、开源项目代码架构（模型无关、不含具体 AI 产品调用）

本仓库完整公开了去除了具体商业 AI CLI / SDK 绑定与个人密钥的五关编排框架（位于 [`autoresearch/`](autoresearch/)）：

```text
autoresearch/
├── ar.py                    # 五关状态机核心（门控校验、prose lint、稿后复审闭环、打包）
├── autopilot.py             # 多路并发调度器（WIP 限流、返修次数熔断、异常人工挂起）
├── worker_runner.py         # 模型无关的统一 Worker 接口（通过 AUTORESEARCH_WORKER_CMD 接入任意模型）
├── precedent_gate.py        # Gate 0：Crossref 与公开问题库查重
├── venue_benchmark.py       # Gate 3：按 ISSN 拉取目标期刊近期 >=5 篇真实发表论文
├── venue_tiers.py / .json   # 冻结的 116 本 L0–L5 期刊阶梯与查表工具
├── check_latex.py           # 本地 pdflatex + bibtex 自动编译与 0 overfull/0 报错检查
├── dashboard.py             # registry 校验与看板生成
├── export_zenodo_batch.py   # 通用期刊 LaTeX -> 中性 Zenodo 预印本一键转换器
├── upload_zenodo.py         # 官方 Zenodo REST API 发布器（仅读环境变量 ZENODO_TOKEN）
├── schemas/                 # 11 份严格约束各角色输出格式的 JSON Schema
├── prompts/                 # 11 份隔离的角色提示词（prover / verifier / redteam / referee / ...）
└── templates/               # PROOF_NOTE.md 与 20 分钟作者审阅指南模板
```

无需任何 AI 密钥即可本地直接测试状态机、期刊查表与提示词组装：

```bash
pip install -r requirements.txt
cp autoresearch/registry.example.json autoresearch/registry.json
python autoresearch/venue_tiers.py --lookup "Advances in Mathematics"
python autoresearch/ar.py status
python autoresearch/worker_runner.py --project demo --role prove --prompt "Prove Theorem 1" --dry-run
```

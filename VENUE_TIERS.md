# Journal Tier Ladder (L0–L5) & Academic Benchmark Mapping

> **中文摘要**：本工作区使用一套在定级前即已冻结的 **L0–L5 数学期刊阶梯**（覆盖 12 个数学与理论方向、100+ 本正规同行评审期刊），用于避免大模型在投稿建议中系统性虚高定级。每篇论文汇报的 `Lx` 严格取自 Gate 3（对照目标期刊 ≥5 篇 2024–2026 年真实发表论文）选定的主投期刊在本表中的固定等级，绝不为迁就单篇论文而临时改档。

---

## 1. L0–L5 Definition & Mapping to Common Academic Metrics

Mathematics citation practices differ sharply from computer science, physics, and biomedical sciences (shorter reference lists, slower citation half-lives, and strong subfield variance). Therefore, our frozen ladder anchors primarily to **mathematical community standing and editorial selectivity**, cross-checked against **OpenAlex 2-year mean citedness**, **journal h-index**, **Clarivate JCR (SCI/SCIE)**, **CAS (中科院期刊分区)**, and **CCF / Management Science rankings** where applicable.

| Tier | Internal Definition | Representative Journals (Frozen Ladder) | Approximate Mapping to Common Metrics | OpenAlex 2yr-Citedness (Typical) | Published in This Corpus |
|---|---|---|---|---:|---:|
| **L5** | **Apex of all mathematics** — once-in-years breakthroughs | *Annals of Mathematics*, *Acta Mathematica*, *JAMS*, *Inventiones Mathematicae*, *Publ. Math. IHÉS* | **Math Top 4 / Top 5** · JCR Q1 (Top ~1%) · 中科院数学 1 区 Top · MathSciNet MCQ Top 1% | 7.9 – 15.4 | 0 |
| **L4** | **Top general & apex subfield flagships** | *Duke Math. J.*, *CPAM*, *JEMS*, *GAFA*, *JCTB*, *Annals of Probability*, *PTRF*, *Journal of the ACM* | **Math Tier-1 / Apex Subfield** · JCR Q1 (Top ~3–5%) · 中科院 1 区 Top · CCF-A (*J. ACM*) | 3.0 – 7.6 | 0 |
| **L3** | **Strong general & premier subfield flagships** *(High Track target)* | *Advances in Mathematics*, *Trans. AMS*, *Math. Ann.*, *JCTA*, *Combinatorica*, *SINUM*, *SIMAX*, *Math. Comp.*, *Numer. Math.*, *MOR*, *Math. Program.*, *IEEE TIT*, *SICOMP*, *DCG*, *GEB*, *Operations Research* | **Strong Q1 / Subfield Flagship** · JCR Q1 (Top ~5–15% in math/OR/info-theory) · 中科院 1 区–2 区 Top · CCF-A (*IEEE TIT*, *SICOMP*) · UTD24 (*Operations Research*) | 1.7 – 6.0 | **9** *(3 submitted)* |
| **L2** | **Solid, mainstream respected specialist journals** *(Standard Track core)* | *PAMS*, *BIT Numer. Math.*, *Eur. J. Combin.*, *E-JC*, *J. Theor. Probab.*, *LAA*, *ORL*, *SIDMA*, *J. Graph Theory*, *Algorithmica*, *DCC*, *BLMS*, *Finite Fields Appl.*, *JCSS* | **Mainstream SCI Specialist** · JCR Q1–Q2 (occasional Q3 in low-citation pure math) · 中科院 2 区–3 区 · CCF-B (*JCSS*, *I&C*, *Algorithmica*) | 1.0 – 3.4 | **36** *(7 submitted)* |
| **L1** | **Reputable broad-scope & short-note journals** | *Discrete Mathematics*, *Stat. Probab. Lett.*, *JMAA*, *TCS*, *JCAM*, *Appl. Math. Lett.*, *Arch. Math.*, *Am. Math. Monthly*, *Optim. Lett.* | **Reputable SCI / SCIE** · JCR Q2–Q3 (Q1 in higher-IF numerical/applied niches like *JCAM*/*AML*) · 中科院 3 区–4 区 · CCF-B/C (*TCS*, *IPL*) | 0.6 – 3.0 | **4** *(1 submitted)* |
| **L0** | **Baseline legitimate peer-reviewed journals** | Other non-predatory peer-reviewed journals outside the table | Legitimate peer-reviewed (SCIE / ESCI / Scopus / MathSciNet); **predatory & pay-to-publish journals strictly banned** | varies | 0 |

---

## 2. Why Raw Impact Factor Alone Does Not Match Mathematical Standing

Two concrete examples from our frozen OpenAlex cross-check explain why we never rank mathematics journals by raw Impact Factor / 2-year citedness alone:

1. **Pure vs. Applied citation velocity**: *Transactions of the American Mathematical Society* (OpenAlex 2yr-citedness `2.49`, `h = 296`), *Journal of Combinatorial Theory, Series A* (`2.34`, `h = 131`), and *Discrete & Computational Geometry* (`1.69`, `h = 130`) are undisputed **L3** flagships—yet have lower 2-year citation counts than broader applied/numerical **L1** venues such as *Journal of Computational and Applied Mathematics* (`2.95`) or *Applied Mathematics Letters* (`2.86`).
2. **Citation half-life**: In pure mathematics, foundational proofs are cited steadily for 10–30 years rather than peaking inside the 2-year JCR window. Consequently, mathematicians rely on **editorial selectivity, MathSciNet Mathematical Citation Quotient (MCQ), AMS/SIAM/INFORMS society flagships, and direct paper-to-paper comparison**.

---

## 3. Governance Rules That Prevent Tier Inflation

1. **Frozen Ladder**: Tiers were frozen on `2026-11-24` (with a breadth batch added `2026-11-25` without altering any existing tier). No journal is ever upgraded to make a paper look stronger.
2. **Benchmark-Anchored Gate 3**: A paper earns label `Lx` only after `venue_benchmark.py` fetches ≥5 real 2024–2026 papers from that journal (and ≥5 from a second publisher's journal) via Crossref and a ruthless desk-screen calibrator verifies proof depth, generality, and low/manageable desk-reject risk.
3. **Downward Calibration Is Expected**: High-track projects aiming at L3 routinely bank at L2 or L1 if the proved theorem does not match L3 benchmarks.
4. **Journals Only & Per-Journal Breadth Cap**: Conferences are excluded across all fields; at most 2 in-flight manuscripts may share a primary journal. All 11 submitted manuscripts in this corpus target **11 distinct journals**.

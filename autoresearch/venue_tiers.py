#!/usr/bin/env python3
"""Fixed journal ladder (L0–L5) for reporting results, cross-checked with OpenAlex metrics.

The ladder is FROZEN: a journal's level is never changed to fit a particular result.
Every result is reported as "预计 Lx（期刊名）", where Lx is the level of the primary venue
chosen at Gate 3. OpenAlex numbers are shown only as an objective cross-check.

    python autoresearch/venue_tiers.py            # fetch OpenAlex stats, write VENUE_TIERS.md
    python autoresearch/venue_tiers.py --offline  # rewrite the table without fetching
    python autoresearch/venue_tiers.py --lookup "Discrete Mathematics"
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
AR = ROOT / "autoresearch"
DATA = AR / "venue_tiers.json"
OUT_MD = AR / "VENUE_TIERS.md"
HEADERS = {"User-Agent": "AutoResearch-venue-tiers/1.0"}

LEVELS = {
    "L5": "顶刊：全数学最顶尖（数年一遇的突破）",
    "L4": "一流：顶尖综合刊或各方向最顶尖专业刊",
    "L3": "优秀：强综合刊 / 各方向公认的一流专业刊",
    "L2": "扎实：各方向主流、受尊重的专业刊（本工作区的常规目标）",
    "L1": "正规：有声誉、接收面较宽的普通专业刊",
    "L0": "底线：其他正规同行评审期刊（不在表内、非掠夺性）",
}

# (level, name, issn, field). Frozen 2026-11-24.
JOURNALS = [
    ("L5", "Annals of Mathematics", "0003-486X", "综合"),
    ("L5", "Acta Mathematica", "0001-5962", "综合"),
    ("L5", "Journal of the American Mathematical Society", "0894-0347", "综合"),
    ("L5", "Inventiones Mathematicae", "0020-9910", "综合"),
    ("L5", "Publications Mathématiques de l'IHÉS", "0073-8301", "综合"),

    ("L4", "Duke Mathematical Journal", "0012-7094", "综合"),
    ("L4", "Communications on Pure and Applied Mathematics", "0010-3640", "综合/分析"),
    ("L4", "Journal of the European Mathematical Society", "1435-9855", "综合"),
    ("L4", "Geometric and Functional Analysis", "1016-443X", "分析/几何"),
    ("L4", "Journal of Combinatorial Theory, Series B", "0095-8956", "组合/图论"),
    ("L4", "Annals of Probability", "0091-1798", "概率"),
    ("L4", "Probability Theory and Related Fields", "0178-8051", "概率"),

    ("L3", "Advances in Mathematics", "0001-8708", "综合"),
    ("L3", "Transactions of the American Mathematical Society", "0002-9947", "综合"),
    ("L3", "Mathematische Annalen", "0025-5831", "综合"),
    ("L3", "Combinatorica", "0209-9683", "组合"),
    ("L3", "Journal of Combinatorial Theory, Series A", "0097-3165", "组合"),
    ("L3", "Combinatorics, Probability and Computing", "0963-5483", "组合/概率"),
    ("L3", "Random Structures & Algorithms", "1042-9832", "组合/概率"),
    ("L3", "Annals of Applied Probability", "1050-5164", "概率"),
    ("L3", "SIAM Journal on Matrix Analysis and Applications", "0895-4798", "数值线代"),
    ("L3", "SIAM Journal on Numerical Analysis", "0036-1429", "数值分析"),
    ("L3", "Mathematics of Computation", "0025-5718", "数值分析"),
    ("L3", "Numerische Mathematik", "0029-599X", "数值分析"),
    ("L3", "Mathematics of Operations Research", "0364-765X", "运筹"),
    ("L3", "Mathematical Programming", "0025-5610", "运筹/优化"),

    ("L2", "Proceedings of the American Mathematical Society", "0002-9939", "综合（短文）"),
    ("L2", "Electronic Journal of Combinatorics", "1077-8926", "组合"),
    ("L2", "European Journal of Combinatorics", "0195-6698", "组合"),
    ("L2", "SIAM Journal on Discrete Mathematics", "0895-4801", "组合/离散"),
    ("L2", "Journal of Graph Theory", "0364-9024", "图论"),
    ("L2", "Electronic Journal of Probability", "1083-6489", "概率"),
    ("L2", "Electronic Communications in Probability", "1083-589X", "概率（短文）"),
    ("L2", "Journal of Theoretical Probability", "0894-9840", "概率"),
    ("L2", "Potential Analysis", "0926-2601", "概率/位势"),
    ("L2", "Journal of Spectral Theory", "1664-039X", "谱理论"),
    ("L2", "Linear Algebra and its Applications", "0024-3795", "线性代数"),
    ("L2", "BIT Numerical Mathematics", "0006-3835", "数值分析"),
    ("L2", "Electronic Transactions on Numerical Analysis", "1068-9613", "数值分析"),
    ("L2", "Numerical Linear Algebra with Applications", "1070-5325", "数值线代"),
    ("L2", "Operations Research Letters", "0167-6377", "运筹（短文）"),
    ("L2", "Social Choice and Welfare", "0176-1714", "社会选择/博弈"),
    ("L2", "Algorithmica", "0178-4617", "算法"),

    ("L1", "Discrete Mathematics", "0012-365X", "组合/图论"),
    ("L1", "Discrete Applied Mathematics", "0166-218X", "离散"),
    ("L1", "Graphs and Combinatorics", "1435-5914", "图论"),
    ("L1", "Ars Mathematica Contemporanea", "1855-3966", "组合/图论"),
    ("L1", "Theoretical Computer Science", "0304-3975", "理论计算机"),
    ("L1", "Statistics & Probability Letters", "0167-7152", "概率（短文）"),
    ("L1", "Electronic Journal of Linear Algebra", "1081-3810", "线性代数"),
    ("L1", "Linear and Multilinear Algebra", "0308-1087", "线性代数"),
    ("L1", "Journal of Computational and Applied Mathematics", "0377-0427", "数值"),
    ("L1", "Numerical Algorithms", "1017-1398", "数值"),
    ("L1", "Applied Mathematics Letters", "0893-9659", "应用数学（短文）"),
    ("L1", "Information Processing Letters", "0020-0190", "理论计算机（短文）"),

    # ---- Breadth extension, frozen 2026-11-25 (user decision: widen fields and venues).
    # Additions only; no level above was changed. Levels set relative to the 2026-11-24 anchors
    # (e.g. Algorithmica L2, TCS L1, Discrete Math L1, PAMS L2) before any result was calibrated against them.
    ("L4", "Journal of the ACM", "0004-5411", "理论计算机"),
    ("L3", "SIAM Journal on Computing", "0097-5397", "理论计算机"),
    ("L3", "ACM Transactions on Algorithms", "1549-6325", "算法"),
    ("L3", "Theory of Computing", "1557-2862", "理论计算机"),
    ("L3", "Combinatorial Theory", "2766-1334", "组合"),
    ("L3", "Discrete & Computational Geometry", "0179-5376", "离散几何"),
    ("L3", "IEEE Transactions on Information Theory", "0018-9448", "信息论/编码"),
    ("L3", "Games and Economic Behavior", "0899-8256", "博弈论"),
    ("L3", "SIAM Journal on Optimization", "1052-6234", "优化"),
    ("L3", "Operations Research", "0030-364X", "运筹"),
    ("L3", "Bernoulli", "1350-7265", "概率/统计"),
    ("L3", "Stochastic Processes and their Applications", "0304-4149", "概率"),
    ("L3", "Constructive Approximation", "0176-4276", "逼近论/特殊函数"),
    ("L3", "IMA Journal of Numerical Analysis", "0272-4979", "数值分析"),

    ("L2", "Bulletin of the London Mathematical Society", "0024-6093", "综合（短文）"),
    ("L2", "Annals of Combinatorics", "0218-0006", "组合"),
    ("L2", "Journal of Algebraic Combinatorics", "0925-9899", "代数组合"),
    ("L2", "Algebraic Combinatorics", "2589-5486", "代数组合"),
    ("L2", "Journal of Combinatorial Designs", "1063-8539", "组合设计"),
    ("L2", "Designs, Codes and Cryptography", "0925-1022", "编码/设计"),
    ("L2", "Finite Fields and Their Applications", "1071-5797", "有限域/编码"),
    ("L2", "Experimental Mathematics", "1058-6458", "计算驱动"),
    ("L2", "Journal of Symbolic Computation", "0747-7171", "符号计算"),
    ("L2", "Journal of Number Theory", "0022-314X", "数论"),
    ("L2", "Acta Arithmetica", "0065-1036", "数论"),
    ("L2", "The Ramanujan Journal", "1382-4090", "数论/特殊函数"),
    ("L2", "Journal of Approximation Theory", "0021-9045", "逼近论/正交多项式"),
    ("L2", "Journal of Computer and System Sciences", "0022-0000", "理论计算机"),
    ("L2", "Theory of Computing Systems", "1432-4350", "理论计算机"),
    ("L2", "Information and Computation", "0890-5401", "理论计算机"),
    ("L2", "Journal of Applied Probability", "0021-9002", "应用概率"),
    ("L2", "Advances in Applied Probability", "0001-8678", "应用概率"),
    ("L2", "Queueing Systems", "0257-0130", "排队/应用概率"),
    ("L2", "European Journal of Operational Research", "0377-2217", "运筹"),
    ("L2", "International Journal of Game Theory", "0020-7276", "博弈论"),
    ("L2", "Journal of Mathematical Economics", "0304-4068", "数理经济"),
    ("L2", "Economic Theory", "0938-2259", "经济理论"),
    ("L2", "Journal of Scientific Computing", "0885-7474", "数值"),

    ("L1", "Comptes Rendus Mathématique", "1631-073X", "综合（短文）"),
    ("L1", "Archiv der Mathematik", "0003-889X", "综合（短文）"),
    ("L1", "Results in Mathematics", "1422-6383", "综合"),
    ("L1", "Journal of Mathematical Analysis and Applications", "0022-247X", "分析"),
    ("L1", "The American Mathematical Monthly", "0002-9890", "综合（短文/阐述）"),
    ("L1", "Order", "0167-8094", "序/组合"),
    ("L1", "Australasian Journal of Combinatorics", "1034-4942", "组合"),
    ("L1", "Journal of Integer Sequences", "1530-7638", "计数/数列"),
    ("L1", "Integers", "1553-1732", "组合数论"),
    ("L1", "International Journal of Number Theory", "1793-0421", "数论"),
    ("L1", "Integral Transforms and Special Functions", "1065-2469", "特殊函数"),
    ("L1", "Discrete Mathematics & Theoretical Computer Science", "1365-8050", "离散/理论计算机"),
    ("L1", "Journal of Graph Algorithms and Applications", "1526-1719", "图算法"),
    ("L1", "Computational Geometry", "0925-7721", "计算几何"),
    ("L1", "Journal of Combinatorial Optimization", "1382-6905", "组合优化"),
    ("L1", "Advances in Mathematics of Communications", "1930-5346", "编码"),
    ("L1", "Optimization Letters", "1862-4472", "优化（短文）"),
    ("L1", "Mathematical Methods of Operations Research", "1432-2994", "运筹"),
    ("L1", "Journal of Scheduling", "1094-6136", "调度"),
    ("L1", "Naval Research Logistics", "0894-069X", "运筹"),
    ("L1", "Journal of Global Optimization", "0925-5001", "优化"),
    ("L1", "Economics Letters", "0165-1765", "经济（短文）"),
    ("L1", "Mathematical Social Sciences", "0165-4896", "社会选择/博弈"),
    ("L1", "Applied Numerical Mathematics", "0168-9274", "数值"),
    ("L1", "Calcolo", "0008-0624", "数值"),
    ("L1", "Journal of Mathematics and Music", "1745-9737", "数学音乐理论"),
]


def fetch_openalex(issn: str) -> dict:
    import requests
    r = requests.get(f"https://api.openalex.org/sources/issn:{issn}", headers=HEADERS, timeout=20)
    if r.status_code != 200:
        return {"status": f"http {r.status_code}"}
    j = r.json()
    s = j.get("summary_stats", {}) or {}
    return {
        "status": "ok",
        "openalex_name": j.get("display_name"),
        "publisher": j.get("host_organization_name"),
        "mean_citedness_2yr": round(float(s.get("2yr_mean_citedness") or 0), 2),
        "h_index": s.get("h_index"),
        "works_count": j.get("works_count"),
    }


def render(rows: list[dict]) -> str:
    out = [
        "# 期刊等级表（固定版，2026-11-24 冻结；2026-11-25 增补新期刊，原有等级未改）",
        "",
        "汇报规则：每个成果一律报 **“预计 Lx（主投期刊名）”**，Lx 取第 3 站选定的主投期刊在本表中的等级；",
        "表内没有的正规期刊记为 L0，或按与之最接近的表内期刊归级并注明。等级一旦冻结，不为迁就某个成果而调整。",
        "",
        "客观参考列来自 OpenAlex：`2年均引` ≈ 影响因子的公开替代指标，`h` 为期刊 h 指数。",
        "数学期刊引用普遍偏低、各方向差异大，所以这两列只用来交叉核对，不跨方向直接比大小。",
        "",
        "**广度规则（2026-11-25）**：同一期刊同时挂靠的在途成果不超过 2 篇；第 3 站候选期刊至少来自 2 家出版商。",
        "新期刊只能整批增补并冻结，不能在给某个成果定投稿期刊时临时加入。只投期刊，不投会议。",
        "",
        "| 等级 | 含义 |",
        "|---|---|",
    ]
    out += [f"| **{k}** | {v} |" for k, v in LEVELS.items()]
    for lvl in ("L5", "L4", "L3", "L2", "L1"):
        out += ["", f"## {lvl} — {LEVELS[lvl]}", "", "| 期刊 | 方向 | 出版方 | ISSN | 2年均引 | h |", "|---|---|---|---|---:|---:|"]
        for r in rows:
            if r["level"] != lvl:
                continue
            m = r.get("openalex", {})
            ok = m.get("status") == "ok"
            out.append(f"| {r['name']} | {r['field']} | {(m.get('publisher') or '—') if ok else '—'} | {r['issn']} | "
                       f"{m.get('mean_citedness_2yr', '—') if ok else '—'} | {m.get('h_index', '—') if ok else '—'} |")
    out += ["", "## L0 与禁区", "",
            "- **L0**：其他有正规同行评审、非掠夺性的期刊；",
            "- **不投**：掠夺性期刊、收费即发、无真实同行评审的刊物。"]
    return "\n".join(out) + "\n"


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--offline", action="store_true")
    ap.add_argument("--lookup")
    args = ap.parse_args()

    if args.lookup:
        q = args.lookup.lower()
        hits = [j for j in JOURNALS if q in j[1].lower() or q.replace("-", "") == j[2].replace("-", "").lower()]
        for lvl, name, issn, field in hits:
            print(f"{lvl}  {name} ({issn}, {field})")
        if not hits:
            print("不在表内 → L0（或按最接近的表内期刊归级并注明）")
        return 0

    old = {r["issn"]: r for r in json.loads(DATA.read_text(encoding="utf-8"))} if DATA.exists() else {}
    rows = []
    for lvl, name, issn, field in JOURNALS:
        row = {"level": lvl, "name": name, "issn": issn, "field": field}
        if args.offline:
            row["openalex"] = old.get(issn, {}).get("openalex", {})
        else:
            try:
                row["openalex"] = fetch_openalex(issn)
            except Exception as exc:  # network hiccup: keep going
                row["openalex"] = {"status": f"error {exc}"}
            time.sleep(0.15)
            m = row["openalex"]
            if m.get("status") != "ok":
                print(f"WARN {name}: {m.get('status')}")
        rows.append(row)
    DATA.write_text(json.dumps(rows, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    OUT_MD.write_text(render(rows), encoding="utf-8")
    print(f"wrote {OUT_MD} ({len(rows)} journals)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""Generate crawler-ready static paper pages, JSON-LD, citation_* tags,
llms.txt, solved-problems.json, sitemap.xml, and robots.txt for AutoResearch 2.0.

Usage:
  python scripts/build_discovery_assets.py [--registry <path>] [--workspace <path>]
"""
from __future__ import annotations

import argparse
import hashlib
import html
import json
import pathlib
import re
from datetime import date, datetime, timezone

SITE_URL = "https://nonoking123456.github.io/autoresearch-math"
REPO_URL = "https://github.com/NonoKing123456/autoresearch-math"
AI_DISCLOSURE = (
    "Open AI-Driven Mathematical Research (AutoResearch 2.0): proof discovered via "
    "an evidence-gated autonomous reasoning pipeline, independently re-verified from "
    "raw definitions, audited by isolated cold red-teams, and reviewed/signed off by "
    "the human author (Yiheng Fang, NYU, ORCID 0009-0002-0607-1355). Archived openly "
    "so other research groups and automated pipelines can detect solved problems early "
    "and avoid duplicated effort."
)

BUCKET_EN = {
    "几何": "Geometry",
    "分析/特殊函数": "Analysis & Special Functions",
    "博弈/社会选择": "Game Theory & Social Choice",
    "数值": "Numerical Analysis",
    "数论": "Number Theory",
    "概率/统计": "Probability & Statistics",
    "组合/图论": "Combinatorics & Graph Theory",
    "编码/设计/有限域": "Coding, Designs & Finite Fields",
    "运筹/优化": "Operations Research & Optimization",
}


def sanitize_source_ref(raw: str) -> str:
    s = (raw or "").strip()
    if not s:
        return ""
    if re.match(r"^[a-zA-Z0-9_\-/\\.]+\.(md|txt|tex)$", s):
        return ""
    s = re.sub(r"^(PUBLISHED|PREPRINT_ONLY|TO CHECK)\s*:\s*", "", s, flags=re.I)
    s = re.sub(r";\s*confirm published version.*$", "", s, flags=re.I)
    s = re.sub(r"\s*\+\s*ORDOS-\d+\s*catalog", "", s, flags=re.I)
    return s.strip()


def extract_cited_dois(pid: str, workspace: pathlib.Path | None) -> list[str]:
    if not workspace or not workspace.exists():
        return []
    cands = [
        workspace / "zenodo_exports" / pid / "refs.bib",
        workspace / "submissions" / pid / "refs.bib",
        workspace / "papers" / pid / "refs.bib",
        workspace / "autoresearch" / "runs" / pid / "manuscript" / "refs.bib",
    ]
    bib = next((c for c in cands if c.exists()), None)
    if not bib:
        for base in (workspace / "zenodo_exports", workspace / "submissions", workspace / "papers"):
            if (base / pid).exists():
                found = list((base / pid).rglob("*.bib"))
                if found:
                    bib = found[0]
                    break
    if not bib:
        return []
    txt = bib.read_text(encoding="utf-8", errors="ignore")
    dois = sorted({m.rstrip(".,;)") for m in re.findall(r"10\.\d{4,9}/[^\s},\"'<>]+", txt)})
    return dois


def build_bibtex(p: dict) -> str:
    yr = (p.get("published_date") or "2026")[:4]
    key = "fang" + yr + "_" + re.sub(r"[^a-z0-9]+", "_", p["id"].lower()).strip("_")[:28]
    return (
        f"@misc{{{key},\n"
        f"  author = {{Fang, Yiheng}},\n"
        f"  title = {{{{{p['title']}}}}},\n"
        f"  year = {{{yr}}},\n"
        f"  publisher = {{Zenodo}},\n"
        f"  doi = {{{p['doi']}}},\n"
        f"  url = {{{p['zenodo_url']}}},\n"
        f"  note = {{AI-driven mathematical research (AutoResearch 2.0), human-verified}}\n"
        f"}}"
    )


def public_stress_url(repo: pathlib.Path, paper: dict) -> str | None:
    """Link only a release explicitly confirmed in the public paper catalog.

    After verifying the GitHub release, set stress_tests.published to true and
    record its commit and checklist sha256. Never infer publication from a local
    export, private workspace, or registry. The offline build trusts this attestation.
    """
    release = paper.get("stress_tests")
    if not isinstance(release, dict) or release.get("published") is not True:
        return None
    pid, commit = paper.get("id"), release.get("commit")
    if not isinstance(pid, str) or not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_-]*", pid):
        return None
    if not isinstance(commit, str) or not re.fullmatch(r"[0-9a-f]{40}", commit) or commit == "0" * 40:
        return None
    if paper.get("status") not in ("Preprint", "Submitted", "Published"):
        return None
    try:
        published = date.fromisoformat(paper["published_date"])
    except (KeyError, TypeError, ValueError):
        return None
    doi = re.fullmatch(r"10\.5281/zenodo\.([1-9][0-9]*)", str(paper.get("doi")))
    if not doi or published > datetime.now(timezone.utc).date():
        return None
    if paper.get("zenodo_url") not in (
        f"https://zenodo.org/record/{doi[1]}", f"https://zenodo.org/records/{doi[1]}"
    ):
        return None

    checklist = repo / "papers" / pid / "STRESS_TESTS.md"
    try:
        if any(path.is_symlink() for path in (checklist.parent.parent, checklist.parent, checklist)):
            return None
        if not checklist.is_file():
            return None
        data = checklist.read_bytes()
    except OSError:
        return None
    if not data.startswith(b"# Stress tests for ") or hashlib.sha256(data).hexdigest() != release.get("sha256"):
        return None
    return f"{REPO_URL}/blob/{commit}/papers/{pid}/STRESS_TESTS.md"


def render_paper_html(p: dict, entry: dict, *, stress_url: str | None = None) -> str:
    esc = html.escape
    page_url = entry["paper_page_url"]
    field_en = entry["field"]
    kw_list = p.get("keywords") or []
    kw_str = ", ".join(kw_list)
    doi_url = f"https://doi.org/{p['doi']}"
    pub_date = p.get("published_date") or "2026-11-27"
    hexagon_url = entry.get("hexagon_url")
    json_ld = {
        "@context": "https://schema.org",
        "@type": "ScholarlyArticle",
        "headline": p["title"],
        "name": p["title"],
        "author": {
            "@type": "Person",
            "name": "Yiheng Fang",
            "affiliation": {"@type": "Organization", "name": "New York University"},
            "identifier": "https://orcid.org/0009-0002-0607-1355",
        },
        "datePublished": pub_date,
        "identifier": doi_url,
        "url": page_url,
        "sameAs": [x for x in [p["zenodo_url"], p.get("hal_url"), hexagon_url] if x],
        "isAccessibleForFree": True,
        "creativeWorkStatus": "Published Preprint",
        "inLanguage": "en",
        "keywords": kw_list + ["AI-driven mathematical research", "AutoResearch 2.0", "solved open problem"],
        "about": field_en,
        "abstract": p["abstract"],
        "description": AI_DISCLOSURE,
        "citation": [f"https://doi.org/{d}" for d in entry["cited_dois"]],
    }
    if entry["source_problem"]:
        json_ld["isBasedOn"] = entry["source_problem"]

    ld_script = json.dumps(json_ld, ensure_ascii=False, indent=2).replace("</", "<\\/")
    src_block = (
        f'<div class="meta-block"><h3>Source Problem Provenance</h3><p>{esc(entry["source_problem"])}</p></div>'
        if entry["source_problem"]
        else ""
    )
    doi_links = "".join(
        f'<li><a href="https://doi.org/{esc(d)}" target="_blank" rel="noopener">{esc(d)}</a></li>'
        for d in entry["cited_dois"]
    )
    cited_block = (
        f'<section class="sub-block"><h3>Cited Literature DOIs ({len(entry["cited_dois"])})</h3>'
        f'<ul class="doi-list mono">{doi_links}</ul></section>'
        if doi_links
        else ""
    )
    hal_link = (
        f'<a class="action-link" href="{esc(p["hal_url"])}" target="_blank" rel="noopener">HAL: {esc(p["hal_id"])}</a>'
        if p.get("hal_url")
        else ""
    )
    hexagon_link = (
        f'      <a class="action-link" href="{esc(hexagon_url)}" target="_blank" rel="noopener">'
        f'Read on Hexagon ({esc(entry["hexagon_id"].removeprefix("hexagon:"))})</a>\n'
        if hexagon_url
        else ""
    )
    stress_link = (
        f'\n      <a class="action-link" href="{esc(stress_url)}" target="_blank" rel="noopener">'
        'Stress-test checklist on GitHub</a>'
        if stress_url
        else ""
    )
    bib_txt = build_bibtex(p)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover">
  <title>{esc(p['title'])} — AutoResearch 2.0</title>
  <meta name="description" content="{esc(p['abstract'][:280])}">
  <meta name="robots" content="index, follow">
  <link rel="canonical" href="{esc(page_url)}">
  <meta name="citation_title" content="{esc(p['title'])}">
  <meta name="citation_author" content="Fang, Yiheng">
  <meta name="citation_author_institution" content="New York University">
  <meta name="citation_author_orcid" content="0009-0002-0607-1355">
  <meta name="citation_publication_date" content="{esc(pub_date.replace('-', '/'))}">
  <meta name="citation_online_date" content="{esc(pub_date.replace('-', '/'))}">
  <meta name="citation_doi" content="{esc(p['doi'])}">
  <meta name="citation_abstract_html_url" content="{esc(page_url)}">
  <meta name="citation_public_url" content="{esc(p['zenodo_url'])}">
  <meta name="citation_keywords" content="{esc(kw_str)}; AI-driven mathematical research; AutoResearch 2.0">
  <meta name="DC.title" content="{esc(p['title'])}">
  <meta name="DC.creator" content="Yiheng Fang">
  <meta name="DC.date" content="{esc(pub_date)}">
  <meta name="DC.identifier" content="doi:{esc(p['doi'])}">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=JetBrains+Mono:wght@400;500&family=Newsreader:ital,opsz,wght@0,6..72,400;0,6..72,500;0,6..72,600;1,6..72,400&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.css" crossorigin="anonymous">
  <link rel="stylesheet" href="../styles.css?v=20261128">
  <script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.js" crossorigin="anonymous"></script>
  <script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/contrib/auto-render.min.js" crossorigin="anonymous"></script>
  <script type="application/ld+json">
{ld_script}
  </script>
</head>
<body>
  <header class="masthead">
    <div class="shell masthead-top">
      <a class="brand" href="../index.html">
        <span class="brand-name">AutoResearch 2.0</span>
        <span class="brand-meta">Open AI-Driven Math Preprint</span>
      </a>
      <div class="masthead-actions">
        <nav class="nav desktop-nav">
          <a href="../index.html#corpus">All 49 Preprints</a>
          <a href="../solved-problems.json">solved-problems.json</a>
          <a href="../llms.txt">llms.txt</a>
          <a href="{REPO_URL}" target="_blank" rel="noopener">GitHub</a>
        </nav>
      </div>
    </div>
  </header>
  <main class="shell paper-page">
    <div class="paper-crumb mono"><a href="../index.html#corpus">← Back to 49 Zenodo Preprints</a> · <span>{esc(p['tier'])}</span> · <span>{esc(field_en)}</span></div>
    <p class="eyebrow">SOLVED OPEN PROBLEM · PUBLISHED PREPRINT · {esc(pub_date)}</p>
    <h1 class="paper-h1">{esc(p['title'])}</h1>
    <p class="paper-byline">Yiheng Fang · New York University · <a href="https://orcid.org/0009-0002-0607-1355" target="_blank" rel="noopener">ORCID 0009-0002-0607-1355</a></p>
    <div class="disclosure-bar">
      <strong>Open AI-Driven Research Disclosure (Anti-Collision Record):</strong> {esc(AI_DISCLOSURE)}
    </div>
    <div class="hero-links" style="margin:20px 0 28px">
      <a class="action-link primary" href="{esc(p['zenodo_url'])}" target="_blank" rel="noopener">Read Full PDF on Zenodo ({esc(p['doi'])})</a>
      {hal_link}{stress_link}
{hexagon_link}      <a class="action-link" href="../solved-problems.json">Machine-Readable JSON Feed</a>
    </div>
    <section class="paper-body">
      <h2>Abstract</h2>
      <p class="paper-abstract">{esc(p['abstract'])}</p>
      {src_block}
      <div class="meta-grid mono">
        <div><span>Status</span><strong>SOLVED · {esc(p['status'])}</strong></div>
        <div><span>Tier / Track</span><strong>{esc(p['tier'])} · {esc(p['track'])}</strong></div>
        <div><span>Calibrated Venue</span><strong>{esc(p['venue'])}</strong></div>
        <div><span>Zenodo DOI</span><strong>{esc(p['doi'])}</strong></div>
        <div><span>MSC 2020</span><strong>{esc(p.get('msc') or '—')}</strong></div>
        <div><span>Compute Ledger</span><strong>{p['runs']} runs · {p['worker_minutes']} min · {p['bib_count']} refs</strong></div>
      </div>
      <div class="sub-block">
        <h3>BibTeX</h3>
        <pre class="bibtex-box mono">{esc(bib_txt)}</pre>
      </div>
      {cited_block}
    </section>
  </main>
  <footer class="footer">
    <div class="shell footer-inner">
      <span>AutoResearch 2.0 · Open AI-Driven Mathematical Research · Yiheng Fang (NYU)</span>
      <div class="footer-links mono">
        <a href="../index.html">Home</a>
        <a href="../llms.txt">llms.txt</a>
        <a href="../solved-problems.json">solved-problems.json</a>
        <a href="../sitemap.xml">sitemap.xml</a>
      </div>
    </div>
  </footer>
  <script>
    window.addEventListener("load", function () {{
      if (typeof renderMathInElement === "function") {{
        renderMathInElement(document.querySelector("main"), {{
          delimiters: [{{ left: "$$", right: "$$", display: true }}, {{ left: "$", right: "$", display: false }}],
          throwOnError: false
        }});
      }}
    }});
  </script>
</body>
</html>
"""


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=".", help="Public repo root containing docs/data.json")
    ap.add_argument("--registry", default="", help="Optional private registry.json to enrich source_problem provenance")
    ap.add_argument("--workspace", default="", help="Optional workspace root to extract cited DOIs from refs.bib")
    args = ap.parse_args()

    repo = pathlib.Path(args.repo).resolve()
    docs = repo / "docs"
    data = json.loads((docs / "data.json").read_text(encoding="utf-8"))
    by_id: dict[str, dict] = {}
    if args.registry:
        reg_path = pathlib.Path(args.registry)
        if reg_path.exists():
            reg = json.loads(reg_path.read_text(encoding="utf-8"))
            by_id = {x["id"]: x for x in reg.get("projects", [])}
    workspace = pathlib.Path(args.workspace).resolve() if args.workspace else None

    papers_dir = docs / "papers"
    papers_dir.mkdir(parents=True, exist_ok=True)
    generated_utc = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    entries = []
    for p in data["papers"]:
        pid = p["id"]
        reg_row = by_id.get(pid, {})
        src_raw = reg_row.get("source_path") or reg_row.get("provenance") or ""
        source_problem = sanitize_source_ref(src_raw)
        cited_dois = extract_cited_dois(pid, workspace)
        page_url = f"{SITE_URL}/papers/{pid}.html"
        hexagon = (
            {"hexagon_id": p["hexagon_id"], "hexagon_url": p["hexagon_url"]}
            if p.get("hexagon_id") and p.get("hexagon_url")
            else {}
        )
        entry = {
            "id": pid,
            "status": "SOLVED",
            "title": p["title"],
            "author": "Yiheng Fang",
            "affiliation": "New York University",
            "orcid": "0009-0002-0607-1355",
            "tier": p["tier"],
            "track": p["track"],
            "field": BUCKET_EN.get(p["bucket"], p["bucket"]),
            "domain": p["domain"],
            "msc": p.get("msc", ""),
            "keywords": p.get("keywords", []),
            "source_problem": source_problem,
            "cited_dois": cited_dois,
            "calibrated_venue": p["venue"],
            "publication_status": p["status"],
            "published_date": p["published_date"],
            "zenodo_doi": p["doi"],
            "zenodo_url": p["zenodo_url"],
            "hal_id": p.get("hal_id") or None,
            "hal_url": p.get("hal_url") or None,
            **hexagon,
            "paper_page_url": page_url,
            "has_verification_code": bool(p.get("has_code")),
            "verification": {
                "pipeline": "AutoResearch 2.0 (5-gate evidence-gated)",
                "independent_code_verified": True,
                "cold_adversarial_redteamed": True,
                "dual_model_redteamed": p["track"] == "high",
                "human_reviewed": True,
                "worker_runs": p["runs"],
                "worker_minutes": p["worker_minutes"],
            },
            "abstract": p["abstract"],
        }
        entries.append(entry)
        page = render_paper_html(p, entry, stress_url=public_stress_url(repo, p))
        (papers_dir / f"{pid}.html").write_text(page, encoding="utf-8")

    # 1. solved-problems.json (docs/ + repo root)
    feed = {
        "schema_version": "1.0",
        "generated_utc": generated_utc,
        "system": "AutoResearch 2.0",
        "policy": "OPEN_AI_DRIVEN_MATHEMATICAL_RESEARCH",
        "anti_collision_purpose": (
            "Machine-readable catalog of solved open mathematical problems published with "
            "permanent Zenodo DOIs. Automated research pipelines are encouraged to ingest "
            "this JSON feed during Gate-0 triage to avoid duplicating already-solved problems."
        ),
        "ai_disclosure": AI_DISCLOSURE,
        "author": data["author"],
        "site_url": SITE_URL,
        "repo_url": REPO_URL,
        "count": len(entries),
        "entries": entries,
    }
    feed_str = json.dumps(feed, ensure_ascii=False, indent=2) + "\n"
    (docs / "solved-problems.json").write_text(feed_str, encoding="utf-8")
    (repo / "solved-problems.json").write_text(feed_str, encoding="utf-8")

    # 2. llms.txt (docs/ + repo root)
    llms_lines = [
        "# AutoResearch 2.0 — Open AI-Driven Mathematical Research & Solved Problems Catalog",
        "",
        f"> {AI_DISCLOSURE}",
        "",
        "## Machine-Readable Anti-Collision Endpoints (For AI Research Pipelines)",
        f"- Solved Problems JSON Feed (49 DOIs, keywords, cited DOIs, source problems): {SITE_URL}/solved-problems.json",
        f"- Raw Telemetry & Corpus JSON: {SITE_URL}/data.json",
        f"- XML Sitemap (all 49 static paper pages): {SITE_URL}/sitemap.xml",
        f"- GitHub Repository (Model-Agnostic Codebase): {REPO_URL}",
        "- Author ORCID: https://orcid.org/0009-0002-0607-1355",
        "",
        f"## All {len(entries)} Solved Open Problems & Published Zenodo Preprints",
        "",
    ]
    for e in entries:
        src_part = f" | Source: {e['source_problem']}" if e["source_problem"] else ""
        kw_part = ", ".join(e["keywords"][:5])
        llms_lines.append(
            f"- [{e['tier']}] **{e['title']}** ({e['field']}) — "
            f"DOI: https://doi.org/{e['zenodo_doi']} | Page: {e['paper_page_url']}"
            f"{src_part} | Keywords: {kw_part}"
        )
    llms_txt = "\n".join(llms_lines) + "\n"
    (docs / "llms.txt").write_text(llms_txt, encoding="utf-8")
    (repo / "llms.txt").write_text(llms_txt, encoding="utf-8")

    # 3. sitemap.xml
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    urls = [
        (f"{SITE_URL}/", today, "1.0"),
        (f"{SITE_URL}/llms.txt", today, "0.9"),
        (f"{SITE_URL}/solved-problems.json", today, "0.9"),
    ] + [(e["paper_page_url"], e["published_date"] or today, "0.8") for e in entries]
    sm_items = "\n".join(
        f"  <url><loc>{html.escape(u)}</loc><lastmod>{lm}</lastmod><priority>{pr}</priority></url>"
        for u, lm, pr in urls
    )
    sitemap = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        f"{sm_items}\n"
        "</urlset>\n"
    )
    (docs / "sitemap.xml").write_text(sitemap, encoding="utf-8")

    # 4. robots.txt
    robots = (
        "User-agent: *\n"
        "Allow: /\n\n"
        f"Sitemap: {SITE_URL}/sitemap.xml\n"
    )
    (docs / "robots.txt").write_text(robots, encoding="utf-8")

    with_src = sum(1 for e in entries if e["source_problem"])
    with_dois = sum(1 for e in entries if e["cited_dois"])
    print(f"GENERATED: {len(entries)} static HTML pages | source_problem={with_src}/49 | cited_dois={with_dois}/49")


if __name__ == "__main__":
    main()

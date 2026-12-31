#!/usr/bin/env python3
"""Generate crawler-ready static paper pages, JSON-LD, citation_* tags,
llms.txt, solved-problems.json, sitemap.xml, and robots.txt for AutoResearch.

Usage:
  python scripts/build_discovery_assets.py [--registry <path>] [--workspace <path>]
"""
from __future__ import annotations

import argparse
import html
import json
import pathlib
import re
from datetime import datetime, timezone

SITE_URL = "https://nonoking123456.github.io/autoresearch-math"
REPO_URL = "https://github.com/NonoKing123456/autoresearch-math"
AI_DISCLOSURE = (
    "Open AI-Driven Mathematical Research (AutoResearch): proof discovered via "
    "an evidence-gated autonomous reasoning pipeline, independently re-verified from "
    "raw definitions, and audited by isolated cold red-teams. Curated and archived openly "
    "by Yiheng Fang (NYU, ORCID 0009-0002-0607-1355), with per-paper human review status "
    "recorded in each verification dossier so other research groups and automated pipelines "
    "can inspect proofs and avoid duplicated effort."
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


def _trim_balanced_url(u: str) -> str:
    u = u.rstrip(".,;:")
    while u.endswith(")") and u.count(")") > u.count("("):
        u = u[:-1]
    return u.rstrip(".,;:")


def extract_cited_dois(pid: str, workspace: pathlib.Path | None) -> list[str]:
    if not workspace or not workspace.exists():
        return []
    cands = [
        workspace / "AutoResearch-TopTier" / "ready_to_submit" / pid / "refs.bib",
        workspace / "AutoResearch-Slim" / "ready_to_submit" / pid / "refs.bib",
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
    dois = sorted({_trim_balanced_url(m) for m in re.findall(r"10\.\d{4,9}/[^\s},\"'<>]+", txt)})
    return dois


TRACK_LABELS = {
    "toptier": "Top-Tier Sprint",
    "slim": "Slim",
    "high": "High Track",
    "standard": "Standard Track",
}


def plural(n: int, singular: str, pl: str | None = None) -> str:
    return f"{n} {singular if n == 1 else (pl or singular + 's')}"


def build_bibtex(p: dict) -> str:
    yr = (p.get("published_date") or "2026")[:4]
    key = "fang" + yr + "_" + re.sub(r"[^a-z0-9]+", "_", p["id"].lower()).strip("_")[:28]
    if p.get("doi"):
        return (
            f"@misc{{{key},\n"
            f"  author = {{Fang, Yiheng}},\n"
            f"  title = {{{{{p['title']}}}}},\n"
            f"  year = {{{yr}}},\n"
            f"  publisher = {{Zenodo}},\n"
            f"  doi = {{{p['doi']}}},\n"
            f"  url = {{{p['zenodo_url']}}},\n"
            f"  note = {{AI-driven mathematical research (AutoResearch), verification dossier archived on GitHub}}\n"
            f"}}"
        )
    url_val = f"{SITE_URL}/papers/{p['id']}.html"
    return (
        f"@misc{{{key},\n"
        f"  author = {{Fang, Yiheng}},\n"
        f"  title = {{{{{p['title']}}}}},\n"
        f"  year = {{{yr}}},\n"
        f"  howpublished = {{AutoResearch Open Preprint (Zenodo DOI queued)}},\n"
        f"  url = {{{url_val}}},\n"
        f"  note = {{AI-driven mathematical research (AutoResearch), verification dossier archived on GitHub}}\n"
        f"}}"
    )


def render_dossier_html(dossier: dict | None) -> str:
    if not dossier:
        return ""
    esc = html.escape

    def rich_text(s: str) -> str:
        raw = str(s or "").replace("C_m □ C_n", r"$C_m \mathbin{\square} C_n$")
        out = esc(raw)
        # 1. Markdown links [label](https://...) allowing balanced parens inside URL (e.g. Elsevier DOIs)
        links: list[str] = []
        def _keep_md(m):
            idx = len(links)
            links.append(f'<a href="{m.group(2)}" target="_blank" rel="noopener">{m.group(1)}</a>')
            return f"@@LINK{idx}@@"
        out = re.sub(r"\[([^\]]+)\]\((https?://(?:[^\s()<>]|\([^\s()<>]*\))+)\)", _keep_md, out)
        # 2. Bare URLs with balanced parentheses
        def _keep_url(m):
            raw_u = m.group(0)
            u = _trim_balanced_url(raw_u)
            trail = raw_u[len(u):]
            idx = len(links)
            links.append(f'<a href="{u}" target="_blank" rel="noopener">{u}</a>')
            return f"@@LINK{idx}@@{trail}"
        out = re.sub(r"https?://(?:[^\s<>()]|\([^\s<>()]*\))+", _keep_url, out)
        # 3. Inline bold and code
        out = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", out)
        out = re.sub(r"`([^`]+)`", r"<code>\1</code>", out)
        for idx, tag in enumerate(links):
            out = out.replace(f"@@LINK{idx}@@", tag)
        return out

    v_verdict = dossier.get("verify_verdict") or "PASS"
    n_rt = int(dossier.get("redteam_count") or 0)
    n_red = int(dossier.get("reductions_ruled_out") or 0)
    n_steps = len(dossier.get("human_reading_map") or [])
    v_scripts = dossier.get("verify_scripts") or []
    n_sc = len(v_scripts)

    pills = [
        f'<span class="dossier-pill pass" data-en="Code Verify: {esc(v_verdict)}" data-zh="代码验算：{esc(v_verdict)}">Code Verify: {esc(v_verdict)}</span>',
        f'<span class="dossier-pill pass" data-en="Cold Audits: {n_rt}" data-zh="独立冷审：{n_rt} 轮">Cold Audits: {n_rt}</span>',
    ]
    if n_red > 0:
        pills.append(f'<span class="dossier-pill" data-en="Prior Work Checked: {n_red}" data-zh="先例与归约核查：{n_red} 项">Prior Work Checked: {n_red}</span>')
    if n_steps > 0:
        pills.append(f'<span class="dossier-pill" data-en="Key Steps Audited: {n_steps}" data-zh="关键步骤核查：{n_steps} 步">Key Steps Audited: {n_steps}</span>')
    pills.append(f'<span class="dossier-pill" data-en="Runnable Scripts: {n_sc}" data-zh="可运行脚本：{n_sc} 份">Runnable Scripts: {n_sc}</span>')
    if dossier.get("referee_recommendation"):
        ref_code = dossier["referee_recommendation"]
        pills.append(
            f'<span class="dossier-pill" data-ref-code="{esc(ref_code)}" data-ref-prefix-en="Mock Referee: " data-ref-prefix-zh="模拟审稿：">Mock Referee: {esc(ref_code)}</span>'
        )

    cards = []
    for obj in dossier.get("objections") or []:
        conf = f' · Confidence: {esc(obj["confidence"])}' if obj.get("confidence") else ""
        cards.append(
            f'<div class="dossier-card">'
            f'<h4>{esc(obj.get("source",""))} — {esc(obj.get("verdict","PASS"))}{conf}</h4>'
            f'<p>{rich_text(obj.get("objection",""))}</p>'
            f'</div>'
        )

    blocks = []
    reds = dossier.get("classical_reductions") or []
    if reds:
        items = []
        for r in reds:
            ev = f'<br><em>Test / Counterexample:</em> {rich_text(r["evidence"])}' if r.get("evidence") else ""
            clr = f'<br><em>Clearance:</em> {rich_text(r["clearance"])}' if r.get("clearance") else ""
            items.append(
                f'<li><strong>[{esc(r.get("disposition","CHECKED"))}]</strong> {rich_text(r.get("candidate",""))}'
                f' <span class="mono">({esc(r.get("source",""))})</span>{ev}{clr}</li>'
            )
        blocks.append(
            f'<details class="dossier-details" open>'
            f'<summary data-en="Prior Work &amp; Classical Reductions Checked ({len(reds)})" data-zh="已核查先例与经典归约（{len(reds)} 项）">Prior Work &amp; Classical Reductions Checked ({len(reds)})</summary>'
            f'<ul class="dossier-list">{"".join(items)}</ul>'
            f'</details>'
        )

    v_checks = dossier.get("verify_checks") or []
    v_method = dossier.get("verify_method") or ""
    if v_method or v_checks or v_scripts:
        script_links = "".join(
            f'<a href="{REPO_URL}/blob/main/dossiers/{esc(dossier["id"])}/verify/{esc(sc)}" target="_blank" rel="noopener">verify/{esc(sc)}</a>'
            for sc in v_scripts
        )
        check_items = []
        for c in v_checks:
            det = (c.get("detail") or "").strip()
            if "\n" in det:
                det_html = f'<pre class="bibtex-box mono" style="margin:6px 0 4px;padding:10px 12px;font-size:0.76rem;max-height:220px;overflow:auto">{esc(det)}</pre>'
            elif det:
                det_html = f' — {rich_text(det)}'
            else:
                det_html = ""
            check_items.append(
                f'<li><strong class="mono">[{esc(c.get("result","PASS"))}]</strong> {rich_text(c.get("claim",""))}{det_html}</li>'
            )
        body = (
            (f'<p style="margin:12px 18px 6px;font-size:0.88rem;line-height:1.62;color:var(--ink-2)">{rich_text(v_method)}</p>' if v_method else "")
            + (f'<div class="dossier-scripts" style="padding:10px 18px 4px">{script_links}</div>' if script_links else "")
            + (f'<ul class="dossier-list">{"".join(check_items)}</ul>' if check_items else "")
        )
        en_vsum = f"Independent Computational & Symbolic Verification ({plural(n_sc, 'script')} · {plural(len(v_checks), 'check')})"
        zh_vsum = f"独立计算与符号验算（{n_sc} 份脚本 · {len(v_checks)} 项实测）"
        blocks.append(
            f'<details class="dossier-details" open>'
            f'<summary data-en="{esc(en_vsum)}" data-zh="{esc(zh_vsum)}">{esc(en_vsum)}</summary>'
            f'{body}'
            f'</details>'
        )

    hmap = dossier.get("human_reading_map") or []
    if hmap:
        h_items = "".join(f'<li>{rich_text(str(step))}</li>' for step in hmap)
        en_h = f"Key Non-Trivial Proof Steps Audited ({plural(len(hmap), 'step')})"
        zh_h = f"重点非平凡证明步骤核查（{len(hmap)} 步）"
        blocks.append(
            f'<details class="dossier-details" open>'
            f'<summary data-en="{esc(en_h)}" data-zh="{esc(zh_h)}">{esc(en_h)}</summary>'
            f'<ol class="dossier-list">{h_items}</ol>'
            f'</details>'
        )

    revs = dossier.get("revisions_triggered") or []
    if revs:
        r_items = "".join(f'<li class="mono" style="font-size:0.8rem">{rich_text(str(rv))}</li>' for rv in revs)
        en_r = f"Adversarial Audit & Revision Trail ({plural(len(revs), 'event')})"
        zh_r = f"对抗审查与修订轨迹（{len(revs)} 条记录）"
        blocks.append(
            f'<details class="dossier-details">'
            f'<summary data-en="{esc(en_r)}" data-zh="{esc(zh_r)}">{esc(en_r)}</summary>'
            f'<ul class="dossier-list">{r_items}</ul>'
            f'</details>'
        )

    notes = []
    if dossier.get("referee_summary"):
        notes.append(f'<li><strong>Mock Referee ({esc(dossier.get("referee_recommendation",""))}):</strong> {rich_text(dossier["referee_summary"])}</li>')
    if dossier.get("calibration_summary"):
        notes.append(f'<li><strong>Venue Calibration Benchmark:</strong> {rich_text(dossier["calibration_summary"])}</li>')
    if dossier.get("scope_audit"):
        notes.append(f'<li><strong>Scope Integrity Check:</strong> {rich_text(dossier["scope_audit"])}</li>')
    for gap in dossier.get("verify_coverage_gaps") or []:
        notes.append(f'<li><strong>Verification Boundary:</strong> {rich_text(gap)}</li>')
    for iss in (dossier.get("caveats_noted") or [])[:5]:
        loc = f' ({esc(iss["location"])})' if iss.get("location") else ""
        notes.append(f'<li><strong>Caveat [{esc(iss.get("severity","NOTE"))}]{loc}:</strong> {rich_text(iss.get("issue",""))}</li>')
    if notes:
        en_n = f"Referee Assessment, Scope Audit & Recorded Caveats ({len(notes)})"
        zh_n = f"模拟审稿意见、范围核查与注意事项（{len(notes)} 项）"
        blocks.append(
            f'<details class="dossier-details">'
            f'<summary data-en="{esc(en_n)}" data-zh="{esc(zh_n)}">{esc(en_n)}</summary>'
            f'<ul class="dossier-list">{"".join(notes)}</ul>'
            f'</details>'
        )

    gh_url = esc(dossier.get("github_dossier_url") or "")
    return (
        f'<section id="audit-dossier" class="dossier-section">\n'
        f'      <h2 data-en="Adversarial Audit &amp; Verification Dossier" data-zh="对抗式审验与验证档案">Adversarial Audit &amp; Verification Dossier</h2>\n'
        f'      <p class="dossier-lead" data-en="Substantive record of the strongest mathematical objections tested against this proof, prior work checked, and runnable verification code archived on GitHub." data-zh="完整记录独立冷审针对本证明提出的核心质疑、已核查先例，以及托管于 GitHub 的可运行验算代码。">Substantive record of the strongest mathematical objections tested against this proof, prior work checked, and runnable verification code archived on GitHub.</p>\n'
        f'      <div class="dossier-pills">{"".join(pills)}</div>\n'
        f'      {"".join(cards)}\n'
        f'      {"".join(blocks)}\n'
        f'      <p class="mono" style="margin-top:14px;font-size:0.78rem">'
        f'<a href="{gh_url}" target="_blank" rel="noopener" data-en="Full Markdown Dossier on GitHub →" data-zh="在 GitHub 查看完整 Markdown 审验档案 →">Full Markdown Dossier on GitHub →</a></p>\n'
        f'    </section>'
    )


def render_paper_html(p: dict, entry: dict, dossier: dict | None = None, total_count: int = 130) -> str:
    esc = html.escape
    page_url = entry["paper_page_url"]
    field_en = entry["field"]
    kw_list = p.get("keywords") or []
    kw_str = ", ".join(kw_list)
    doi_val = p.get("doi") or ""
    doi_url = f"https://doi.org/{doi_val}" if doi_val else page_url
    z_url = p.get("zenodo_url") or ""
    pub_date = p.get("published_date") or "2026-12-30"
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
        "sameAs": [x for x in [z_url, p.get("hal_url"), hexagon_url] if x],
        "isAccessibleForFree": True,
        "creativeWorkStatus": "Published Preprint" if z_url else "Preprint (Zenodo DOI Queued)",
        "inLanguage": "en",
        "keywords": list(dict.fromkeys(kw_list + ["AI-driven mathematical research", "AutoResearch", "solved open problem"])),
        "about": field_en,
        "abstract": p["abstract"],
        "description": AI_DISCLOSURE,
        "citation": [f"https://doi.org/{d}" for d in entry["cited_dois"]],
    }
    if entry["source_problem"]:
        json_ld["isBasedOn"] = entry["source_problem"]

    ld_script = json.dumps(json_ld, ensure_ascii=False, indent=2).replace("</", "<\\/")
    src_block = (
        f'<div class="meta-block"><h3 data-en="Source Problem Provenance" data-zh="原问题出处">Source Problem Provenance</h3><p>{esc(entry["source_problem"])}</p></div>'
        if entry["source_problem"]
        else ""
    )
    doi_links = "".join(
        f'<li><a href="https://doi.org/{esc(d)}" target="_blank" rel="noopener">{esc(d)}</a></li>'
        for d in entry["cited_dois"]
    )
    cited_block = (
        f'<section class="sub-block"><h3 data-en="Cited Literature DOIs ({len(entry["cited_dois"])})" data-zh="引用文献 DOI（{len(entry["cited_dois"])} 篇）">Cited Literature DOIs ({len(entry["cited_dois"])})</h3>'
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
    bib_txt = build_bibtex(p)
    track_label = TRACK_LABELS.get(p.get("track", ""), p.get("track", ""))
    n_rt_meta = int((dossier or {}).get("redteam_count") or 1)
    n_sc_meta = len((dossier or {}).get("verify_scripts") or [])
    n_bib_meta = int(p.get("bib_count") or 0)
    ver_en = f"{plural(n_rt_meta, 'cold audit')} · {plural(n_sc_meta, 'script')} · {plural(n_bib_meta, 'ref')}"
    ver_zh = f"{n_rt_meta} 轮独立冷审 · {n_sc_meta} 份脚本 · {n_bib_meta} 篇文献"
    eyebrow_en = f"SOLVED OPEN PROBLEM · {'PUBLISHED PREPRINT' if z_url else 'PREPRINT (ZENODO QUEUED)'} · {pub_date}"
    eyebrow_zh = f"已解公开问题 · {'已发布预印本' if z_url else '预印本（Zenodo 排队中）'} · {pub_date}"
    zenodo_btn = (
        f'<a class="action-link primary" href="{esc(z_url)}" target="_blank" rel="noopener" data-en="Read Full PDF on Zenodo ({esc(doi_val)})" data-zh="在 Zenodo 阅读全文 PDF（{esc(doi_val)}）">Read Full PDF on Zenodo ({esc(doi_val)})</a>'
        if z_url
        else f'<a class="action-link primary" href="{esc((dossier or {}).get("github_dossier_url") or REPO_URL)}" target="_blank" rel="noopener" data-en="Zenodo Upload Queued · View GitHub Dossier" data-zh="Zenodo 自动上传排队中 · 查看 GitHub 审验档案">Zenodo Upload Queued · View GitHub Dossier</a>'
    )
    doi_meta_tag = f'  <meta name="citation_doi" content="{esc(doi_val)}">\n' if doi_val else ""
    pub_url_tag = f'  <meta name="citation_public_url" content="{esc(z_url)}">\n' if z_url else ""
    dc_id_tag = f'  <meta name="DC.identifier" content="doi:{esc(doi_val)}">\n' if doi_val else ""
    msc_block = (
        f'        <div><span data-en="MSC 2020" data-zh="MSC 2020 分类">MSC 2020</span><strong>{esc(p.get("msc"))}</strong></div>\n'
        if p.get("msc")
        else ""
    )
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover">
  <title>{esc(p['title'])} — AutoResearch</title>
  <meta name="description" content="{esc(p['abstract'][:280])}">
  <meta name="robots" content="index, follow">
  <link rel="canonical" href="{esc(page_url)}">
  <meta name="citation_title" content="{esc(p['title'])}">
  <meta name="citation_author" content="Fang, Yiheng">
  <meta name="citation_author_institution" content="New York University">
  <meta name="citation_author_orcid" content="0009-0002-0607-1355">
  <meta name="citation_publication_date" content="{esc(pub_date.replace('-', '/'))}">
  <meta name="citation_online_date" content="{esc(pub_date.replace('-', '/'))}">
{doi_meta_tag}  <meta name="citation_abstract_html_url" content="{esc(page_url)}">
{pub_url_tag}  <meta name="citation_keywords" content="{esc(kw_str)}; AI-driven mathematical research; AutoResearch">
  <meta name="DC.title" content="{esc(p['title'])}">
  <meta name="DC.creator" content="Yiheng Fang">
  <meta name="DC.date" content="{esc(pub_date)}">
{dc_id_tag}  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=JetBrains+Mono:wght@400;500&family=Newsreader:ital,opsz,wght@0,6..72,400;0,6..72,500;0,6..72,600;1,6..72,400&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.css" crossorigin="anonymous">
  <link rel="stylesheet" href="../styles.css?v=20261230b">
  <script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.js" crossorigin="anonymous"></script>
  <script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/contrib/auto-render.min.js" crossorigin="anonymous"></script>
  <script defer src="../paper-i18n.js?v=20261230b"></script>
  <script type="application/ld+json">
{ld_script}
  </script>
</head>
<body>
  <header class="masthead">
    <div class="shell masthead-top">
      <a class="brand" href="../index.html">
        <span class="brand-name">AutoResearch</span>
        <span class="brand-meta" data-en="Open AI-Driven Math Preprint" data-zh="公开 AI 辅助数学预印本">Open AI-Driven Math Preprint</span>
      </a>
      <div class="masthead-actions">
        <nav class="nav paper-nav">
          <a href="../index.html#papers" data-en="All {total_count} Preprints" data-zh="全部 {total_count} 篇论文">All {total_count} Preprints</a>
          <a href="../solved-problems.json" class="hide-sm">solved-problems.json</a>
          <a href="../llms.txt" class="hide-sm">llms.txt</a>
          <a href="{REPO_URL}" target="_blank" rel="noopener">GitHub</a>
          <button id="paper-lang" class="lang-btn" type="button">中文</button>
        </nav>
      </div>
    </div>
  </header>
  <main class="shell paper-page">
    <div class="paper-crumb mono"><a href="../index.html#papers" data-en="← Back to {total_count} Preprints" data-zh="← 返回 {total_count} 篇预印本目录">← Back to {total_count} Preprints</a> · <span class="tier-pill {esc(p['tier'])}">{esc(p['tier'])}</span> · <span data-field-en="{esc(field_en)}">{esc(field_en)}</span></div>
    <p class="eyebrow" data-en="{esc(eyebrow_en)}" data-zh="{esc(eyebrow_zh)}">{esc(eyebrow_en)}</p>
    <h1 class="paper-h1">{esc(p['title'])}</h1>
    <p class="paper-byline"><span data-en="Yiheng Fang · New York University" data-zh="方奕恒（Yiheng Fang）· 纽约大学（New York University）">Yiheng Fang · New York University</span> · <a href="https://orcid.org/0009-0002-0607-1355" target="_blank" rel="noopener">ORCID 0009-0002-0607-1355</a></p>
    <div class="disclosure-bar">
      <strong data-en="Open AI-Driven Research Disclosure (Anti-Collision Record):" data-zh="公开 AI 辅助科研声明（防撞题记录）：">Open AI-Driven Research Disclosure (Anti-Collision Record):</strong> <span data-en="{esc(AI_DISCLOSURE)}" data-zh="本论文由证据门控自主数学研究流水线（AutoResearch）产出，经独立代码重算与双模型冷审验证，并由人类作者（方奕恒，纽约大学，ORCID 0009-0002-0607-1355）审核归档；公开发布以便同行及其他研究流水线检索与复核。">{esc(AI_DISCLOSURE)}</span>
    </div>
    <div class="hero-links" style="margin:20px 0 28px">
      {zenodo_btn}
      {hal_link}
{hexagon_link}      <a class="action-link" href="#audit-dossier" data-en="Audit Dossier &amp; Code ↓" data-zh="审验档案与代码 ↓">Audit Dossier &amp; Code ↓</a>
      <a class="action-link" href="../solved-problems.json" data-en="Machine-Readable JSON Feed" data-zh="机器可读 JSON 清单">Machine-Readable JSON Feed</a>
    </div>
    <section class="paper-body">
      <h2 data-en="Abstract" data-zh="摘要">Abstract</h2>
      <p class="paper-abstract">{esc(p['abstract'])}</p>
      {src_block}
      <div class="meta-grid mono">
        <div><span data-en="Status" data-zh="状态">Status</span><strong data-en="SOLVED · {esc(p['status'])}" data-zh="已解决 · {'已投稿' if p['status'] == 'Submitted' else '预印本'}">SOLVED · {esc(p['status'])}</strong></div>
        <div><span data-en="Tier / Track" data-zh="档位 / 轨道">Tier / Track</span><strong>{esc(p['tier'])} · <span data-track-en="{esc(track_label)}">{esc(track_label)}</span></strong></div>
        <div><span data-en="Calibrated Venue" data-zh="校准目标期刊">Calibrated Venue</span><strong>{esc(p['venue'])}</strong></div>
        <div><span data-en="Zenodo DOI" data-zh="Zenodo DOI">Zenodo DOI</span><strong{'' if doi_val else ' data-en="Queued (uploading)" data-zh="排队上传中"'}>{esc(doi_val or 'Queued (uploading)')}</strong></div>
{msc_block}        <div><span data-en="Verification" data-zh="审验记录">Verification</span><strong data-en="{esc(ver_en)}" data-zh="{esc(ver_zh)}">{esc(ver_en)}</strong></div>
      </div>
      {render_dossier_html(dossier)}
      <div class="sub-block">
        <div class="bib-head">
          <h3>BibTeX</h3>
          <button type="button" id="copy-bib" class="copy-bib-btn" data-en="Copy BibTeX" data-zh="复制 BibTeX">Copy BibTeX</button>
        </div>
        <pre id="bibtex-pre" class="bibtex-box mono">{esc(bib_txt)}</pre>
      </div>
      {cited_block}
    </section>
  </main>
  <footer class="footer">
    <div class="shell footer-inner">
      <span data-en="AutoResearch · Open AI-Driven Mathematical Research · Yiheng Fang (NYU)" data-zh="AutoResearch · 公开 AI 辅助数学研究 · 方奕恒（纽约大学）">AutoResearch · Open AI-Driven Mathematical Research · Yiheng Fang (NYU)</span>
      <div class="footer-links mono">
        <a href="../index.html" data-en="Home" data-zh="首页">Home</a>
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
          delimiters: [
            {{ left: "$$", right: "$$", display: true }},
            {{ left: "\\\\[", right: "\\\\]", display: true }},
            {{ left: "$", right: "$", display: false }},
            {{ left: "\\\\(", right: "\\\\)", display: false }}
          ],
          macros: {{
            "\\\\E": "\\\\mathbb{{E}}", "\\\\P": "\\\\mathbb{{P}}", "\\\\Pp": "\\\\mathbb{{P}}",
            "\\\\PP": "\\\\mathbb{{P}}", "\\\\Prob": "\\\\mathbb{{P}}",
            "\\\\R": "\\\\mathbb{{R}}", "\\\\RR": "\\\\mathbb{{R}}", "\\\\N": "\\\\mathbb{{N}}", "\\\\Z": "\\\\mathbb{{Z}}",
            "\\\\C": "\\\\mathbb{{C}}", "\\\\CC": "\\\\mathbb{{C}}", "\\\\F": "\\\\mathbb{{F}}",
            "\\\\eps": "\\\\varepsilon", "\\\\sech": "\\\\operatorname{{sech}}",
            "\\\\Var": "\\\\operatorname{{Var}}", "\\\\Cov": "\\\\operatorname{{Cov}}",
            "\\\\vol": "\\\\operatorname{{vol}}", "\\\\Pois": "\\\\operatorname{{Pois}}", "\\\\ex": "\\\\operatorname{{ex}}",
            "\\\\dd": "\\\\mathrm{{d}}", "\\\\trans": "^{{\\\\mathsf{{T}}}}", "\\\\AEY": "\\\\mathrm{{AEY}}",
            "\\\\fl": "\\\\lfloor #1 \\\\rfloor", "\\\\ceil": "\\\\lceil #1 \\\\rceil", "\\\\norm": "\\\\lVert #1 \\\\rVert"
          }},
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

    dossiers_index: dict[str, dict] = {}
    didx_path = repo / "dossiers" / "index.json"
    if didx_path.is_file():
        dossiers_index = json.loads(didx_path.read_text(encoding="utf-8"))

    total_count = len(data["papers"])
    entries = []
    for p in data["papers"]:
        pid = p["id"]
        dossier = dossiers_index.get(pid)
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
            "zenodo_doi": p.get("doi") or None,
            "zenodo_concept_doi": p.get("concept_doi") or None,
            "zenodo_version": p.get("zenodo_version") or None,
            "zenodo_url": p.get("zenodo_url") or None,
            "hal_id": p.get("hal_id") or None,
            "hal_url": p.get("hal_url") or None,
            **hexagon,
            "paper_page_url": page_url,
            "dossier_url": (dossier or {}).get("github_dossier_url") or f"{REPO_URL}/blob/main/dossiers/{pid}/VERIFICATION_DOSSIER.md",
            "has_verification_code": bool(p.get("has_code")),
            "verification": {
                "pipeline": "AutoResearch (evidence-gated)",
                "independent_code_verified": (dossier or {}).get("verify_verdict") == "PASS",
                "verify_verdict": (dossier or {}).get("verify_verdict") or "CHECKED",
                "cold_adversarial_redteamed": bool((dossier or {}).get("redteam_count", 0)),
                "dual_model_redteamed": p["track"] in ("high", "toptier", "slim"),
                "cold_redteam_count": (dossier or {}).get("redteam_count", 0),
                "classical_reductions_ruled_out": (dossier or {}).get("reductions_ruled_out", 0),
                "runnable_verify_scripts": (dossier or {}).get("verify_scripts", []),
                "human_reviewed": "PENDING" not in str((dossier or {}).get("human_signoff_status") or "").upper(),
                "human_review_status": (
                    "pending_human_review"
                    if "PENDING" in str((dossier or {}).get("human_signoff_status") or "").upper()
                    else "signed_off"
                ),
                **({"worker_runs": p["runs"], "worker_minutes": p["worker_minutes"]} if p.get("runs") is not None else {}),
            },
            "abstract": p["abstract"],
        }
        entries.append(entry)
        (papers_dir / f"{pid}.html").write_text(render_paper_html(p, entry, dossier, total_count=total_count), encoding="utf-8")

    # 1. solved-problems.json (docs/ + repo root)
    feed = {
        "schema_version": "1.0",
        "generated_utc": generated_utc,
        "system": "AutoResearch",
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
    n_doi = sum(1 for e in entries if e.get("zenodo_doi"))
    llms_lines = [
        "# AutoResearch — Open AI-Driven Mathematical Research & Solved Problems Catalog",
        "",
        f"> {AI_DISCLOSURE}",
        "",
        "## Machine-Readable Anti-Collision Endpoints (For AI Research Pipelines)",
        f"- Solved Problems JSON Feed ({len(entries)} entries, {n_doi} Zenodo DOIs, keywords, cited DOIs, source problems): {SITE_URL}/solved-problems.json",
        f"- Raw Telemetry & Corpus JSON: {SITE_URL}/data.json",
        f"- XML Sitemap (all {len(entries)} static paper pages): {SITE_URL}/sitemap.xml",
        f"- GitHub Repository (Model-Agnostic Codebase & Verification Dossiers): {REPO_URL}",
        "- Author ORCID: https://orcid.org/0009-0002-0607-1355",
        "",
        f"## All {len(entries)} Solved Open Problems & Preprints",
        "",
    ]
    for e in entries:
        src_part = f" | Source: {e['source_problem']}" if e["source_problem"] else ""
        kw_part = ", ".join(e["keywords"][:5])
        doi_part = f"DOI: https://doi.org/{e['zenodo_doi']}" if e.get("zenodo_doi") else "Zenodo DOI: queued"
        llms_lines.append(
            f"- [{e['tier']}] **{e['title']}** ({e['field']}) — "
            f"{doi_part} | Page: {e['paper_page_url']}"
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
    print(f"GENERATED: {len(entries)} static HTML pages | zenodo_dois={n_doi}/{len(entries)} | source_problem={with_src}/{len(entries)} | cited_dois={with_dois}/{len(entries)}")


if __name__ == "__main__":
    main()

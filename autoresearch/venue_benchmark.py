#!/usr/bin/env python3
"""Fetch real recently published papers from a target journal via Crossref.

Anchors Gate-3 venue calibration to actual published papers in the exact journal
(by ISSN) rather than LLM impressions or generic Aims & Scope blurbs.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import re
from pathlib import Path

import requests

if __package__:
    from . import precedent_gate
else:
    import precedent_gate

HEADERS = precedent_gate.HEADERS


def strip_html(text: str) -> str:
    if not text:
        return ""
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", text)).strip()


def fetch_journal_meta(issn: str) -> dict:
    url = f"https://api.crossref.org/journals/{issn}"
    r = requests.get(url, headers=HEADERS, timeout=15)
    r.raise_for_status()
    msg = r.json().get("message", {})
    return {
        "title": msg.get("title", ""),
        "publisher": msg.get("publisher", ""),
        "issn": issn,
        "total_dois": msg.get("counts", {}).get("total-dois"),
        "current_dois": msg.get("counts", {}).get("current-dois"),
    }


def _extract_works(raw_items: list[dict]) -> list[dict]:
    items = []
    for it in raw_items:
        title = (it.get("title") or [""])[0]
        year = None
        for field in ("published-online", "published-print", "issued"):
            parts = it.get(field, {}).get("date-parts", [[]])
            if parts and parts[0]:
                year = "-".join(str(x) for x in parts[0])
                break
        authors = [
            f"{a.get('given', '')} {a.get('family', '')}".strip()
            for a in it.get("author", [])[:5]
        ]
        items.append(
            {
                "title": title,
                "authors": authors,
                "published": year,
                "page": it.get("page"),
                "references_count": it.get("references-count"),
                "is_referenced_by_count": it.get("is-referenced-by-count"),
                "doi": it.get("DOI"),
                "abstract": strip_html(it.get("abstract", ""))[:700],
            }
        )
    return items


def fetch_benchmark_works(issn: str, query: str, since_year: int, rows: int) -> list[dict]:
    url = f"https://api.crossref.org/journals/{issn}/works"
    seen: set[str] = set()
    items: list[dict] = []

    def _run(params: dict) -> None:
        r = requests.get(url, params=params, headers=HEADERS, timeout=20)
        r.raise_for_status()
        for w in _extract_works(r.json().get("message", {}).get("items", [])):
            doi = w.get("doi") or w.get("title")
            if doi and doi not in seen and len(items) < rows:
                seen.add(doi)
                # Keep the origin visible so latest-issue filler cannot satisfy a topic benchmark.
                w["source"] = "query" if params.get("query.bibliographic") else "latest"
                items.append(w)

    if query:
        _run(
            {
                "query.bibliographic": query,
                "filter": f"from-issued-date:{since_year}-01-01,type:journal-article",
                "rows": rows,
                "sort": "relevance",
                "order": "desc",
            }
        )
    if len(items) < rows:
        _run(
            {
                "filter": f"from-issued-date:{since_year}-01-01,type:journal-article",
                "rows": rows,
                "sort": "issued",
                "order": "desc",
            }
        )
    return items


def render_md(meta: dict, query: str, works: list[dict]) -> str:
    lines = [
        f"# Venue Benchmark: {meta['title']} (ISSN `{meta['issn']}`)",
        f"- Publisher: {meta['publisher']} | Recent DOIs: {meta.get('current_dois')} / Total: {meta.get('total_dois')}",
        f"- Topic Query: `{query or '(latest articles)'}` | Fetched: {len(works)}",
        "",
    ]
    for i, w in enumerate(works, 1):
        auth = ", ".join(w["authors"]) if w["authors"] else "Unknown"
        lines.append(
            f"{i}. **{w['title']}** ({w['published']}) — {auth} | {w.get('source', 'unrecorded')} | pp. `{w['page'] or '?'}` | refs: `{w['references_count']}` | DOI: `{w['doi']}`"
        )
        if w["abstract"]:
            lines.append(f"   - Abstract: {w['abstract']}")
    return "\n".join(lines) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser(description="Fetch real recent benchmark papers for a journal.")
    ap.add_argument("--issn", required=True, help="Journal ISSN (e.g. 1077-8926 for E-JC)")
    ap.add_argument("--query", default="", help="Optional topic keywords to find closest recent papers")
    ap.add_argument("--since", type=int, default=2023, help="Earliest publication year (default: 2023)")
    ap.add_argument("--rows", type=int, default=8, help="Number of papers to fetch (default: 8)")
    ap.add_argument("--out", help="Output markdown path (JSON written alongside)")
    args = ap.parse_args()

    def fetch():
        try:
            meta = fetch_journal_meta(args.issn)
            works = fetch_benchmark_works(args.issn, args.query, args.since, args.rows)
            return dict(meta=meta, works=works)
        except requests.RequestException as exc:
            response = exc.response
            status = getattr(response, "status_code", None)
            if status is not None and status not in (408, 429) and not 500 <= status < 600:
                raise
            return dict(transient=True, http_status=status, error=type(exc).__name__,
                        retry_after=getattr(response, "headers", {}).get("Retry-After", ""))

    result = precedent_gate.guarded_call(fetch)
    if result is None or result.get("transient"):
        print("Crossref deferred: venue benchmark", precedent_gate._backoff())
        return precedent_gate.TEMPFAIL
    meta, works = result["meta"], result["works"]
    payload = {
        "generated_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "journal": meta,
        "query": args.query,
        "since_year": args.since,
        "works": works,
    }
    md = render_md(meta, args.query, works)

    if args.out:
        out_md = Path(args.out)
        out_md.parent.mkdir(parents=True, exist_ok=True)
        out_md.write_text(md, encoding="utf-8")
        out_md.with_suffix(".json").write_text(
            json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        print(
            json.dumps(
                {
                    "journal": meta["title"],
                    "issn": args.issn,
                    "fetched": len(works),
                    "out_md": str(out_md),
                },
                ensure_ascii=False,
                indent=2,
            )
        )
    else:
        print(md)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""Automated Gate-0 / Gate-2 Precedent & Collision Checker.

Checks:
1. Crossref API (published journal/book papers by keyword)
2. OpenProblemsInNLA GitHub repository catalog (known AI-solved NLA problems)
3. arXiv API (recent preprints, best-effort with graceful timeout)

Outputs both JSON and human-readable Markdown so red-team & calibration steps
have concrete external citations rather than LLM memory.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import time
from email.utils import parsedate_to_datetime
import re
import xml.etree.ElementTree as ET
from pathlib import Path

try:
    import requests
except ImportError:
    requests = None  # Autopilot can still inspect offline queue state.

if __package__:
    from .autopilot_process import instance_lock
else:
    from autopilot_process import instance_lock

SERVICE_DIR = Path(__file__).resolve().parent / "runs"
TEMPFAIL = 75
NO_MATCH = 65
MIN_DELAY = 300


def _retry_at(value: str, now: float) -> float:
    """Retry-After can be decimal seconds or a GMT date."""
    try:
        if value.strip().isdigit():
            seconds = int(value)
            dt.datetime.fromtimestamp(now + seconds, dt.timezone.utc)
            return now + seconds
        return parsedate_to_datetime(value).timestamp()
    except (ValueError, TypeError, OverflowError, OSError):
        return now


def _backoff() -> dict:
    try:
        return json.loads((SERVICE_DIR / "_crossref_backoff.json").read_text(encoding="utf-8"))
    except FileNotFoundError:
        return {}


def cooling_down() -> bool:
    return _backoff().get("retry_at", 0) > time.time()


def guarded_crossref(query: str, rows: int) -> dict | None:
    return guarded_call(lambda: query_crossref(query, rows))


def guarded_call(fetch) -> dict | None:
    """Single flight across projects. Never retry on a cooldown poll."""
    SERVICE_DIR.mkdir(parents=True, exist_ok=True)
    state = SERVICE_DIR / "_crossref_backoff.json"
    with instance_lock(SERVICE_DIR / "_crossref.lock") as acquired:
        if not acquired or cooling_down():
            return None
        result = fetch()
        if result.get("transient"):
            attempts = _backoff().get("attempts", 0) + 1
            now = time.time()
            delay = min(3600, MIN_DELAY * 2**min(attempts-1, 4))
            retry = max(now + delay, _retry_at(result.get("retry_after", ""), now))
            result["retry_at"] = retry
            record = dict(attempts=attempts, error=result["error"], http_status=result.get("http_status"),
                          retry_at=retry, retry_utc=dt.datetime.fromtimestamp(retry, dt.timezone.utc).isoformat())
            tmp = state.with_suffix(".tmp")
            tmp.write_text(json.dumps(record), encoding="utf-8")
            tmp.replace(state)
        else:
            state.unlink(missing_ok=True)
        return result

HEADERS = {"User-Agent": "AutoResearch/2.0"}


def strip_html(text: str) -> str:
    if not text:
        return ""
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", text)).strip()


def query_crossref(query: str, rows: int = 10) -> dict:
    url = "https://api.crossref.org/works"
    params = {
        "query.bibliographic": query,
        "filter": "type:journal-article",
        "rows": rows,
        "sort": "relevance",
    }
    try:
        r = requests.get(url, params=params, headers=HEADERS, timeout=15)
        r.raise_for_status()
        items = []
        for it in r.json().get("message", {}).get("items", []):
            title = (it.get("title") or [""])[0]
            journal = (it.get("container-title") or [""])[0]
            year = None
            for field in ("published-print", "published-online", "issued", "created"):
                parts = it.get(field, {}).get("date-parts", [[]])
                if parts and parts[0]:
                    year = parts[0][0]
                    break
            authors = [
                f"{a.get('given', '')} {a.get('family', '')}".strip()
                for a in it.get("author", [])[:5]
            ]
            items.append(
                {
                    "title": title,
                    "authors": authors,
                    "journal": journal,
                    "year": year,
                    "doi": it.get("DOI"),
                    "type": it.get("type"),
                    "abstract": strip_html(it.get("abstract", ""))[:600],
                }
            )
        if not items or not all(it["title"].strip() for it in items):
            return {"status": "error", "error": "No usable Crossref results for this query", "items": []}
        return {"status": "ok", "count": len(items), "items": items}
    except Exception as exc:
        response = getattr(exc, "response", None)
        code = getattr(response, "status_code", None)
        transient = code in (408, 429) or (code is not None and 500 <= code < 600)
        if code is None:
            transient = isinstance(exc, (requests.RequestException, OSError))
        return {"status": "error", "error": str(exc), "items": [], "http_status": code,
                "transient": transient, "retry_after": getattr(response, "headers", {}).get("Retry-After", "")}


def query_arxiv(query: str, max_results: int = 8) -> dict:
    url = "https://export.arxiv.org/api/query"
    params = {
        "search_query": f"all:{query}",
        "start": 0,
        "max_results": max_results,
        "sortBy": "relevance",
        "sortOrder": "descending",
    }
    try:
        r = requests.get(url, params=params, headers=HEADERS, timeout=25)
        r.raise_for_status()
        root = ET.fromstring(r.text)
        ns = {"atom": "http://www.w3.org/2005/Atom"}
        items = []
        for entry in root.findall("atom:entry", ns):
            title = re.sub(r"\s+", " ", (entry.findtext("atom:title", "", ns) or "")).strip()
            summary = re.sub(r"\s+", " ", (entry.findtext("atom:summary", "", ns) or "")).strip()
            arxiv_id = (entry.findtext("atom:id", "", ns) or "").strip()
            published = (entry.findtext("atom:published", "", ns) or "")[:10]
            authors = [
                a.findtext("atom:name", "", ns)
                for a in entry.findall("atom:author", ns)
            ][:5]
            items.append(
                {
                    "title": title,
                    "authors": authors,
                    "published": published,
                    "id": arxiv_id,
                    "summary": summary[:600],
                }
            )
        return {"status": "ok", "count": len(items), "items": items}
    except Exception as exc:
        return {"status": "error", "error": str(exc), "items": []}


def query_open_problems_nla(query: str) -> dict:
    """Fetch OpenProblemsInNLA CATALOG.md / README.md and keyword-match."""
    terms = [t.lower() for t in re.findall(r"[A-Za-z0-9_-]{4,}", query)]
    urls = [
        "https://raw.githubusercontent.com/ajt60gaibb/OpenProblemsInNLA/main/CATALOG.md",
        "https://raw.githubusercontent.com/ajt60gaibb/OpenProblemsInNLA/main/README.md",
    ]
    for url in urls:
        try:
            r = requests.get(url, headers=HEADERS, timeout=15)
            if r.status_code != 200:
                continue
            lines = r.text.splitlines()
            hits = []
            for idx, line in enumerate(lines, 1):
                low = line.lower()
                matched = [t for t in terms if t in low]
                if len(matched) >= min(2, max(1, len(terms))):
                    hits.append({"line": idx, "matched": matched, "text": line[:240]})
            return {
                "status": "ok",
                "source": url,
                "hit_count": len(hits),
                "hits": hits[:15],
            }
        except Exception as exc:
            last_err = str(exc)
    return {"status": "unavailable", "error": locals().get("last_err", "not found"), "hits": []}


def render_markdown(report: dict) -> str:
    lines = [
        f"# Precedent Gate Report: `{report['project_id']}`",
        f"- Generated (UTC): `{report['generated_utc']}`",
        f"- Query: `{report['query']}`",
        "",
        "## 1. Crossref (Published Literature)",
    ]
    cr = report["crossref"]
    if cr["status"] != "ok":
        lines.append(f"- Status: ERROR ({cr.get('error')})")
    else:
        for i, it in enumerate(cr["items"], 1):
            auth = ", ".join(it["authors"]) if it["authors"] else "Unknown"
            lines.append(
                f"{i}. **{it['title']}** ({it['year'] or '?'}) — {auth} | *{it['journal'] or 'N/A'}* | DOI: `{it['doi']}`"
            )
            if it["abstract"]:
                lines.append(f"   - Abstract snippet: {it['abstract'][:300]}")

    lines.extend(["", "## 2. arXiv (Preprints)"])
    ax = report["arxiv"]
    if ax["status"] != "ok":
        lines.append(f"- Status: {ax['status']} ({ax.get('error', '')})")
    else:
        for i, it in enumerate(ax["items"], 1):
            auth = ", ".join(it["authors"]) if it["authors"] else "Unknown"
            lines.append(f"{i}. **{it['title']}** ({it['published']}) — {auth} | {it['id']}")
            if it["summary"]:
                lines.append(f"   - Summary: {it['summary'][:300]}")

    lines.extend(["", "## 3. OpenProblemsInNLA Catalog Check"])
    nla = report["open_problems_nla"]
    lines.append(f"- Status: `{nla['status']}` | Matches: `{nla.get('hit_count', 0)}`")
    for h in nla.get("hits", []):
        lines.append(f"  - L{h['line']} ({', '.join(h['matched'])}): {h['text']}")

    return "\n".join(lines) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser(description="Run automated precedent/collision check.")
    ap.add_argument("--project", required=True)
    ap.add_argument("--query", required=True)
    ap.add_argument("--rows", type=int, default=10)
    ap.add_argument("--out-dir", help="Directory to write precedent_report.{json,md}")
    args = ap.parse_args()

    if requests is None:
        ap.error("requests is required to run live precedent checks")
    root = Path(__file__).resolve().parent.parent
    out_dir = (
        Path(args.out_dir)
        if args.out_dir
        else root / "autoresearch" / "runs" / args.project
    )
    out_dir.mkdir(parents=True, exist_ok=True)

    crossref = guarded_crossref(args.query, args.rows)
    if crossref is None:
        print("Crossref deferred: query in flight or provider cooldown", _backoff())
        return TEMPFAIL
    ok = crossref["status"] == "ok"
    report = {
        "project_id": args.project,
        "query": args.query,
        "generated_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "crossref": crossref,
        "arxiv": query_arxiv(args.query, max_results=min(8, args.rows)) if ok else {"status": "skipped", "items": []},
        "open_problems_nla": query_open_problems_nla(args.query) if ok else {"status": "skipped", "hits": []},
    }

    json_path = out_dir / "precedent_report.json"
    md_path = out_dir / "precedent_report.md"
    json_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    md_path.write_text(render_markdown(report), encoding="utf-8")

    print(
        json.dumps(
            {
                "project_id": args.project,
                "crossref_hits": report["crossref"].get("count", 0),
                "arxiv_status": report["arxiv"]["status"],
                "arxiv_hits": report["arxiv"].get("count", 0),
                "nla_hits": report["open_problems_nla"].get("hit_count", 0),
                "md_path": str(md_path),
            },
            ensure_ascii=False,
            indent=2,
        )
    )
    if not ok:
        print("Crossref query failed:", crossref)
        return TEMPFAIL if crossref.get("transient") else NO_MATCH
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

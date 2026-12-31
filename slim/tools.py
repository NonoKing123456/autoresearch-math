"""Host-verified tools: multi-source literature search, journal benchmarks, Python verify, and LaTeX build."""
from __future__ import annotations

import json
import re
import subprocess
import sys
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

USER_AGENT = "AutoResearch-Slim/1.0 (mailto:research@local.invalid)"


def _http_get(url: str, timeout: int = 18) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read()


def search_openalex(query: str, limit: int = 8) -> list[dict[str, Any]]:
    q = urllib.parse.quote(query)
    url = f"https://api.openalex.org/works?search={q}&per-page={limit}&sort=relevance_score:desc"
    data = json.loads(_http_get(url).decode("utf-8", errors="replace"))
    out = []
    for w in data.get("results", []):
        loc = (w.get("primary_location") or {}).get("source") or {}
        authors = [a.get("author", {}).get("display_name", "") for a in (w.get("authorships") or [])[:5]]
        out.append({
            "source": "openalex",
            "title": w.get("display_name") or w.get("title") or "",
            "year": w.get("publication_year"),
            "venue": loc.get("display_name") or "",
            "doi": (w.get("doi") or "").replace("https://doi.org/", ""),
            "authors": [a for a in authors if a],
            "cited_by": w.get("cited_by_count", 0),
        })
    return out


def search_arxiv(query: str, limit: int = 8) -> list[dict[str, Any]]:
    q = urllib.parse.quote(query)
    url = f"https://export.arxiv.org/api/query?search_query=all:{q}&start=0&max_results={limit}"
    xml_bytes = _http_get(url)
    root = ET.fromstring(xml_bytes)
    ns = {"a": "http://www.w3.org/2005/Atom"}
    out = []
    for entry in root.findall("a:entry", ns):
        title = re.sub(r"\s+", " ", (entry.findtext("a:title", "", ns) or "")).strip()
        summary = re.sub(r"\s+", " ", (entry.findtext("a:summary", "", ns) or "")).strip()
        pub = (entry.findtext("a:published", "", ns) or "")[:4]
        aid = (entry.findtext("a:id", "", ns) or "").split("/abs/")[-1]
        authors = [a.findtext("a:name", "", ns) for a in entry.findall("a:author", ns)][:5]
        out.append({
            "source": "arxiv",
            "title": title,
            "year": int(pub) if pub.isdigit() else None,
            "arxiv_id": aid,
            "authors": [a for a in authors if a],
            "abstract_snippet": summary[:320],
        })
    return out


def search_crossref(query: str, limit: int = 6) -> list[dict[str, Any]]:
    q = urllib.parse.quote(query)
    url = f"https://api.crossref.org/works?query={q}&rows={limit}"
    data = json.loads(_http_get(url).decode("utf-8", errors="replace"))
    out = []
    for item in (data.get("message") or {}).get("items", []):
        title = (item.get("title") or [""])[0]
        venue = (item.get("container-title") or [""])[0]
        parts = ((item.get("published") or {}).get("date-parts") or [[None]])[0]
        authors = [f"{a.get('given', '')} {a.get('family', '')}".strip() for a in (item.get("author") or [])[:5]]
        out.append({
            "source": "crossref",
            "title": title,
            "year": parts[0] if parts else None,
            "venue": venue,
            "doi": item.get("DOI") or "",
            "authors": [a for a in authors if a],
        })
    return out


def lookup_doi(doi: str) -> dict[str, Any] | None:
    """Resolve DOI via Crossref first, falling back to DataCite (fixes Crossref 404 drops)."""
    clean = doi.strip().replace("https://doi.org/", "").replace("http://doi.org/", "")
    if not clean:
        return None
    enc = urllib.parse.quote(clean, safe="")
    for src, url in (
        ("crossref", f"https://api.crossref.org/works/{enc}"),
        ("datacite", f"https://api.datacite.org/dois/{enc}"),
    ):
        try:
            data = json.loads(_http_get(url, timeout=12).decode("utf-8", errors="replace"))
            if src == "crossref":
                m = data.get("message", {})
                return {"source": "crossref", "doi": clean, "title": (m.get("title") or [""])[0]}
            attrs = (data.get("data") or {}).get("attributes") or {}
            titles = attrs.get("titles") or []
            return {"source": "datacite", "doi": clean, "title": (titles[0].get("title") if titles else "")}
        except Exception:
            continue
    return None


def fetch_literature(query: str, out_path: Path | None = None) -> dict[str, Any]:
    """Multi-source literature search; partial network errors never abort the pipeline."""
    results: list[dict[str, Any]] = []
    errors: dict[str, str] = {}
    for name, fn in (("openalex", search_openalex), ("arxiv", search_arxiv), ("crossref", search_crossref)):
        try:
            results.extend(fn(query))
        except Exception as exc:
            errors[name] = str(exc)[:180]
    report = {"query": query, "count": len(results), "errors": errors, "results": results}
    if out_path is not None:
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    return report


def fetch_venue_benchmarks(venue_name: str, issn: str, query: str, limit: int = 8) -> dict[str, Any]:
    """Fetch >=5 recent papers from the exact journal via OpenAlex (fallback: Crossref)."""
    papers: list[dict[str, Any]] = []
    errors: list[str] = []
    if issn:
        try:
            q = urllib.parse.quote(query)
            filt = urllib.parse.quote(f"primary_location.source.issn:{issn},publication_year:>2019")
            url = f"https://api.openalex.org/works?filter={filt}&search={q}&per-page={limit}&sort=relevance_score:desc"
            data = json.loads(_http_get(url).decode("utf-8", errors="replace"))
            for w in data.get("results", []):
                papers.append({
                    "title": w.get("display_name") or "",
                    "year": w.get("publication_year"),
                    "doi": (w.get("doi") or "").replace("https://doi.org/", ""),
                    "cited_by": w.get("cited_by_count", 0),
                })
            # If narrow search got < 5 papers, broaden to recent works in that exact journal
            if len(papers) < 5:
                url2 = f"https://api.openalex.org/works?filter={filt}&per-page={limit}&sort=publication_year:desc"
                data2 = json.loads(_http_get(url2).decode("utf-8", errors="replace"))
                seen = {p["title"].lower() for p in papers}
                for w in data2.get("results", []):
                    t = w.get("display_name") or ""
                    if t.lower() not in seen:
                        seen.add(t.lower())
                        papers.append({
                            "title": t,
                            "year": w.get("publication_year"),
                            "doi": (w.get("doi") or "").replace("https://doi.org/", ""),
                            "cited_by": w.get("cited_by_count", 0),
                        })
        except Exception as exc:
            errors.append(f"openalex:{exc}")
    if len(papers) < 5 and issn:
        try:
            q = urllib.parse.quote(query)
            url = f"https://api.crossref.org/journals/{urllib.parse.quote(issn)}/works?query={q}&rows={limit}"
            data = json.loads(_http_get(url).decode("utf-8", errors="replace"))
            seen = {p["title"].lower() for p in papers}
            for it in (data.get("message") or {}).get("items", []):
                t = (it.get("title") or [""])[0]
                if t and t.lower() not in seen:
                    seen.add(t.lower())
                    parts = ((it.get("published") or {}).get("date-parts") or [[None]])[0]
                    papers.append({"title": t, "year": parts[0] if parts else None, "doi": it.get("DOI") or ""})
        except Exception as exc:
            errors.append(f"crossref:{exc}")
    return {"venue": venue_name, "issn": issn, "query": query, "papers": papers[:limit], "errors": errors}


def run_verify_scripts(verify_dir: Path, timeout: int = 60) -> list[dict[str, Any]]:
    """Execute every *.py script in verify_dir in isolation and capture real outputs."""
    results: list[dict[str, Any]] = []
    if not verify_dir.is_dir():
        return results
    for script in sorted(verify_dir.glob("*.py")):
        try:
            proc = subprocess.run(
                [sys.executable, "-B", script.name],
                cwd=str(verify_dir),
                capture_output=True,
                text=True,
                timeout=timeout,
            )
            results.append({
                "script": script.name,
                "exit_code": proc.returncode,
                "stdout": proc.stdout.strip()[-2500:],
                "stderr": proc.stderr.strip()[-1000:],
            })
        except subprocess.TimeoutExpired:
            results.append({
                "script": script.name,
                "exit_code": -1,
                "stdout": "",
                "stderr": f"Timed out after {timeout}s",
            })
    return results


def compile_latex(manuscript_dir: Path, tex_name: str = "main.tex") -> dict[str, Any]:
    """Run real pdflatex + bibtex + pdflatex + pdflatex and inspect errors/warnings."""
    tex_path = manuscript_dir / tex_name
    if not tex_path.is_file():
        return {"build_ok": False, "error": f"{tex_name} not found", "pdf_bytes": 0, "overfull_severe": 0}
    stem = tex_path.stem
    steps: list[dict[str, Any]] = []
    has_bib = any(manuscript_dir.glob("*.bib"))

    def _run(cmd: list[str]) -> subprocess.CompletedProcess:
        p = subprocess.run(cmd, cwd=str(manuscript_dir), capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=120)
        steps.append({"cmd": " ".join(cmd), "rc": p.returncode})
        return p

    _run(["pdflatex", "-interaction=nonstopmode", "-halt-on-error", tex_name])
    aux_path = manuscript_dir / f"{stem}.aux"
    aux_text = aux_path.read_text(encoding="utf-8", errors="replace") if aux_path.is_file() else ""
    if has_bib and "\\citation{" in aux_text:
        _run(["bibtex", stem])
    _run(["pdflatex", "-interaction=nonstopmode", "-halt-on-error", tex_name])
    last = _run(["pdflatex", "-interaction=nonstopmode", "-halt-on-error", tex_name])

    log_path = manuscript_dir / f"{stem}.log"
    log_text = log_path.read_text(encoding="utf-8", errors="replace") if log_path.is_file() else last.stdout
    log_flat = re.sub(r"\r?\n", "", log_text)
    pdf_path = manuscript_dir / f"{stem}.pdf"
    pdf_bytes = pdf_path.stat().st_size if pdf_path.is_file() else 0

    errors = [ln for ln in log_text.splitlines() if ln.startswith("!")]
    undef_cites = len(re.findall(r"Citation `[^']+' on page .*? undefined", log_flat))
    undef_refs = len(re.findall(r"Reference `[^']+' on page .*? undefined", log_flat))
    has_undef_summary = bool(re.search(r"There were undefined (?:references|citations)", log_text))
    overfull_pts = [float(m) for m in re.findall(r"Overfull \\hbox \(([0-9.]+)pt too wide\)", log_text)]
    severe_overfull = sum(1 for pt in overfull_pts if pt >= 12.0)

    all_rc_ok = all(s["rc"] == 0 for s in steps)
    build_ok = (
        all_rc_ok
        and (pdf_bytes > 5000)
        and (len(errors) == 0)
        and (undef_cites == 0)
        and (undef_refs == 0)
        and (not has_undef_summary)
    )
    return {
        "build_ok": build_ok,
        "pdf_path": str(pdf_path) if pdf_bytes > 0 else "",
        "pdf_bytes": pdf_bytes,
        "errors": errors[:12],
        "undefined_citations": undef_cites,
        "undefined_references": undef_refs,
        "has_undef_summary": has_undef_summary,
        "overfull_severe": severe_overfull,
        "steps": steps,
        "log_tail": log_text[-2000:],
    }


def generate_author_guide(project: dict[str, Any], run_dir: Path) -> Path:
    """Write the mandatory 20-minute Author Verification Guide opening with the Scope Trace."""
    orig = project.get("original_problem", "").strip()
    final = project.get("final_statement", "").strip() or orig
    narrowed = project.get("scope_narrowed", False)
    cal = project.get("calibration") or {}
    ref = project.get("referee_draft") or {}
    audit_a = project.get("audit_a") or {}
    audit_b = project.get("audit_b") or {}
    verify_runs = project.get("verify_runs") or []

    lines = [
        f"# Author 20-Minute Verification Guide: `{project['id']}`",
        "",
        "## 1. Scope Trace (Original Problem vs. Final Theorem)",
        f"- **Scope Narrowed**: `{'YES' if narrowed else 'NO'}`",
        f"- **Original Target**: {orig}",
        f"- **Final Proved Theorem**: {final}",
    ]
    if project.get("open_gap"):
        lines.append(f"- **Remaining Open Gap**: {project['open_gap']}")
    lines += [
        "",
        "## 2. Objective Venue Calibration",
        f"- **Primary Venue**: {cal.get('primary_level', 'L?')} — {cal.get('primary_venue', 'TBD')}",
        f"- **Backup Venue**: {cal.get('backup_level', 'L?')} — {cal.get('backup_venue', 'TBD')}",
        f"- **AI Policy Note**: {cal.get('ai_policy_note', 'Disclose AI assistance truthfully per journal policy.')}",
        f"- **Referee Draft Verdict**: `{ref.get('recommendation', 'PENDING')}`",
        "",
        "## 3. Dual Cold-Audit Summary",
        f"- **Audit A (`gpt-6.2-astra`)**: `{audit_a.get('verdict', 'N/A')}` — {audit_a.get('summary', '')[:300]}",
        f"- **Audit B (`gpt-6.3-astra`)**: `{audit_b.get('verdict', 'N/A')}` — {audit_b.get('summary', '')[:300]}",
        "",
        "## 4. Runnable Verification Commands",
    ]
    if verify_runs:
        for r in verify_runs:
            lines.append(f"- `python3 runs/{project['id']}/verify/{r['script']}` → exit `{r['exit_code']}`")
    else:
        lines.append("- No standalone numerical scripts recorded (pure analytical proof; inspect `PROOF_NOTE.md`).")
    lines += [
        "",
        "## 5. Non-Trivial Steps for Human Sign-Off",
    ]
    for step in (ref.get("key_steps_to_check") or cal.get("non_trivial_steps") or ["Verify main theorem hypotheses, edge cases, and every cited external theorem in `manuscript/main.tex`."]):
        lines.append(f"- {step}")
    lines += [
        "",
        "## 6. Pre-Submission Checklist (Human Only)",
        "- [ ] Read `manuscript/main.pdf` and verify all non-trivial lemmas above.",
        "- [ ] Confirm AI-assistance disclosure matches the target journal's current guidelines.",
        "- [ ] Submit manually — AutoResearch-Slim never auto-submits, emails, or uploads preprints.",
    ]
    out = run_dir / "AUTHOR_VERIFY_GUIDE.md"
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return out

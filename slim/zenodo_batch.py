#!/usr/bin/env python3
"""Prepare and publish L2+ AutoResearch preprints (TopTier + Slim) to Zenodo."""
from __future__ import annotations

import argparse
import datetime as dt
import difflib
import hashlib
import html
import json
import os
import re
import shutil
import sys
import time
import zipfile
from pathlib import Path

import requests

ROOT = Path(os.environ.get("AUTORESEARCH_ROOT", str(Path(__file__).resolve().parent.parent)))
TT_READY = ROOT / "AutoResearch-TopTier" / "ready_to_submit"
SLIM_READY = ROOT / "AutoResearch-Slim" / "ready_to_submit"
EXPORT_DIR = ROOT / "zenodo_exports_20261230"
EXPORT_V2_DIR = ROOT / "zenodo_exports_v2_20261231"
LOG_PATH = EXPORT_DIR / "publish.log"
REPO_URL = "https://github.com/NonoKing123456/autoresearch-math"
SITE_URL = "https://nonoking123456.github.io/autoresearch-math"
USER_AGENT = os.environ.get("ZENODO_USER_AGENT", "AutoResearch-ZenodoUploader/3.1")
PUB_DATE = "2026-12-30"
PUB_DATE_V2 = "2026-12-31"
EXCLUDED_DUPLICATES = {"random-walk-hull-joint-perimeter-clt"}

ACCENTS = {
    r"\'a": "á", r"\'e": "é", r"\'i": "í", r"\'o": "ó", r"\'u": "ú", r"\'y": "ý",
    r"\'A": "Á", r"\'E": "É", r"\`a": "à", r"\`e": "è", r"\"a": "ä", r"\"o": "ö",
    r"\"u": "ü", r"\v{c}": "č", r"\v{s}": "š", r"\v{z}": "ž", r"\l{}": "ł",
    r"\l ": "ł ", r"\'s": "ś", r"\'n": "ń", r"\'c": "ć", r"\~n": "ñ", r"\c{c}": "ç",
}


def log(msg: str) -> None:
    EXPORT_DIR.mkdir(parents=True, exist_ok=True)
    ts = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    line = f"[{ts}] {msg}"
    print(line, flush=True)
    with LOG_PATH.open("a", encoding="utf-8") as fh:
        fh.write(line + "\n")


def extract_braced(text: str, macro: str) -> str:
    m = re.search(rf"\\{macro}(?:\[[^\]]*\])?\s*\{{", text)
    if not m:
        return ""
    i, depth, out = m.end(), 1, []
    while i < len(text) and depth > 0:
        ch = text[i]
        if ch == "{" and (i == 0 or text[i - 1] != "\\"):
            depth += 1
        elif ch == "}" and (i == 0 or text[i - 1] != "\\"):
            depth -= 1
            if depth == 0:
                break
        out.append(ch)
        i += 1
    return "".join(out).strip()


def clean_tex_text(s: str) -> str:
    s = re.sub(r"\\thanks\{.*?\}", "", s, flags=re.S)
    s = re.sub(r"\\(?:textbf|textit|emph|text|mathrm)\{([^}]*)\}", r"\1", s)
    s = s.replace(r"\\", " ").replace("~", " ").replace("---", "—").replace("--", "–")
    s = s.replace(r"\(", "$").replace(r"\)", "$").replace(r"\Sinai{}", "Sinai")
    for k, v in ACCENTS.items():
        s = s.replace(k, v)
    s = re.sub(r"\\['`\"^~]\{?([A-Za-z])\}?", r"\1", s)
    return re.sub(r"\s+", " ", s).strip()


def extract_keywords(tex: str, venue: str, tier: str) -> list[str]:
    kws: list[str] = []
    for pat in (r"\\keywords\{([^}]+)\}", r"\\begin\{keyword\}(.*?)\\end\{keyword\}", r"\\paragraph\{Keywords\.?\}\s*([^\n]+)"):
        m = re.search(pat, tex, re.S | re.I)
        if m:
            raw = re.sub(r"\\sep|\\and", ",", m.group(1))
            kws = [clean_tex_text(x).strip(" .;") for x in raw.split(",") if x.strip()]
            break
    if not kws:
        kws = ["Mathematics", "Preprint", venue]
    for extra in ("AutoResearch", "Verification Dossier"):
        if extra not in kws:
            kws.append(extra)
    return kws[:12]


def discover_l2_plus(levels=("L4", "L3", "L2")) -> list[dict]:
    items = []
    for source, root in (("TopTier", TT_READY), ("Slim", SLIM_READY)):
        for d in sorted(root.iterdir()):
            if not d.is_dir() or d.name in EXCLUDED_DUPLICATES or not (d / "main.pdf").exists():
                continue
            cal = json.loads((d / "calibration.json").read_text(encoding="utf-8")) if (d / "calibration.json").exists() else {}
            lvl = (cal.get("primary_level") or "L1").upper()
            if lvl not in levels:
                continue
            items.append({
                "id": d.name,
                "source": source,
                "dir": d,
                "tier": lvl,
                "venue": cal.get("primary_venue", "Mathematics"),
                "priority": (0 if source == "TopTier" else 1, {"L4": 0, "L3": 1, "L2": 2, "L1": 3}[lvl], d.name),
            })
    items.sort(key=lambda x: x["priority"])
    return items


def export_one(item: dict, export_dir: Path = EXPORT_DIR, pub_date: str = PUB_DATE, is_v2: bool = False) -> Path:
    pid = item["id"]
    src = item["dir"]
    out = export_dir / pid
    out.mkdir(parents=True, exist_ok=True)
    tex = (src / "main.tex").read_text(encoding="utf-8", errors="replace")
    title = clean_tex_text(extract_braced(tex, "title"))
    m_abs = re.search(r"\\begin\{abstract\}(.*?)\\end\{abstract\}", tex, re.S)
    abstract = clean_tex_text(m_abs.group(1)) if m_abs else ""
    if not title or not abstract:
        raise ValueError(f"Missing title/abstract for {pid}")

    shutil.copy2(src / "main.pdf", out / "main.pdf")
    sup_zip = out / "supplement.zip"
    with zipfile.ZipFile(sup_zip, "w", zipfile.ZIP_DEFLATED) as zf:
        for fn in ("main.tex", "refs.bib", "VERIFICATION_DOSSIER.md", "AUTHOR_VERIFY_GUIDE.md", "dossier.json"):
            fp = src / fn
            if fp.is_file():
                zf.write(fp, fn)
        vdir = src / "verify"
        if vdir.is_dir():
            for vf in sorted(vdir.rglob("*")):
                if vf.is_file() and "__pycache__" not in vf.parts:
                    zf.write(vf, f"verify/{vf.relative_to(vdir).as_posix()}")

    dos = json.loads((src / "dossier.json").read_text(encoding="utf-8")) if (src / "dossier.json").exists() else {}
    n_rt = int(dos.get("redteam_count") or 0)
    n_sc = len(dos.get("verify_scripts") or [])
    desc_html = (
        f"<p>{html.escape(abstract)}</p>"
        f"<p><strong>Open Verification &amp; Audit Dossier:</strong> Produced with the AutoResearch "
        f"evidence-gated mathematical research pipeline ({n_rt} isolated cold adversarial audits, "
        f"{n_sc} runnable verification scripts bundled in <code>supplement.zip</code>). "
        f"Full dossier &amp; interactive record: "
        f"<a href=\"{SITE_URL}/papers/{pid}.html\">{SITE_URL}/papers/{pid}.html</a> · "
        f"<a href=\"{REPO_URL}/tree/main/dossiers/{pid}\">GitHub Verification Dossier</a>.</p>"
    )
    meta = {
        "title": title,
        "upload_type": "publication",
        "publication_type": "preprint",
        "publication_date": pub_date,
        "description": desc_html,
        "creators": [{"name": "Fang, Yiheng", "affiliation": "New York University", "orcid": "0009-0002-0607-1355"}],
        "keywords": extract_keywords(tex, item["venue"], item["tier"]),
        "access_right": "open",
        "license": "cc-by-4.0",
        "language": "eng",
        "prereserve_doi": True,
    }
    if is_v2:
        meta["version"] = "2.0"
        meta["notes"] = (
            "Version 2 (2026-12-31): Restored complete LaTeX source and rebuilt PDF with zero "
            "undefined references after correcting an over-broad preprint sanitization regex in v1."
        )
    (out / "meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    return out


def get_token() -> str:
    tok = os.environ.get("ZENODO_TOKEN", "").strip()
    if not tok:
        sp = Path.home() / ".autoresearch_secrets.json"
        if sp.exists():
            tok = str(json.loads(sp.read_text(encoding="utf-8")).get("ZENODO_TOKEN", "")).strip()
    if not tok:
        raise RuntimeError("Missing ZENODO_TOKEN")
    return tok


def req_with_retry(method: str, url: str, headers: dict, **kwargs) -> requests.Response:
    last_exc = None
    for attempt in range(12):
        try:
            r = requests.request(method, url, headers=headers, **kwargs)
        except requests.RequestException as exc:
            last_exc = exc
            wait = min(10 * (attempt + 1), 60)
            log(f"Request error on {method} {url}: {exc}; retrying in {wait}s...")
            time.sleep(wait)
            continue
        if r.status_code == 429 or r.status_code >= 500:
            wait = min(int(r.headers.get("Retry-After", 10 * (attempt + 1))), 90)
            log(f"HTTP {r.status_code} on {method} {url}; retrying in {wait}s...")
            time.sleep(wait)
            continue
        return r
    if last_exc:
        raise last_exc
    return r


def publish_one(item: dict, token: str) -> dict:
    pid = item["id"]
    out = EXPORT_DIR / pid
    rec_a = out / "zenodo_receipt.json"
    rec_b = item["dir"] / "zenodo_receipt.json"
    for rp in (rec_a, rec_b):
        if rp.exists():
            old = json.loads(rp.read_text(encoding="utf-8"))
            if old.get("status") == "published":
                return old

    meta = json.loads((out / "meta.json").read_text(encoding="utf-8"))
    h_json = {"Authorization": f"Bearer {token}", "User-Agent": USER_AGENT, "Content-Type": "application/json"}
    h_raw = {"Authorization": f"Bearer {token}", "User-Agent": USER_AGENT}
    base = "https://zenodo.org/api"

    # Resume existing unpublished draft if present to avoid orphan drafts
    dep_id = None
    bucket = None
    if rec_a.exists():
        old = json.loads(rec_a.read_text(encoding="utf-8"))
        if old.get("deposition_id") and old.get("bucket"):
            dep_id = old["deposition_id"]
            bucket = old["bucket"]
    if not dep_id:
        r = req_with_retry("POST", f"{base}/deposit/depositions", h_json, json={}, timeout=45)
        if r.status_code != 201:
            raise RuntimeError(f"Create failed for {pid}: HTTP {r.status_code} {r.text[:300]}")
        dep = r.json()
        dep_id = dep["id"]
        bucket = dep["links"]["bucket"]
        rec_a.write_text(json.dumps({"project_id": pid, "status": "draft", "deposition_id": dep_id, "bucket": bucket}, indent=2), encoding="utf-8")

    uploaded = []
    for lp, rn in ((out / "main.pdf", f"{pid}.pdf"), (out / "supplement.zip", f"{pid}_supplement.zip")):
        payload = lp.read_bytes()
        local_md5 = hashlib.md5(payload).hexdigest()
        ru = req_with_retry("PUT", f"{bucket}/{rn}", h_raw, data=payload, timeout=180)
        if ru.status_code not in (200, 201):
            raise RuntimeError(f"Upload {rn} failed: HTTP {ru.status_code} {ru.text[:300]}")
        info = ru.json()
        remote_md5 = str(info.get("checksum") or "").removeprefix("md5:")
        remote_sz = info.get("size")
        if remote_md5 and remote_md5 != local_md5:
            raise RuntimeError(f"Checksum mismatch for {pid}/{rn}: local={local_md5} remote={remote_md5}")
        if remote_sz is not None and int(remote_sz) != len(payload):
            raise RuntimeError(f"Size mismatch for {pid}/{rn}: local={len(payload)} remote={remote_sz}")
        uploaded.append({"filename": rn, "size": len(payload), "checksum": f"md5:{local_md5}"})

    rm = req_with_retry("PUT", f"{base}/deposit/depositions/{dep_id}", h_json, data=json.dumps({"metadata": meta}), timeout=45)
    if rm.status_code != 200:
        raise RuntimeError(f"Metadata failed for {pid}: HTTP {rm.status_code} {rm.text[:300]}")
    preres = rm.json().get("metadata", {}).get("prereserve_doi", {}).get("doi")

    pub = None
    rp_pub = req_with_retry("POST", f"{base}/deposit/depositions/{dep_id}/actions/publish", h_raw, timeout=120)
    if rp_pub.status_code in (200, 202):
        pub = rp_pub.json()
    else:
        rchk = req_with_retry("GET", f"{base}/deposit/depositions/{dep_id}", h_raw, timeout=45)
        if rchk.status_code == 200 and rchk.json().get("submitted"):
            pub = rchk.json()
        else:
            raise RuntimeError(f"Publish failed for {pid}: HTTP {rp_pub.status_code} {rp_pub.text[:300]}")

    rconf = req_with_retry("GET", f"{base}/deposit/depositions/{dep_id}", h_raw, timeout=45)
    conf = rconf.json() if rconf.status_code == 200 else pub
    concept_doi = conf.get("conceptdoi") or pub.get("conceptdoi") or ""
    rec = {
        "project_id": pid,
        "source": item["source"],
        "tier": item["tier"],
        "venue": item["venue"],
        "title": meta["title"],
        "deposition_id": dep_id,
        "status": "published",
        "submitted": bool(conf.get("submitted", True)),
        "concept_doi": concept_doi,
        "concept_url": f"https://doi.org/{concept_doi}" if concept_doi else "",
        "doi": conf.get("doi") or pub.get("doi") or preres,
        "record_url": (conf.get("links") or {}).get("record_html") or (pub.get("links") or {}).get("html") or f"https://zenodo.org/records/{dep_id}",
        "files": uploaded,
        "published_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
    }
    rec_txt = json.dumps(rec, ensure_ascii=False, indent=2)
    rec_a.write_text(rec_txt, encoding="utf-8")
    rec_b.write_text(rec_txt, encoding="utf-8")
    return rec


def needs_v2_republish(item: dict) -> bool:
    """Return True if v1 published supplement.zip main.tex has any substantive non-blank diff vs rebuilt main.tex."""
    pid = item["id"]
    v1_dir = EXPORT_DIR / pid
    rec_p = v1_dir / "zenodo_receipt.json"
    sup_p = v1_dir / "supplement.zip"
    if not rec_p.exists() or not sup_p.exists():
        return False
    rec = json.loads(rec_p.read_text(encoding="utf-8"))
    if rec.get("status") != "published":
        return False
    with zipfile.ZipFile(sup_p) as zf:
        old_tex = zf.read("main.tex").decode("utf-8", errors="replace")
    new_tex = (item["dir"] / "main.tex").read_text(encoding="utf-8", errors="replace")
    if old_tex == new_tex:
        return False
    diff_nonblank = [
        l for l in difflib.unified_diff(old_tex.splitlines(), new_tex.splitlines(), n=0)
        if (l.startswith("+") or l.startswith("-")) and not l.startswith(("+++", "---")) and l[1:].strip()
    ]
    return bool(diff_nonblank)


def publish_newversion_one(item: dict, token: str) -> dict:
    """Publish a clean v2 under the SAME Zenodo Concept DOI via official /actions/newversion."""
    pid = item["id"]
    v1_rec_p = EXPORT_DIR / pid / "zenodo_receipt.json"
    if not v1_rec_p.exists():
        raise RuntimeError(f"Missing v1 receipt for {pid}")
    v1_rec = json.loads(v1_rec_p.read_text(encoding="utf-8"))
    v1_dep_id = v1_rec["deposition_id"]
    v1_doi = v1_rec.get("doi", "")

    out = EXPORT_V2_DIR / pid
    rec_a = out / "zenodo_v2_receipt.json"
    rec_b = item["dir"] / "zenodo_v2_receipt.json"
    for rp in (rec_a, rec_b):
        if rp.exists():
            old = json.loads(rp.read_text(encoding="utf-8"))
            if old.get("status") == "published":
                return old

    meta = json.loads((out / "meta.json").read_text(encoding="utf-8"))
    h_json = {"Authorization": f"Bearer {token}", "User-Agent": USER_AGENT, "Content-Type": "application/json"}
    h_raw = {"Authorization": f"Bearer {token}", "User-Agent": USER_AGENT}
    base = "https://zenodo.org/api"

    # Resume existing unpublished v2 draft if present
    v2_dep_id = None
    v2_bucket = None
    draft_obj = None
    if rec_a.exists():
        old = json.loads(rec_a.read_text(encoding="utf-8"))
        if old.get("status") == "draft" and old.get("deposition_id"):
            rg = req_with_retry("GET", f"{base}/deposit/depositions/{old['deposition_id']}", h_raw, timeout=45)
            if rg.status_code == 200:
                draft_obj = rg.json()
                v2_dep_id = draft_obj["id"]
                v2_bucket = draft_obj["links"]["bucket"]

    if not v2_dep_id:
        rnv = req_with_retry("POST", f"{base}/deposit/depositions/{v1_dep_id}/actions/newversion", h_raw, timeout=60)
        latest_draft_url = None
        if rnv.status_code in (200, 201):
            latest_draft_url = (rnv.json().get("links") or {}).get("latest_draft")
        elif rnv.status_code == 400:
            # A previous timed-out newversion call may already have created latest_draft on Zenodo
            rv1 = req_with_retry("GET", f"{base}/deposit/depositions/{v1_dep_id}", h_raw, timeout=45)
            if rv1.status_code == 200:
                latest_draft_url = (rv1.json().get("links") or {}).get("latest_draft")
        if not latest_draft_url:
            raise RuntimeError(f"newversion failed for {pid} (v1={v1_dep_id}): HTTP {rnv.status_code} {rnv.text[:300]}")
        rg = req_with_retry("GET", latest_draft_url, h_raw, timeout=45)
        if rg.status_code != 200:
            raise RuntimeError(f"GET latest_draft failed for {pid}: HTTP {rg.status_code} {rg.text[:300]}")
        draft_obj = rg.json()
        v2_dep_id = draft_obj["id"]
        v2_bucket = draft_obj["links"]["bucket"]
        rec_a.write_text(json.dumps({
            "project_id": pid,
            "status": "draft",
            "version": "2.0",
            "v1_deposition_id": v1_dep_id,
            "v1_doi": v1_doi,
            "deposition_id": v2_dep_id,
            "bucket": v2_bucket,
        }, indent=2), encoding="utf-8")

    # Delete ALL inherited v1 files from the v2 draft
    for fobj in (draft_obj.get("files") or []):
        fid = fobj.get("id")
        if fid:
            rd = req_with_retry("DELETE", f"{base}/deposit/depositions/{v2_dep_id}/files/{fid}", h_raw, timeout=45)
            if rd.status_code not in (200, 204, 404):
                raise RuntimeError(f"DELETE inherited file {fid} failed for {pid}: HTTP {rd.status_code} {rd.text[:200]}")

    # Upload fresh restored PDF & supplement.zip and verify exact MD5 & size
    uploaded = []
    for lp, rn in ((out / "main.pdf", f"{pid}.pdf"), (out / "supplement.zip", f"{pid}_supplement.zip")):
        payload = lp.read_bytes()
        local_md5 = hashlib.md5(payload).hexdigest()
        ru = req_with_retry("PUT", f"{v2_bucket}/{rn}", h_raw, data=payload, timeout=180)
        if ru.status_code not in (200, 201):
            raise RuntimeError(f"Upload v2 {rn} failed for {pid}: HTTP {ru.status_code} {ru.text[:300]}")
        info = ru.json()
        remote_md5 = str(info.get("checksum") or "").removeprefix("md5:")
        remote_sz = info.get("size")
        if remote_md5 and remote_md5 != local_md5:
            raise RuntimeError(f"Checksum mismatch for {pid}/{rn}: local={local_md5} remote={remote_md5}")
        if remote_sz is not None and int(remote_sz) != len(payload):
            raise RuntimeError(f"Size mismatch for {pid}/{rn}: local={len(payload)} remote={remote_sz}")
        uploaded.append({"filename": rn, "size": len(payload), "checksum": f"md5:{local_md5}"})

    # Update metadata on v2 draft
    rm = req_with_retry("PUT", f"{base}/deposit/depositions/{v2_dep_id}", h_json, data=json.dumps({"metadata": meta}), timeout=45)
    if rm.status_code != 200:
        raise RuntimeError(f"Metadata v2 failed for {pid}: HTTP {rm.status_code} {rm.text[:300]}")

    # Publish v2 (with idempotent check if server published right before a read timeout)
    pub = None
    rp_pub = req_with_retry("POST", f"{base}/deposit/depositions/{v2_dep_id}/actions/publish", h_raw, timeout=120)
    if rp_pub.status_code in (200, 202):
        pub = rp_pub.json()
    else:
        rchk = req_with_retry("GET", f"{base}/deposit/depositions/{v2_dep_id}", h_raw, timeout=45)
        if rchk.status_code == 200 and rchk.json().get("submitted"):
            pub = rchk.json()
        else:
            raise RuntimeError(f"Publish v2 failed for {pid}: HTTP {rp_pub.status_code} {rp_pub.text[:300]}")

    # Confirm submitted=true via GET
    rconf = req_with_retry("GET", f"{base}/deposit/depositions/{v2_dep_id}", h_raw, timeout=45)
    conf = rconf.json() if rconf.status_code == 200 else pub
    if not conf.get("submitted", True):
        raise RuntimeError(f"v2 deposition {v2_dep_id} not marked submitted=true after publish!")

    concept_doi = conf.get("conceptdoi") or pub.get("conceptdoi") or ""
    v2_doi = conf.get("doi") or pub.get("doi") or ""
    rec = {
        "project_id": pid,
        "source": item["source"],
        "tier": item["tier"],
        "venue": item["venue"],
        "title": meta["title"],
        "version": "2.0",
        "v1_deposition_id": v1_dep_id,
        "v1_doi": v1_doi,
        "deposition_id": v2_dep_id,
        "status": "published",
        "submitted": bool(conf.get("submitted", True)),
        "concept_doi": concept_doi,
        "concept_url": f"https://doi.org/{concept_doi}" if concept_doi else "",
        "doi": v2_doi,
        "record_url": (conf.get("links") or {}).get("record_html") or (pub.get("links") or {}).get("html") or f"https://zenodo.org/records/{v2_dep_id}",
        "files": uploaded,
        "published_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
    }
    rec_txt = json.dumps(rec, ensure_ascii=False, indent=2)
    rec_a.write_text(rec_txt, encoding="utf-8")
    rec_b.write_text(rec_txt, encoding="utf-8")
    return rec


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--export-only", action="store_true")
    ap.add_argument("--skip-export", action="store_true")
    ap.add_argument("--publish", action="store_true")
    ap.add_argument("--only-l1", action="store_true")
    ap.add_argument("--all-levels", action="store_true")
    ap.add_argument("--newversion", action="store_true", help="Republish affected v1 papers as v2 under same Concept DOI")
    ap.add_argument("--only", default="", help="Comma-separated project IDs to process")
    ap.add_argument("--delay", type=int, default=12)
    ap.add_argument("--limit", type=int, default=0)
    args = ap.parse_args()

    global LOG_PATH
    if args.newversion:
        EXPORT_V2_DIR.mkdir(parents=True, exist_ok=True)
        LOG_PATH = EXPORT_V2_DIR / "publish_v2.log"

    if args.all_levels or args.newversion:
        levels = ("L4", "L3", "L2", "L1")
    elif args.only_l1:
        levels = ("L1",)
    else:
        levels = ("L4", "L3", "L2")
    items = discover_l2_plus(levels=levels)
    if args.only:
        want = {x.strip() for x in args.only.split(",") if x.strip()}
        items = [it for it in items if it["id"] in want]
    elif args.newversion:
        items = [it for it in items if needs_v2_republish(it)]

    log(f"Discovered {len(items)} papers (mode={'v2-newversion' if args.newversion else 'v1'}, levels={levels}, L4={sum(x['tier']=='L4' for x in items)}, L3={sum(x['tier']=='L3' for x in items)}, L2={sum(x['tier']=='L2' for x in items)}, L1={sum(x['tier']=='L1' for x in items)})")
    target_export_dir = EXPORT_V2_DIR if args.newversion else EXPORT_DIR
    if not args.skip_export:
        exported_cnt = 0
        for it in items:
            pid = it["id"]
            existing_rec = (EXPORT_V2_DIR / pid / "zenodo_v2_receipt.json") if args.newversion else (EXPORT_DIR / pid / "zenodo_receipt.json")
            if existing_rec.exists():
                try:
                    if json.loads(existing_rec.read_text(encoding="utf-8")).get("status") == "published":
                        continue
                except Exception:
                    pass
            export_one(it, export_dir=target_export_dir, pub_date=PUB_DATE_V2, is_v2=args.newversion)
            exported_cnt += 1
        log(f"Exported {exported_cnt} pending packages to {target_export_dir}")
    if args.export_only or not args.publish:
        return 0

    token = get_token()
    done = 0
    failed = 0
    for idx, it in enumerate(items):
        pid = it["id"]
        rec_file = (EXPORT_V2_DIR / pid / "zenodo_v2_receipt.json") if args.newversion else (EXPORT_DIR / pid / "zenodo_receipt.json")
        if rec_file.exists():
            old = json.loads(rec_file.read_text(encoding="utf-8"))
            if old.get("status") == "published":
                continue
        if done > 0 and args.delay > 0:
            time.sleep(args.delay)
        try:
            rec = publish_newversion_one(it, token) if args.newversion else publish_one(it, token)
            done += 1
            if args.newversion:
                log(f"PUBLISHED_V2 [{done}] ({it['source']} {it['tier']}) {pid} -> v2={rec['doi']} (concept={rec.get('concept_doi')}) | {rec['record_url']}")
            else:
                log(f"PUBLISHED [{done}] ({it['source']} {it['tier']}) {pid} -> {rec['doi']} | {rec['record_url']}")
        except Exception as exc:
            failed += 1
            log(f"ERROR ({it['source']} {it['tier']}) {pid}: {exc}")
            time.sleep(20)
        if args.limit and (done + failed) >= args.limit:
            break
    log(f"Batch run finished: newly published={done} failed={failed}")
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())

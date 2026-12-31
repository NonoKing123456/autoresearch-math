#!/usr/bin/env python3
"""Upload clean neutral LaTeX preprints from zenodo_preprint/ to Hexagon (hexagonmath.org).

Reads bearer token from HEXAGON_API_TOKEN env var (never hardcoded).
Supports --preview-only (compile check without publishing) and --commit (publish).
"""
from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import os
import pathlib
import re
import time
import urllib.error
import urllib.request
import uuid
import zipfile

BASE = "https://hexagonmath.org"
ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA_JSON = ROOT / "autoresearch-public" / "docs" / "data.json"
RUNS_DIR = ROOT / "autoresearch" / "runs"
RECEIPTS_DIR = ROOT / "autoresearch" / "hexagon_receipts"
TT_READY_DIR = ROOT / "AutoResearch-TopTier" / "ready_to_submit"
SLIM_READY_DIR = ROOT / "AutoResearch-Slim" / "ready_to_submit"

BUCKET_DEFAULT_MSC = {
    "组合/图论": ("05C99", "math.CO"),
    "概率/统计": ("60K35", "math.PR"),
    "分析/特殊函数": ("46B20", "math.FA"),
    "几何": ("52A40", "math.MG"),
    "数值": ("65F99", "math.NA"),
    "运筹/优化": ("90C99", "math.OC"),
    "博弈/社会选择": ("91B32", "math.OC"),
    "编码/设计/有限域": ("94B05", "math.IT"),
    "数论": ("11B75", "math.NT"),
}

MSC_TO_SUBJECT = {
    "05": "math.CO", "06": "math.CO", "11": "math.NT", "13": "math.AC",
    "14": "math.AG", "15": "math.RA", "20": "math.GR", "26": "math.CA",
    "28": "math.CA", "30": "math.CV", "33": "math.CA", "35": "math.AP",
    "41": "math.CA", "42": "math.CA", "46": "math.FA", "47": "math.FA",
    "52": "math.MG", "53": "math.DG", "55": "math.AT", "57": "math.GT",
    "58": "math.DG", "60": "math.PR", "62": "math.ST", "65": "math.NA",
    "68": "cs.DS", "81": "math-ph", "82": "math-ph", "90": "math.OC",
    "91": "math.OC", "94": "math.IT",
}

PROVENANCE_TEMPLATE = (
    "Human author (Yiheng Fang, NYU) reviewed the theorem statements, core proof architecture, "
    "and the structured 20-minute author verification guide, while detailed proof steps, finite "
    "computational certificates, and formatting were generated and audited by the AutoResearch 2.0 "
    "evidence-gated pipeline. Before any LaTeX manuscript is drafted, every result must pass five "
    "machine-enforced gates: (G0) Crossref/arXiv precedent triage, (G1) self-contained Markdown "
    "proof with iterative weight calibration, (G2) independent code re-implementation from raw "
    "definitions (isolated from author scripts) plus dual-model cold adversarial red-teaming "
    "(0 fatal/major flaws), (G3) benchmark calibration against >=5 recent published papers per "
    "candidate journal plus mock refereeing, and (G4) closed-loop LaTeX drafting and post-draft "
    "refereeing clearing all major concerns to zero. Open-source pipeline & audit catalog: "
    "https://github.com/NonoKing123456/autoresearch-math"
)


def api_call(method: str, path: str, token: str, body=None, headers=None, raw_bytes: bytes | None = None):
    hdrs = {
        "Authorization": f"Bearer {token}",
        "User-Agent": "AutoResearch-2.0/1.0",
        "Accept": "application/json",
    }
    if headers:
        hdrs.update(headers)
    data = None
    if raw_bytes is not None:
        data = raw_bytes
        hdrs.setdefault("Content-Type", "application/octet-stream")
    elif body is not None:
        data = json.dumps(body, ensure_ascii=False).encode("utf-8")
        hdrs["Content-Type"] = "application/json"
    req = urllib.request.Request(BASE + path, data=data, headers=hdrs, method=method)
    try:
        with urllib.request.urlopen(req, timeout=180) as resp:
            raw = resp.read().decode("utf-8", errors="replace")
            return resp.status, (json.loads(raw) if raw.strip().startswith(("{", "[")) else raw)
    except urllib.error.HTTPError as e:
        raw = e.read().decode("utf-8", errors="replace")
        try:
            parsed = json.loads(raw)
        except Exception:
            parsed = raw
        raise RuntimeError(f"HTTP {e.code} {method} {path}: {parsed}") from None


def parse_msc(msc_str: str, bucket: str = "", domain: str = "") -> list[str]:
    # Hexagon strictly requires complete 5-char MSC2020 codes like 14J60 (rejects XX-XX like 00-02 or 65-02)
    codes = re.findall(r"\b\d{2}[A-Z]\d{2}\b", msc_str or "")
    out = []
    for c in codes:
        if c not in out:
            out.append(c)
    if out:
        return out[:5]
    if bucket in BUCKET_DEFAULT_MSC:
        return [BUCKET_DEFAULT_MSC[bucket][0]]
    d = (domain or "").lower()
    if "probab" in d: return ["60K35"]
    if "geom" in d: return ["52A40"]
    if "pde" in d or "anal" in d: return ["46B20"]
    if "numer" in d or "matrix" in d: return ["65F99"]
    if "optim" in d or "oper" in d: return ["90C99"]
    if "game" in d or "social" in d: return ["91B32"]
    if "code" in d or "coding" in d or "info" in d: return ["94B05"]
    if "number" in d: return ["11B75"]
    return ["05C99"]


def infer_subjects(msc_codes: list[str], domain: str, bucket: str = "") -> tuple[str, list[str]]:
    subs = []
    for c in msc_codes:
        s = MSC_TO_SUBJECT.get(c[:2])
        if s and s not in subs:
            subs.append(s)
    if not subs:
        if bucket in BUCKET_DEFAULT_MSC:
            subs.append(BUCKET_DEFAULT_MSC[bucket][1])
        else:
            d = (domain or "").lower()
            if "probab" in d: subs.append("math.PR")
            elif "geom" in d: subs.append("math.MG")
            elif "pde" in d: subs.append("math.AP")
            elif "anal" in d: subs.append("math.FA")
            elif "numer" in d: subs.append("math.NA")
            elif "optim" in d or "game" in d or "auction" in d: subs.append("math.OC")
            elif "code" in d or "coding" in d or "info" in d: subs.append("math.IT")
            elif "number" in d: subs.append("math.NT")
            else: subs.append("math.CO")
    return subs[0], subs[1:8]


def receipt_path_for(pid: str) -> pathlib.Path:
    legacy = RUNS_DIR / pid / "hexagon_receipt.json"
    if legacy.exists() or (RUNS_DIR / pid).is_dir():
        return legacy
    RECEIPTS_DIR.mkdir(parents=True, exist_ok=True)
    return RECEIPTS_DIR / f"{pid}.json"


def find_source_dir(pid: str) -> pathlib.Path:
    for cand in (
        RUNS_DIR / pid / "zenodo_preprint",
        TT_READY_DIR / pid,
        SLIM_READY_DIR / pid,
    ):
        if (cand / "main.tex").is_file():
            return cand
    raise FileNotFoundError(f"Missing main.tex for {pid} in zenodo_preprint/ or ready_to_submit/")


def collect_source_files(pid: str) -> list[pathlib.Path]:
    zdir = find_source_dir(pid)
    # Hexagon rejects .bbl files (runs BibTeX directly from .tex + .bib)
    allowed_ext = {".tex", ".bib", ".sty", ".bst", ".cls"}
    files = [f for f in sorted(zdir.iterdir()) if f.is_file() and f.suffix.lower() in allowed_ext]
    files.sort(key=lambda f: (0 if f.name == "main.tex" else 1, f.name))
    return files


def build_metadata(p: dict) -> dict:
    msc_codes = parse_msc(p.get("msc", ""), p.get("bucket", ""), p.get("domain", ""))
    primary, cross = infer_subjects(msc_codes, p.get("domain", ""), p.get("bucket", ""))
    comments_parts = []
    if p.get("doi") and p.get("zenodo_url"):
        comments_parts.append(f"Archived on Zenodo with permanent DOI: https://doi.org/{p['doi']} ({p['zenodo_url']}).")
    if p.get("hal_url"):
        comments_parts.append(f"HAL mirror: {p['hal_url']}.")
    comments_parts.append(
        "AutoResearch open AI-driven mathematical research (independently code-verified & "
        "dual-model cold audited). Public verification dossier & runnable code: "
        f"https://nonoking123456.github.io/autoresearch-math/papers/{p['id']}.html#audit-dossier"
    )
    tags = []
    for k in (p.get("keywords") or [])[:10]:
        ks = str(k).strip()[:80]
        if ks and ks not in tags:
            tags.append(ks)
    for extra in ("AutoResearch", "AI-assisted mathematics"):
        if extra not in tags:
            tags.append(extra)
    return {
        "title": p["title"][:240],
        "abstract": p["abstract"][:8000],
        "comments": " ".join(comments_parts)[:2000],
        "subject": primary,
        "crossListSubjects": cross,
        "tags": tags[:12],
        "mscCodes": msc_codes,
        "authorshipMode": "no-human-author-claimed",
        "authors": [
            {
                "name": "Yiheng Fang",
                "orcid": "0009-0002-0607-1355",
                "affiliation": "New York University",
            }
        ],
        "submittingContributorIndex": 0,
        "aiSystems": [
            {
                "provider": "AutoResearch",
                "model": "AutoResearch",
                "version": "2.0",
            }
        ],
        "sponsorName": "Yiheng Fang",
        "humanUnderstanding": "some",
        "provenance": PROVENANCE_TEMPLATE,
        "correctnessConfirmed": True,
        "communityInterestConfirmed": True,
        "citationsConfirmed": True,
        "license": "CC BY 4.0",
        "rightsConfirmed": True,
    }


def upload_one(p: dict, token: str, do_commit: bool, dry_run: bool) -> dict:
    pid = p["id"]
    meta = build_metadata(p)
    src_files = collect_source_files(pid)
    members = [f.name for f in src_files]
    if dry_run:
        return {"id": pid, "dry_run": True, "files": members, "total_bytes": sum(f.stat().st_size for f in src_files), "metadata": meta}

    utc_tag = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%d")
    idem = f"ar2-{hashlib.sha256(pid.encode()).hexdigest()[:12]}-{utc_tag}-{uuid.uuid4().hex[:8]}"
    _, draft = api_call("POST", "/api/v1/submissions", token, body=meta, headers={"Idempotency-Key": idem})
    draft_id = draft.get("draftId") or draft.get("id") or draft.get("draft", {}).get("id")
    print(f"[{pid}] Draft created: {draft_id}", flush=True)

    upload_ids = []
    for f in src_files:
        raw = f.read_bytes()
        is_main = f.name == "main.tex"
        up_req = {
            "kind": "source" if is_main else "source-asset",
            "filename": f.name,
            "relativePath": f.name,
            "contentType": "application/x-tex" if f.suffix.lower() == ".tex" else "text/plain",
            "sizeBytes": len(raw),
        }
        _, up = api_call("POST", f"/api/v1/submissions/{draft_id}/uploads", token, body=up_req)
        uid = up.get("uploadId") or up.get("id") or up.get("upload", {}).get("id")
        api_call("PUT", f"/api/v1/submissions/{draft_id}/uploads/{uid}/parts/1", token, raw_bytes=raw)
        api_call("POST", f"/api/v1/submissions/{draft_id}/uploads/{uid}/complete", token, body={})
        upload_ids.append(uid)
    print(f"[{pid}] Uploaded {len(src_files)} source files directly: {members}", flush=True)

    _, precheck = api_call("GET", f"/api/v1/submissions/{draft_id}/preview/check", token)
    print(f"[{pid}] Static pre-check: {json.dumps(precheck, ensure_ascii=False)[:300]}", flush=True)

    api_call("POST", f"/api/v1/submissions/{draft_id}/preview", token, body={})
    preview_state = None
    for _ in range(40):
        time.sleep(3)
        _, pv = api_call("GET", f"/api/v1/submissions/{draft_id}/preview", token)
        latest = pv.get("latestPreview") or pv.get("preview") or pv
        st = latest.get("status") if isinstance(latest, dict) else None
        preview_state = pv
        if st in ("succeeded", "completed", "ready", "passed", "failed", "error"):
            break
    print(f"[{pid}] Preview result: {json.dumps(preview_state, ensure_ascii=False)[:400]}", flush=True)

    receipt = {"id": pid, "draftId": draft_id, "uploadIds": upload_ids, "files": members, "precheck": precheck, "preview": preview_state}
    pv_obj = (preview_state or {}).get("preview") or (preview_state or {}).get("latestPreview") or {}
    pv_status = pv_obj.get("status") if isinstance(pv_obj, dict) else None
    gate_allowed = bool(((preview_state or {}).get("gate") or {}).get("allowed"))
    precheck_ready = bool((precheck or {}).get("ready"))
    rpath = receipt_path_for(pid)
    if do_commit:
        if pv_status not in ("succeeded", "completed", "ready", "passed") or not gate_allowed:
            rpath.write_text(json.dumps(receipt, ensure_ascii=False, indent=2), encoding="utf-8")
            raise RuntimeError(f"[{pid}] Refusing commit: preview={pv_status!r}, precheck_ready={precheck_ready}, gate_allowed={gate_allowed}")
        _, committed = api_call("POST", f"/api/v1/submissions/{draft_id}/commit", token, body={})
        receipt["commit"] = committed
        print(f"[{pid}] COMMITTED: {json.dumps(committed, ensure_ascii=False)[:400]}", flush=True)
    rpath.write_text(json.dumps(receipt, ensure_ascii=False, indent=2), encoding="utf-8")
    return receipt


def revise_one(p: dict, token: str, old_draft_id: str, do_commit: bool = True) -> dict:
    """Pause (if under_review/processing), open a revision draft under the SAME Hexagon
    identifier, replace source files with restored TeX, verify preview+gate, and commit."""
    pid = p["id"]
    src_files = collect_source_files(pid)
    members = [f.name for f in src_files]

    _, st_obj = api_call("GET", f"/api/v1/submissions/{old_draft_id}", token)
    cur_status = (
        st_obj.get("status")
        or (st_obj.get("submission") or {}).get("status")
        or (st_obj.get("draft") or {}).get("status")
        or ""
    )
    print(f"[{pid}] Current Hexagon status for {old_draft_id}: {cur_status!r}", flush=True)

    pause_resp = None
    if cur_status in ("under_review", "processing", "queued", "submitted", "pending_review"):
        _, pause_resp = api_call("POST", f"/api/v1/submissions/{old_draft_id}/corrections", token, body={})
        print(f"[{pid}] Paused for corrections: {json.dumps(pause_resp, ensure_ascii=False)[:300]}", flush=True)

    _, rev_resp = api_call("POST", f"/api/v1/submissions/{old_draft_id}/revise", token, body={})
    print(f"[{pid}] Opened revision draft: {json.dumps(rev_resp, ensure_ascii=False)[:300]}", flush=True)
    rev_draft_id = (
        rev_resp.get("draftId")
        or rev_resp.get("revisionDraftId")
        or rev_resp.get("id")
        or (rev_resp.get("draft") or {}).get("id")
        or (rev_resp.get("revision") or {}).get("draftId")
    )
    if not rev_draft_id:
        raise RuntimeError(f"[{pid}] Could not determine revision draftId from: {rev_resp}")

    # Remove inherited old files from revision draft before uploading restored files
    _, rev_detail = api_call("GET", f"/api/v1/submissions/{rev_draft_id}", token)
    old_uploads = (
        rev_detail.get("uploads")
        or (rev_detail.get("draft") or {}).get("uploads")
        or []
    )
    deleted_ids = []
    for u in old_uploads:
        uid = u.get("id") or u.get("uploadId")
        if uid:
            api_call("DELETE", f"/api/v1/submissions/{rev_draft_id}/uploads/{uid}", token)
            deleted_ids.append(uid)
    print(f"[{pid}] Cleared {len(deleted_ids)} inherited upload(s) from {rev_draft_id}", flush=True)

    # Upload fresh restored source files
    upload_ids = []
    for f in src_files:
        raw = f.read_bytes()
        is_main = f.name == "main.tex"
        up_req = {
            "kind": "source" if is_main else "source-asset",
            "filename": f.name,
            "relativePath": f.name,
            "contentType": "application/x-tex" if f.suffix.lower() == ".tex" else "text/plain",
            "sizeBytes": len(raw),
        }
        _, up = api_call("POST", f"/api/v1/submissions/{rev_draft_id}/uploads", token, body=up_req)
        uid = up.get("uploadId") or up.get("id") or (up.get("upload") or {}).get("id")
        api_call("PUT", f"/api/v1/submissions/{rev_draft_id}/uploads/{uid}/parts/1", token, raw_bytes=raw)
        api_call("POST", f"/api/v1/submissions/{rev_draft_id}/uploads/{uid}/complete", token, body={})
        upload_ids.append(uid)
    print(f"[{pid}] Uploaded {len(src_files)} restored file(s): {members}", flush=True)

    _, precheck = api_call("GET", f"/api/v1/submissions/{rev_draft_id}/preview/check", token)
    print(f"[{pid}] Static pre-check: {json.dumps(precheck, ensure_ascii=False)[:300]}", flush=True)

    api_call("POST", f"/api/v1/submissions/{rev_draft_id}/preview", token, body={})
    preview_state = None
    for _ in range(40):
        time.sleep(3)
        _, pv = api_call("GET", f"/api/v1/submissions/{rev_draft_id}/preview", token)
        latest = pv.get("latestPreview") or pv.get("preview") or pv
        st = latest.get("status") if isinstance(latest, dict) else None
        preview_state = pv
        if st in ("succeeded", "completed", "ready", "passed", "failed", "error"):
            break
    print(f"[{pid}] Revision preview result: {json.dumps(preview_state, ensure_ascii=False)[:400]}", flush=True)

    pv_obj = (preview_state or {}).get("preview") or (preview_state or {}).get("latestPreview") or {}
    pv_status = pv_obj.get("status") if isinstance(pv_obj, dict) else None
    gate_allowed = bool(((preview_state or {}).get("gate") or {}).get("allowed"))
    precheck_ready = bool((precheck or {}).get("ready"))

    rev_receipt = {
        "id": pid,
        "previousDraftId": old_draft_id,
        "draftId": rev_draft_id,
        "uploadIds": upload_ids,
        "deletedUploadIds": deleted_ids,
        "files": members,
        "pause": pause_resp,
        "revise": rev_resp,
        "precheck": precheck,
        "preview": preview_state,
        "revised_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
    }
    rpath = receipt_path_for(pid)
    v2_path = rpath.with_name(f"{rpath.stem}_v2.json")
    if do_commit:
        if pv_status not in ("succeeded", "completed", "ready", "passed") or not gate_allowed:
            v2_path.write_text(json.dumps(rev_receipt, ensure_ascii=False, indent=2), encoding="utf-8")
            raise RuntimeError(f"[{pid}] Refusing revision commit: preview={pv_status!r}, precheck_ready={precheck_ready}, gate_allowed={gate_allowed}")
        _, committed = api_call("POST", f"/api/v1/submissions/{rev_draft_id}/commit", token, body={})
        rev_receipt["commit"] = committed
        print(f"[{pid}] REVISION COMMITTED: {json.dumps(committed, ensure_ascii=False)[:400]}", flush=True)

    v2_path.write_text(json.dumps(rev_receipt, ensure_ascii=False, indent=2), encoding="utf-8")
    # Preserve v1 history inside primary receipt while updating current head
    prev_history = []
    if rpath.exists():
        try:
            old_rec = json.loads(rpath.read_text(encoding="utf-8"))
            prev_history = list(old_rec.pop("previous_revisions", []))
            prev_history.append(old_rec)
        except Exception:
            pass
    merged = dict(rev_receipt)
    if prev_history:
        merged["previous_revisions"] = prev_history
    rpath.write_text(json.dumps(merged, ensure_ascii=False, indent=2), encoding="utf-8")
    return rev_receipt


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", required=True)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--commit", action="store_true")
    ap.add_argument("--revise-draft", default="", help="Existing Hexagon draftId to pause/revise under same identifier")
    args = ap.parse_args()

    token = os.environ.get("HEXAGON_API_TOKEN", "").strip()
    if not token and not args.dry_run:
        tok_file = ROOT / "autoresearch" / ".hexagon_token"
        if tok_file.exists():
            token = tok_file.read_text(encoding="utf-8-sig").strip()
    if not token and not args.dry_run:
        raise SystemExit("Set HEXAGON_API_TOKEN env var first.")
    data = json.loads(DATA_JSON.read_text(encoding="utf-8"))
    paper = next((x for x in data["papers"] if x["id"] == args.project), None)
    if not paper:
        raise SystemExit(f"Unknown project: {args.project}")
    if args.revise_draft:
        res = revise_one(paper, token, old_draft_id=args.revise_draft, do_commit=args.commit)
    else:
        res = upload_one(paper, token, do_commit=args.commit, dry_run=args.dry_run)
    print(json.dumps({"ok": True, "id": res["id"], "draftId": res.get("draftId"), "committed": "commit" in res}, ensure_ascii=False))


if __name__ == "__main__":
    main()

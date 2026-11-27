#!/usr/bin/env python3
"""Official Zenodo REST API uploader for AutoResearch 2.0 preprints.

Uses a Zenodo Personal Access Token (env: ZENODO_TOKEN, scopes: deposit:write,
deposit:actions). Defaults to creating a DRAFT deposit so you can review the
rendered record before minting a permanent DOI, unless --publish is specified.

Examples:
  # 1. Dry-run validation (no network, no token required)
  python autoresearch/upload_zenodo.py hho-nonobtuse-stability --dry-run

  # 2. Upload as DRAFT to production Zenodo (default, safe)
  $env:ZENODO_TOKEN = "your_token"
  python autoresearch/upload_zenodo.py hho-nonobtuse-stability

  # 3. Publish an already-uploaded DRAFT (mints permanent DOI)
  python autoresearch/upload_zenodo.py hho-nonobtuse-stability --publish-draft

  # 4. Upload and publish in one step
  python autoresearch/upload_zenodo.py hho-nonobtuse-stability --publish

  # 5. Test end-to-end on Zenodo Sandbox (needs sandbox token)
  python autoresearch/upload_zenodo.py hho-nonobtuse-stability --sandbox --publish
"""

from __future__ import annotations

import argparse
import datetime as dt
import html
import json
import os
import re
import sys
import time
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parent.parent
RUNS = ROOT / "autoresearch" / "runs"
USER_AGENT = "AutoResearch-ZenodoUploader/2.0 (mailto:author@example.edu)"


def parse_metadata_txt(meta_path: Path) -> dict:
    text = meta_path.read_text(encoding="utf-8")

    def _after(label: str) -> str:
        m = re.search(rf"^{re.escape(label)}:\s*\n\s*(.+)", text, re.M)
        if m:
            return m.group(1).strip()
        m2 = re.search(rf"^{re.escape(label)}:\s*(.+)", text, re.M)
        return m2.group(1).strip() if m2 else ""

    title = _after("Title")
    pub_date = _after("Publication date") or dt.date.today().isoformat()
    family = _after("Family name") or os.environ.get("AUTORESEARCH_FAMILY", "Author")
    given = _after("Given name") or os.environ.get("AUTORESEARCH_GIVEN", "Name")
    affil = _after("Affiliation") or os.environ.get("AUTORESEARCH_AFFIL", "Institution")
    kw_raw = _after("Keywords")
    kw_clean = re.sub(r"\\(?:textit|emph|textbf)\{([^}]*)\}", r"\1", kw_raw)
    keywords = [k.strip() for k in kw_clean.split(",") if k.strip()]

    m_desc = re.search(
        r"^Description \(Abstract\):\s*\n(.*?)\n\nPre-upload checklist:",
        text,
        re.S | re.M,
    )
    abstract = m_desc.group(1).strip() if m_desc else ""
    abstract = abstract.replace("~", " ")
    if not title or not abstract:
        raise ValueError(f"Incomplete metadata in {meta_path}")

    # Zenodo description accepts simple HTML; escape cleanly and wrap in <p>
    desc_html = "<p>" + html.escape(abstract) + "</p>"

    return {
        "title": title,
        "upload_type": "publication",
        "publication_type": "preprint",
        "publication_date": pub_date,
        "description": desc_html,
        "creators": [
            {
                "name": f"{family}, {given}",
                "affiliation": affil,
                "orcid": os.environ.get("AUTORESEARCH_ORCID", ""),
            }
        ],
        "keywords": keywords,
        "access_right": "open",
        "license": "cc-by-4.0",
        "language": "eng",
        "prereserve_doi": True,
    }


def api_headers(token: str, json_ct: bool = False) -> dict:
    h = {"Authorization": f"Bearer {token}", "User-Agent": USER_AGENT}
    if json_ct:
        h["Content-Type"] = "application/json"
    return h


def upload_file_to_bucket(bucket_url: str, local_path: Path, remote_name: str, token: str) -> dict:
    url = f"{bucket_url}/{remote_name}"
    with local_path.open("rb") as fp:
        r = requests.put(url, data=fp, headers=api_headers(token), timeout=180)
    if r.status_code not in (200, 201):
        raise RuntimeError(f"Upload failed for {remote_name}: HTTP {r.status_code} - {r.text[:400]}")
    return r.json()


def publish_deposition(base_url: str, dep_id: int, token: str) -> dict:
    url = f"{base_url}/deposit/depositions/{dep_id}/actions/publish"
    r = requests.post(url, headers=api_headers(token), timeout=60)
    if r.status_code not in (200, 202):
        raise RuntimeError(f"Publish failed for {dep_id}: HTTP {r.status_code} - {r.text[:400]}")
    return r.json()


def process_project(pid: str, args: argparse.Namespace, token: str) -> dict:
    zdir = RUNS / pid / "zenodo_preprint"
    meta_path = zdir / "ZENODO_METADATA.txt"
    pdf_path = zdir / "main.pdf"
    sup_path = zdir / "supplement.zip"
    receipt_name = "zenodo_sandbox_receipt.json" if args.sandbox else "zenodo_receipt.json"
    receipt_path = zdir / receipt_name

    for req in (meta_path, pdf_path):
        if not req.exists() or req.stat().st_size == 0:
            raise FileNotFoundError(f"Missing required preprint artifact: {req}")

    metadata = parse_metadata_txt(meta_path)
    base_url = "https://sandbox.zenodo.org/api" if args.sandbox else "https://zenodo.org/api"
    web_base = "https://sandbox.zenodo.org" if args.sandbox else "https://zenodo.org"

    files_to_send = [(pdf_path, f"{pid}.pdf")]
    if sup_path.exists() and sup_path.stat().st_size > 0 and not args.pdf_only:
        files_to_send.append((sup_path, f"{pid}_supplement.zip"))

    if args.dry_run:
        return {
            "project_id": pid,
            "mode": "DRY_RUN",
            "target": base_url,
            "files": [{"local": str(p), "remote": rn, "bytes": p.stat().st_size} for p, rn in files_to_send],
            "metadata": metadata,
        }

    # Publish an existing draft if --publish-draft was requested
    if args.publish_draft:
        if not receipt_path.exists():
            raise FileNotFoundError(f"No existing draft receipt at {receipt_path}")
        old = json.loads(receipt_path.read_text(encoding="utf-8"))
        if old.get("status") == "published":
            return {"project_id": pid, "status": "already_published", "doi": old.get("doi"), "record_url": old.get("record_url")}
        dep_id = int(old["deposition_id"])
        pub = publish_deposition(base_url, dep_id, token)
        old.update(
            {
                "status": "published",
                "doi": pub.get("doi"),
                "record_url": pub.get("links", {}).get("record_html") or pub.get("links", {}).get("html"),
                "published_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
            }
        )
        receipt_path.write_text(json.dumps(old, ensure_ascii=False, indent=2), encoding="utf-8")
        return old

    # Duplicate upload guard
    if receipt_path.exists() and not args.force_new:
        old = json.loads(receipt_path.read_text(encoding="utf-8"))
        raise RuntimeError(
            f"{pid} already has {receipt_name} (status={old.get('status')}, id={old.get('deposition_id')}). "
            f"Use --publish-draft to publish it, or --force-new to create a separate deposit."
        )

    # Step 1: Create empty deposition
    r = requests.post(
        f"{base_url}/deposit/depositions",
        json={},
        headers=api_headers(token, json_ct=True),
        timeout=30,
    )
    if r.status_code != 201:
        raise RuntimeError(f"Create deposition failed: HTTP {r.status_code} - {r.text[:400]}")
    dep = r.json()
    dep_id = dep["id"]
    bucket_url = dep["links"]["bucket"]

    # Step 2: Upload PDF & supplement.zip via Bucket API
    uploaded_files = []
    for local_p, remote_n in files_to_send:
        info = upload_file_to_bucket(bucket_url, local_p, remote_n, token)
        uploaded_files.append({"filename": remote_n, "size": info.get("size"), "checksum": info.get("checksum")})

    # Step 3: Set metadata
    r_meta = requests.put(
        f"{base_url}/deposit/depositions/{dep_id}",
        data=json.dumps({"metadata": metadata}),
        headers=api_headers(token, json_ct=True),
        timeout=30,
    )
    if r_meta.status_code != 200:
        raise RuntimeError(f"Metadata update failed for {dep_id}: HTTP {r_meta.status_code} - {r_meta.text[:400]}")
    dep_updated = r_meta.json()
    prereserved_doi = dep_updated.get("metadata", {}).get("prereserve_doi", {}).get("doi")

    receipt = {
        "project_id": pid,
        "environment": "sandbox" if args.sandbox else "production",
        "deposition_id": dep_id,
        "status": "draft",
        "prereserve_doi": prereserved_doi,
        "doi": None,
        "edit_url": f"{web_base}/uploads/{dep_id}",
        "record_url": None,
        "files": uploaded_files,
        "uploaded_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
    }

    # Step 4: Optional publish
    if args.publish:
        pub = publish_deposition(base_url, dep_id, token)
        receipt.update(
            {
                "status": "published",
                "doi": pub.get("doi") or prereserved_doi,
                "record_url": pub.get("links", {}).get("record_html") or pub.get("links", {}).get("html"),
                "published_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
            }
        )

    receipt_path.write_text(json.dumps(receipt, ensure_ascii=False, indent=2), encoding="utf-8")
    return receipt


def main() -> int:
    ap = argparse.ArgumentParser(description="Upload AutoResearch Zenodo preprints via official Zenodo REST API.")
    ap.add_argument("projects", nargs="*", help="Project IDs (e.g. hho-nonobtuse-stability)")
    ap.add_argument("--all-exported", action="store_true", help="Target all projects with a zenodo_preprint/ directory")
    ap.add_argument("--sandbox", action="store_true", help="Use sandbox.zenodo.org instead of production")
    ap.add_argument("--dry-run", action="store_true", help="Validate files and print payload without calling API")
    ap.add_argument("--publish", action="store_true", help="Publish immediately (mints permanent DOI; default is DRAFT)")
    ap.add_argument("--publish-draft", action="store_true", help="Publish an already-uploaded draft from zenodo_receipt.json")
    ap.add_argument("--pdf-only", action="store_true", help="Upload only the PDF without supplement.zip")
    ap.add_argument("--force-new", action="store_true", help="Allow creating a new deposit even if a receipt exists")
    ap.add_argument("--token-file", help="Optional path to a file containing the Zenodo token")
    ap.add_argument("--delay", type=int, default=5, help="Seconds to pause between multiple uploads (default: 5)")
    args = ap.parse_args()

    projects = list(args.projects)
    if args.all_exported:
        projects = sorted(p.parent.parent.name for p in RUNS.glob("*/zenodo_preprint/ZENODO_METADATA.txt"))
    if not projects:
        ap.error("Specify one or more project IDs, or pass --all-exported")

    token = ""
    if not args.dry_run:
        env_var = "ZENODO_SANDBOX_TOKEN" if args.sandbox else "ZENODO_TOKEN"
        token = os.environ.get(env_var, "").strip()
        if not token and args.token_file:
            token = Path(args.token_file).read_text(encoding="utf-8").strip()
        if not token:
            print(
                f"ERROR: Missing {env_var}.\n"
                f"Create a Personal Access Token (scopes: deposit:write, deposit:actions) at:\n"
                f"  {'https://sandbox.zenodo.org' if args.sandbox else 'https://zenodo.org'}/account/settings/applications/tokens/new/\n"
                f"Then run in PowerShell:\n"
                f"  $env:{env_var} = '<your_token>'\n",
                file=sys.stderr,
            )
            return 2

    out = []
    for idx, pid in enumerate(projects):
        if idx > 0 and not args.dry_run and args.delay > 0:
            time.sleep(args.delay)
        out.append(process_project(pid, args, token))

    print(json.dumps(out, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

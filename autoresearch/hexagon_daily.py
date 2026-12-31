#!/usr/bin/env python3
"""Daily automated Hexagon uploader: picks the next un-uploaded paper (L3 -> L2 -> L1),
runs Hexagon server-side LaTeX compile preview, commits on success, and logs progress.

Usage:
  python autoresearch/hexagon_daily.py [--count 1] [--dry-run] [--status]
"""
from __future__ import annotations

import argparse
import datetime
import json
import os
import pathlib
import sys
import time
import urllib.request

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import upload_hexagon as uh  # noqa: E402

TOKEN_FILE = HERE / ".hexagon_token"
LOG_FILE = HERE / "hexagon_daily.log"
LOCK_FILE = HERE / ".hexagon_daily.lock"
STATUS_FILE = HERE / "hexagon_queue_status.json"
TIER_ORDER = {"L4": 0, "L3": 1, "L2": 2, "L1": 3, "L0": 4}

# Active under-review journal submissions skipped from automated Hexagon uploads
# (remove an ID here if/when it is released or cleared for Hexagon mirroring)
SKIP_UNDER_REVIEW = {
    "jacobi-widom-monotonicity",    # PAMS 261125-bef29 (double-blind review)
    "hho-nonobtuse-stability",      # BIT Numerical Mathematics
    "infinite-words-abelian-min",   # Electronic Journal of Combinatorics
    "stockout-threshold-optimal",   # Operations Research Letters
    "cube-1indep-connectivity",     # Journal of Theoretical Probability
    "young-tableau-minors",         # Discrete Mathematics
}


def utc_now() -> str:
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def log(msg: str) -> None:
    line = f"[{utc_now()}] {msg}"
    if sys.stdout is not None:
        try:
            print(line, flush=True)
        except Exception:
            pass
    with LOG_FILE.open("a", encoding="utf-8") as fh:
        fh.write(line + "\n")


def acquire_lock():
    """Acquire non-blocking cross-process lock so overlapping scheduler runs never race."""
    fh = LOCK_FILE.open("a+b")
    try:
        if os.name == "nt":
            import msvcrt
            fh.seek(0)
            msvcrt.locking(fh.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            import fcntl
            fcntl.flock(fh.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        fh.close()
        return None
    return fh


def is_quota_error(err: str) -> bool:
    el = err.lower()
    if "http 429" in el or "too many requests" in el:
        return True
    return any(tok in el for tok in (
        "rate_limit", "daily_limit", "site_daily_limit", "quota_exceeded",
        "submission_limit", "daily submission limit", "daily account allowance",
        "daily allowance", "allowance reached",
    ))


def load_token() -> str:
    tok = os.environ.get("HEXAGON_API_TOKEN", "").strip()
    if tok:
        return tok
    if TOKEN_FILE.exists():
        tok = TOKEN_FILE.read_text(encoding="utf-8-sig").strip()
        if tok:
            return tok
    raise SystemExit(f"Missing Hexagon token: set HEXAGON_API_TOKEN or write {TOKEN_FILE}")


def wait_for_network(max_wait_sec: int = 120) -> bool:
    """After reboot/logon, Wi-Fi or local proxy may come up 15-60s late; wait gracefully."""
    deadline = time.time() + max_wait_sec
    while time.time() < deadline:
        try:
            req = urllib.request.Request(uh.BASE, method="HEAD", headers={"User-Agent": "AutoResearch/2.0"})
            with urllib.request.urlopen(req, timeout=10):
                return True
        except Exception:
            time.sleep(5)
    return False


def get_committed_id(pid: str) -> str | None:
    for rp in (uh.RUNS_DIR / pid / "hexagon_receipt.json", uh.RECEIPTS_DIR / f"{pid}.json"):
        if not rp.exists():
            continue
        try:
            rec = json.loads(rp.read_text(encoding="utf-8"))
            c = rec.get("commit")
            if isinstance(c, dict):
                return c.get("identifier") or c.get("versionId") or c.get("receipt", {}).get("identifier") or "committed"
        except Exception:
            continue
    return None


def ordered_papers() -> list[dict]:
    data = json.loads(uh.DATA_JSON.read_text(encoding="utf-8"))
    papers = list(data["papers"])
    papers.sort(key=lambda p: (
        TIER_ORDER.get(p.get("tier", "L0"), 9),
        0 if p.get("track") == "toptier" else 1,
        p["id"],
    ))
    return papers


def write_status(papers: list[dict]) -> dict:
    uploaded = {}
    skipped = []
    remaining = []
    for p in papers:
        hid = get_committed_id(p["id"])
        if hid:
            uploaded[p["id"]] = {"tier": p["tier"], "hexagon_id": hid, "title": p["title"]}
        elif p["id"] in SKIP_UNDER_REVIEW:
            skipped.append({"id": p["id"], "tier": p["tier"], "venue": p.get("venue", ""), "title": p["title"]})
        else:
            remaining.append({"id": p["id"], "tier": p["tier"], "title": p["title"]})
    summary = {
        "updated_utc": utc_now(),
        "total": len(papers),
        "uploaded_count": len(uploaded),
        "skipped_under_review_count": len(skipped),
        "remaining_count": len(remaining),
        "next_up": remaining[:5],
        "skipped_under_review": skipped,
        "uploaded": uploaded,
    }
    STATUS_FILE.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return summary


def committed_today_count(papers: list[dict]) -> int:
    today = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d")
    cnt = 0
    for p in papers:
        for rp in (uh.RUNS_DIR / p["id"] / "hexagon_receipt.json", uh.RECEIPTS_DIR / f"{p['id']}.json"):
            if not rp.exists():
                continue
            try:
                rec = json.loads(rp.read_text(encoding="utf-8"))
                c = rec.get("commit")
                if not isinstance(c, dict):
                    continue
                ts = (c.get("receipt") or {}).get("receivedAt") or ""
                if str(ts).startswith(today):
                    cnt += 1
                    break
            except Exception:
                pass
    return cnt


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--count", type=int, default=1, help="Target number of papers to upload per UTC day")
    ap.add_argument("--dry-run", action="store_true", help="Preview queue without contacting Hexagon")
    ap.add_argument("--status", action="store_true", help="Refresh and print queue status only")
    ap.add_argument("--force", action="store_true", help="Ignore today's UTC upload guard")
    args = ap.parse_args()

    papers = ordered_papers()
    summary = write_status(papers)
    if args.status:
        print(json.dumps(summary, ensure_ascii=False, indent=2))
        return

    queue = [p for p in papers if not get_committed_id(p["id"]) and p["id"] not in SKIP_UNDER_REVIEW]
    if not queue:
        log("ALL_DONE: all eligible papers have been committed to Hexagon.")
        return

    already_today = committed_today_count(papers)
    remaining_today = max(0, args.count - already_today) if not args.force else max(1, args.count)
    if remaining_today == 0:
        log(f"ALREADY_UPLOADED_TODAY: already committed {already_today} paper(s) on UTC {utc_now()[:10]}; skipping.")
        return

    if args.dry_run:
        log(f"DRY_RUN: uploaded={summary['uploaded_count']}/{summary['total']} | next={[p['id'] for p in queue[:remaining_today]]}")
        return

    if not wait_for_network(max_wait_sec=120):
        log("ERROR: Network unreachable after 120s wait; will retry on next schedule/logon.")
        sys.exit(1)

    lock_fh = acquire_lock()
    if lock_fh is None:
        log("SKIP_LOCKED: another hexagon_daily instance is already running.")
        return

    token = load_token()
    done_now = 0
    attempts = 0
    hit_quota = False
    max_attempts = max(remaining_today + 4, 5)
    try:
        for p in queue:
            if done_now >= remaining_today or attempts >= max_attempts:
                break
            attempts += 1
            pid = p["id"]
            log(f"START [{p['tier']}] {pid} — {p['title']}")
            try:
                rec = uh.upload_one(p, token, do_commit=True, dry_run=False)
                c = rec.get("commit", {})
                hid = c.get("identifier") or c.get("versionId") or "unknown"
                log(f"SUCCESS [{p['tier']}] {pid} -> {hid} (draft={rec.get('draftId')})")
                done_now += 1
            except Exception as ex:
                err = str(ex)
                log(f"ERROR [{p['tier']}] {pid}: {err}")
                if is_quota_error(err):
                    hit_quota = True
                    log("STOP_QUOTA: hit Hexagon daily/rate limit; will resume next scheduled run.")
                    break
                log(f"SKIP_AND_CONTINUE: moving past {pid} so one paper never stalls the daily queue.")
                continue
        write_status(papers)
        log(f"RUN_COMPLETE: committed_this_run={done_now} | remaining={len(queue) - done_now}")
    finally:
        try:
            if os.name == "nt":
                import msvcrt
                lock_fh.seek(0)
                msvcrt.locking(lock_fh.fileno(), msvcrt.LK_UNLCK, 1)
            lock_fh.close()
        except Exception:
            pass
    if attempts > 0 and done_now == 0 and not hit_quota:
        sys.exit(1)


if __name__ == "__main__":
    main()

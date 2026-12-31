#!/usr/bin/env python3
"""Aggregate exact cumulative Wave 1 + Wave 2 (Slim + TopTier) telemetry from raw logs."""
from __future__ import annotations

import datetime as dt
import json
import pathlib
import re
from collections import Counter, defaultdict

# Frozen audited Wave-1 baseline (2026-11-19 to 2026-11-27)
W1_OVERVIEW = {
    "calendar_start": "2026-11-19",
    "total_projects": 100,
    "completed_manuscripts": 68,
    "total_worker_runs": 2103,
    "ok_worker_runs": 2089,
    "total_worker_hours": 389.7,
    "daily_runs": [
        {"date": "2026-11-19", "runs": 2},
        {"date": "2026-11-24", "runs": 163},
        {"date": "2026-11-25", "runs": 267},
        {"date": "2026-11-26", "runs": 876},
        {"date": "2026-11-27", "runs": 795},
    ],
    "funnel": {
        "G0 Registered": 100,
        "G1 Proved": 92,
        "G2 Verified & Red-Teamed": 84,
        "G3 Venue Calibrated": 71,
        "G4 Drafted & Bundled": 66,
    },
    "role_stats": [
        {"role": "scout_high", "runs": 368, "ok_rate": 100.0, "avg_minutes": 11.7, "total_hours": 71.8},
        {"role": "speedtest", "runs": 62, "ok_rate": 98.4, "avg_minutes": 28.7, "total_hours": 29.7},
        {"role": "prove", "runs": 536, "ok_rate": 98.9, "avg_minutes": 18.0, "total_hours": 161.2},
        {"role": "weigh", "runs": 379, "ok_rate": 98.9, "avg_minutes": 4.7, "total_hours": 29.6},
        {"role": "verify", "runs": 155, "ok_rate": 100.0, "avg_minutes": 8.8, "total_hours": 22.8},
        {"role": "redteam", "runs": 130, "ok_rate": 99.2, "avg_minutes": 6.5, "total_hours": 14.0},
        {"role": "redteam2", "runs": 81, "ok_rate": 100.0, "avg_minutes": 7.8, "total_hours": 10.5},
        {"role": "calibrate", "runs": 80, "ok_rate": 100.0, "avg_minutes": 3.6, "total_hours": 4.8},
        {"role": "referee", "runs": 53, "ok_rate": 100.0, "avg_minutes": 5.1, "total_hours": 4.5},
        {"role": "draft", "runs": 75, "ok_rate": 100.0, "avg_minutes": 16.2, "total_hours": 20.2},
        {"role": "referee_draft", "runs": 5, "ok_rate": 100.0, "avg_minutes": 6.5, "total_hours": 0.5},
    ],
}


def compute_cumulative_telemetry(root: pathlib.Path, zenodo_live: int, n_sub: int) -> dict:
    slim = root / "AutoResearch-Slim"
    tt = root / "AutoResearch-TopTier"

    # 1. Deduplicated Wave-2 project funnel (Slim 192 + TopTier 6 = 193 unique projects)
    s_projs = {}
    if (slim / "registry.json").is_file():
        raw = json.loads((slim / "registry.json").read_text(encoding="utf-8")).get("projects", [])
        for p in (raw.values() if isinstance(raw, dict) else raw):
            s_projs[p["id"]] = p

    tt_projs = {}
    for sf in ("state.json", "state_w2.json"):
        sp = tt / sf
        if sp.is_file():
            for pid, p in (json.loads(sp.read_text(encoding="utf-8")).get("projects") or {}).items():
                tt_projs[pid] = p

    all_w2_ids = set(s_projs.keys()) | set(tt_projs.keys())
    w2_g0 = len(all_w2_ids)
    w2_g1 = w2_g2 = w2_g3 = w2_g4 = 0
    for pid in all_w2_ids:
        sp = s_projs.get(pid) or {}
        tp = tt_projs.get(pid) or {}
        st_s, st_t = sp.get("stage", ""), tp.get("stage", "")
        g1 = (
            st_s in ("AUDIT", "CALIBRATE", "DRAFT", "DONE")
            or sp.get("proof_verdict") == "PROVED"
            or bool(sp.get("audit_a") or sp.get("audit_b"))
            or bool(tp)
        )
        g2 = (
            st_s in ("CALIBRATE", "DRAFT", "DONE")
            or (bool(sp.get("audit_a")) and sp["audit_a"].get("verdict") == "PASS" and bool(sp.get("audit_b")) and sp["audit_b"].get("verdict") == "PASS")
            or bool(sp.get("calibration"))
            or (bool(tp.get("audit_a")) and tp["audit_a"].get("verdict") == "PASS" and bool(tp.get("audit_b")) and tp["audit_b"].get("verdict") == "PASS")
            or st_t in ("DRAFT", "DONE")
        )
        g3 = (
            st_s in ("DRAFT", "DONE")
            or (bool(sp.get("calibration")) and sp["calibration"].get("verdict") == "PASS")
            or bool(sp.get("referee_draft"))
            or bool(tp.get("calibration"))
            or st_t in ("DRAFT", "DONE")
        )
        g4 = st_s == "DONE" or st_t == "DONE" or (tt / "ready_to_submit" / pid / "main.pdf").is_file()
        w2_g1 += int(g1)
        w2_g2 += int(g2)
        w2_g3 += int(g3)
        w2_g4 += int(g4)

    # 2. Scan all Wave-2 worker runs from worker_logs + TopTier logs + _scout_logs
    role_w2 = defaultdict(lambda: {"runs": 0, "ok": 0, "sec": 0.0})
    daily_w2 = Counter()
    per_proj = defaultdict(lambda: {"runs": 0, "sec": 0.0})

    log_dirs = []
    if (slim / "runs").is_dir():
        for d in (slim / "runs").iterdir():
            if d.is_dir():
                if d.name == "_scout_logs":
                    log_dirs.append(("_scout", d))
                elif (d / "worker_logs").is_dir():
                    log_dirs.append((d.name, d / "worker_logs"))
    if (tt / "projects").is_dir():
        for d in (tt / "projects").iterdir():
            if d.is_dir() and (d / "logs").is_dir():
                log_dirs.append((d.name, d / "logs"))

    for pid, ldir in log_dirs:
        for p in ldir.glob("*_prompt.txt"):
            m = re.match(r"^(\d{8}T\d{6}Z)_(.+)_prompt$", p.stem)
            if not m:
                continue
            ts_str, raw_role = m.group(1), m.group(2)
            # Group by Beijing calendar date (UTC+8) for Wave 2 so 12-29 & 12-30 overnight splits naturally
            t_utc = dt.datetime.strptime(ts_str, "%Y%m%dT%H%M%SZ").replace(tzinfo=dt.timezone.utc)
            day = (t_utc + dt.timedelta(hours=8)).strftime("%Y-%m-%d")
            daily_w2[day] += 1
            out_p = p.with_name(p.name.replace("_prompt.txt", "_out.json"))
            err_p = p.with_name(p.name.replace("_prompt.txt", "_stderr.log"))
            ok = out_p.exists() and out_p.stat().st_size > 10
            try:
                t1 = (out_p if ok else (err_p if err_p.exists() else p)).stat().st_mtime
                dur = max(10.0, min(3600.0, t1 - t_utc.timestamp()))
            except Exception:
                dur = 120.0
            rl = raw_role.lower()
            if "scout" in rl: role = "scout_high"
            elif "route_a" in rl or "route_b" in rl or "synth" in rl or "consolid" in rl or rl.startswith("prove"): role = "prove"
            elif "attack" in rl or "audit_a" in rl: role = "redteam"
            elif "audit_b" in rl: role = "redteam2"
            elif "calibrat" in rl: role = "calibrate"
            elif "referee" in rl: role = "referee_draft"
            elif "draft" in rl: role = "draft"
            elif "verify" in rl: role = "verify"
            else: role = "prove"
            role_w2[role]["runs"] += 1
            if ok: role_w2[role]["ok"] += 1
            role_w2[role]["sec"] += dur
            if pid != "_scout":
                per_proj[pid]["runs"] += 1
                per_proj[pid]["sec"] += dur

    # 2b. Compute exact adversarial bounce / revision / honest-narrowing stats from raw logs
    bounced_pids: set[str] = set()
    audit_revise_events = 0
    narrowed_pids: set[str] = set()
    referee_major_revisions = 0

    # Wave 1 red-team bounces
    w1_runs = root / "autoresearch" / "runs"
    if w1_runs.is_dir():
        for rp in w1_runs.glob("*/redteam*.json"):
            try:
                rd = json.loads(rp.read_text(encoding="utf-8"))
                rv = str(rd.get("verdict") or rd.get("decision") or "").upper()
                if any(k in rv for k in ("REVISE", "FAIL", "REJECT", "FIX", "MAJOR", "BLOCK", "KILL")):
                    bounced_pids.add(rp.parent.name)
                    audit_revise_events += 1
            except Exception:
                pass

    # Wave 2 Slim events
    slim_ev = slim / "events.jsonl"
    if slim_ev.is_file():
        for line in slim_ev.read_text(encoding="utf-8", errors="replace").splitlines():
            if not line.strip():
                continue
            try:
                rec = json.loads(line)
            except Exception:
                continue
            ev = rec.get("event")
            pid = rec.get("project")
            if ev == "prove_done" and rec.get("status") == "NARROWED_PROVED" and pid:
                narrowed_pids.add(pid)
            elif ev in ("audit_a_done", "audit_b_done") and rec.get("verdict") == "REVISE":
                audit_revise_events += 1
                if pid:
                    bounced_pids.add(pid)
            elif ev == "draft_done" and rec.get("referee") == "MAJOR_REVISION":
                referee_major_revisions += 1

    # Wave 2 TopTier events
    for fn in ("events.jsonl", "events_w2.jsonl"):
        tp_ev = tt / fn
        if not tp_ev.is_file():
            continue
        for line in tp_ev.read_text(encoding="utf-8", errors="replace").splitlines():
            if not line.strip():
                continue
            try:
                rec = json.loads(line)
            except Exception:
                continue
            ev = rec.get("event")
            pid = rec.get("project")
            if ev == "audit_done":
                va, vb = rec.get("audit_a"), rec.get("audit_b")
                revs = int(va == "REVISE") + int(vb == "REVISE")
                if revs:
                    audit_revise_events += revs
                    if pid:
                        bounced_pids.add(pid)
            elif ev == "draft_done" and rec.get("referee") == "MAJOR_REVISION":
                referee_major_revisions += 1

    # 3. Merge Wave 1 + Wave 2
    w2_total_runs = sum(v["runs"] for v in role_w2.values())
    w2_ok_runs = sum(v["ok"] for v in role_w2.values())
    w2_total_hrs = round(sum(v["sec"] for v in role_w2.values()) / 3600.0, 1)

    merged_roles = []
    for r in W1_OVERVIEW["role_stats"]:
        name = r["role"]
        w2 = role_w2.get(name, {"runs": 0, "ok": 0, "sec": 0.0})
        w1_ok = round(r["runs"] * r["ok_rate"] / 100.0)
        tot_runs = r["runs"] + w2["runs"]
        tot_ok = w1_ok + w2["ok"]
        tot_hrs = round(r["total_hours"] + w2["sec"] / 3600.0, 1)
        avg_min = round((tot_hrs * 60.0) / max(1, tot_runs), 1)
        merged_roles.append({
            "role": name,
            "runs": tot_runs,
            "ok_rate": round(100.0 * tot_ok / max(1, tot_runs), 1),
            "avg_minutes": avg_min,
            "total_hours": tot_hrs,
        })

    daily_merged = list(W1_OVERVIEW["daily_runs"]) + [
        {"date": d, "runs": cnt} for d, cnt in sorted(daily_w2.items())
    ]

    f1 = W1_OVERVIEW["funnel"]
    funnel = [
        {"stage": "G0 Registered", "count": f1["G0 Registered"] + w2_g0},
        {"stage": "G1 Proved", "count": f1["G1 Proved"] + w2_g1},
        {"stage": "G2 Verified & Red-Teamed", "count": f1["G2 Verified & Red-Teamed"] + w2_g2},
        {"stage": "G3 Venue Calibrated", "count": f1["G3 Venue Calibrated"] + w2_g3},
        {"stage": "G4 Drafted & Bundled", "count": f1["G4 Drafted & Bundled"] + w2_g4},
        {"stage": "Zenodo Published (DOI)", "count": zenodo_live},
        {"stage": "Journal Submitted", "count": n_sub},
    ]

    tot_runs_all = W1_OVERVIEW["total_worker_runs"] + w2_total_runs
    tot_ok_all = W1_OVERVIEW["ok_worker_runs"] + w2_ok_runs
    tot_hrs_all = round(W1_OVERVIEW["total_worker_hours"] + w2_total_hrs, 1)

    return {
        "overview_patch": {
            "calendar_start": "2026-11-19",
            "calendar_end": daily_merged[-1]["date"] if daily_merged else "2026-12-31",
            "calendar_days": len(daily_merged),
            "total_projects": f1["G0 Registered"] + w2_g0,
            "completed_manuscripts": W1_OVERVIEW["completed_manuscripts"] + w2_g4,
            "total_worker_runs": tot_runs_all,
            "ok_worker_runs": tot_ok_all,
            "success_rate_pct": round(100.0 * tot_ok_all / max(1, tot_runs_all), 1),
            "total_worker_hours": tot_hrs_all,
            "max_parallel_workers": 30,
            "wip_limit": 30,
            "core_role_runs": sum(r["runs"] for r in merged_roles),
            "audit_bounced_projects": len(bounced_pids),
            "audit_revise_events": audit_revise_events,
            "narrowed_projects": len(narrowed_pids),
            "referee_major_revisions": referee_major_revisions,
        },
        "funnel": funnel,
        "daily_runs": daily_merged,
        "role_stats": merged_roles,
        "per_proj": {k: {"runs": v["runs"], "minutes": round(v["sec"] / 60.0, 1)} for k, v in per_proj.items()},
    }

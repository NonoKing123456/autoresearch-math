"""AutoResearch-Slim: single-loop, reverse-priority research pipeline engine."""
from __future__ import annotations

import argparse
from collections import Counter
from concurrent.futures import Future, ThreadPoolExecutor
import fcntl
import json
import os
import re
import shutil
import sys
import threading
import time
from pathlib import Path
from typing import Any

from .codex import run_codex
from .dossier import build_verification_dossier
from .config import (
    ACTIVE_STAGES,
    BOARD_PATH,
    EVENTS_PATH,
    LOCK_PATH,
    MAX_AUDIT_REVISES,
    MAX_PER_VENUE,
    MAX_PROVE_ROUNDS,
    MAX_SCOUT_CONCURRENT,
    MAX_WORKERS,
    PUBLISHER_AI_POLICIES,
    READY_DIR,
    REGISTRY_PATH,
    RUNS_DIR,
    SCOUT_BUCKETS,
    SCOUT_TRIGGER_WIP,
    STAGE_PRIORITY,
    STOP_FLAG,
    WIP_LIMIT,
    load_venue_tiers,
    lookup_venue,
)
from .prompts import (
    AUDIT_SCHEMA,
    CALIBRATE_SCHEMA,
    DRAFT_SCHEMA,
    PROVE_SCHEMA,
    REFEREE_SCHEMA,
    SCOUT_SCHEMA,
    build_audit_a_prompt,
    build_audit_b_prompt,
    build_calibrate_prompt,
    build_draft_prompt,
    build_prove_prompt,
    build_referee_draft_prompt,
    build_scout_prompt,
)
from .tools import (
    compile_latex,
    fetch_literature,
    fetch_venue_benchmarks,
    generate_author_guide,
    run_verify_scripts,
)

REG_LOCK = threading.RLock()


def now_utc() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def log_event(event: str, project_id: str | None = None, **extra: Any) -> None:
    rec = {"utc": now_utc(), "event": event, "project": project_id, **extra}
    line = json.dumps(rec, ensure_ascii=False)
    with REG_LOCK:
        with EVENTS_PATH.open("a", encoding="utf-8") as fh:
            fh.write(line + "\n")
    print(line, flush=True)


def load_registry() -> dict[str, Any]:
    with REG_LOCK:
        if not REGISTRY_PATH.is_file():
            return {"version": "slim-1.0", "updated_at": now_utc(), "projects": []}
        return json.loads(REGISTRY_PATH.read_text(encoding="utf-8"))


def save_registry(reg: dict[str, Any]) -> None:
    with REG_LOCK:
        reg["updated_at"] = now_utc()
        tmp = REGISTRY_PATH.with_suffix(".json.tmp")
        tmp.write_text(json.dumps(reg, ensure_ascii=False, indent=2), encoding="utf-8")
        os.replace(tmp, REGISTRY_PATH)


def get_project(reg: dict[str, Any], pid: str) -> dict[str, Any]:
    for p in reg["projects"]:
        if p["id"] == pid:
            return p
    raise KeyError(f"Unknown project: {pid}")


def update_project(pid: str, fn) -> dict[str, Any]:
    with REG_LOCK:
        reg = load_registry()
        p = get_project(reg, pid)
        fn(p)
        p["updated_at"] = now_utc()
        save_registry(reg)
        return dict(p)


def active_wip_count(reg: dict[str, Any]) -> int:
    return sum(1 for p in reg["projects"] if p.get("stage") in ACTIVE_STAGES)


def saturated_venues(reg: dict[str, Any]) -> list[str]:
    counts: Counter[str] = Counter()
    for p in reg["projects"]:
        if p.get("stage") in ACTIVE_STAGES or p.get("stage") == "DONE":
            v = (p.get("calibration") or {}).get("primary_venue") or ""
            if v:
                counts[v] += 1
    return [v for v, c in counts.items() if c >= MAX_PER_VENUE]


def venue_ladder_text() -> str:
    lines = []
    for v in load_venue_tiers():
        lvl = v.get("level") or v.get("tier") or "L?"
        name = v.get("name") or ""
        pub = v.get("publisher") or "Other"
        issn = v.get("issn") or ""
        field = v.get("field") or ""
        lines.append(f"- {lvl} | {name} | pub={pub} | issn={issn} | {field}")
    return "\n".join(lines[:140])


def pick_candidate_venues(field: str, sat: list[str], limit: int = 3) -> list[dict[str, Any]]:
    low_field = (field or "").lower()
    scored = []
    for v in load_venue_tiers():
        name = v.get("name") or ""
        if not name or name in sat:
            continue
        lvl = str(v.get("level") or v.get("tier") or "")
        if lvl not in ("L1", "L2", "L3", "L4"):
            continue
        blob = json.dumps(v, ensure_ascii=False).lower()
        hit = 2 if (low_field and low_field in blob) else 0
        lvl_pref = 1 if lvl in ("L2", "L3") else 0
        scored.append((hit + lvl_pref, v))
    scored.sort(key=lambda x: x[0], reverse=True)
    picked, pubs = [], set()
    for _, v in scored:
        pub = v.get("publisher") or "Other"
        if len(picked) < limit and (pub not in pubs or len(pubs) >= 2):
            picked.append(v)
            pubs.add(pub)
    return picked


def render_board(reg: dict[str, Any], running_tasks: dict[str, str] | None = None, worker_count: int | None = None) -> None:
    running_tasks = running_tasks or {}
    wcount = len(running_tasks) if worker_count is None else worker_count
    projs = reg.get("projects", [])
    by_stage = Counter(p.get("stage", "?") for p in projs)
    done = [p for p in projs if p.get("stage") == "DONE"]
    active = sorted(
        [p for p in projs if p.get("stage") in ACTIVE_STAGES],
        key=lambda p: (-STAGE_PRIORITY.get(p["stage"], 0), p.get("updated_at", "")),
    )
    lines = [
        "# AutoResearch-Slim Board",
        f"Updated: `{now_utc()}` | Active WIP: **{len(active)}/{WIP_LIMIT}** | Running Workers: **{wcount}/{MAX_WORKERS}** | Ready Papers (DONE): **{len(done)}**",
        "",
        f"Stage counts: `{dict(by_stage)}`",
        "",
        "## Ready to Submit (DONE)",
    ]
    if done:
        lines.append("| Project | Venue Fit | Referee | PDF | Guide |")
        lines.append("|---|---|---|---|---|")
        for p in done:
            c = p.get("calibration") or {}
            fit = f"{c.get('primary_level','?')} ({c.get('primary_venue','?')}) / {c.get('backup_level','?')} ({c.get('backup_venue','?')})"
            ref = (p.get("referee_draft") or {}).get("recommendation", "?")
            lines.append(f"| `{p['id']}` | {fit} | {ref} | `ready_to_submit/{p['id']}/main.pdf` | `AUTHOR_VERIFY_GUIDE.md` |")
    else:
        lines.append("_None yet._")

    lines += ["", "## Active Pipeline (Reverse Priority: DRAFT > CALIBRATE > AUDIT > PROVE)"]
    if active:
        lines.append("| Stage | Project | Round | Running | Note |")
        lines.append("|---|---|---:|---|---|")
        for p in active:
            run_lbl = running_tasks.get(p["id"], "")
            note = (p.get("note") or p.get("status_note") or "")[:90].replace("|", "/")
            lines.append(f"| **{p['stage']}** | `{p['id']}` | {p.get('prove_rounds', 0)} | `{run_lbl}` | {note} |")
    else:
        lines.append("_No active projects._")

    BOARD_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")


def _stop_requested() -> bool:
    return STOP_FLAG.exists()


def step_scout(bucket_name: str, bucket_desc: str) -> None:
    reg = load_registry()
    existing = [p["id"] for p in reg["projects"]]
    sat = saturated_venues(reg)
    log_event("scout_start", bucket=bucket_name)
    prompt = build_scout_prompt(bucket_name, bucket_desc, existing, sat)
    res = run_codex("scout", prompt, SCOUT_SCHEMA, RUNS_DIR, RUNS_DIR / "_scout_logs", tag=bucket_name, stop_check=_stop_requested)
    if not res.get("is_novel"):
        log_event("scout_rejected", bucket=bucket_name, reason=res.get("reject_reason", ""))
        return
    slug = re.sub(r"[^a-z0-9-]+", "-", res["slug"].lower()).strip("-")[:48]
    if not slug:
        log_event("scout_invalid_slug", bucket=bucket_name)
        return
    with REG_LOCK:
        reg = load_registry()
        if any(p["id"] == slug for p in reg["projects"]):
            log_event("scout_duplicate", slug)
            return
        if active_wip_count(reg) >= WIP_LIMIT:
            log_event("scout_wip_full", slug)
            return
        run_dir = RUNS_DIR / slug
        run_dir.mkdir(parents=True, exist_ok=True)
        (run_dir / "SPEC.md").write_text(
            f"# {res['title']}\n\nField: {bucket_name}\n\n## Problem\n{res['problem_statement']}\n\n"
            f"## Known Prior State\n{res['known_prior_state']}\n\n"
            f"## Attack Idea\n{res['concrete_attack_idea']}\n\n"
            f"## Fallback Theorem Idea\n{res['fallback_theorem_idea']}\n",
            encoding="utf-8",
        )
        proj = {
            "id": slug,
            "title": res["title"],
            "field": bucket_name,
            "stage": "PROVE",
            "original_problem": res["problem_statement"],
            "final_statement": res["problem_statement"],
            "scope_narrowed": False,
            "open_gap": "",
            "literature_query": res["literature_query"],
            "known_prior_state": res["known_prior_state"],
            "prove_rounds": 0,
            "audit_revises": 0,
            "draft_revises": 0,
            "prove_feedback": f"Initial attack idea: {res['concrete_attack_idea']}\nFallback theorem idea: {res['fallback_theorem_idea']}",
            "audit_a": None,
            "audit_b": None,
            "calibration": None,
            "referee_draft": None,
            "note": f"Scouted ({res['target_level']} target)",
            "created_at": now_utc(),
            "updated_at": now_utc(),
        }
        reg["projects"].append(proj)
        save_registry(reg)
    # Fetch real literature right after registration (network errors non-fatal)
    fetch_literature(res["literature_query"], RUNS_DIR / slug / "precedent.json")
    log_event("scout_registered", slug, field=bucket_name, target=res["target_level"])


def step_prove(pid: str) -> None:
    reg = load_registry()
    proj = get_project(reg, pid)
    run_dir = RUNS_DIR / pid
    run_dir.mkdir(parents=True, exist_ok=True)
    round_num = int(proj.get("prove_rounds", 0)) + 1
    proof_path = run_dir / "PROOF_NOTE.md"
    prior_proof = proof_path.read_text(encoding="utf-8", errors="replace") if proof_path.is_file() else ""
    log_event("prove_start", pid, round=round_num)
    prompt = build_prove_prompt(proj, round_num, MAX_PROVE_ROUNDS, prior_proof, proj.get("prove_feedback", ""))
    res = run_codex("prove", prompt, PROVE_SCHEMA, run_dir, tag=f"r{round_num}", stop_check=_stop_requested)
    verify_runs = run_verify_scripts(run_dir / "verify")

    def _apply(p: dict[str, Any]) -> None:
        p["prove_rounds"] = round_num
        p["verify_runs"] = verify_runs
        status = res["status"]
        has_note = proof_path.is_file() and proof_path.stat().st_size > 400
        if status in ("PROVED", "NARROWED_PROVED") and has_note:
            p["final_statement"] = res["final_statement"].strip() or p["original_problem"]
            p["scope_narrowed"] = (status == "NARROWED_PROVED")
            p["open_gap"] = res.get("open_gap", "").strip()
            p["audit_a"] = None
            p["audit_b"] = None
            p["stage"] = "AUDIT"
            p["note"] = f"{status} in R{round_num}; awaiting dual cold audit"
        elif status == "PARTIAL" and round_num < MAX_PROVE_ROUNDS:
            p["prove_feedback"] = res.get("next_step_if_partial", "")
            p["note"] = f"PARTIAL R{round_num}/{MAX_PROVE_ROUNDS}: {res.get('proof_summary','')[:70]}"
        else:
            p["stage"] = "PARKED"
            p["note"] = f"Parked after R{round_num} ({status}): {res.get('proof_summary','')[:80]}"

    updated = update_project(pid, _apply)
    log_event("prove_done", pid, round=round_num, status=res["status"], next_stage=updated["stage"])


def step_audit(pid: str, side: str) -> None:
    """Run Cold Audit A (gpt-6.2-astra) or Cold Audit B (gpt-6.3-astra) independently."""
    reg = load_registry()
    proj = get_project(reg, pid)
    run_dir = RUNS_DIR / pid
    proof_note = (run_dir / "PROOF_NOTE.md").read_text(encoding="utf-8", errors="replace")
    log_event(f"{side}_start", pid)

    if side == "audit_a":
        pre_verify = run_verify_scripts(run_dir / "verify")
        prompt = build_audit_a_prompt(proj, proof_note, pre_verify)
        res = run_codex("audit_a", prompt, AUDIT_SCHEMA, run_dir, stop_check=_stop_requested)
        # Host re-runs verify/ including any new adversarial script written by Audit A
        post_verify = run_verify_scripts(run_dir / "verify")
        failed_scripts = [r for r in post_verify if r["exit_code"] != 0]
        if failed_scripts and res["verdict"] == "PASS":
            res["verdict"] = "REVISE"
            res["fixable_flaws"].append(f"Host verify script failed: {failed_scripts[0]['script']} (rc={failed_scripts[0]['exit_code']})")
            res["concrete_fix_instruction"] = (res.get("concrete_fix_instruction", "") + "\nFix failing verify script: " + failed_scripts[0]["stderr"][:400]).strip()
        (run_dir / "audit_a.json").write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
    else:
        prec_path = run_dir / "precedent.json"
        if not prec_path.is_file():
            prec = fetch_literature(proj.get("literature_query") or proj["id"].replace("-", " "), prec_path)
        else:
            prec = json.loads(prec_path.read_text(encoding="utf-8"))
        prompt = build_audit_b_prompt(proj, proof_note, prec)
        res = run_codex("audit_b", prompt, AUDIT_SCHEMA, run_dir, stop_check=_stop_requested)
        (run_dir / "audit_b.json").write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
        post_verify = None

    def _apply(p: dict[str, Any]) -> None:
        p[side] = res
        if post_verify is not None:
            p["verify_runs"] = post_verify
        a, b = p.get("audit_a"), p.get("audit_b")
        if not (a and b):
            p["note"] = f"{side}={res['verdict']}; waiting for peer audit"
            return
        va, vb = a["verdict"], b["verdict"]
        if va == "PASS" and vb == "PASS":
            p["stage"] = "CALIBRATE"
            p["note"] = "Dual cold audit PASS -> CALIBRATE"
        elif va == "KILL" or vb == "KILL" or a.get("prior_work_risk") == "ALREADY_PROVED" or b.get("prior_work_risk") == "ALREADY_PROVED":
            p["stage"] = "KILLED"
            p["note"] = f"Audit KILL (A={va}, B={vb}): {(a.get('summary') or b.get('summary'))[:80]}"
        else:
            if int(p.get("audit_revises", 0)) < MAX_AUDIT_REVISES:
                p["audit_revises"] = int(p.get("audit_revises", 0)) + 1
                p["prove_rounds"] = max(0, int(p.get("prove_rounds", 1)) - 1)  # Grant 1 targeted revision round
                p["prove_feedback"] = (
                    f"TARGETED AUDIT REVISION (A={va}, B={vb}):\n"
                    f"Audit A: {a.get('concrete_fix_instruction', '')} | Flaws: {a.get('fixable_flaws', [])}\n"
                    f"Audit B: {b.get('concrete_fix_instruction', '')} | Flaws: {b.get('fixable_flaws', [])}"
                )
                p["audit_a"] = None
                p["audit_b"] = None
                p["stage"] = "PROVE"
                p["note"] = f"Audit REVISE ({p['audit_revises']}/{MAX_AUDIT_REVISES}) -> PROVE"
            else:
                p["stage"] = "PARKED"
                p["note"] = f"Audit REVISE exhausted (A={va}, B={vb})"

    updated = update_project(pid, _apply)
    log_event(f"{side}_done", pid, verdict=res["verdict"], next_stage=updated["stage"])


def step_calibrate(pid: str) -> None:
    reg = load_registry()
    proj = get_project(reg, pid)
    if (proj.get("audit_a") or {}).get("verdict") != "PASS" or (proj.get("audit_b") or {}).get("verdict") != "PASS":
        raise RuntimeError(f"Refusing CALIBRATE for {pid}: dual audit not PASS")
    run_dir = RUNS_DIR / pid
    proof_note = (run_dir / "PROOF_NOTE.md").read_text(encoding="utf-8", errors="replace")
    log_event("calibrate_start", pid)

    # Fresh prior-work search on FINAL theorem (scope integrity invariant)
    query = proj.get("literature_query") or " ".join((proj.get("final_statement") or pid).split()[:8])
    fresh_lit = fetch_literature(query, run_dir / "fresh_precedent.json")

    # Gather >=5 real papers per candidate journal (reuse existing bench_*.json if present + fetch fresh)
    benchmarks: list[dict[str, Any]] = []
    for bf in sorted(run_dir.glob("bench_*.json"))[:3]:
        try:
            benchmarks.append(json.loads(bf.read_text(encoding="utf-8")))
        except Exception:
            pass
    sat = saturated_venues(reg)
    if len(benchmarks) < 2:
        for v in pick_candidate_venues(proj.get("field", ""), sat, limit=3):
            issn = v.get("issn") or v.get("eissn") or ""
            b = fetch_venue_benchmarks(v.get("name", ""), issn, query, limit=6)
            if len(b.get("papers", [])) >= 5:
                slug_v = re.sub(r"[^a-z0-9]+", "_", v.get("name", "v").lower())[:24]
                (run_dir / f"bench_{slug_v}.json").write_text(json.dumps(b, ensure_ascii=False, indent=2), encoding="utf-8")
                benchmarks.append(b)

    prompt = build_calibrate_prompt(proj, proof_note, fresh_lit, benchmarks, venue_ladder_text(), sat)
    res = run_codex("calibrate", prompt, CALIBRATE_SCHEMA, run_dir, stop_check=_stop_requested)

    # Enforce frozen venue ladder levels + attach static publisher AI policy (never blocks G3!)
    prim = lookup_venue(res["primary_venue"])
    back = lookup_venue(res["backup_venue"])
    if prim and (prim.get("tier") or prim.get("level")):
        res["primary_level"] = str(prim.get("tier") or prim.get("level"))
        res["primary_venue"] = prim.get("name", res["primary_venue"])
    if back and (back.get("tier") or back.get("level")):
        res["backup_level"] = str(back.get("tier") or back.get("level"))
        res["backup_venue"] = back.get("name", res["backup_venue"])
    pub = (prim or {}).get("publisher") or "Other"
    res["publisher"] = pub
    res["ai_policy_note"] = PUBLISHER_AI_POLICIES.get(pub, PUBLISHER_AI_POLICIES["Other"])
    (run_dir / "calibration.json").write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")

    def _apply(p: dict[str, Any]) -> None:
        p["calibration"] = res
        p["scope_narrowed"] = bool(res["scope_narrowed"])
        if res["verdict"] == "PASS" and res["scope_honest"]:
            p["stage"] = "DRAFT"
            p["note"] = f"Calibrated {res['primary_level']} ({res['primary_venue']}) -> DRAFT"
        else:
            p["stage"] = "PARKED"
            p["note"] = f"Calibrate REJECT: {res.get('reject_reason','')[:80]}"

    updated = update_project(pid, _apply)
    log_event("calibrate_done", pid, verdict=res["verdict"], venue=res["primary_venue"], level=res["primary_level"], next_stage=updated["stage"])


def step_draft(pid: str) -> None:
    reg = load_registry()
    proj = get_project(reg, pid)
    cal = proj.get("calibration") or {}
    if (proj.get("audit_a") or {}).get("verdict") != "PASS" or (proj.get("audit_b") or {}).get("verdict") != "PASS" or cal.get("verdict") != "PASS":
        raise RuntimeError(f"Refusing DRAFT for {pid}: AUDIT/CALIBRATE not PASS")
    run_dir = RUNS_DIR / pid
    ms_dir = run_dir / "manuscript"
    ms_dir.mkdir(parents=True, exist_ok=True)
    proof_note = (run_dir / "PROOF_NOTE.md").read_text(encoding="utf-8", errors="replace")
    ai_note = cal.get("ai_policy_note") or PUBLISHER_AI_POLICIES["Other"]
    log_event("draft_start", pid, venue=cal.get("primary_venue"))

    build_feedback = proj.get("draft_feedback", "")
    build_info: dict[str, Any] = {"build_ok": False}
    for attempt in range(2):
        prompt = build_draft_prompt(proj, proof_note, cal, ai_note, build_feedback)
        draft_res = run_codex("draft", prompt, DRAFT_SCHEMA, run_dir, tag=f"a{attempt+1}", stop_check=_stop_requested)
        build_info = compile_latex(ms_dir, "main.tex")
        (ms_dir / "build_report.json").write_text(json.dumps(build_info, ensure_ascii=False, indent=2), encoding="utf-8")
        log_event("latex_build", pid, attempt=attempt + 1, build_ok=build_info["build_ok"], pdf_bytes=build_info["pdf_bytes"], errors=len(build_info.get("errors", [])))
        if build_info["build_ok"] and build_info.get("undefined_citations", 0) == 0 and build_info.get("undefined_references", 0) == 0:
            break
        build_feedback = (
            f"LaTeX build failed or had undefined refs/cites on attempt {attempt+1}. Fix manuscript/main.tex and manuscript/refs.bib.\n"
            f"Errors: {build_info.get('errors')}\nUndefined cites: {build_info.get('undefined_citations')}, "
            f"Undefined refs: {build_info.get('undefined_references')}\nLog tail:\n{build_info.get('log_tail', '')[-1800:]}"
        )

    if not build_info["build_ok"]:
        update_project(pid, lambda p: p.update({"stage": "PARKED", "note": f"LaTeX build failed: {build_info.get('errors', ['unknown'])[:2]}"}))
        log_event("draft_failed_build", pid)
        return

    # Mandatory cold referee_draft on actual compiled manuscript
    tex_text = (ms_dir / "main.tex").read_text(encoding="utf-8", errors="replace")
    bib_path = ms_dir / "refs.bib"
    bib_text = bib_path.read_text(encoding="utf-8", errors="replace") if bib_path.is_file() else ""
    ref_prompt = build_referee_draft_prompt(proj, tex_text, bib_text, build_info)
    ref_res = run_codex("referee_draft", ref_prompt, REFEREE_SCHEMA, run_dir, stop_check=_stop_requested)
    (run_dir / "referee_draft.json").write_text(json.dumps(ref_res, ensure_ascii=False, indent=2), encoding="utf-8")

    def _apply(p: dict[str, Any]) -> None:
        p["referee_draft"] = ref_res
        p["build_info"] = {"pdf_bytes": build_info["pdf_bytes"], "overfull_severe": build_info["overfull_severe"]}
        rec = ref_res["recommendation"]
        if rec in ("ACCEPT", "MINOR_REVISION"):
            p["stage"] = "DONE"
            p["note"] = f"DONE ({rec}) | {cal.get('primary_level')} {cal.get('primary_venue')}"
        elif rec == "MAJOR_REVISION" and int(p.get("draft_revises", 0)) < 1:
            p["draft_revises"] = int(p.get("draft_revises", 0)) + 1
            p["draft_feedback"] = f"Referee MAJOR_REVISION blocking issues: {ref_res.get('blocking_issues', [])}\nSummary: {ref_res.get('summary', '')}"
            p["note"] = f"Referee MAJOR_REVISION -> retrying draft once"
        else:
            p["stage"] = "PARKED"
            p["note"] = f"Referee {rec}: {ref_res.get('summary','')[:80]}"

    updated = update_project(pid, _apply)
    if updated["stage"] == "DONE":
        guide_path = generate_author_guide(updated, run_dir)
        dest = READY_DIR / pid
        dest.mkdir(parents=True, exist_ok=True)
        for src in (ms_dir / "main.pdf", ms_dir / "main.tex", ms_dir / "refs.bib", guide_path, run_dir / "calibration.json", run_dir / "referee_draft.json"):
            if src.is_file():
                shutil.copy2(src, dest / src.name)
        build_verification_dossier(updated, run_dir, dest)
    log_event("draft_done", pid, referee=ref_res["recommendation"], next_stage=updated["stage"], pdf_bytes=build_info["pdf_bytes"])


def _next_tasks(reg: dict[str, Any], inflight: set[str], allow_scout: bool, bucket_idx: int) -> list[tuple[str, str, Any]]:
    """Return candidate tasks strictly ordered: DRAFT > CALIBRATE > AUDIT(A,B) > PROVE > SCOUT."""
    projs = reg["projects"]
    tasks: list[tuple[int, str, str, Any]] = []
    for p in projs:
        pid, st = p["id"], p.get("stage")
        if st not in ACTIVE_STAGES:
            continue
        if st == "DRAFT" and pid not in inflight:
            tasks.append((50, pid, "draft", (step_draft, pid)))
        elif st == "CALIBRATE" and pid not in inflight:
            tasks.append((40, pid, "calibrate", (step_calibrate, pid)))
        elif st == "AUDIT":
            if not p.get("audit_a") and f"{pid}:audit_a" not in inflight:
                tasks.append((30, f"{pid}:audit_a", "audit_a", (step_audit, pid, "audit_a")))
            if not p.get("audit_b") and f"{pid}:audit_b" not in inflight:
                tasks.append((30, f"{pid}:audit_b", "audit_b", (step_audit, pid, "audit_b")))
        elif st == "PROVE" and pid not in inflight:
            tasks.append((20, pid, "prove", (step_prove, pid)))

    tasks.sort(key=lambda x: -x[0])
    # Hard backpressure: ONLY scout when active WIP < SCOUT_TRIGGER_WIP AND zero downstream tasks are waiting
    running_scouts = sum(1 for k in inflight if k.startswith("scout:"))
    if allow_scout and not tasks and active_wip_count(reg) < SCOUT_TRIGGER_WIP and running_scouts < MAX_SCOUT_CONCURRENT:
        bname, bdesc = SCOUT_BUCKETS[bucket_idx % len(SCOUT_BUCKETS)]
        key = f"scout:{bname}:{int(time.time())}"
        tasks.append((10, key, f"scout:{bname}", (step_scout, bname, bdesc)))
    return [(k, lbl, fn_args) for _, k, lbl, fn_args in tasks]


def run_loop(max_workers: int, allow_scout: bool, once_project: str | None = None) -> int:
    STOP_FLAG.unlink(missing_ok=True)
    LOCK_PATH.parent.mkdir(parents=True, exist_ok=True)
    lock_fh = LOCK_PATH.open("w")
    try:
        fcntl.flock(lock_fh.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        print("Another AutoResearch-Slim engine is already running.", file=sys.stderr)
        return 2

    log_event("engine_start", max_workers=max_workers, allow_scout=allow_scout, once_project=once_project)
    inflight: dict[str, tuple[Future, str]] = {}
    bucket_idx = 0

    try:
        with ThreadPoolExecutor(max_workers=max_workers) as pool:
            while True:
                # Reap completed futures
                for key in list(inflight.keys()):
                    fut, lbl = inflight[key]
                    if fut.done():
                        del inflight[key]
                        exc = fut.exception()
                        if exc is not None:
                            pid = key.split(":")[0]
                            log_event("worker_error", pid, task=lbl, error=f"{type(exc).__name__}: {str(exc)[:260]}")
                            if not key.startswith("scout:"):
                                try:
                                    def _mark_err(p: dict[str, Any]) -> None:
                                        errs = int(p.get("consecutive_errors", 0)) + 1
                                        p["consecutive_errors"] = errs
                                        p["note"] = f"Error #{errs} ({lbl}): {str(exc)[:90]}"
                                        if errs >= 4:
                                            p["stage"] = "PARKED"
                                    update_project(pid, _mark_err)
                                except KeyError:
                                    pass
                        elif not key.startswith("scout:"):
                            try:
                                update_project(key.split(":")[0], lambda p: p.update({"consecutive_errors": 0}))
                            except KeyError:
                                pass

                reg = load_registry()
                running_labels: dict[str, str] = {}
                for k, (_, lbl) in inflight.items():
                    base = k.split(":")[0]
                    running_labels[base] = (running_labels[base] + "+" + lbl) if base in running_labels else lbl
                render_board(reg, running_labels, worker_count=len(inflight))

                if STOP_FLAG.exists():
                    if not inflight:
                        log_event("engine_stopped_clean")
                        return 0
                    time.sleep(2)
                    continue

                if once_project:
                    p = get_project(reg, once_project)
                    if p["stage"] in ("DONE", "PARKED", "KILLED"):
                        if not inflight:
                            log_event("once_project_finished", once_project, stage=p["stage"])
                            return 0
                    elif len(inflight) < max_workers:
                        for key, lbl, fn_args in _next_tasks({"projects": [p]}, set(inflight.keys()), False, 0):
                            fn, *args = fn_args
                            inflight[key] = (pool.submit(fn, *args), lbl)
                    time.sleep(2)
                    continue

                if not allow_scout and active_wip_count(reg) == 0 and not inflight:
                    log_event("engine_drained_clean")
                    return 0

                slots = max_workers - len(inflight)
                if slots > 0:
                    candidates = _next_tasks(reg, set(inflight.keys()), allow_scout, bucket_idx)
                    for key, lbl, fn_args in candidates[:slots]:
                        if key.startswith("scout:"):
                            bucket_idx += 1
                        fn, *args = fn_args
                        inflight[key] = (pool.submit(fn, *args), lbl)
                time.sleep(4)
    finally:
        fcntl.flock(lock_fh.fileno(), fcntl.LOCK_UN)
        lock_fh.close()


def main() -> int:
    ap = argparse.ArgumentParser(description="AutoResearch-Slim pipeline engine")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("status")
    sub.add_parser("stop")
    rp = sub.add_parser("run")
    rp.add_argument("--max-workers", type=int, default=MAX_WORKERS)
    rp.add_argument("--no-scout", action="store_true")
    rp.add_argument("--once-project", default=None)
    args = ap.parse_args()

    if args.cmd == "stop":
        STOP_FLAG.write_text(now_utc() + "\n", encoding="utf-8")
        print("Wrote stop.flag; engine will drain and exit cleanly.")
        return 0
    if args.cmd == "status":
        reg = load_registry()
        render_board(reg)
        by_stage = Counter(p.get("stage", "?") for p in reg["projects"])
        running = False
        if LOCK_PATH.is_file():
            with LOCK_PATH.open("r+") as fh:
                try:
                    fcntl.flock(fh.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
                    fcntl.flock(fh.fileno(), fcntl.LOCK_UN)
                except BlockingIOError:
                    running = True
        print(json.dumps({
            "running": running,
            "active_wip": active_wip_count(reg),
            "wip_limit": WIP_LIMIT,
            "max_workers": MAX_WORKERS,
            "stages": dict(by_stage),
            "done_papers": [p["id"] for p in reg["projects"] if p.get("stage") == "DONE"],
        }, ensure_ascii=False, indent=2))
        return 0
    return run_loop(args.max_workers, allow_scout=not args.no_scout, once_project=args.once_project)


if __name__ == "__main__":
    raise SystemExit(main())

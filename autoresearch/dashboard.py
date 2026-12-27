#!/usr/bin/env python3
"""Validate autoresearch/registry.json and regenerate CURRENT_RESEARCH.txt + BOARD.md."""

from __future__ import annotations

import datetime as dt
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ar  # noqa: E402  (shared gate/lint/next-step logic)

ROOT = Path(__file__).resolve().parent.parent
AR_DIR = ROOT / "autoresearch"
REGISTRY_PATH = AR_DIR / "registry.json"
USAGE_LOG = AR_DIR / "usage_log.jsonl"
CURRENT_TXT = ROOT / "CURRENT_RESEARCH.txt"
BOARD_MD = AR_DIR / "BOARD.md"

ACTIVE_STAGES = {"GATE1_MVP", "GATE2_VERIFY", "GATE3_CALIBRATE", "GATE4_DRAFT"}


def load_usage_totals() -> dict:
    totals = {
        "missing_usage": 0,
        "runs": 0,
        "ok_runs": 0,
        "uncached_input_tokens": 0,
        "cached_input_tokens": 0,
        "output_tokens": 0,
        "reasoning_output_tokens": 0,
        "by_project": {},
    }
    if not USAGE_LOG.exists():
        return totals
    for line in USAGE_LOG.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        rec = json.loads(line)
        totals["runs"] += 1
        if rec.get("returncode") == 0 and not rec.get("timed_out"):
            totals["ok_runs"] += 1
        u = rec.get("usage") or {}
        if not u:
            totals["missing_usage"] += 1
        for k in ("uncached_input_tokens", "cached_input_tokens", "output_tokens", "reasoning_output_tokens"):
            totals[k] += int(u.get(k, 0) or 0)
        pid = rec.get("project_id", "unknown")
        bp = totals["by_project"].setdefault(
            pid, {"runs": 0, "uncached_in": 0, "out": 0}
        )
        bp["runs"] += 1
        bp["uncached_in"] += int(u.get("uncached_input_tokens", 0) or 0)
        bp["out"] += int(u.get("output_tokens", 0) or 0)
    return totals


def main() -> int:
    reg = json.loads(REGISTRY_PATH.read_text(encoding="utf-8"))
    wip_limit = int(reg.get("wip_limit", 3))
    projects = reg.get("projects", [])

    active = [p for p in projects if p["stage"] in ACTIVE_STAGES]
    ready = [p for p in projects if p["stage"] in ("READY_FOR_AUTHOR", "AWAITING_AUTHOR")]
    reserves = [p for p in projects if p["stage"] == "RESERVE"]
    submitted = [p for p in projects if p["stage"] == "SUBMITTED"]
    rejected = [p for p in projects if p["stage"] == "REJECTED"]
    parked = [p for p in projects if p["stage"].startswith("PARKED")]

    lint_issues = ar.lint(reg)
    warnings = [f"{i['project'] or '-'}: {i['msg']}" for i in lint_issues if i["level"] in ("ERROR", "WARN")]
    errors = [i for i in lint_issues if i["level"] == "ERROR"]
    scouts = [p for p in projects if p["stage"] == "SCOUT"]
    occupancy = sum(ar.in_wip(p) for p in projects)
    open_blockers = [b for b in reg.get("infra_blockers", []) if b.get("status") not in ("CLOSED", "RESOLVED")]

    def gate_str(p):
        return " ".join(f"{g}:{p.get('gates', {}).get(g, '-')}" for g in ar.GATES)

    usage = load_usage_totals()
    now_str = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

    # 1. Concise CURRENT_RESEARCH.txt (strictly <= 50 lines)
    cur_lines = [
        f"AutoResearch 2.0 Control Summary (auto-generated {now_str})",
        f"SSOT: autoresearch/registry.json | Full board: autoresearch/BOARD.md",
        f"Workflow: v2.0 (WIP limit: {occupancy}/{wip_limit}) | Default worker: {reg.get('default_worker_model', 'primary-reasoner')}",
        f"Worker runs: {usage['ok_runs']}/{usage['runs']} ok | uncached_in={usage['uncached_input_tokens']:,} | cached_in={usage['cached_input_tokens']:,} | out={usage['output_tokens']:,}",
        "",
        f"Usage unavailable for {usage['missing_usage']} runs. Token totals cover known records only.",
        "=== ACTIVE PROOFS AND MANUSCRIPTS ===",
    ]
    for p in active:
        cur_lines.append(
            f"- [{p['stage']}] {p['id']}: {p['title_short']} | Venue: {p.get('target_venue', 'TBD')} | Next: {ar.suggest(p)}"
        )
    if ready:
        cur_lines.append("")
        cur_lines.append("=== READY FOR AUTHOR SIGN-OFF ===")
        for p in ready:
            cur_lines.append(f"- {p['id']}: {p['title_short']} | Venue: {p.get('target_venue')} | Blocker: {p.get('blocker', 'Author approval')}")
    cur_lines.extend(
        [
            "",
            f"=== COUNTS === Submitted/Pending: {len(submitted)} | Rejected: {len(rejected)} | Reserves: {len(reserves)} | Parked: {len(parked)}",
            "Open blockers: " + ("; ".join(f"{b['name']} ({b['status']})" for b in open_blockers) or "none"),
            "Orchestrator: python autoresearch/ar.py status | check <id> | run <id> <role> | advance <id>",
        ]
    )
    if warnings:
        cur_lines.append(f"LINT ({len(warnings)}): run `python autoresearch/ar.py lint`")
        cur_lines.extend(f"  ! {w}" for w in warnings[:8])

    CURRENT_TXT.write_text("\n".join(cur_lines) + "\n", encoding="utf-8")

    # 2. Full readable autoresearch/BOARD.md
    b = [
        f"# AutoResearch 2.0 Portfolio Board",
        f"Updated: `{now_str}` | WIP: `{occupancy}/{wip_limit}` | Default Worker: `{reg.get('default_worker_model', 'primary-reasoner')}`",
        "",
    ]
    if warnings:
        b.append("> [!WARNING]")
        b.append(f"> Lint found {len(warnings)} issue(s) (`python autoresearch/ar.py lint`):")
        for w in warnings:
            b.append(f"> - {w}")
        b.append("")

    b.extend([
        "## Active Proofs and Manuscripts",
        "",
        "| ID | Stage | Title | Target Venue | Gates | Director Note | Suggested Command |",
        "|---|---|---|---|---|---|---|",
    ])
    for p in active:
        b.append(
            f"| `{p['id']}` | `{p['stage']}` | {p['title_short']} | {p.get('target_venue', 'TBD')} | {gate_str(p)} | {p.get('next_action', '')} | `{ar.suggest(p)}` |"
        )
    if ready:
        b.extend(["", "## Ready for Author Sign-Off", "", "| ID | Title | Venue | Blocker / Next |", "|---|---|---|---|"])
        for p in ready:
            b.append(f"| `{p['id']}` | {p['title_short']} | {p.get('target_venue', '-')} | {p.get('blocker', ar.suggest(p))} |")
    if scouts:
        b.extend(["", "## Scouting (Gate 0, included in WIP)", "", "| ID | Title | Suggested Command |", "|---|---|---|"])
        for p in scouts:
            b.append(f"| `{p['id']}` | {p['title_short']} | `{ar.suggest(p)}` |")

    b.extend([
        "",
        "## Reserve Pool (Verified / Promising Assets Ready for Next WIP Slot)",
        "",
        "| ID | Domain | Title | Source Path | Why Reserved |",
        "|---|---|---|---|---|",
    ])
    for p in reserves:
        b.append(
            f"| `{p['id']}` | {p['domain']} | {p['title_short']} | `{p['source_path']}` | {p.get('notes', '')} |"
        )

    b.extend([
        "",
        "## Historical Outcomes & Legacy Backlog Triage",
        "",
        "| ID | Stage | Title | Venue / Outcome | Postmortem Lesson |",
        "|---|---|---|---|---|",
    ])
    for p in submitted + rejected + parked:
        b.append(
            f"| `{p['id']}` | `{p['stage']}` | {p['title_short']} | {p.get('target_venue', '-')} ({p.get('external_outcome', p.get('blocker', '-'))}) | {p.get('notes', '')} |"
        )

    b.extend(["", "## Breadth: fields and journal load (`ar.py breadth`, cap 2 per journal)", ""])
    b.extend(ar.breadth_report(reg))

    b.extend([
        "",
        "## Infrastructure Blockers",
    ])
    for blk in reg.get("infra_blockers", []):
        b.append(f"- **{blk['name']}** (`{blk['status']}`): {blk['detail']}")

    b.extend([
        "",
        "## Worker Usage (`autoresearch/usage_log.jsonl`)",
        f"- Runs without token telemetry: {usage['missing_usage']} (excluded from token totals)",
        f"- Total runs: `{usage['runs']}` (`{usage['ok_runs']}` succeeded)",
        f"- Uncached input: `{usage['uncached_input_tokens']:,}` | Cached input: `{usage['cached_input_tokens']:,}` | Output: `{usage['output_tokens']:,}` (reasoning: `{usage['reasoning_output_tokens']:,}`)",
    ])

    BOARD_MD.write_text("\n".join(b) + "\n", encoding="utf-8")

    print(
        json.dumps(
            {
                "ok": not errors,
                "lint_errors": len(errors),
                "active_wip": occupancy,
                "wip_limit": wip_limit,
                "warnings": warnings,
                "current_research_lines": len(cur_lines),
                "board_md": str(BOARD_MD),
            },
            ensure_ascii=False,
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

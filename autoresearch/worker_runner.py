#!/usr/bin/env python3
"""Model-agnostic worker runner for AutoResearch 2.0.

This module decouples the 5-gate state machine (`ar.py`) and parallel scheduler
(`autopilot.py`) from any specific LLM vendor or CLI product.

How to plug in your own LLM / agent backend:
  1. Set environment variable `AUTORESEARCH_WORKER_CMD` to a shell command that
     reads the assembled prompt from stdin and writes the final JSON response
     to `{out}` (or stdout). Available template placeholders:
       {role} {model} {effort} {sandbox} {schema} {out} {cwd} {timeout} {project}
     Example:
       export AUTORESEARCH_WORKER_CMD="python my_backend.py --model {model} --schema {schema} --out {out}"
  2. Or subclass `WorkerBackend` below and implement `invoke(...)`.

No proprietary AI SDK, vendor CLI, or API credentials are bundled in this file.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import shlex
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
AR_DIR = ROOT / "autoresearch"
PROMPTS_DIR = AR_DIR / "prompts"
USAGE_LOG = AR_DIR / "usage_log.jsonl"

ROLE_PROMPT_MAP = {
    "policy_review": None, "paper_review": None,
    "literature": None,
    "speed_validation": None,
    "l4_overlap": None,
    "l4_topic": PROMPTS_DIR / "l4_card.md",
    "l4_upgrade": PROMPTS_DIR / "l4_card.md",
    "priority": None,
    "director": PROMPTS_DIR / "director.md",
    "triage": PROMPTS_DIR / "triage.md",
    "prove": PROMPTS_DIR / "prover.md",
    "verify": PROMPTS_DIR / "verifier.md",
    "redteam": PROMPTS_DIR / "redteam.md",
    "calibrate": PROMPTS_DIR / "venue_calibrator.md",
    "draft": PROMPTS_DIR / "academic_writer.md",
    "scout": PROMPTS_DIR / "scout.md",
    "scout_high": PROMPTS_DIR / "scout_high.md",
    "speedtest": PROMPTS_DIR / "prover.md",
    "weigh": PROMPTS_DIR / "weigher.md",
    "redteam2": PROMPTS_DIR / "redteam.md",
    "referee": PROMPTS_DIR / "referee.md",
    "referee_draft": PROMPTS_DIR / "referee.md",
    "scope": PROMPTS_DIR / "scope_checker.md",
}


def build_prompt(role: str, task_text: str) -> str:
    """Combine the isolated role system prompt with the project-specific task brief."""
    parts = []
    role_file = ROLE_PROMPT_MAP.get(role)
    if role_file and role_file.exists():
        parts.append(role_file.read_text(encoding="utf-8").strip())
    parts.append("# Task\n" + task_text.strip())
    return "\n\n---\n\n".join(parts) + "\n"


class WorkerBackend:
    """Abstract interface for any model/agent backend."""

    def invoke(
        self,
        *,
        full_prompt: str,
        project: str,
        role: str,
        model: str,
        effort: str,
        sandbox: str,
        schema: str | None,
        out: str | None,
        cwd: str,
        timeout: int,
        search: bool,
    ) -> dict[str, Any]:
        cmd_tpl = os.environ.get("AUTORESEARCH_WORKER_CMD", "").strip()
        if not cmd_tpl:
            raise RuntimeError(
                "No worker backend configured. Set AUTORESEARCH_WORKER_CMD or subclass "
                "WorkerBackend in autoresearch/worker_runner.py (use --dry-run to inspect prompts)."
            )
        fields = dict(
            project=project,
            role=role,
            model=model,
            effort=effort,
            sandbox=sandbox,
            schema=schema or "",
            out=out or "",
            cwd=cwd,
            timeout=timeout,
            search="1" if search else "0",
        )
        cmd = [arg.format(**fields) for arg in shlex.split(cmd_tpl)]
        t0 = time.monotonic()
        proc = subprocess.run(
            cmd,
            input=full_prompt,
            cwd=cwd,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout,
        )
        elapsed = round(time.monotonic() - t0, 2)
        if out and not Path(out).exists() and proc.stdout.strip():
            Path(out).parent.mkdir(parents=True, exist_ok=True)
            Path(out).write_text(proc.stdout.strip() + "\n", encoding="utf-8")
        return {
            "ok": proc.returncode == 0,
            "returncode": proc.returncode,
            "elapsed_s": elapsed,
            "timed_out": False,
            "usage": None,  # This adapter has no provider usage telemetry.
            "stderr": proc.stderr[-500:] if proc.returncode != 0 else "",
        }


def log_usage(record: dict[str, Any]) -> None:
    USAGE_LOG.parent.mkdir(parents=True, exist_ok=True)
    with USAGE_LOG.open("a", encoding="utf-8") as fp:
        fp.write(json.dumps(record, ensure_ascii=False) + "\n")


def main() -> int:
    ap = argparse.ArgumentParser(description="Model-agnostic worker runner for AutoResearch 2.0.")
    ap.add_argument("--project", required=True)
    ap.add_argument("--role", required=True, choices=[*ROLE_PROMPT_MAP.keys(), "custom"])
    ap.add_argument("--model", default="primary-reasoner", help="Abstract model slot name")
    ap.add_argument("--effort", default="high", choices=["low", "medium", "high", "xhigh", "max", "ultra", "persistent"])
    ap.add_argument("--sandbox", default="read-only", choices=["read-only", "workspace-write"])
    ap.add_argument("--prompt", help="Inline prompt string")
    ap.add_argument("--prompt-file", help="Path to task prompt markdown/text file")
    ap.add_argument("--schema", help="Path to JSON schema enforcing structured output")
    ap.add_argument("--out", help="Path to write structured JSON verdict")
    ap.add_argument("--cwd", default=str(ROOT))
    ap.add_argument("--timeout", type=int, default=1800)
    ap.add_argument("--search", action="store_true", help="Enable web/literature search if backend supports it")
    ap.add_argument("--dry-run", action="store_true", help="Assemble prompt and exit without calling backend")
    args = ap.parse_args()

    if not args.prompt and not args.prompt_file:
        ap.error("Must provide --prompt or --prompt-file")

    task_text = Path(args.prompt_file).read_text(encoding="utf-8") if args.prompt_file else args.prompt
    full_prompt = build_prompt(args.role, task_text)

    if args.dry_run:
        info = {
            "mode": "dry_run",
            "project_id": args.project,
            "role": args.role,
            "model_slot": args.model,
            "effort": args.effort,
            "timeout": args.timeout,
            "sandbox": args.sandbox,
            "schema": args.schema,
            "prompt_chars": len(full_prompt),
            "role_prompt_used": str(ROLE_PROMPT_MAP.get(args.role, "")),
        }
        print(json.dumps(info, ensure_ascii=False, indent=2))
        return 0

    backend = WorkerBackend()
    started = time.monotonic()
    try:
        res = backend.invoke(
            full_prompt=full_prompt,
            project=args.project,
            role=args.role,
            model=args.model,
            effort=args.effort,
            sandbox=args.sandbox,
            schema=args.schema,
            out=args.out,
            cwd=str(Path(args.cwd).resolve()),
            timeout=args.timeout,
            search=args.search,
        )
    except (subprocess.TimeoutExpired, OSError, RuntimeError, ValueError) as exc:
        expired = isinstance(exc, subprocess.TimeoutExpired)
        res = dict(ok=False, returncode=124 if expired else 1,
                   timed_out=expired, elapsed_s=round(time.monotonic() - started, 2),
                   stderr="worker timed out" if expired else str(exc)[:500], usage=None)
    record = {
        "ts_utc": dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        "project_id": args.project,
        "role": args.role,
        "model": args.model,
        "effort": args.effort,
        "sandbox": args.sandbox,
        "out_file": args.out,
        **res,
    }
    log_usage(record)
    print(json.dumps(record, ensure_ascii=False, indent=2))
    return 0 if res.get("ok") else int(res.get("returncode") or 1)


if __name__ == "__main__":
    raise SystemExit(main())

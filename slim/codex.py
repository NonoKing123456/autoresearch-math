"""Clean, zero-queue Codex CLI runner (portable across Linux, macOS, Windows, and WSL)."""
from __future__ import annotations

import json
import os
import shutil
import re
import signal
import subprocess
import tempfile
import time
from pathlib import Path
from typing import Any

from .config import CLEAN_CODEX_HOME, CODEX_EXE, ROLE_CONFIG


def clean_codex_env() -> dict[str, str]:
    env = dict(os.environ)
    if CLEAN_CODEX_HOME.is_dir():
        env["CODEX_HOME"] = str(CLEAN_CODEX_HOME)
        wslenv = [p for p in env.get("WSLENV", "").split(":") if p and not p.startswith("CODEX_HOME")]
        wslenv.append("CODEX_HOME/p")
        env["WSLENV"] = ":".join(wslenv)
    return env


def to_win_path(path: Path) -> str:
    """Convert a WSL path under /mnt/... to a native Windows path for codex.exe."""
    resolved = str(path.resolve())
    if os.name == "nt" or not CODEX_EXE.lower().endswith(".exe"):
        return resolved
    return subprocess.check_output(["wslpath", "-w", resolved], text=True).strip()


def _extract_json(raw: str) -> dict[str, Any]:
    text = raw.strip()
    if not text:
        raise ValueError("Empty response from Codex")
    # Strip optional markdown code fences
    m = re.search(r"```(?:json)?\s*(\{.*\})\s*```", text, re.S)
    if m:
        text = m.group(1).strip()
    try:
        obj = json.loads(text)
    except json.JSONDecodeError:
        # Fallback: first '{' to last '}'
        start, end = text.find("{"), text.rfind("}")
        if start == -1 or end <= start:
            raise ValueError(f"Non-JSON response: {text[:240]}")
        obj = json.loads(text[start : end + 1])
    if not isinstance(obj, dict):
        raise ValueError(f"Expected JSON object, got {type(obj).__name__}")
    return obj


def _kill_proc_group(proc: subprocess.Popen) -> None:
    if proc.poll() is not None:
        return
    try:
        if os.name != "nt":
            os.killpg(proc.pid, signal.SIGTERM)
            try:
                proc.wait(timeout=5)
                return
            except subprocess.TimeoutExpired:
                os.killpg(proc.pid, signal.SIGKILL)
        else:
            proc.terminate()
    except ProcessLookupError:
        pass
    try:
        proc.wait(timeout=5)
    except Exception:
        pass


def run_codex(
    role: str,
    prompt: str,
    schema: dict[str, Any],
    workdir: Path,
    log_dir: Path | None = None,
    tag: str = "",
    stop_check=None,
) -> dict[str, Any]:
    """Run one isolated Codex CLI call and return the parsed JSON object."""
    cfg = ROLE_CONFIG[role]
    workdir.mkdir(parents=True, exist_ok=True)
    if log_dir is None:
        log_dir = workdir / "worker_logs"
    log_dir.mkdir(parents=True, exist_ok=True)

    ts = time.strftime("%Y%m%dT%H%M%SZ", time.gmtime())
    stem = f"{ts}_{role}" + (f"_{tag}" if tag else "")
    prompt_file = log_dir / f"{stem}_prompt.txt"
    schema_file = log_dir / f"{stem}_schema.json"
    out_file = log_dir / f"{stem}_out.json"
    stderr_file = log_dir / f"{stem}_stderr.log"

    prompt_file.write_text(prompt, encoding="utf-8")
    schema_file.write_text(json.dumps(schema, ensure_ascii=False, indent=2), encoding="utf-8")

    exe = shutil.which(CODEX_EXE) or CODEX_EXE
    if not Path(exe).is_file():
        raise FileNotFoundError(f"Codex executable not found: {exe} (set SLIM_CODEX_EXE)")

    cmd = [
        exe,
        "exec",
        "--ephemeral",
        "--skip-git-repo-check",
        "--model", cfg["model"],
        "--sandbox", cfg["sandbox"],
        "-c", f'model_reasoning_effort="{cfg["effort"]}"',
        "-c", 'web_search="live"' if cfg["search"] else 'web_search="disabled"',
        "-c", "features.multi_agent=false",
        "--cd", to_win_path(workdir),
        "--output-schema", to_win_path(schema_file),
        "--output-last-message", to_win_path(out_file),
        "-",
    ]

    t0 = time.monotonic()
    timeout = int(cfg["timeout"])
    env = clean_codex_env()
    parsed_early: dict[str, Any] | None = None
    seen_done_at: float | None = None
    with stderr_file.open("wb") as err_fh:
        proc = subprocess.Popen(
            cmd,
            cwd=str(workdir),
            stdin=subprocess.PIPE,
            stdout=subprocess.DEVNULL,
            stderr=err_fh,
            env=env,
            start_new_session=(os.name != "nt"),
        )
        try:
            payload: bytes | None = prompt.encode("utf-8")
            while True:
                if stop_check and stop_check():
                    raise RuntimeError("Stopped by operator stop.flag")
                elapsed = time.monotonic() - t0
                if elapsed > timeout:
                    raise TimeoutError(f"Codex role={role} timed out after {int(elapsed)}s")
                try:
                    proc.communicate(payload, timeout=3)
                    break
                except subprocess.TimeoutExpired:
                    payload = None
                    if out_file.is_file() and out_file.stat().st_size > 2:
                        try:
                            parsed_early = _extract_json(out_file.read_text(encoding="utf-8", errors="replace"))
                            if seen_done_at is None:
                                seen_done_at = time.monotonic()
                            elif time.monotonic() - seen_done_at >= 4.0:
                                break
                        except Exception:
                            seen_done_at = None
        finally:
            _kill_proc_group(proc)

    elapsed = round(time.monotonic() - t0, 1)
    if parsed_early is not None:
        parsed = parsed_early
    else:
        if proc.returncode != 0:
            err_tail = stderr_file.read_text(encoding="utf-8", errors="replace")[-600:]
            raise RuntimeError(f"Codex role={role} exited {proc.returncode} ({elapsed}s): {err_tail}")
        if not out_file.is_file():
            raise RuntimeError(f"Codex role={role} produced no output file ({elapsed}s)")
        raw = out_file.read_text(encoding="utf-8", errors="replace")
        parsed = _extract_json(raw)
    # Attach lightweight timing metadata in a separate meta file (keep parsed JSON clean)
    meta = {
        "role": role,
        "model": cfg["model"],
        "effort": cfg["effort"],
        "elapsed_s": elapsed,
        "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    }
    (log_dir / f"{stem}_meta.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    return parsed

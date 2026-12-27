"""Opt-in Codex CLI bridge for the existing AutoResearch scheduler.

No login material is read or copied. Only a successful live probe enables run.
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import shlex
import shutil
from datetime import datetime, timezone
import subprocess
import sys
import tempfile

import jsonschema

if __package__:
    from . import model_policy
else:
    import model_policy

HERE = Path(__file__).resolve().parent
PROBE = {"type": "object", "properties": {"sum": {"type": "integer"}},
         "required": ["sum"], "additionalProperties": False}


def strict_schema(value):
    """Codex structured output requires every object property to be required."""
    if isinstance(value, list):
        return [strict_schema(x) for x in value]
    if not isinstance(value, dict):
        return value
    obj = {key: strict_schema(item) for key, item in value.items()}
    if obj.get("type") == "object" and "properties" in obj:
        obj["required"] = list(obj["properties"])
    return obj


def invoke(prompt, *, model, effort, sandbox, search, schema, timeout, cwd):
    # Never use the final report as CLI output: failed requests can leave empty files.
    with tempfile.TemporaryDirectory() as work:
        result = Path(work) / "reply"
        cmd = ["codex", "exec", "--ephemeral", "--skip-git-repo-check",
               "--sandbox", sandbox, "-c", f"model_reasoning_effort={json.dumps(effort)}",
               "-c", 'web_search="live"' if search else 'web_search="disabled"',
               "--output-last-message", str(result)]
        if model:
            cmd.extend(["--model", model])
        if schema is not None:
            spec = Path(work) / "schema.json"
            spec.write_text(json.dumps(strict_schema(schema)), encoding="utf-8")
            cmd.extend(["--output-schema", str(spec)])
        proc = subprocess.run([*cmd, "-"], cwd=cwd, input=prompt, text=True, encoding="utf-8",
                              errors="replace", timeout=timeout, stdout=subprocess.DEVNULL,
                              stderr=subprocess.PIPE)
        if proc.returncode:
            err = proc.stderr.lower()
            if "401 unauthorized" in err or "please sign in" in err or "not logged in" in err:
                raise RuntimeError("Codex sign-in required. Authenticate in this runtime and retry check.")
            if "usage limit" in err or "429 too many requests" in err:
                raise RuntimeError("Codex usage limit reached")
            if "failed to connect to responses" in err:
                raise RuntimeError("Failed to connect to Responses")
            raise RuntimeError(f"Codex exec failed (exit {proc.returncode}). Check model and CLI availability.")
        raw = result.read_text(encoding="utf-8").strip()
        if not raw:
            raise ValueError("Empty CLI reply")
        if schema is not None:
            try:
                jsonschema.validate(json.loads(raw), schema)
            except (jsonschema.ValidationError, jsonschema.SchemaError, json.JSONDecodeError):
                raise ValueError("CLI reply or schema failed validation") from None
        return raw


def probe(model):
    with tempfile.TemporaryDirectory() as d:
        answer = invoke("Do not use tools. Return the sum of 127 and 148 under the key sum.",
                        model=model, effort="low", sandbox="read-only", search=False,
                        schema=PROBE, timeout=60, cwd=d)
        if json.loads(answer) != {"sum": 275}:
            raise ValueError("Unexpected preflight reply")


def worker_template():
    return shlex.join([sys.executable, str(HERE / "codex_autopilot.py"), "worker",
                       "{model}", "{effort}", "{sandbox}", "{search}", "{schema}", "{timeout}", "{role}"])


def prepare(root: Path, jobs: int):
    """Start an empty portfolio in a new directory. Never copy logs or user data."""
    if jobs < 1:
        raise ValueError("jobs must be positive")
    root = root.resolve()
    if root.is_relative_to(HERE):
        raise ValueError("Choose a directory outside the source module")
    root.mkdir(parents=True, exist_ok=False)
    work = root / "autoresearch"
    work.mkdir()
    for path in [*HERE.glob("*.py"), HERE / "venue_tiers.json", HERE / "registry.example.json"]:
        shutil.copyfile(path, work / path.name)
    for name in ("schemas", "prompts", "templates"):
        shutil.copytree(HERE / name, work / name, ignore=shutil.ignore_patterns("__pycache__"))
    for name in ("VENUE_TIERS.md", "requirements.txt", "LICENSE", ".gitignore"):
        shutil.copyfile(HERE.parent / name, root / name)
    reg = json.loads((work / "registry.example.json").read_text(encoding="utf-8"))
    reg.update(projects=[], max_jobs=jobs, wip_limit=jobs, updated_utc=datetime.now(timezone.utc).isoformat())
    (work / "registry.json").write_text(json.dumps(reg, indent=2) + "\n", encoding="utf-8")
    print(f"Prepared empty portfolio at {root}. No scheduler started.")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    init = sub.add_parser("prepare", help="create a separate, empty portfolio")
    init.add_argument("directory", type=Path)
    init.add_argument("--jobs", type=int, default=8)
    check = sub.add_parser("check", help="send only a small arithmetic probe")
    check.add_argument("--model")
    run = sub.add_parser("run", help="probe both roles before starting the existing scheduler")
    run.add_argument("--portfolio-models", action="store_true", help="Use the approved flagship and cold-review models")
    run.add_argument("--primary")
    run.add_argument("--auditor")
    run.add_argument("--jobs", type=int, default=8)
    run.add_argument("--max-launches", type=int)
    run.add_argument("--poll", type=float, default=60)
    run.add_argument("--forever", action="store_true")
    worker = sub.add_parser("worker", help="internal worker_runner adapter")
    for field in ("slot", "effort", "sandbox", "search", "schema", "timeout"):
        worker.add_argument(field)
    worker.add_argument("role", nargs="?", default="ordinary")
    args = parser.parse_args(argv)
    if args.action == "prepare":
        prepare(args.directory, args.jobs)
        return 0
    if args.action == "check":
        probe(args.model)
        print("Codex live preflight passed.")
        return 0
    if args.action == "worker":
        if args.sandbox not in {"read-only", "workspace-write"}:
            raise ValueError("Unsupported sandbox")
        model = {"primary-reasoner": os.environ["AR_CODEX_PRIMARY"],
                 "secondary-auditor": os.environ["AR_CODEX_AUDITOR"]}.get(args.slot, args.slot)
        if os.environ.get("AR_CODEX_PORTFOLIO") == "1":
            model = model_policy.requested(args.role)
        model_policy.check_model(args.role, model)
        schema = json.loads(Path(args.schema).read_text(encoding="utf-8")) if args.schema else None
        print(invoke(sys.stdin.read(), model=model, effort=args.effort, sandbox=args.sandbox,
                     search=args.search == "1", schema=schema,
                     timeout=max(1, int(args.timeout)-5), cwd=Path.cwd()))
        return 0
    if not 0 < args.poll < float("inf") or (args.max_launches is not None and args.max_launches < 1):
        parser.error("Use a positive poll interval and launch limit")
    if args.portfolio_models:
        if args.primary is not None or args.auditor is not None:
            parser.error("Do not override portfolio models")
        args.primary = model_policy.FLAGSHIP
        args.auditor = model_policy.REVIEWS["redteam2"]
        first = model_policy.REVIEWS["redteam"]
    else:
        if not args.primary or not args.auditor:
            parser.error("Specify --portfolio-models or both --primary and --auditor")
        model_policy.check_model("ordinary", args.primary)
        model_policy.check_model("redteam", args.primary)
        model_policy.check_model("redteam2", args.auditor)
        first = args.primary
    if (args.jobs < 1 or not first.strip() or not args.auditor.strip()
            or first.strip().casefold() == args.auditor.strip().casefold()):
        parser.error("Use positive jobs and distinct first and second reviewer model IDs")
    reg = json.loads((HERE / "registry.json").read_text(encoding="utf-8"))
    if any(p.get("id") == "example-theorem-project" for p in reg["projects"]):
        raise ValueError("Example project detected. Use a separate real or empty registry.")
    if reg.get("default_worker_model") not in (None, "primary-reasoner", args.primary):
        raise ValueError("Registry default_worker_model disagrees with --primary")
    for model in dict.fromkeys((args.primary, first, args.auditor)):
        probe(model)
    env = dict(os.environ, AUTORESEARCH_WORKER_CMD=worker_template(),
               AR_CODEX_PRIMARY=args.primary, AR_CODEX_AUDITOR=args.auditor,
               AR_CODEX_PORTFOLIO="1" if args.portfolio_models else "0")
    cmd = [sys.executable, str(HERE / "autopilot.py"), "--jobs", str(args.jobs)]
    cmd.extend(["--poll", str(args.poll)])
    if args.max_launches is not None:
        cmd.extend(["--max-launches", str(args.max_launches)])
    if args.forever:
        cmd.append("--forever")
    os.execve(sys.executable, cmd, env)


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, RuntimeError, subprocess.TimeoutExpired, KeyError) as exc:
        print(f"codex-autopilot: {exc}", file=sys.stderr)
        sys.exit(1)

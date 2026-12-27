#!/usr/bin/env python3
"""Advance manuscript reviews independently of the portfolio scheduler."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import re
import sys
import time

DEFAULT_ROOT = Path(__file__).resolve().parents[1] / "research-review" / "audit7"
MANUSCRIPTS = {"sample-a": "first.tex", "sample-b": "second.tex"}
TERMINAL = {"AUTHOR_REVIEW", "ESCALATED"}


def manuscripts(root: Path) -> dict[str, str]:
    """Load {project: filename} from the audit directory, defaulting to the original pair."""
    root = root.resolve()
    config = root / "projects.json"

    def unique_keys(pairs):
        if len({key.casefold() for key, _ in pairs}) != len(pairs):
            raise ValueError("duplicate project name")
        return dict(pairs)

    if config.is_symlink():
        raise ValueError(f"unexpected symbolic link: {config}")
    try:
        entries = json.loads(config.read_text(encoding="utf-8"), object_pairs_hook=unique_keys)
    except FileNotFoundError:
        entries = MANUSCRIPTS.copy()
    except ValueError as exc:
        raise ValueError(f"invalid {config}: {exc}") from exc
    if not isinstance(entries, dict) or not entries:
        raise ValueError(f"expected a nonempty project mapping in {config}")
    for project, filename in entries.items():
        if (not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]*", project)
                or project.casefold() == root.name.casefold()
                or not isinstance(filename, str)
                or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]*\.tex", filename)):
            raise ValueError(f"invalid project or source in {config}: {project!r} -> {filename!r}")
        source_dir = root.parent / project
        for path in (source_dir, source_dir / filename, root / project):
            if path.is_symlink():
                raise ValueError(f"unexpected symbolic link: {path}")
    return entries


def positive_seconds(text: str) -> float:
    seconds = float(text)
    if not 0 < seconds < float("inf"):
        raise argparse.ArgumentTypeError("expected a finite positive duration in seconds")
    return seconds


def configure(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--root", type=Path, default=DEFAULT_ROOT,
                        help="audit directory with optional projects.json (default: research-review/audit7)")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--status", action="store_true", help="read saved status without advancing or creating files")
    mode.add_argument("--watch", action="store_true", help="poll until all manuscripts reach AUTHOR_REVIEW or ESCALATED")
    parser.add_argument("--stay", action="store_true", help="with --watch, keep polling for edits after AUTHOR_REVIEW")
    parser.add_argument("--interval", type=positive_seconds, default=2, help="polling interval in seconds (default: 2)")
    parser.add_argument("--timeout", type=positive_seconds, default=900, help="watch deadline in seconds (default: 900)")
    parser.set_defaults(fn=run)


def read_status(root: Path, project: str, source: Path) -> dict:
    if __package__:
        from . import review_queue
    else:
        import review_queue

    directory = root / project
    if not any((directory / name).exists() for name in ("status.json", "history.jsonl", ".lock")):
        return {"project": project, "stage": "UNINITIALIZED"}
    state = review_queue.inspect(directory, project)
    try:
        data = source.read_bytes()
    except FileNotFoundError:
        data = b""
    digest = hashlib.sha256(data).hexdigest() if data.strip() else ""
    if digest != state["sha256"]:
        raise ValueError(f"source_changed: {source} no longer matches saved status")
    return state


def run(args: argparse.Namespace) -> int:
    if args.stay and not args.watch:
        print("review-relay: --stay requires --watch", file=sys.stderr)
        return 2
    try:
        root = args.root.resolve()
        if __package__:
            from . import review_queue
        else:
            import review_queue

        deadline = time.monotonic() + args.timeout
        previous = None
        while True:
            states = {}
            for project, filename in manuscripts(root).items():
                source = root.parent / project / filename
                try:
                    if args.status:
                        states[project] = read_status(root, project, source)
                    else:
                        result = review_queue.tick(root, {project: source}, max_revisions=3)
                        states[project] = result[project]
                except (OSError, ValueError, RuntimeError, KeyError, TypeError, AttributeError) as exc:
                    states[project] = {"project": project, "stage": "ERROR", "reason": str(exc)}
            errors = [key for key, state in states.items() if state["stage"] == "ERROR"]
            line = json.dumps(states, sort_keys=True)
            if line != previous:
                print(line, flush=True)
                previous = line
                for key in errors:
                    print(f"review-relay: {key}: {states[key]['reason']}", file=sys.stderr)
            if not args.watch or all(state["stage"] in TERMINAL | {"ERROR"} for state in states.values()):
                if errors:
                    return 1
                if args.status:
                    return 0
                escalated = [key for key, state in states.items() if state["stage"] == "ESCALATED"]
                if escalated:
                    print(f"review-relay: human intervention required for {', '.join(escalated)}", file=sys.stderr)
                    return 3
                if not args.stay:
                    return 0
            remaining = deadline - time.monotonic()
            if remaining > 0:
                time.sleep(min(args.interval, remaining))
            if time.monotonic() >= deadline:
                print(f"review-relay timed out after {args.timeout:g}s", file=sys.stderr)
                return 124
    except (OSError, ValueError, RuntimeError) as exc:
        print(f"review-relay: {exc}", file=sys.stderr)
        return 1


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    configure(parser)
    return run(parser.parse_args(argv))


if __name__ == "__main__":
    raise SystemExit(main())

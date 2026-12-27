"""Verify a separate extracted worker archive offline. No model calls or writes."""
from __future__ import annotations

import argparse
from collections import Counter
from contextlib import closing
import hashlib
import json
from pathlib import Path
import re
import sqlite3
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from autoresearch import codex_cold


def require(condition, message):
    if not condition:
        raise ValueError(message)


def verify_files(root):
    manifest = root / "SHA256SUMS"
    require(manifest.is_file() and not manifest.is_symlink(), "missing manifest")
    names = set()
    for line in manifest.read_text(encoding="utf-8").splitlines():
        digest, sep, name = line.partition("  ")
        require(sep and re.fullmatch("[0-9a-f]{64}", digest), "invalid manifest")
        path = root / name
        require(name not in names and not Path(name).is_absolute()
                and ".." not in Path(name).parts and path.is_file()
                and path.resolve() == path and path.is_relative_to(root), "invalid file " + name)
        names.add(name)
        with path.open("rb") as stream:
            require(hashlib.file_digest(stream, "sha256").hexdigest() == digest, "changed file " + name)
    for path in root.rglob("*"):
        require(not path.is_symlink(), "symlink in snapshot")
    require(names == {p.relative_to(root).as_posix() for p in root.rglob("*")
                      if p.is_file() and p != manifest}, "file inventory mismatch")
    return len(names)


def audit(folder):
    root = folder.resolve(strict=True)
    count = verify_files(root)
    summary = json.loads((root / "summary.json").read_bytes())
    engine = root / "research-cloud"
    queue = engine / "session"
    require(all((queue / flag).exists() for flag in ("cli.pause", "paused"))
            and not (queue / "cli.enabled").exists(), "expected an offline copy")
    with closing(sqlite3.connect((queue / "jobs.sqlite").as_uri()+"?mode=ro", uri=True)) as db:
        db.row_factory = sqlite3.Row
        require(db.execute("pragma integrity_check").fetchone()[0] == "ok", "damaged database")
        tickets = dict(db.execute("select stage, count(*) from jobs group by stage"))
        require(tickets == summary["tickets"], "ticket count mismatch")
        require(not summary["final"] or not set(tickets) - {"expired", "delivered"}, "unfinished tickets")
        require(db.execute("select count(*) from assignments").fetchone()[0] == summary["assignments"],
                "assignment count mismatch")
        cold = codex_cold.audit(engine, db)
        require(cold == summary["independent_cli_audit"]["verified"], "receipt count mismatch")
    reg = json.loads((engine / "autoresearch/registry.json").read_bytes())["projects"]
    initial = json.loads((root / "registry.initial.json").read_bytes())["projects"]
    require({p["id"] for p in initial} == {p["id"] for p in reg}
            and len(reg) == len(initial) == len({p["id"] for p in reg}), "project scope mismatch")
    require(Counter(p["stage"] for p in reg) == summary["projects"], "stage mismatch")
    return dict(verified_files=count, **summary)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    print(json.dumps(audit(parser.parse_args().folder), ensure_ascii=False, indent=2))

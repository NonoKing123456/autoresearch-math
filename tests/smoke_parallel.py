"""Opt-in Linux acceptance run with a local mock backend and isolated registry."""

import argparse
import collections
import json
import os
from pathlib import Path
import shlex
import shutil
import subprocess
import sys
import tempfile
import time

repo = Path(__file__).resolve().parents[1]
if __name__ != "__main__" or not sys.platform.startswith("linux") or not __debug__:
    raise SystemExit("Run directly on Linux with assertions enabled")
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument(
    "--jobs", type=int, default=16, help="mock backend concurrency (default: %(default)s)"
)
jobs = parser.parse_args().jobs
# The first batch includes three scouts, a director and at least one prover.
proof_count = jobs - 4
if proof_count < 1:
    parser.error("--jobs must be at least 5 (3 scouts, 1 director and 1 prover)")
# Parking the blocked project leaves exactly two slots for triage.
wip_limit = proof_count + 2
workspace = tempfile.TemporaryDirectory()
root = Path(workspace.name)
for name in ("tests", "autoresearch"):
    shutil.copytree(
        repo / name,
        root / name,
        ignore=shutil.ignore_patterns(
            "registry.json",
            "runs",
            "__pycache__",
            "*.log",
            "*.jsonl",
            "*.lock",
            "autopilot_*.json",
            "autopilot_*.txt",
        ),
    )
shutil.copy(repo / "VENUE_TIERS.md", root)
shutil.copy(root / "tests" / "fixtures" / "fake_backend.py", root)
ar = root / "autoresearch"
active = {"GATE1_MVP", "GATE2_VERIFY", "GATE3_CALIBRATE", "GATE4_DRAFT", "SCOUT"}


def dump(path, obj):
    path.write_text(
        json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def lines(path):
    return [json.loads(x) for x in path.read_text(encoding="utf-8").splitlines()]


def count_wip(reg):
    return sum(p["stage"] in active for p in reg["projects"])


proof_ids = [f"synthetic-prove-{i:02d}" for i in range(1, proof_count + 1)]
admissions = ["synthetic-prob-a", "synthetic-prob-b", "synthetic-prob-c"]
seed = [
    {
        "id": pid,
        "title_short": f"Synthetic arithmetic fixture {pid}",
        "domain": "analysis",
        "stage": "SCOUT",
        "track": "standard",
        "gates": {
            "G0": "PENDING",
            "G1": "PENDING",
            "G2": "PENDING",
            "G3": "PENDING",
            "G4": "PENDING",
        },
    }
    for pid in proof_ids
]
seed.append(
    {
        "id": "synthetic-blocked",
        "title_short": "A blocked synthetic fixture",
        "domain": "analysis",
        "stage": "SCOUT",
        "track": "standard",
        "gates": dict.fromkeys(("G0", "G1", "G2", "G3", "G4"), "PENDING"),
    }
)
dump(
    ar / "registry.json",
    {
        "wip_limit": wip_limit,
        "max_jobs": jobs,
        "projects": seed,
        "updated_utc": "fixture",
    },
)
with (root / "seed-g0.log").open("w", encoding="utf-8") as fp:
    for pid in proof_ids:
        d = ar / "runs" / pid
        d.mkdir(parents=True)
        dump(
            d / "precedent_report.json",
            {
                "project_id": pid,
                "query": "synthetic arithmetic fixture",
                "crossref": {
                    "status": "ok",
                    "items": [{"title": "Fixture source only"}],
                },
                "open_problems_nla": {"status": "ok"},
            },
        )
        subprocess.run(
            [sys.executable, str(ar / "ar.py"), "advance", pid],
            cwd=root,
            stdout=fp,
            stderr=subprocess.STDOUT,
            check=True,
        )
dump(
    ar / "autopilot_hold.json",
    {"synthetic-blocked": {"ts": "2026-12-26T00:00:00Z", "why": "synthetic fixture"}},
)
env = {
    **os.environ,
    "AUTORESEARCH_WORKER_CMD": shlex.join(
        [
            sys.executable,
            str(root / "fake_backend.py"),
            "{role}",
            "{project}",
            "{schema}",
            "{out}",
            str(jobs),
            proof_ids[-1],
        ]
    ),
}
cmd = [
    sys.executable,
    str(ar / "autopilot.py"),
    "--jobs",
    str(jobs),
    "--poll",
    "0.10",
    "--min-free-gb",
    "0",
    "--exclude",
    ",".join(admissions),
    "--max-launches",
    str(jobs + 7),
]
counts = set()
excluded = False
with (root / "acceptance.stdout.log").open("w", encoding="utf-8") as fp:
    proc = subprocess.Popen(cmd, cwd=root, env=env, stdout=fp, stderr=subprocess.STDOUT)
    deadline = time.monotonic() + 28
    try:
        while proc.poll() is None and time.monotonic() < deadline:
            counts.add(count_wip(load(ar / "registry.json")))
            log = ar / "autopilot.log"
            if (
                not excluded
                and log.exists()
                and log.read_text().count("  START ") >= jobs
            ):
                (ar / "autopilot_exclude.txt").write_text(
                    "\n".join(proof_ids) + "\n", encoding="utf-8"
                )
                excluded = True
                contenders = [
                    subprocess.run(
                        cmd + [flag],
                        cwd=root,
                        env=env,
                        capture_output=True,
                        text=True,
                        timeout=4,
                    )
                    for flag in ("--ensure", "--forever")
                ]
                dump(
                    root / "lock-competition.json",
                    [
                        {"rc": x.returncode, "stdout": x.stdout, "stderr": x.stderr}
                        for x in contenders
                    ],
                )
                assert all(x.returncode == 0 for x in contenders)
                assert not contenders[0].stdout and not contenders[0].stderr
                assert "another autopilot instance is running" in contenders[1].stderr
            time.sleep(0.025)
    finally:
        if proc.poll() is None:
            proc.terminate()
        rc = proc.wait(timeout=8)
reg = load(ar / "registry.json")
counts.add(count_wip(reg))
backend = lines(root / "backend.jsonl")
peak = live = 0
for r in sorted(backend, key=lambda row: row["time"]):
    live += 1 if r["event"] == "start" else -1
    peak = max(live, peak)
assert live == 0
history = lines(ar / "history.jsonl")
usages = lines(ar / "usage_log.jsonl")
state = load(ar / "autopilot_state.json")
issues = subprocess.run(
    [sys.executable, str(ar / "ar.py"), "lint"],
    cwd=root,
    capture_output=True,
    text=True,
)
status = subprocess.run(
    [sys.executable, str(ar / "ar.py"), "status"],
    cwd=root,
    capture_output=True,
    text=True,
)
(root / "ar-status.log").write_text(status.stdout + status.stderr, encoding="utf-8")
(root / "ar-lint.log").write_text(issues.stdout + issues.stderr, encoding="utf-8")
by_pid = {p["id"]: p for p in reg["projects"]}
report = {
    "exit": rc,
    "peak_backend": peak,
    "jobs_by_role": dict(
        collections.Counter(r["role"] for r in backend if r["event"] == "start")
    ),
    "wip_samples": sorted(counts),
    "registry_count": len(by_pid),
    "stage_counts": dict(collections.Counter(p["stage"] for p in reg["projects"])),
    "worker_usage": len(usages),
    "history_events": dict(collections.Counter(r["event"] for r in history)),
    "failed": state["_fails"],
    "status_first_line": status.stdout.splitlines()[0],
    "lint_rc": issues.returncode,
    "lint": issues.stdout + issues.stderr,
    "refill": state["_refill"],
}
dump(root / "acceptance-summary.json", report)
print(json.dumps(report, ensure_ascii=False, indent=2))
assert excluded and rc == status.returncode == issues.returncode == 0
assert peak == jobs and max(counts) == wip_limit
assert report["jobs_by_role"] == {
    "prove": proof_count,
    "scout_high": 4,
    "director": 1,
    "triage": 1,
}
assert len(by_pid) == len(reg["projects"]) == wip_limit + 1
assert set(admissions).intersection(by_pid) == set(admissions[:2])
assert all(
    by_pid[p]["stage"] == "SCOUT" and set(by_pid[p]["gates"].values()) == {"PENDING"}
    for p in admissions[:2]
)
assert by_pid["synthetic-blocked"]["stage"] == "PARKED_BLOCKED"
assert by_pid[proof_ids[-1]]["last_runs"]["prove"]["failed"]
assert all(
    by_pid[pid]["last_runs"]["prove"]["status"] == "PROVED" for pid in proof_ids[:-1]
)
# The first batch is followed by one retry of the malformed scout and one triage.
assert len(usages) == len(backend) / 2 == jobs + 2
assert not state["_refill"]["phase"]
assert any(
    r["event"] == "run_failed" and r["project"] == proof_ids[-1] for r in history
)
assert f"WIP {wip_limit}/{wip_limit}" in status.stdout
assert len([p for p in by_pid.values() if p["stage"] == "GATE1_MVP"]) == proof_count
assert all(by_pid[pid]["gates"]["G0"] == "PASS" for pid in proof_ids)

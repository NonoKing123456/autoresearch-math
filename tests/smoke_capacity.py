"""Opt-in Linux check for a saturated 21-slot scheduler with 22 ready jobs."""

import contextlib
import io
from itertools import accumulate
import json
from pathlib import Path
import sys
import tempfile
import time
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "autoresearch"))
import autopilot  # noqa: E402


PROJECTS = [f"mock-{i:02}" for i in range(1, 23)]
WORKER = """
from pathlib import Path
import sys
import time

pid = sys.argv[1]
Path(pid + ".start").write_text(str(time.monotonic_ns()))
if pid == "mock-22":
    assert Path("mock-01.end").exists(), "overflow started before first completion"
    Path("release-rest").touch()
release = Path("release-one" if pid == "mock-01" else "release-rest")
deadline = time.monotonic() + 10
while not release.exists():
    if time.monotonic() >= deadline:
        raise TimeoutError("mock release barrier")
    time.sleep(0.01)
Path(pid + ".end").write_text(str(time.monotonic_ns()))
"""


def check(root, cli_jobs, registry_jobs):
    registry = root / "registry.json"
    registry.write_text(json.dumps({
        "max_jobs": registry_jobs,
        "wip_limit": len(PROJECTS),
        "projects": [{"id": pid, "stage": "GATE1_MVP"} for pid in PROJECTS],
    }))
    deadline = time.monotonic() + 15

    def plan(project, state):
        pid = project["id"]
        state.setdefault(pid, {})
        if (root / f"{pid}.end").exists():
            return None
        return "mock", [[sys.executable, "-c", WORKER, pid]]

    def observe(_ar, own):
        # Called at the start of each scheduling pass. Keep every worker
        # blocked through at least one full pass with all 21 slots occupied.
        assert time.monotonic() < deadline, "scheduler stalled"
        assert len(own) <= 21, "too many jobs launched"
        if not (root / "release-one").exists() and len(list(root.glob("*.start"))) == 21:
            assert len(own) == 21
            assert not (root / "mock-22.start").exists()
            if (root / "full-pass").exists():
                (root / "release-one").touch()
            else:
                (root / "full-pass").touch()
        return []  # No process discovery outside the isolated fixture.

    with contextlib.ExitStack() as stack:
        for name in ("STATE", "HOLD", "LOG", "LOCK", "RELOAD", "EXCL_FILE"):
            stack.enter_context(patch.object(autopilot, name, root / name))
        stack.enter_context(patch.multiple(autopilot.ar, ROOT=root, REG=registry, RUNS=root / "runs"))
        stack.enter_context(patch.multiple(
            autopilot, ROOT=root, AR=root, plan=plan, external_busy=observe,
            progress_fp=lambda p: p["id"],
        ))
        stack.enter_context(contextlib.redirect_stdout(io.StringIO()))
        rc = autopilot.main([
            "--jobs", str(cli_jobs), "--poll", "0.01", "--min-free-gb", "0",
            "--no-refill", "--max-launches", str(len(PROJECTS)),
        ])
    assert rc == 0
    assert json.loads((root / "STATE").read_text())["_fails"] == dict.fromkeys(PROJECTS, 0)
    events = sorted(
        (int((root / f"{pid}.{event}").read_text()), event, pid)
        for pid in PROJECTS for event in ("start", "end")
    )
    peak = max(accumulate(1 if event == "start" else -1 for _, event, _ in events))
    assert peak == 21
    assert {pid for _, event, pid in events[:21] if event == "start"} == set(PROJECTS[:21])
    assert [row[1:] for row in events[21:23]] == [("end", "mock-01"), ("start", "mock-22")]
    print(f"CLI={cli_jobs} registry={registry_jobs} peak={peak} completed={len(PROJECTS)} "
          "mock-01 ended before mock-22 started")


if __name__ == "__main__":
    if not sys.platform.startswith("linux") or not __debug__:
        raise SystemExit("Run directly on Linux with assertions enabled")
    for cli, limit in ((24, 21), (21, 24)):
        with tempfile.TemporaryDirectory() as tmp:
            check(Path(tmp), cli, limit)

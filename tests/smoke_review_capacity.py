"""Exercise the real relay CLI with 20 externally limited execution slots on Linux."""
from concurrent.futures import ThreadPoolExecutor
import hashlib
from itertools import accumulate
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time

AR = Path(__file__).resolve().parents[1] / "autoresearch"
PROJECTS = [f"sample-{i:02}" for i in range(1, 22)]
ROLES = ("write", "verify", "redteam")
SLOTS = 20
TIMEOUT = 60


def wait_for(test, deadline):
    while not test():
        if time.monotonic() >= deadline:
            raise TimeoutError("capacity barrier timed out")
        time.sleep(0.01)


def mock_backend():
    """The real review_worker run --once sends its own ticket via stdin."""
    ticket = json.load(sys.stdin)
    project, role = ticket["project"], ticket["role"]
    assert ticket["agent"] == f"{project}-{role}" and ticket["round"] == 1
    name = f"{project}-{role}"
    source = Path(ticket["source"])
    assert source.is_relative_to(Path.cwd())
    data = source.read_bytes()
    assert data == f"Synthetic manuscript {project}".encode()
    start = time.monotonic_ns()
    with Path(name + ".start").open("x") as marker:
        marker.write(str(os.getpid()))
    if role == "write":
        release = Path("release-one" if project == PROJECTS[0] else "release-rest")
        wait_for(release.exists, time.monotonic() + TIMEOUT / 2)
    digest = hashlib.sha256(data).hexdigest()
    if role != "write":
        assert ticket["sha256"] == digest
    print(json.dumps({"sha256": digest, "verdict": "READY" if role == "write" else "PASS",
                      "body": f"Synthetic capacity test for {name}, isolated round one fixture."}))
    Path(name + ".times").write_text(f"{start} {time.monotonic_ns()}")


def check(tmp):
    root = tmp / "queue"
    root.mkdir()
    (root / "projects.json").write_text(json.dumps(dict.fromkeys(PROJECTS, "demo.tex")))
    for project in PROJECTS:
        (tmp / project).mkdir()
        (tmp / project / "demo.tex").write_text(f"Synthetic manuscript {project}")
        (root / project).mkdir()
        roles = {role: f"{project}-{role}" for role in ROLES}
        (root / project / "roles.json").write_text(json.dumps(roles))

    def run_worker(project, role):
        args = [sys.executable, str(AR / "review_worker.py"), "run", project, f"{project}-{role}",
                "--root", str(root), "--once", "--timeout", str(TIMEOUT),
                "--backend", sys.executable, str(Path(__file__).resolve()), "--mock-backend"]
        result = subprocess.run(args, cwd=tmp, capture_output=True, text=True, timeout=TIMEOUT + 5)
        assert result.returncode == 0, (project, role, result.stderr)
        assert Path(result.stdout.strip()) == root / project / "inbox" / f"1-{role}.md"

    t0 = time.monotonic()
    cmd = [sys.executable, str(AR / "ar.py"), "review-relay", "--root", str(root)]
    with (tmp / "relay.log").open("w") as log:
        watch = subprocess.Popen(cmd + ["--watch", "--interval", "0.03", "--timeout", str(TIMEOUT)],
                                 cwd=tmp, stdout=log)
        try:
            with ThreadPoolExecutor(max_workers=SLOTS) as slots:
                # Submit all 63 commands before releasing any writer. Slots hold
                # real OS subprocesses, and only the test harness limits them.
                jobs = [slots.submit(run_worker, p, r) for r in ROLES for p in PROJECTS]
                try:
                    starts = [tmp / f"{p}-write.start" for p in PROJECTS]
                    wait_for(lambda: all(p.stat().st_size if p.exists() else 0 for p in starts[:SLOTS]),
                             t0 + TIMEOUT / 2)
                    assert len({p.read_text() for p in starts[:SLOTS]}) == SLOTS
                    assert not starts[-1].exists() and not any(tmp.glob("*.times"))
                    (tmp / "release-one").touch()
                    wait_for(starts[-1].exists, t0 + TIMEOUT / 2)
                    assert jobs[0].done() and jobs[0].exception() is None
                    assert len(list(tmp.glob("*.times"))) == 1
                finally:
                    (tmp / "release-one").touch()
                    (tmp / "release-rest").touch()
                for job in jobs:
                    job.result(timeout=TIMEOUT)
            assert watch.wait(timeout=TIMEOUT) == 0
        finally:
            if watch.poll() is None:
                watch.kill()
                watch.wait()

    states = json.loads(subprocess.check_output(cmd + ["--status"], cwd=tmp, timeout=10))
    assert set(states) == set(PROJECTS)
    events = []
    for project, state in states.items():
        assert state["stage"] == "AUTHOR_REVIEW" and state["round"] == 1
        assert state["verdicts"] == {"write": "READY", "verify": "PASS", "redteam": "PASS"}
        assert set(state["accepted"]) == {f"1-{role}" for role in ROLES}
        previous = 0
        for role in ROLES:
            name = f"{project}-{role}"
            begin, end = map(int, (tmp / (name + ".times")).read_text().split())
            assert previous < begin < end
            events.extend([(begin, 1, name), (end, -1, name)])
            previous = end
    events.sort()
    peak = max(accumulate(delta for _, delta, _ in events))
    assert peak == SLOTS
    assert [row[1:] for row in events[SLOTS:SLOTS + 2]] == [(-1, "sample-01-write"), (1, "sample-21-write")]
    delay = (events[SLOTS + 1][0] - events[SLOTS][0]) / 1e6
    print(f"external_slots={SLOTS} peak_mock_backends={peak} overflow_after_one={delay:.1f}ms "
          f"accepted={len(events)//2} AUTHOR_REVIEW={len(states)} elapsed={time.monotonic()-t0:.2f}s")


if __name__ == "__main__":
    if not sys.platform.startswith("linux") or not __debug__:
        raise SystemExit("Linux and enabled assertions required")
    if sys.argv[1:] == ["--mock-backend"]:
        mock_backend()
    else:
        with tempfile.TemporaryDirectory() as directory:
            check(Path(directory).resolve())

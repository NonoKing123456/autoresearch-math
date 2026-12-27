"""Offline Linux test: real serve and offer/claim/submit, simulated codex exec.

Run with python -B tests/stress_cli_relay.py. No production engine, scheduler,
login, cold review, network or model. Only a private stub is on the child PATH.
"""
from collections import Counter
from contextlib import ExitStack, closing
import fcntl
import hashlib
import json
from pathlib import Path
import shutil
import signal
import sqlite3
import subprocess
import sys
import tempfile
import time

SOURCE = Path(__file__).resolve().parents[1] / "autoresearch"
PYTHON = [sys.executable, "-B"]
WORKER = [*PYTHON, "autoresearch/session_worker.py"]
SERVE = """
from pathlib import Path
import signal
from autoresearch import codex_queue as cq
signal.signal(signal.SIGTERM, lambda *_: cq.STOP.set())
raise SystemExit(cq.serve(Path.cwd(), 20, False))
"""
STUB = r"""
import json, os, sys, time
from pathlib import Path
assert sys.argv[1] == 'exec' and 'web_search="disabled"' in sys.argv
project = sys.stdin.read().split('\nWork order:\n')[-1].splitlines()[0]
assert project.startswith("fixture-") and project[8:].isdigit()
out = Path(sys.argv[sys.argv.index('--output-last-message')+1])
assert out.is_relative_to(Path.cwd() / "session/attempts")
with Path(project+'.start').open('x') as start:
    print(time.monotonic_ns(), os.getpid(), file=start)
deadline = time.monotonic() + 90
while not Path(project+'.go').exists():
    if time.monotonic() > deadline or os.getppid() == 1:
        sys.exit(1)
    time.sleep(.05)
out.write_text(json.dumps(dict(project_id=project, simulated=True)))
Path(project+'.end').write_text(str(time.monotonic_ns()))
"""


def prepare(root, stack):
    ar = root / "autoresearch"
    ar.mkdir()
    for path in [*SOURCE.glob("*.py"), SOURCE / "SESSION_POOL.md", SOURCE / "venue_tiers.json"]:
        shutil.copyfile(path, ar / path.name)
    for folder in ("schemas", "prompts"):
        shutil.copytree(SOURCE / folder, ar / folder)
    queue = root / "session"
    queue.mkdir()
    (ar / "require_review_seats").touch()
    (queue / "cli.enabled").touch()
    # Hold readiness locks in lieu of starting a cycle or scheduler.
    for path in (ar / "autopilot.lock", queue / "cycle.lock"):
        lock = stack.enter_context(path.open("w"))
        fcntl.flock(lock, fcntl.LOCK_EX)
    (root / "fixture.json").write_text(json.dumps(dict(
        type="object", required=["project_id", "simulated"],
        properties=dict(project_id=dict(type="string"), simulated={"const": True}))))
    private = root / "bin"
    private.mkdir()
    stub = private / "codex"
    stub.write_text(f"#!{sys.executable} -B\n" + STUB)
    stub.chmod(0o700)
    return dict(cwd=root, env=dict(PATH=str(private), HOME=str(root), TMPDIR=str(root),
                                   AR_SESSION_QUEUE=str(queue), LC_ALL="C.UTF-8"))


def stop(proc):
    if proc.poll() is None:
        proc.terminate()
        try:
            proc.wait(timeout=10)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait()


def run(root, stack):
    options = prepare(root, stack)
    started = time.monotonic_ns()
    deadline = time.monotonic() + 100
    log = root / "serve.log"
    offers = {}
    server = None
    pilot = "fixture-0"
    first = [f"fixture-{i}" for i in range(1, 21)]
    second = [f"fixture-{i}" for i in range(21, 31)]
    projects = [pilot] + first + second

    def batch(names):
        for name in names:
            proc = subprocess.Popen([*WORKER, "offer", "--project", name, "--role", "verify", "--effort", "high",
                                     "--schema", "fixture.json", "--model", "primary-reasoner",
                                     "--out", "out/" + name, "--timeout", "150", "--cwd", "."],
                                    stdin=subprocess.PIPE, **options)
            stack.callback(stop, proc)
            offers[name] = proc
            proc.stdin.write((name + "\n").encode())
            proc.stdin.close()

    def release(names):
        for name in names:
            (root / (name + ".go")).touch()

    def snapshot(event, expected, running=()):
        while time.monotonic() < deadline:
            rows = dict(db.execute("SELECT project, stage FROM jobs"))
            if Counter(rows.values()) == expected and all(
                    (root / (name + ".start")).exists() for name in running):
                assert all(rows[name] == "claimed" and not (root / (name + ".end")).exists()
                           for name in running)
                print(json.dumps(dict(event=event, elapsed_s=round((time.monotonic_ns()-started)/1e9, 3),
                                      counts=expected, simulated=True)), flush=True)
                return
            assert not (root / "session/cli.blocked").exists(), log.read_text()
            assert server is None or server.poll() is None, log.read_text()
            assert all(p.poll() in (None, 0) for p in offers.values()), rows
            time.sleep(.05)
        raise TimeoutError((event, rows, log.read_text()))

    subprocess.run([*WORKER, "status"], check=True, stdout=subprocess.DEVNULL, timeout=10, **options)
    db = stack.enter_context(closing(sqlite3.connect(
        (root / "session/jobs.sqlite").as_uri() + "?mode=ro", uri=True)))
    batch([pilot])
    snapshot("pilot_pending", dict(pending=1))
    release([pilot])
    server = subprocess.Popen([*PYTHON, "-c", SERVE], stdout=stack.enter_context(log.open("w")), **options)
    stack.callback(stop, server)
    stack.callback(release, projects)
    snapshot("pilot_delivered", dict(delivered=1))
    batch(first)
    snapshot("first_full", dict(delivered=1, claimed=20), first)
    batch(second)
    snapshot("backlog", dict(delivered=1, claimed=20, pending=10), first)
    release(first[:10])
    snapshot("refilled", dict(delivered=11, claimed=20), first[10:] + second)
    release(first[10:] + second)
    snapshot("drained", dict(delivered=31))
    assert all(proc.wait(timeout=5) == 0 for proc in offers.values())
    server.terminate()
    assert server.wait(timeout=12) == 0, log.read_text()

    logs = [json.loads(line) for line in log.read_text().splitlines()]
    assert logs[-1]["event"] == "stopped" and logs[-1]["started"] == 31 and not logs[-1]["failed"]
    assert sum(e["event"] == "expanded" for e in logs) == 1
    records = db.execute("SELECT ticket,agent,project,response,details FROM jobs").fetchall()
    assignments = db.execute("SELECT ticket, agent FROM assignments").fetchall()
    expected = Counter((ticket, agent) for ticket, agent, *_ in records)
    assert len(expected) == len({a for _, a in assignments}) == len(projects)
    assert Counter(assignments) == expected
    for event in ("claimed", "submitted", "delivered"):
        assert Counter((e["ticket"], e["agent"]) for e in logs if e["event"] == event) == expected
    receipts = {e["ticket"]: e["sha256"] for e in logs if e["event"] == "delivered"}
    assert {p.name for p in (root / "out").iterdir()} == set(projects)
    for ticket, agent, name, raw, details in records:
        assert (root / "out" / name).read_bytes() == raw
        assert json.loads(raw) == dict(project_id=name, simulated=True)
        assert hashlib.sha256(raw).hexdigest() == receipts[ticket]
    replay = subprocess.run([*WORKER, "submit", "--agent", agent, "--ticket", ticket,
                             "--file", json.loads(details)["claim"]["response_file"]],
                            capture_output=True, timeout=10, **options)
    assert replay.returncode == 1 and b"not an active claim" in replay.stderr, replay
    assert (root / "out" / name).read_bytes() == raw
    assert db.execute("SELECT count(*) FROM jobs WHERE stage='delivered'").fetchone()[0] == 31
    markers = {n: (root / (n + ".start")).read_text().split() for n in projects}
    starts = {n: int(t) for n, (t, pid) in markers.items()}
    ends = {n: int((root / (n + ".end")).read_text()) for n in projects}
    for ticket, agent, name, *_ in sorted(records, key=lambda r: starts[r[2]]):
        print(json.dumps(dict(simulated=True, project=name, ticket=ticket, agent=agent,
                              stub_pid=int(markers[name][1]), sha256=receipts[ticket],
                              start_ms=round((starts[name]-started)/1e6, 3),
                              response_ms=round((ends[name]-started)/1e6, 3))))
    active = peak = 0
    for _, delta in sorted([(t, 1) for t in starts.values()] + [(t, -1) for t in ends.values()]):
        active += delta
        peak = max(peak, active)
    assert peak == 20 and active == 0
    assert max(starts[n] for n in second) < min(ends[n] for n in first[10:])
    freed = min(ends[n] for n in first[:10])
    print(json.dumps(dict(simulated=True, peak=peak, delivered=len(records), duplicate_receipts=0,
                          replay_rejected=True, refill_after_first_stub_response_s=[
                              round((t-freed)/1e9, 3) for t in sorted(starts[n] for n in second)])))


if __name__ == "__main__":
    if not __debug__ or not sys.platform.startswith("linux"):
        raise SystemExit("Linux with assertions required")
    signal.signal(signal.SIGTERM, signal.default_int_handler)
    with tempfile.TemporaryDirectory(prefix="offline-cli-") as folder, ExitStack() as cleanup:
        run(Path(folder).resolve(), cleanup)

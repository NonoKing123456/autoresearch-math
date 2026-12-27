"""Kill only a disposable, offline CLI consumer during a cold reservation.

The offer producer and real queue stay alive. The model, login, work inputs
and scheduler locks are test doubles. No research engine or network access.
"""
from contextlib import ExitStack, closing
from pathlib import Path
import json
import sqlite3
import subprocess
import sys
import tempfile
import time
import uuid

from stress_cli_mixed import STUB
from stress_cli_relay import prepare, stop, PYTHON, WORKER


def wait_for(condition, process):
    end = time.monotonic() + 15
    while not condition():
        assert process.poll() is None and time.monotonic() < end, "timed out waiting for fixture"
        time.sleep(.05)


def run(root, stack):
    opts = prepare(root, stack)
    # First app-server holds its thread response until parent pipe closes.
    fixture = STUB.replace("    setup = receive('thread/start')", """
    setup = receive('thread/start')
    marker = base / 'interrupted'
    if not marker.exists():
        marker.touch()
        assert sys.stdin.readline() == ''
        (base / 'child_exited').touch()
        sys.exit(0)
""")
    (root / "bin/codex").write_text(f"#!{sys.executable} -B\n" + fixture)
    project = "mixed-2"
    rid = uuid.uuid4().hex
    project_dir = root / "autoresearch/runs" / project
    work = project_dir / "cold_audit" / rid
    work.mkdir(parents=True)
    out = project_dir / f".redteam_{rid}.json"
    for d in (root, work):
        (d / (project + ".txt")).write_text(project)
    owner = subprocess.Popen([*WORKER, "offer", "--role", "redteam", "--project", project,
                              "--model", "gpt-6.2-astra", "--effort", "high", "--cwd", work,
                              "--schema", "fixture.json", "--out", out, "--timeout", "300"],
                             stdin=subprocess.PIPE, **opts)
    stack.callback(stop, owner)
    owner.stdin.write(project.encode())
    owner.stdin.close()
    cli = [*PYTHON, "autoresearch/codex_queue.py", "--engine", root, "--jobs", "20"]
    log = stack.enter_context((root / "log").open("w"))
    first = subprocess.Popen(cli, stdout=log, **opts)
    stack.callback(stop, first)
    wait_for((root / "interrupted").exists, first)
    with closing(sqlite3.connect(root/"session/jobs.sqlite")) as db:
        stage = lambda: db.execute("SELECT stage FROM jobs").fetchone()[0]
        assert stage() == "pending"
        reserved = db.execute("SELECT agent FROM review_seats WHERE cancelled IS NULL").fetchone()[0]
        conflict = subprocess.run(cli, capture_output=True, timeout=10, **opts)
        assert conflict.returncode and b"CLI consumer already running" in conflict.stderr
        first.kill()
        first.wait(timeout=10)
        wait_for((root / "child_exited").exists, owner)
        assert owner.poll() is None and stage() == "pending"
        (root / (project + ".go")).touch()
        second = subprocess.Popen([*cli, "--once"], stdout=log, **opts)
        stack.callback(stop, second)
        assert second.wait(timeout=20) == 0 and owner.wait(timeout=5) == 0
        assert stage() == "delivered"
        rows = db.execute("SELECT agent, cancelled FROM review_seats ORDER BY reserved").fetchall()
        assert len(rows) == 2 and rows[0][0] == reserved and rows[0][1] and rows[1][1] is None
        assert rows[1][0] != rows[0][0]
        assert db.execute("SELECT agent FROM assignments").fetchall() == [(rows[1][0],)]
        assert json.loads(out.read_bytes()) == {"simulated": True, "project_id": project}
        audit = json.loads(subprocess.check_output([*cli, "--audit"], timeout=10, **opts))
        assert audit["verified"] == 1
        print(json.dumps(dict(simulated=True, duplicate_service_rejected=True, old_reservation_cancelled=True,
                              distinct_replacement=True, delivered=1, verified=audit["verified"])))


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp, ExitStack() as cleanup:
        run(Path(tmp).resolve(), cleanup)

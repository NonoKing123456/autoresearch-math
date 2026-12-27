"""Local fake CLI, real relay. A rejected pilot must not expand or block other tickets."""
from contextlib import ExitStack, closing
import json
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
import time

from stress_cli_relay import prepare, stop, WORKER, PYTHON, SERVE


def run(root, stack):
    opts = prepare(root, stack)
    stub = root / "bin/codex"
    stub.write_text(f"#!{sys.executable} -B\n" + """
from pathlib import Path
import json, sys
name = sys.stdin.read().split('\\nWork order:\\n')[-1].splitlines()[0]
path = Path(sys.argv[sys.argv.index('--output-last-message')+1])
report = dict(project_id=name)
if name == 'healthy' or (name == 'pilot' and path.parent.name.startswith('2-')):
    report['simulated'] = True
path.write_text(json.dumps(report))
""")
    subprocess.run([*WORKER, "status"], check=True, stdout=subprocess.DEVNULL, timeout=10, **opts)
    db = stack.enter_context(closing(sqlite3.connect(
        (root / "session/jobs.sqlite").as_uri()+"?mode=ro", uri=True)))
    offers = {}
    for name in ("pilot", "invalid", "healthy"):
        proc = subprocess.Popen([*WORKER, "offer", "--project", name, "--role", "verify",
                                 "--schema", "fixture.json", "--model", "primary-reasoner",
                                 "--effort", "high", "--timeout", "300", "--out", "out/"+name,
                                 "--cwd", "."], stdin=subprocess.PIPE, stderr=subprocess.PIPE, **opts)
        stack.callback(stop, proc)
        offers[name] = proc
        proc.stdin.write((name+"\n").encode())
        proc.stdin.close()
        deadline = time.monotonic()+10
        while not db.execute("select 1 from jobs where project=?", (name,)).fetchone():
            assert time.monotonic() < deadline and proc.poll() is None
            time.sleep(.05)
    log = root / "serve.log"
    proc = subprocess.Popen([*PYTHON, "-c", SERVE], stdout=stack.enter_context(log.open("w")), **opts)
    stack.callback(stop, proc)
    for name, offer in offers.items():
        assert (offer.wait(timeout=35) == 0) == (name != "invalid"), log.read_text()
    stop(proc)
    events = [json.loads(line) for line in log.read_text().splitlines()]
    assert not (root / "session/cli.blocked").exists()
    assert not events[-1]["failed"]
    assert sum(e["event"]=="format_rejected" for e in events)==3
    assert sum(e["event"]=="delivered" for e in events)==2
    assert len({e["agent"] for e in events if e["event"]=="claimed"})==5
    assert next(i for i,e in enumerate(events) if e["event"]=="expanded") > next(
        i for i,e in enumerate(events) if e["event"]=="delivered")
    assert not (root/"out/invalid").exists()
    assert dict(db.execute("select project,stage from jobs")) == {
        "pilot":"delivered", "invalid":"expired", "healthy":"delivered"}
    print(log.read_text())


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as folder, ExitStack() as stack:
        run(Path(folder), stack)

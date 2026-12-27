"""Linux offline CLI stress test. Run python -B tests/stress_cli_mixed.py.

Real queue CLI, worker subprocesses and review reservations. Simulated
scheduler locks, synthetic inputs, private codex stub for all model traffic.
No live engine, model authentication, research or network required.
"""
from collections import Counter
from contextlib import ExitStack, closing
import hashlib
import json
from pathlib import Path
import runpy
import signal
import sqlite3
import subprocess
import sys
import tempfile
import time
import uuid

from stress_cli_relay import prepare, stop, PYTHON, WORKER

STUB = r"""
import json, os, sys, time, uuid
from pathlib import Path

base = Path(os.environ["HOME"])
if sys.argv[1:] == ["login", "status"]:
    sys.exit(0)
assert 'web_search="disabled"' in sys.argv


def reply(project, model):
    assert project.startswith('mixed-') and project[6:].isdigit()
    with (base / (project+'.start')).open('x') as f:
        print(time.monotonic_ns(), os.getpid(), model, file=f)
    deadline = time.monotonic() + 90
    while not (base / (project+'.go')).exists():
        if time.monotonic() > deadline or os.getppid() == 1:
            sys.exit(1)
        time.sleep(.05)
    (base / (project+'.end')).write_text(str(time.monotonic_ns()))
    return json.dumps(dict(project_id=project, simulated=True))


def send(**fields):
    print(json.dumps(fields), flush=True)


def receive(method):
    request = json.loads(input())
    assert request['method'] == method
    return request['params']


if sys.argv[1] == 'exec':
    prompt = sys.stdin.read()
    out = Path(sys.argv[sys.argv.index('--output-last-message')+1])
    assert out.is_relative_to(base / 'session')
    if '--output-schema' in sys.argv:
        assert '127 and 148' in prompt
        out.write_text('{"sum":275}')
    else:
        assert 'model_reasoning_effort="high"' in sys.argv
        project = prompt.split('\nWork order:\n')[-1].splitlines()[0]
        out.write_text(reply(project, sys.argv[sys.argv.index('--model')+1]))
else:
    assert sys.argv[1] == 'app-server'
    receive('initialize')
    send(id=1, result={})
    receive('initialized')
    setup = receive('thread/start')
    assert setup['ephemeral'] and setup['sandbox'] == 'read-only'
    assert setup['approvalPolicy'] == 'never' and Path(setup['cwd']) == Path.cwd()
    project = next(Path.cwd().glob('mixed-*.txt')).read_text()
    tid = str(uuid.uuid5(uuid.NAMESPACE_URL, project))
    send(id=2, result=dict(thread=dict(id=tid, ephemeral=True), model=setup['model'],
                           modelProvider='openai', sandbox=dict(type='readOnly'),
                           approvalPolicy='never', cwd=str(Path.cwd())))
    task = receive('turn/start')
    assert task['threadId'] == tid
    assert task['effort'] == ('xhigh' if int(project[6:]) % 5 == 4 else 'high')
    assert task['input'][0]['text'].strip().endswith(project)
    turn = 'turn-' + project
    send(id=3, result=dict(turn=dict(id=turn, status='inProgress')))
    item = dict(type='agentMessage', phase='final_answer', id='message-'+project,
                text=reply(project, setup['model']))
    send(method='item/completed', params=dict(threadId=tid, turnId=turn, item=item))
    send(method='turn/completed', params=dict(threadId=tid, turn=dict(id=turn, status='completed')))
"""


def run(root, stack):
    options = prepare(root, stack)
    (root / "bin/codex").write_text(f"#!{sys.executable} -B\n" + STUB)
    policy = runpy.run_path(str(root / "autoresearch/model_policy.py"))
    models = dict(verify=policy["FLAGSHIP"], **policy["REVIEWS"])
    cli = [*PYTHON, "autoresearch/codex_queue.py", "--engine", str(root)]
    log = root / "consumer.log"
    start = time.monotonic()
    offers, outputs = {}, {}
    names = [f"mixed-{n}" for n in range(26)]
    roles = dict(zip(names, ["verify"] + ["verify", "redteam", "verify", "redteam2", "verify"] * 5))
    pilot, first, second = names[:1], names[1:21], names[21:]
    server = None

    def batch(projects):
        for name in projects:
            role = roles[name]
            effort = "xhigh" if role == "redteam2" else "high"
            cwd = root
            out = root / "outputs" / name
            if role != "verify":
                folder = root / "autoresearch/runs" / name
                run_id = uuid.uuid5(uuid.NAMESPACE_DNS, name).hex
                cwd = folder / "cold_audit" / run_id
                cwd.mkdir(parents=True)
                (cwd / (name + ".txt")).write_text(name)
                (root / (name + ".txt")).write_text(name)
                stem = "redteam" if role == "redteam" else "redteam_b"
                out = folder / f".{stem}_{run_id}.json"
            outputs[name] = out
            proc = subprocess.Popen([*WORKER, "offer", "--role", role, "--project", name,
                                     "--model", models[role], "--effort", effort, "--cwd", cwd,
                                     "--schema", "fixture.json", "--out", out, "--timeout", "300"],
                                    stdin=subprocess.PIPE, **options)
            stack.callback(stop, proc)
            offers[name] = proc
            proc.stdin.write((name + "\n").encode())
            proc.stdin.close()

    def release(projects):
        for name in projects:
            (root / (name + ".go")).touch()

    def wait_for(event, counts, held=()):
        while time.monotonic() - start < 100:
            rows = dict(db.execute("SELECT project,stage FROM jobs"))
            if Counter(rows.values()) == counts and all((root / (p + ".start")).exists() for p in held):
                assert all(rows[p] == "claimed" and not (root / (p + ".end")).exists() for p in held)
                print(json.dumps(dict(simulated=True, event=event, elapsed_s=round(time.monotonic()-start, 3),
                                      counts=counts, active=Counter(roles[p] for p in held))), flush=True)
                return
            assert not (root / "session/cli.blocked").exists(), log.read_text()
            assert server is None or server.poll() is None, log.read_text()
            assert all(p.poll() in (None, 0) for p in offers.values()), rows
            time.sleep(.05)
        raise TimeoutError((event, rows, log.read_text()))

    subprocess.run([*WORKER, "status"], check=True, stdout=subprocess.DEVNULL, timeout=10, **options)
    db = stack.enter_context(closing(sqlite3.connect(
        (root / "session/jobs.sqlite").as_uri() + "?mode=ro", uri=True)))
    batch(pilot)
    wait_for("pilot_pending", dict(pending=1))
    release(pilot)
    server = subprocess.Popen([*cli, "--jobs", "20"], stdout=stack.enter_context(log.open("w")), **options)
    stack.callback(stop, server)
    stack.callback(release, names)
    wait_for("pilot_delivered", dict(delivered=1))
    batch(first)
    wait_for("mixed_full", dict(delivered=1, claimed=20), first)
    batch(second)
    wait_for("backlog", dict(delivered=1, claimed=20, pending=5), first)
    release(first[:5])
    wait_for("mixed_refilled", dict(delivered=6, claimed=20), first[5:] + second)
    release(first[5:] + second)
    wait_for("drained", dict(delivered=26))
    assert all(p.wait(timeout=5) == 0 for p in offers.values())
    # Wait for the consumer to see all deliveries before requesting shutdown.
    while time.monotonic() - start < 110:
        text = log.read_text()
        if text.count('"event": "cold_verified"') == 10 and text.count('"event": "delivered"') == 26:
            break
        assert server.poll() is None and not (root / "session/cli.blocked").exists(), log.read_text()
        time.sleep(.05)
    server.terminate()
    assert server.wait(timeout=12) == 0, log.read_text()
    events = [json.loads(line) for line in log.read_text().splitlines()]
    assert events[-1]["event"] == "stopped" and not events[-1]["failed"] and events[-1]["started"] == 26
    records = db.execute("SELECT ticket,agent,project,role,response,details FROM jobs").fetchall()
    expected = Counter((t, a) for t, a, *_ in records)
    assert len(expected) == len(set(a for _, a in expected)) == len(names)
    assert Counter(db.execute("SELECT ticket,agent FROM assignments")) == expected
    for kinds in ({"claimed", "cold_claimed"}, {"submitted"}, {"delivered"}):
        assert Counter((e["ticket"], e["agent"]) for e in events if e["event"] in kinds) == expected
    seats = db.execute("""SELECT s.ticket,s.reserved,s.confirmed,a.started,s.agent_id
                          FROM review_seats s JOIN assignments a USING(ticket,agent)
                          WHERE s.cancelled IS NULL AND s.reserved<=s.confirmed AND s.confirmed<=a.started""")
    cold = Counter(t for t, _, _, r, *_ in records if r != "verify")
    timings = {t: dict(reserved=r, confirmed=c, claimed=a, thread_id=i) for t, r, c, a, i in seats}
    assert Counter(timings.keys()) == cold == Counter(
        e["ticket"] for e in events if e["event"] == "cold_verified")
    assert db.execute("SELECT count(*) FROM review_seats").fetchone()[0] == len(cold) == 10
    intervals, starts, ends = [], {}, {}
    digests = {e["ticket"]: e["sha256"] for e in events if e["event"] == "delivered"}
    for ticket, agent, name, role, raw, details in records:
        assert role == roles[name] and outputs[name].read_bytes() == raw
        assert json.loads(raw) == dict(project_id=name, simulated=True)
        assert hashlib.sha256(raw).hexdigest() == digests[ticket]
        begin, pid, model = (root / (name + ".start")).read_text().split()
        assert model == models[role] == json.loads(details)["model"]
        effort = json.loads(details)["effort"]
        assert effort == ("xhigh" if role == "redteam2" else "high")
        starts[name] = int(begin)
        ends[name] = int((root / (name + ".end")).read_text())
        intervals.extend([(starts[name], 1), (ends[name], -1)])
        print(json.dumps(dict(simulated=True, ticket=ticket, role=role, project=name, agent=agent,
                              pid=int(pid), requested_model=model, effort=effort, digest=digests[ticket],
                              review_seat=timings.get(ticket),
                              start_ns=starts[name], response_ns=ends[name])))
    peak = active = 0
    for _, delta in sorted(intervals):
        active += delta
        peak = max(peak, active)
    assert peak == 20 and active == 0
    assert max(starts[p] for p in second) < min(ends[p] for p in first[5:])
    receipt = next((root / "session/cli-reviews").glob("*.json"))
    original = receipt.read_bytes()
    receipt.write_text(json.dumps(dict(json.loads(original), report_digest="0"*64)))
    bad = subprocess.run([*cli, "--audit"], capture_output=True, timeout=15, **options)
    assert bad.returncode != 0 and b"cold receipt verification failed" in bad.stderr, bad
    receipt.write_bytes(original)
    audit = json.loads(subprocess.check_output([*cli, "--audit"], timeout=15, **options))
    assert audit["event"] == "receipt_audit" and audit["verified"] == 10
    freed = min(ends[p] for p in first[:5])
    print(json.dumps(dict(simulated=True, peak=peak, delivered=Counter(roles.values()),
                          audit=audit, modified_receipt_rejected=True, duplicate_deliveries=0,
                          refill_s=sorted(round((starts[p]-freed)/1e9, 3) for p in second))))


if __name__ == "__main__":
    if not __debug__ or not sys.platform.startswith("linux"):
        raise SystemExit("Linux with assertions required")
    signal.signal(signal.SIGTERM, signal.default_int_handler)
    with tempfile.TemporaryDirectory(prefix="offline-mixed-") as folder, ExitStack() as cleanup:
        run(Path(folder).resolve(), cleanup)

"""A fresh, read-only Codex app-server thread for one scheduler-issued cold audit."""
import hashlib
import json
import os
from pathlib import Path
import queue
import subprocess
import sys
import threading
import time
import uuid

if __package__:
    from . import autopilot_process, session_worker as worker, review_seats as seats
else:
    import autopilot_process, session_worker as worker, review_seats as seats


def ensure(ok, why):
    if not ok:
        raise ValueError(why)


def register(root, cmd, name, ticket, model, thread=None):
    args = [sys.executable, "-B", "autoresearch/review_seats.py", cmd,
            "--agent", name, "--ticket", ticket]
    if cmd != "cancel":
        args.extend(["--model", model])
    if thread:
        args.extend(["--agent-id", thread])
    p = subprocess.run(args, cwd=root, capture_output=True, timeout=20)
    ensure(not p.returncode, "seat " + cmd + " refused")
    return worker.strict(p.stdout)


def identity(result, model, cwd):
    thread = result["thread"]
    tid = thread["id"]
    ensure(str(uuid.UUID(tid)) == tid and thread["ephemeral"] is True, "expected a fresh thread")
    ensure(result["model"] == model and result["modelProvider"] == "openai", "model mismatch")
    ensure(result["sandbox"]["type"] == "readOnly" and result["approvalPolicy"] == "never"
           and Path(result["cwd"]).resolve() == cwd, "wrong sandbox")
    return tid


class Server:
    def __init__(self, cwd, search):
        self.proc = subprocess.Popen(
            ["codex", "app-server", "-c", "features.multi_agent=false",
             "-c", "features.apps=false", "-c", "features.memories=false",
             "-c", 'web_search="live"' if search else 'web_search="disabled"'],
            cwd=cwd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
            start_new_session=True)
        self.inbox = queue.Queue()
        try:
            threading.Thread(target=self.read, daemon=True).start()
        except BaseException:
            autopilot_process.stop_process(self.proc)
            raise

    def read(self):
        try:
            for raw in self.proc.stdout:
                self.inbox.put(worker.strict(raw))
        except ValueError:
            # Malformed or ambiguous frames fail the whole exchange via EOF.
            return
        finally:
            self.inbox.put(None)

    def send(self, method, params, request=None):
        message = dict(method=method, params=params)
        if request:
            message["id"] = request
        self.proc.stdin.write(json.dumps(message).encode() + b"\n")
        self.proc.stdin.flush()

    def next(self, tick):
        while True:
            tick()
            try:
                msg = self.inbox.get(timeout=2)
            except queue.Empty:
                continue
            ensure(msg and "error" not in msg, "app server failure")
            method = msg.get("method", "")
            ensure("rerout" not in method.lower() and method != "error", "routing or service error")
            ensure(not (method and "id" in msg), "unexpected interactive request")
            return msg

    def result(self, request, tick):
        while True:
            msg = self.next(tick)
            if msg.get("id") == request:
                return msg["result"]

    def start(self, model, cwd, tick):
        self.send("initialize", {"clientInfo": {"name": "math_relay", "version": "1.0"}}, 1)
        self.result(1, tick)
        self.send("initialized", {})
        self.send("thread/start", dict(model=model, cwd=str(cwd), ephemeral=True,
                                       sandbox="read-only", approvalPolicy="never"), 2)
        result = self.result(2, tick)
        return identity(result, model, cwd), result["model"]

    def turn(self, tid, task, schema, effort, tick):
        tick()
        self.send("turn/start", dict(threadId=tid, effort=effort, outputSchema=schema,
                                    input=[dict(type="text", text=task)]), 3)
        started = self.result(3, tick)["turn"]
        ensure(started.get("error") is None and started.get("status") not in ("failed", "interrupted"),
               "turn start failed")
        turn = started["id"]
        answer = None
        while True:
            msg = self.next(tick)
            params = msg.get("params", {})
            if params.get("threadId") != tid:
                continue
            if msg.get("method") == "item/completed" and params.get("turnId") == turn:
                item = params["item"]
                if item["type"] == "agentMessage" and item.get("phase") == "final_answer":
                    ensure(answer is None, "multiple answers")
                    answer = item
            if msg.get("method") == "turn/completed":
                done = params["turn"]
                ensure(done["id"] == turn and done["status"] == "completed"
                       and done.get("error") is None and answer,
                       "incomplete review")
                check_ids((tid, turn, answer["id"]), set())
                return turn, answer["id"], answer["text"].encode()


def check_ids(values, seen):
    for value in values:
        ensure(isinstance(value, str) and value.strip() and value == value.strip()
               and value not in seen, "missing or reused platform identifier")
        seen.add(value)


def cold_inputs(cwd, root=None):
    """Check retained copies against local originals before starting the review."""
    publish = worker.session_publish
    files = publish.snapshot(cwd, ["."])
    ensure(any(files.values()), "cold input directory is empty")
    if root is not None:
        for name, digest in files.items():
            path = Path(name)
            # ar.py maps out-of-tree sources to external/<basename>.
            if digest is None or path.parts[0] == "external":
                continue
            original = root / path
            ensure(path.parts[0] != "session" and path.name not in ("redteam.json", "redteam_b.json")
                   and original.resolve() == original and original.is_file(), "cold input not isolated")
            with original.open("rb") as fp:
                ensure(hashlib.file_digest(fp, "sha256").hexdigest() == digest,
                       "cold input differs from original")
    return publish.fingerprint(files)


def candidates(db):
    for seat in seats.status(db):
        if seat["next_action"] == "reserve":
            job = db.execute("SELECT * FROM jobs WHERE ticket=?", (seat["ticket"],)).fetchone()
            if job and job["stage"] == "pending":
                yield dict(job)


def execute(root, job, call, submit, log, stop):
    meta = worker.strict(job["details"])
    ticket, role, model = job["ticket"], job["role"], meta["model"]
    name = "cli_review_" + uuid.uuid4().hex
    cwd = Path(meta["cwd"]).resolve()
    run = meta["review_run"]
    project = job["project"]
    ensure(project not in ("", ".", "..") and Path(project).name == project
           and meta["backend"] == "session-agent" and meta["search"] in ("0", "1")
           and Path(meta["prompt_file"]) == root/"session"/(ticket+".md")
           and cwd == Path(meta["cwd"]) and seats.MODELS[role] == model and meta["sandbox"] == "read-only"
           and cwd == root/"autoresearch/runs"/job["project"]/"cold_audit"/run
           and uuid.UUID(run).hex == run, "invalid cold offer")
    end = min(time.time()+90, job["deadline"])
    claimed = False
    server = None

    def tick():
        nonlocal end
        ensure(not stop.is_set() and not (root/"session/paused").exists()
               and time.time() < end - 10, "stopped or expired")
        if claimed and end < job["deadline"] and end-time.time() < 150:
            end = call(root, "renew", name, "--ticket", ticket)["lease_until"]

    tick()
    inputs = cold_inputs(cwd, root)
    ensure(meta.get("cold_fingerprint", inputs) == inputs, "cold input changed after offer")
    tick()
    register(root, "reserve", name, ticket, model)
    try:
        tick()
        server = Server(cwd, meta["search"] == "1")
        # A reservation is reusable only after both old processes have exited.
        if isinstance(server.proc.pid, int):
            owners = root / "session/cli-owners"
            owners.mkdir(exist_ok=True)
            processes = [(pid, worker.identity(pid)) for pid in (os.getpid(), server.proc.pid)]
            ensure(all(v for _, v in processes), "missing cold owner identity")
            with (owners / (name + ".json")).open("x") as f:
                json.dump(dict(ticket=ticket, agent=name, processes=processes), f)
        tid, actual = server.start(model, cwd, tick)
        tick()
        ensure(actual == model, "model mismatch")
        registration = register(root, "confirm", name, ticket, model, tid)
        ensure(registration["agent_id"] == tid and registration["agent"] == name
               and registration["ticket"] == ticket and registration["model"] == model
               and registration["run_id"] == run and registration["confirmed"]
               and registration["cancelled"] is None, "thread identity changed")
        tick()
        item = call(root, "claim", name)
        ensure(item["ticket"] == ticket, "dedicated claim failed")
        claimed = True
        end = min(item["lease_until"], item["deadline"])
        ensure(all(item[key] == meta[key] for key in
                   ("review_run", "model", "cwd", "sandbox", "prompt_file", "prompt_sha256",
                    "schema", "schema_sha256", "search", "effort", "backend"))
               and item["agent"] == name and item["project"] == project and item["role"] == role
               and item["deadline"] == job["deadline"] and item["stage"] == "claimed", "review inputs changed")
        log("cold_claimed", ticket=ticket, agent=name, thread_id=tid, role=role, model=actual)
        prompt = Path(item["prompt_file"]).read_bytes()
        schema = Path(item["schema"]).read_bytes()
        ensure(worker.digest(prompt) == item["prompt_sha256"] and
               worker.digest(schema) == item["schema_sha256"], "changed prompt or schema")
        rules = (Path(__file__).parent/"SESSION_POOL.md").read_text()
        text = ("Independent cold mathematical review. Use only files under the current "
                "isolated directory and public literature. Never access parent directories, "
                "other opinions, private data or the queue. No uploads, credentials, "
                "subagents, third-party contact or submission. Return a single JSON report. "
                "State unresolved gaps and access limits honestly.\n" +
                rules.split("## 科研边界")[1].split("无法诚实交付")[0] +
                rules.split("## 冷审结论一致性")[1].split("\n##")[0] + "\n" + prompt.decode())
        ensure(cold_inputs(cwd) == inputs, "cold input changed before review")
        tick()
        turn, reply, raw = server.turn(tid, text, worker.strict(schema), item["effort"], tick)
        tick()
    finally:
        try:
            if server:
                autopilot_process.stop_process(server.proc)
        finally:
            if not claimed:
                register(root, "cancel", name, ticket, model)
    ensure(cold_inputs(cwd) == inputs, "cold input changed during review")
    check_ids((tid, turn, reply), set())
    ensure(worker.strict(raw).get("project_id") == job["project"], "wrong project")
    record = dict(ticket=ticket, role=role, project=job["project"], run_id=run, agent=name,
                  agent_id=tid, model=actual, turn_id=turn, message_id=reply,
                  prompt_sha256=item["prompt_sha256"], report_digest=worker.digest(raw),
                  sandbox="read-only", ephemeral=True, effort=item["effort"],
                  cold_fingerprint=inputs)
    folder = root/"session/cli-reviews"
    folder.mkdir(exist_ok=True)
    local = folder / (name + ".json")
    with local.open("x") as fp:
        json.dump(record, fp, indent=2)
    with Path(item["response_file"]).open("xb") as fp:
        fp.write(raw)
    tick()
    submit(root, item, end, dict(ticket=ticket, agent=name, role=role, thread_id=tid,
                                 requested_model=model, model=actual, effort=item["effort"]))
    receipt = seats._delivery(root/"autoresearch", job["project"], role, run)
    ensure(worker.strict(local.read_bytes()) == record
           and all(receipt.get(k) == record[k] for k in RECEIPT_KEYS), "receipt mismatch")
    log("cold_verified", **record)


RECEIPT_KEYS = ("ticket", "role", "project", "run_id", "agent", "agent_id", "model",
                "report_digest", "prompt_sha256")


def audit(root, db):
    """Compare local thread receipts against delivered bytes, including superseded runs."""
    rows = db.execute("""SELECT ticket,project,agent,role,details FROM jobs
                         WHERE stage='delivered' AND agent GLOB 'cli_review_*'""")
    ids = set()
    count = 0
    for row in rows:
        meta = worker.strict(row["details"])
        agent = row["agent"]
        ensure(agent == "cli_review_" + uuid.UUID(agent.removeprefix("cli_review_")).hex,
               "invalid cold worker name")
        data = worker.strict((root/"session/cli-reviews"/(agent+".json")).read_bytes())
        receipt = seats._delivery(root/"autoresearch", row["project"], row["role"], meta["review_run"])
        if "cold_fingerprint" in meta:
            ensure(meta["cold_fingerprint"] == data.get("cold_fingerprint")
                   and meta["effort"] == data.get("effort"), "cold input or effort mismatch")
        ensure(data["ephemeral"] is True and data["sandbox"] == "read-only"
               and data["model"] == seats.MODELS[row["role"]]
               and receipt["ticket"] == row["ticket"] and receipt["agent"] == agent
               and receipt["role"] == row["role"] and receipt["project"] == row["project"]
               and receipt["run_id"] == meta["review_run"]
               and all(data[k] == receipt[k] for k in RECEIPT_KEYS),
               "cold receipt verification failed")
        check_ids((data["agent_id"], data["turn_id"], data["message_id"]), ids)
        count += 1
    return count

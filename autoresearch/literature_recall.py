"""Recall literature receipts with a proven reviewer conflict, under the cycle lock.

Read assignments only. The original evidence and report stay in place until a
new independent review is received. The scheduler alone reopens changed gates.
"""
import hashlib
import json
from pathlib import Path
import sqlite3
from contextlib import closing
import tempfile


def conflict(db, d, pid):
    source = d / "scout_candidate.json"
    report = d / "literature_review.json"
    if not source.is_file() or not report.is_file():
        return None
    if __package__:
        from . import session_worker
    else:
        import session_worker
    related = session_worker.review_conflicts(d.parents[2] / "session", pid, d)
    if not related:
        return None
    raw = report.read_bytes()
    job = db.execute("""
        SELECT ticket,agent FROM jobs WHERE project=? AND role='literature'
        AND stage='delivered' AND response=? ORDER BY rowid DESC LIMIT 1
    """, (pid, raw)).fetchone()
    if not job:
        return None
    hit = db.execute("SELECT ticket, role, project FROM assignments WHERE agent=? AND project IN ("
                     + ",".join("?" for _ in related) + ") ORDER BY rowid LIMIT 1",
                     (job[1], *related)).fetchone()
    if not hit:
        return None
    record = {"project": pid, "related_project":hit[2], "ticket":job[0], "agent":job[1],
              "related_ticket":hit[0], "related_role":hit[1],
              "sha256":hashlib.sha256(raw).hexdigest()}
    previous = json.loads(raw)
    if previous.get("verdict") == "PRIOR_FOUND":
        record["prior_source"] = previous["primary_source"]
        record["prior_location"] = previous["location"]
    return record


def archive(d):
    """Archive all versions of the outgoing report and receipt, including partial pairs."""
    files = {name:(d / name).read_bytes() for name in
             ("literature_review.json", "literature_receipt.json", "literature_recall.json",
              "literature_evidence.md") if (d / name).is_file()}
    if not files:
        return
    hashes = {n:hashlib.sha256(raw).hexdigest() for n,raw in files.items()}
    key = hashlib.sha256(json.dumps(hashes, sort_keys=True).encode()).hexdigest()
    target = d / "history" / "literature" / key
    target.parent.mkdir(exist_ok=True, parents=True)
    if not target.exists():
        with tempfile.TemporaryDirectory(dir=target.parent) as tmp:
            src = Path(tmp) / "snapshot"
            src.mkdir()
            for name,raw in files.items():
                (src / name).write_bytes(raw)
            src.rename(target)
    if any((target / name).read_bytes()!=raw for name,raw in files.items()):
        raise ValueError("literature archive mismatch")


def audit(engine, *, apply=False):
    ar = engine / "autoresearch"
    queue = engine / "session/jobs.sqlite"
    if not queue.is_file():
        return []
    records = []
    with closing(sqlite3.connect(queue.as_uri()+"?mode=ro",uri=True)) as db:
        if apply and db.execute("SELECT 1 FROM jobs WHERE stage IN ('pending','claimed','submitted')").fetchone():
            raise ValueError("cannot recall literature while jobs are in flight")
        for p in json.loads((ar / "registry.json").read_bytes())["projects"]:
            pid = p["id"]
            d = ar / "runs" / pid
            if p.get("parked_by_user") or p["stage"] not in {
                    "SCOUT","GATE1_MVP","GATE2_VERIFY","GATE3_CALIBRATE","GATE4_DRAFT",
                    "READY_FOR_AUTHOR","PARKED_BLOCKED"}:
                continue
            hit = conflict(db, d, pid)
            if not hit:
                continue
            records.append(hit)
            if not apply:
                continue
            marker = d / "literature_recall.json"
            if marker.exists() and json.loads(marker.read_bytes()) == hit:
                continue
            archive(d)
            with tempfile.NamedTemporaryFile(dir=d,delete=False) as tmp:
                tmp.write(json.dumps(hit,sort_keys=True).encode())
            Path(tmp.name).replace(marker)
    return records

import json
from pathlib import Path
import sys
import time

root = Path(__file__).resolve().parent
sys.path.insert(0, str(root / "tests"))
from test_refill import candidate, selection, decision

role, pid, schema, output, jobs_arg, failing_proof_id = sys.argv[1:]
jobs = int(jobs_arg)
p = Path(output)
trace = root / "backend.jsonl"


def event(status):
    with trace.open("a", encoding="utf-8") as fp:
        fp.write(
            json.dumps(
                {"event": status, "role": role, "pid": pid, "time": time.monotonic()}
            )
            + "\n"
        )


def rows():
    return [json.loads(line) for line in trace.read_text().splitlines()]


def emit(data):
    p.write_text(json.dumps(data), encoding="utf-8")


assert Path(schema).is_file(), schema
assert "# Task" in sys.stdin.read()
event("start")
deadline = time.monotonic() + 20
try:
    while sum(row["event"] == "start" for row in rows()) < jobs:
        if time.monotonic() > deadline:
            raise RuntimeError(f"did not reach the {jobs}-worker barrier")
        time.sleep(0.025)
    if role == "prove":
        time.sleep(2.5)
        if pid == failing_proof_id:
            emit({"project_id": pid, "status": "INVALID"})
        else:
            proof = p.parent / "PROOF_NOTE.md"
            proof.write_text("# Synthetic evidence\n\nZero plus one equals one.\n")
            emit(
                {
                    "project_id": pid,
                    "status": "PROVED",
                    "proof_note_path": str(proof.relative_to(root)),
                    "main_claims": ["Zero plus one equals one."],
                    "genuinely_new_idea": True,
                    "open_gaps": [],
                    "dependencies": [],
                    "suggested_checks": ["Evaluate 0 + 1."],
                }
            )
    elif role == "director":
        emit(
            decision(
                "WAIT_HUMAN",
                project_id="synthetic-blocked",
                human_note="A synthetic task requires human judgment.",
            )
        )
    elif role == "scout_high":
        key = pid.split("-")[1]
        reports = []
        if key == "prob":
            for letter in "abc":
                c = candidate("synthetic-working-" + letter)
                c.update(title="Synthetic moments fixture " + letter)
                c["source"].update(
                    doi_or_url="https://example.org/synthetic-moments-" + letter
                )
                reports.append(c)
        if (
            key == "optim"
            and sum(r["pid"] == pid and r["event"] == "start" for r in rows()) == 1
        ):
            p.write_text("{invalid json", encoding="utf-8")
        else:
            emit(
                {
                    "domain": key,
                    "searches_performed": ["fixture only"],
                    "candidates": reports,
                    "rejected": [],
                }
            )
    elif role == "triage":
        selections = []
        for letter in "abc":
            s = selection("synthetic-prob-" + letter)
            s.update(
                working_id="synthetic-working-" + letter,
                title="Synthetic moments fixture " + letter,
            )
            selections.append(s)
        emit(
            {
                "selected": selections,
                "rejected": [],
                "notes": "Test admission stops at WIP capacity.",
            }
        )
    else:
        raise AssertionError((role, pid))
finally:
    event("end")

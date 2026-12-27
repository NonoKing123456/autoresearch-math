"""Request time-scoped scouting from the running scheduler. Never start workers here."""
from datetime import datetime, timezone
import argparse
import fcntl
import json
from pathlib import Path
import sys
import tempfile
import uuid

import session_cycle


def scopes(year):
    return (f"published before {year-9}", f"published between {year-9} and {year-3} inclusive",
            f"published from {year-2} onward")


def groups(slots, vacancies, buckets):
    if not buckets:
        return 0
    return min(3, max(0, min(slots, vacancies)) // len(buckets))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--engine", type=Path, required=True)
    parser.add_argument("--preview", action="store_true")
    engine = parser.parse_args()
    root = engine.engine.resolve()
    sys.path.insert(0, str(root / "autoresearch"))
    import ar
    import autoscout
    import autopilot_process

    if ar.ROOT != root:
        raise RuntimeError("wrong registry")
    lock = root / "session/refill_capacity.lock"
    request = ar.AR / "refill_request.json"
    with lock.open("ab") as fd:
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        state = session_cycle.inspect(root)
        reg = ar.load_reg()
        buckets = autoscout.pick_buckets(reg, [])
        vacancies = autoscout.need_slots(reg)
        saved = session_cycle.read(ar.AR / "autopilot_state.json", {})
        free = 0
        if (state["cycle"] and state["scheduler"] and not state["code_drift"]
                and not (ar.AR / "autopilot_reload").exists() and not (root / "session/paused").exists()):
            limit = min(20, int(reg["max_jobs"]), int(saved.get("_job_limit", 0)))
            running = len(autopilot_process.external_busy(ar.AR, set()))
            free = max(0, limit - max(running, len(state["active"])))
        # Preview is advisory. Only Scheduler.launch can allocate a slot, and
        # the scheduler rechecks WIP before each round and on admission.
        refill = saved.get("_refill", {})
        pending = request.exists() or bool(refill.get("periods") or
                                           (refill.get("phase") and refill.get("source_period")))
        count = 0 if pending else groups(free, vacancies, buckets)
        queued = False
        if count and not engine.preview:
            payload = dict(id=uuid.uuid4().hex, periods=scopes(datetime.now(timezone.utc).year)[:count])
            with tempfile.NamedTemporaryFile(mode="w", dir=ar.AR, delete=False) as tmp:
                json.dump(payload, tmp)
            Path(tmp.name).replace(request)
            queued = True
        print(json.dumps(dict(open_slots=free, vacancies=vacancies, scout_count=count*len(buckets),
                              queued=queued, already_pending=pending, dispatcher="autopilot")), flush=True)


if __name__ == "__main__":
    main()

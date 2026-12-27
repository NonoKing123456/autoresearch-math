"""Independent checks for automatically parked G0 speed-test proofs."""
import fcntl
import json
import os

if __package__:
    from . import priority_review, speed_review, speed_validation, literature_review
else:
    import priority_review, speed_review, speed_validation, literature_review

paper_flow = None
if (speed_review.AR / "require_paper_flow").is_file():
    if __package__:
        from . import paper_flow as pipeline
    else:
        import paper_flow as pipeline
    paper_flow = pipeline

PROOF_PARK = "G0 speed-test proof: independent proof and priority review"
LEGACY_PARK = "G0 speed test claims a proof. Independently check novelty, depth and track before resuming."


def managed(p, history):
    if p.get("parked_by_user") or p.get("stage") != "PARKED_BLOCKED":
        return False
    if p.get("gates", {}).get("G0", "PENDING") != "PENDING":
        return False
    # A previous version recorded the reason only in history. The latest
    # stage change wins, even if an older automatic marker remains in blocker.
    if history.is_file():
        for line in reversed(history.read_bytes().splitlines()):
            try:
                item = json.loads(line)
            except ValueError:
                return False
            if item.get("project") != p["id"]:
                continue
            if item.get("event") == "director_disposition":
                return (item.get("stage") == "PARKED_BLOCKED" and
                        item.get("reason") in (PROOF_PARK, LEGACY_PARK))
            if item.get("event") == "set" and "stage" in item.get("changes", {}):
                return (item["changes"]["stage"].get("new") == "PARKED_BLOCKED" and
                        item.get("reason") in ("literature_review=WAIT", "literature_review=PRIOR_FOUND"))
            if item.get("event") in {"promote", "advance", "new"}:
                return False
    return False


def route(p, history):
    """No registry writes, no implicit reactivation and no credit for an unverified claim."""
    if not managed(p, history):
        return None
    folder = speed_review.AR / "runs" / p["id"]
    if not folder.is_dir():
        return None
    if not (folder / speed_review.REPORT).is_file() and not recalled(folder):
        return None
    fd = os.open(folder, os.O_RDONLY | os.O_DIRECTORY)
    try:
        try:
            fcntl.flock(fd, fcntl.LOCK_SH | fcntl.LOCK_NB)
        except BlockingIOError:
            return None
        return _next_check(p)
    finally:
        os.close(fd)


def recalled(folder):
    if any((folder / name).exists() for name in (literature_review.RECALL, literature_review.LEADS)):
        return True
    return (folder / "history/literature").is_dir() or bool(literature_review.leads(folder))


def _next_check(p):
    folder = speed_review.AR / "runs" / p["id"]
    if recalled(folder):
        status = literature_review.status(folder, p)
        if status == "PENDING":
            return "literature_review"
        if status != "RELEVANT":
            return None
    proof = speed_review.state(p)
    if proof == "PENDING":
        return "speed_review"
    if proof == "SUPPORTED":
        priority = priority_review.state(p)
        if priority == "PENDING":
            return "priority_review"
        if priority == priority_review.READY and speed_validation.state(p) == "PENDING":
            return "speed_validation"
        if priority == priority_review.READY and paper_flow and paper_flow.needs(p, "speed"):
            return "paper_flow"
    return None


def status():
    result = {}
    for pid, p in speed_review.registry().items():
        if p.get("stage") == "READY_FOR_AUTHOR":
            if __package__:
                from . import ar
            else:
                import ar
            result[pid] = dict(ready_current=not ar.lineage.stale(ar, p) and
                               all(ok for ok, _ in ar.requirements(p, "G4", build=False)))
        if managed(p, speed_review.AR / "history.jsonl"):
            folder = speed_review.AR / "runs" / pid
            if recalled(folder):
                state = literature_review.status(folder,p)
                if state != "RELEVANT":
                    result[pid] = dict(literature=state, proof="SKIP", priority="SKIP")
                    continue
            result[pid] = dict(proof=speed_review.state(p), priority=priority_review.state(p))
            if result[pid]["priority"] == priority_review.READY:
                result[pid].update(speed_validation.status(p))
                if paper_flow and paper_flow.enabled() and result[pid]["validation"] == "VALIDATED":
                    result[pid].update(paper_flow.status(p))
    return result


if __name__ == "__main__":
    print(json.dumps(status()))

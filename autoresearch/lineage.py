"""Bind mathematical evidence to the inputs actually reviewed, independently of mtimes."""
from __future__ import annotations

import hashlib
import json
import re

if __package__:
    from . import review_seats
else:
    import review_seats


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest() if path.is_file() else None


def fingerprint(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True).encode()).hexdigest()


def tree(root):
    return {p.relative_to(root).as_posix(): digest(p) for p in sorted(root.rglob("*"))
            if p.is_file() and "__pycache__" not in p.parts and p.suffix != ".pyc"}


def proof(ar, p):
    d = ar.rundir(p["id"])
    doc = ar.proof_doc(p)
    return fingerprint([ar.rel(doc) if doc else None, digest(doc) if doc else None,
                        tree(d / "prove_work")])


def verification(ar, p):
    return fingerprint(tree(ar.rundir(p["id"]) / "verify"))


def cold_certificates(ar, p):
    """List only standalone code, never source-folder reports or internal notes."""
    source = ar.source_dir(p)
    if not source or not source.is_dir():
        return []
    return sorted(path for path in source.iterdir() if path.is_file()
                  and not path.is_symlink() and not path.name.startswith(".")
                  and path.suffix in {".py", ".sage", ".g", ".m", ".jl", ".cpp",
                                      ".c", ".h", ".hpp", ".rs"})


def baseline(ar, p, gate, *, include_review=True):
    """Inputs whose change invalidates this gate and every later gate."""
    d = ar.rundir(p["id"])
    if gate == "G0":
        values = [p.get("track", "standard"), p.get("title_short"), p.get("title"), p.get("source_path"),
                  p.get("closest_sources", []),
                  digest(d / "precedent_report.json"), digest(d / "scout_candidate.json"),
                  digest(d / "G0_DIRECTOR_NOTE.md")]
        if p.get("paper_parent"):
            values.extend([p["paper_parent"], p.get("paper_record"), tree(d / "paper_source"),
                           digest(d / "precedent_query.txt")])
        # Preserve the historical digest when no continuation exists. The speed-test
        # report must stay last because inputs() omits it for speedtest and prove.
        continuation = digest(d / "CONTINUATION.md")
        if continuation is not None:
            values.extend([continuation, digest(d / "precedent_query.txt"), digest(d / "followup_query.txt")])
        if include_review and ar.literature_review.enabled(d):
            values.extend([ar.literature_review.snapshot(d, p), digest(d / "literature_review.json"),
                           digest(d / "literature_receipt.json")])
        return [*values, digest(d / "speedtest_report.json")]
    if gate == "G1":
        return [proof(ar, p), digest(d / "prove_report.json"), digest(d / "weight_check.json")]
    if gate == "G2":
        return [verification(ar, p), [p.get("last_runs", {}).get(role) for role in
                ("verify", "redteam", "redteam2")], *[digest(d / name) for name in
                ("verify.json", "redteam.json", "redteam_b.json", "attest_G2A.json")]]
    if gate == "G3":
        return [p.get("ai_policy"), p.get("target_venue"), *[digest(d / name) for name in
                ("scope_check.json", "calibration.json", "referee_report.json")],
                {x.name: digest(x) for x in sorted(d.glob("bench_*")) if x.is_file()}]
    raise ValueError(gate)


def seal(ar, p, gate):
    data = baseline(ar, p, gate)
    if gate in {"G1", "G3"}:
        runs = p.get("last_runs") or {}
        data.append({key: runs.get(key) for key in required_roles(ar, p, gate)})
    return fingerprint(data)


def stale(ar, p):
    seals = p.get("evidence_versions", {})
    for gate in ar.GATES[:-1]:
        if not ar.is_pass(p.get("gates", {}).get(gate)):
            break
        # Legacy seals lack run IDs. Accept those only when every current
        # required report, input and run record independently validates.
        if (seals.get(gate) != fingerprint(baseline(ar, p, gate))
                and (gate not in {"G1", "G3"} or seals.get(gate) != seal(ar, p, gate))):
            return gate
        if gate in {"G1", "G3"} and not all(ok for _, ok in run_status(ar, p, gate)):
            return gate
        if (gate == "G3" and ar.is_high(p)
                and ar.scope_conflict(ar.read_json(ar.rundir(p["id"]) / "scope_check.json"))):
            return gate
        if gate == "G3" and ar.policy_review.enabled(ar) and not ar.policy_review.current(ar, p):
            return gate
        if gate == "G2" and ar.needs_second_review(p) and not (ar.rundir(p["id"]) / "redteam_b.json").is_file():
            return gate
        # A historical seal cannot vouch for a missing supervisor receipt.
        if gate == "G2":
            if any(not ok for role, ok in run_status(ar, p, gate) if role in review_seats.MODELS):
                return gate
    return None


def invalidate(ar, p, gate):
    for g in ar.GATES[ar.GATES.index(gate):]:
        p.setdefault("gates", {})[g] = "PENDING"
        p.get("evidence_versions", {}).pop(g, None)
    p["stage"] = ar.GATE_STAGE[gate]


def inputs(ar, p, role, *, include_cold_files=True):
    """Take a snapshot before launching a worker. Do not include its own outputs."""
    d = ar.rundir(p["id"])
    if role in {"prove", "speedtest"}:
        # Literature decisions gate eligibility. They do not change a completed
        # speed test's original mathematical inputs, but do bind the subsequent proof.
        return fingerprint(baseline(ar, p, "G0", include_review=role != "speedtest")[:-1])
    data = [baseline(ar, p, "G0"), proof(ar, p), digest(d / "prove_report.json")]
    if role in {"redteam", "redteam2", "scope", "calibrate", "referee"}:
        data.extend([verification(ar, p), digest(d / "verify.json")])
    if include_cold_files and role in review_seats.MODELS:
        extras = {ar.rel(src): digest(src) for src in cold_certificates(ar, p)}
        md = d / "precedent_report.md"
        if md.is_file():
            extras[ar.rel(md)] = digest(md)
        if extras:
            data.append(extras)
    if role in {"calibrate", "referee"}:
        data.extend([digest(d / "scope_check.json"), digest(d / "redteam.json"),
                     digest(d / "redteam_b.json"),
                     {x.name: digest(x) for x in sorted(d.glob("bench_*")) if x.is_file()}])
    if role == "referee":
        data.append(digest(d / "calibration.json"))
    return fingerprint(data)


def _current_inputs(ar, p, role, record):
    value = record.get("inputs")
    current = value == inputs(ar, p, role)
    if (role not in review_seats.MODELS
            or not re.fullmatch(r"[0-9a-f]{32}", record["run_id"])):
        return current
    # Before the cold-input manifest was introduced, only the retained
    # per-run copy can establish which Markdown the reviewer received.
    d = ar.rundir(p["id"])
    md = d / "precedent_report.md"
    if not md.is_relative_to(ar.ROOT):
        return current
    archived = d / "cold_audit" / record["run_id"] / md.relative_to(ar.ROOT)
    if current:
        return md.is_file() or not archived.is_file()
    return bool(md.is_file() and not cold_certificates(ar, p)
                and value == inputs(ar, p, role, include_cold_files=False)
                and digest(archived) == digest(md))


def required_roles(ar, p, gate):
    dual = gate == "G2" and ar.needs_second_review(p)
    roles = {"G0": ["speedtest"] if ar.is_high(p) else [],
             "G1": ["prove", "weigh"] if ar.is_high(p) else ["prove"],
             "G2": ["verify", "redteam"] + (["redteam2"] if dual else []),
             "G3": ["scope", "calibrate"] + (["referee"] if ar.is_high(p) else [])}
    return roles[gate]


def run_status(ar, p, gate):
    d = ar.rundir(p["id"])
    records = p.get("last_runs") or {}
    for role in required_roles(ar, p, gate):
        record = records.get(role)
        if not isinstance(record, dict) or record.get("failed"):
            yield role, False
            continue
        name = ar.ROLES[role]["out"]
        ok = bool(isinstance(record.get("run_id"), str) and record["run_id"].strip() and record.get("report_digest")
                  and record["report_digest"] == digest(d / name)
                  and _current_inputs(ar, p, role, record))
        if role == "prove":
            ok = ok and record.get("proof") == proof(ar, p)
        if role == "verify":
            ok = ok and record.get("verification") == verification(ar, p)
        if role in review_seats.MODELS and review_seats.enabled(ar.AR):
            ok = ok and review_seats.valid(ar.AR, p["id"], role, record)
            if role == "redteam2":
                ok = ok and review_seats.independent(records.get("redteam", {}), record)
        yield role, ok


def check_runs(ar, p, gate):
    records = p.get("last_runs", {})
    req = [(ok, f"{ar.ROLES[role]['out']}: report and inputs match recorded run (re-run {role} if stale)")
           for role, ok in run_status(ar, p, gate)]
    if gate == "G2" and p.get("verification_disputed"):
        req.append((False, "verify.json: independent rerun needed after failed manual verification"))
    if gate == "G2" and ar.needs_second_review(p):
        a, b = (records.get(k, {}) for k in ("redteam", "redteam2"))
        ok = all(a.get(k) and b.get(k) and a[k] != b[k] for k in ("model", "run_id"))
        req.append((ok, "redteam2 needs a distinct run and requested model"))
    return req

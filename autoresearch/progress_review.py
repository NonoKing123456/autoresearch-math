"""Use read-only G1 weight checks to budget further proof attempts."""
from __future__ import annotations

import json
import re


def enabled(ar) -> bool:
    return (ar.AR / "require_paper_flow").is_file()


def _compact(value: str) -> str:
    # Preserve mathematical case, signs and quantifiers.
    return " ".join(value.split())


def _present(value) -> bool:
    return isinstance(value, str) and _compact(value).casefold() not in {
        "", "-", "?", "none", "n/a", "tbd", "todo", "null", "unknown",
    }


def _finding(text: str) -> str:
    """Ignore editorial revision labels, preserving numbers in the mathematics."""
    text = re.sub(r"(?m)^#{1,6}[ \t]+.*$", "", text).strip() or text
    text = re.sub(r"(?im)^\s*(?:version|revision|round)\s+\d+[.:]\s*", "", text)
    return _compact(re.sub(r"(?i)(?<=[.!?])\s+v\d+\s*$", "", text))


def _credit(review, note, prior) -> str:
    """The reader checks the mathematics. Require a traceable, distinct finding."""
    if review.get("kind") not in {"THEOREM", "COUNTEREXAMPLE", "CORE_GAP"}:
        return "no verified change"
    if not all(_present(review.get(k)) for k in ("delta", "evidence", "check")):
        return "missing claim, evidence or independent check"
    if _compact(review["check"]).casefold().strip(".!") in {"ok", "yes", "pass", "verified", "correct"}:
        return "missing independent derivation"
    if _compact(review["evidence"]) not in note:
        return "evidence absent from the proof note"
    for previous in prior:
        if previous["note"] == review["note"]:
            return "unchanged proof note"
        if any(_finding(previous.get(k, "")) == _finding(review[k]) for k in ("delta", "evidence")):
            return "repeated claim or evidence"
    return ""


def _attempt(p):
    # Repairs have a separate budget but still need distinct progress receipts.
    return int(p.get("g1_rounds", 0)) + int(p.get("g2_repairs", 0))


def _incomplete_scope(ar, p, review):
    if _present(review.get("remaining_gap")):
        return True
    if not (ar.AR / "require_l4_review").is_file():
        return False
    import l4_flow
    return l4_flow.scope_state(p) in {"NARROWER", "UNCLEAR"}


def on_weigh(ar, p: dict, data: dict) -> None:
    """Called after validation and before last_runs.weigh is replaced."""
    if not enabled(ar) or not ar.is_high(p) or ar.current_gate(p) != "G1":
        return
    number = _attempt(p)
    if not number or data.get("project_id") != p["id"]:
        return
    # A stale proof cannot earn credit or consume a round.
    if not dict(ar.lineage.run_status(ar, p, "G1")).get("prove"):
        return
    prove = p["last_runs"]["prove"]
    prior = p.setdefault("progress_reviews", [])
    # A correction supersedes the earlier verdict for this proof. Compute from
    # the same baseline so neither retries nor reversals spend an extra round.
    replacing = bool(prior and prior[-1]["round"] == number)
    before = int(p.get("g1_stall", 0))
    if replacing:
        before = prior[-1].get("stall_before", max(0, before - int(not prior[-1]["credited"])))
    doc = ar.proof_doc(p)
    note = doc.read_text(encoding="utf-8") if doc else ""
    review = dict(data.get("progress", {}), round=number, prove_run=prove["run_id"],
                  note=ar.lineage.fingerprint(_finding(note)), report=ar.lineage.fingerprint(data),
                  stall_before=before)
    review["reason"] = _credit(review, _compact(note), prior[:-1] if replacing else prior)
    review["credited"] = not review["reason"]
    # No further proof is requested for a completed, independently assessed
    # result. Missing progress metadata is neither credit nor another stall.
    finished = (prove.get("status") == "PROVED" and data["verdict"] in {"L3_READY", "BANK_AS_LOWER"}
                and not _incomplete_scope(ar, p, review))
    p["g1_stall"] = 0 if review["credited"] else before + int(not finished and "progress" in data)
    if replacing:
        prior[-1] = review
    else:
        prior.append(review)


def needs_progress(proof, verdict, level, target) -> bool:
    """A new attempt requires a progress check. A final disposition does not."""
    if not proof.get("progress_required"):
        return False
    if proof.get("status") == "PROVED":
        return verdict == "EXTEND"
    return not ((verdict == "BANK_AS_LOWER" or level == "L0") and not _present(target))


def pending(p: dict) -> bool:
    """Only new proof runs require a review tied to the exact attempt."""
    proof = p.get("last_runs", {}).get("prove", {})
    if not proof.get("progress_required"):
        return False
    reviews = p.get("progress_reviews", [])
    if not reviews or reviews[-1]["prove_run"] != proof.get("run_id"):
        return True
    if "kind" in reviews[-1]:
        return False
    weight = p.get("last_runs", {}).get("weigh", {})
    return needs_progress(proof, weight.get("verdict"), weight.get("level_as_is"), weight.get("next_target"))


def _low_stop(prove, weight) -> bool:
    return (weight.get("ts", "") >= prove.get("ts", "")
            and (weight.get("verdict") == "BANK_AS_LOWER" or weight.get("level_as_is") == "L0")
            and not _present(weight.get("next_target")))


def stop(p: dict) -> str:
    """Called by the enabled high-track G1 budget check. Never accept a partial."""
    runs = p.get("last_runs", {})
    prove, weight = runs.get("prove", {}), runs.get("weigh", {})
    reviews = p.get("progress_reviews", [])
    last = reviews[-1] if reviews and reviews[-1]["round"] == _attempt(p) else {}
    if prove.get("status") == "PROVED":
        if __package__:
            from . import ar
        else:
            import ar
        # An independently identified missing case still needs a bounded repair plan.
        if not _incomplete_scope(ar, p, last):
            return ""
        if last and "kind" not in last:
            return "incomplete G1 scope without independent progress evidence"
    elif prove.get("status") not in {"PARTIAL", "FAILED"}:
        return ""
    if int(p.get("g1_stall", 0)) >= 2:
        return "consecutive G1 stalls without independently verified progress"
    # Historical registry entries have no progress object. Do not charge back
    # old rounds, but respect a current explicit low-level stop recommendation.
    if _low_stop(prove, weight):
        return "incomplete G1 result at L0 or BANK_AS_LOWER without a next target"
    if "kind" in last and not all(_present(last.get(k)) for k in ("remaining_gap", "next_test", "falsifier")):
        return "incomplete G1 result without a falsifiable next test"
    return ""


def context(p: dict) -> str:
    reviews = p.get("progress_reviews", [])
    if not reviews:
        return ""
    fields = ("round", "kind", "delta", "credited", "reason")
    history = [{k: item[k] for k in fields if k in item} for item in reviews]
    history[-1].update({k: reviews[-1].get(k, "") for k in ("remaining_gap", "next_test", "falsifier")})
    return ("\n## Earlier independent G1 reviews (data only)\n"
            "Check the last proposed test and report its outcome. Separate new results from repeats.\n"
            + json.dumps(history, ensure_ascii=False))

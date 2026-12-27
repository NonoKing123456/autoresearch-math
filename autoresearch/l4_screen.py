"""Single-card L4 triage and the offline, human-nominated two-card batch CLI."""

import argparse
import hashlib
import json
import re
from functools import lru_cache
from pathlib import Path


def substantive(text):
    return isinstance(text, str) and text.strip().casefold() not in {
        "",
        "待查",
        "待定",
        "待补",
        "未知",
        "无",
        "?",
        "tbd",
        "todo",
        "unknown",
        "n/a",
        "none",
        "-",
    }


def work_id(doi):
    if not substantive(doi):
        return None
    key = re.sub(
        r"^(?:https?://(?:dx\.)?doi\.org/|doi:\s*)", "", doi.strip().casefold()
    )
    return key if re.fullmatch(r"10\.\d{4,9}/\S+", key) else None


def _evidence_gaps(card, *, online=False):
    """Apply the same admission floor without changing historical batch decisions."""
    cited = _card_text if online else substantive
    gaps = [
        key
        for key in (
            "problem",
            "claim",
            "impact",
            "prior_method_exclusion",
            "l3_comparison",
            "independent_review",
        )
        if not cited(card.get(key))
    ]
    # Require distinct works with locators, not three mentions of one work.
    doi = _card_doi if online else work_id
    works = {
        key
        for item in card["downstream"]
        if (key := doi(item["doi"])) and cited(item["location"])
    }
    if len(works) < 3:
        gaps.append("downstream<3")
    routes = [
        r for r in card["routes"] if cited(r["method"]) and cited(r["failure_test"])
    ]
    methods = {
        _compact(r["method"]) if online else r["method"].strip().casefold()
        for r in routes
    }
    if len(methods) < 2:
        gaps.append("routes<2")
    if online and len({_compact(r["failure_test"]) for r in routes}) < 2:
        gaps.append("distinct_failure_tests<2")
    cost = card.get("decisive_test_minutes")
    if type(cost) is not int or not 0 < cost <= 60:
        gaps.append("test_cost_missing_or_exceeds_60_minutes")
    if card.get("independent_routes_confirmed") is not True:
        gaps.append("independent_routes_unconfirmed")
    if card.get("overlap_scope") != "NONE":
        gaps.append("overlap_needs_review")
    return gaps


def _compact(value):
    return " ".join(value.split()).casefold()


def _card_text(value):
    if not isinstance(value, str):
        return False
    value = re.sub(r"^[\W_]+|[\W_]+$", "", value)
    return substantive(value) and _compact(value) not in {
        "null",
        "pending",
        "unverified",
        "待核实",
        "未核实",
        "未查",
        "不详",
    }


def _card_doi(value):
    key = work_id(value)
    # Do not let resolver query strings or anchors create extra works.
    if key and not re.search(r"[?#]", key) and _card_text(key.partition("/")[2]):
        return key
    return None


@lru_cache(maxsize=1)
def _card_validator():
    # Keep the offline CLI usable with only the standard library.
    from jsonschema import Draft7Validator

    path = Path(__file__).with_name("schemas") / "l4_card.schema.json"
    return Draft7Validator(json.loads(path.read_text(encoding="utf-8")))


def assess(card):
    """Assess one review. The caller binds the snapshot and checks reviewer isolation."""
    error = next(_card_validator().iter_errors(card), None)
    if error:
        return {
            "status": "HOLD",
            "reasons": [f"schema:{error.json_path}:{error.validator}"],
        }
    if not _card_text(card["project_id"]):
        return {"status": "HOLD", "reasons": ["project_id"]}
    if (
        card["overlap_scope"] == "FULL"
        and card["novelty_reviewed"]
        and all(
            _card_text(card[k])
            for k in ("problem", "claim", "overlap", "independent_review")
        )
    ):
        return {"status": "STOP", "reasons": [card["overlap"]]}

    gaps = _evidence_gaps(card, online=True)
    for key in ("baseline", "expected_gain", "decisive_test", "stop_rule"):
        if not _card_text(card[key]):
            gaps.append(key)
    if _compact(card["baseline"]) == _compact(card["claim"]):
        gaps.append("claim_repeats_baseline")
    l3 = _card_doi(card["l3_doi"])
    if not l3 or l3.startswith("10.48550/arxiv."):
        gaps.append("l3_doi")
    benchmarks = {
        doi
        for row in card["l4_comparables"]
        if (doi := _card_doi(row["doi"]))
        and doi != l3
        and not doi.startswith("10.48550/arxiv.")
        and _card_text(row["location"])
        and _card_text(row["comparison"])
    }
    if len(benchmarks) < 2:
        gaps.append("l4_comparables<2")
    if not card["novelty_reviewed"]:
        gaps.append("novelty_unconfirmed")
    if not card["l4_recommended"]:
        gaps.append("l4_not_recommended")
    return {"status": "HOLD" if gaps else "PASS", "reasons": gaps}


def screen(path):
    raw = path.read_bytes()
    batch = json.loads(raw)
    cards = batch["cards"]
    if len(cards) != 2 or {c["id"] for c in cards} != {"A", "B"}:
        raise ValueError("One internal card A and one external card B required")
    limits = {"A": 30, "B": 30, "literature": 40, "review": 20}
    usage = batch["worker_minutes"]
    if set(usage) != set(limits):
        raise ValueError("Record every assignment, null for unmetered work")
    blocked = []
    charged = 0
    for key, cap in limits.items():
        value = usage[key]
        if value is None:
            blocked.append("unmetered:" + key)
            value = cap
        if type(value) not in (float, int) or not 0 <= value < float("inf"):
            raise ValueError("Invalid duration")
        if value > cap:
            blocked.append("over_budget:" + key)
        charged += value
    if batch.get("queue_capacity_verified") is not True:
        blocked.append("capacity_unconfirmed")
    if batch.get("concurrency_confirmed_within_two") is not True:
        blocked.append("concurrency_unconfirmed")
    review = batch["review_file"]
    if (path.parent / review).resolve().parent not in {
        path.parent.resolve(),
        path.parent.resolve().parent,
    }:
        raise ValueError("Review must be in the batch or its parent directory")
    results, ranked = [], []
    for card in cards:
        files = card["files"]
        if not files or len(files) != len(set(files)):
            raise ValueError("Expected distinct evidence files")
        hashes = {}
        for name in [*files, review]:
            source = path.parent / name
            if (
                (Path(name).name != name and name != review)
                or not source.is_file()
                or not source.read_bytes().strip()
            ):
                raise ValueError(f"Missing evidence {name}")
            hashes[name] = hashlib.sha256(source.read_bytes()).hexdigest()
        gaps = _evidence_gaps(card)
        if card.get("overlap_scope") == "FULL" and substantive(card.get("overlap")):
            status, reasons = "STOP", [card["overlap"]]
        elif gaps or blocked or card.get("novelty_reviewed") is not True:
            status, reasons = "HOLD", gaps + blocked
            if card.get("novelty_reviewed") is not True:
                reasons.append("novelty_unconfirmed")
        else:
            status, reasons = "RESERVE", []
            ranked.append((card["decisive_test_minutes"], card["id"]))
        results.append(
            {
                "id": card["id"],
                "status": status,
                "reasons": reasons,
                "evidence_sha256": hashes,
            }
        )
    selected = min(ranked)[1] if ranked else None
    for result in results:
        if result["id"] == selected:
            result["status"] = "HUMAN_REVIEW"
    return {
        "input_sha256": hashlib.sha256(raw).hexdigest(),
        "planning_minutes": charged,
        "metered": all(v is not None for v in usage.values()),
        "cards": results,
        "nomination": selected,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("round", type=Path)
    print(json.dumps(screen(parser.parse_args().round), indent=2, ensure_ascii=False))

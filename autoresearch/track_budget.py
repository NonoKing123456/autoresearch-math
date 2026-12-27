"""Pure concurrency policy for the three research levels."""

from collections.abc import Iterable, Mapping

_WEIGHTS = {"L3": 8, "L4": 9, "L5": 3}


def quotas(n: int) -> dict[str, int]:
    """Use largest remainders, favoring the smaller track on exact ties."""
    if n < 0:
        raise ValueError("capacity must be nonnegative")
    total = sum(_WEIGHTS.values())
    slots = {level: n * weight // total for level, weight in _WEIGHTS.items()}
    order = sorted(_WEIGHTS, key=lambda k: (-(n * _WEIGHTS[k] % total), _WEIGHTS[k]))
    for level in order[:n - sum(slots.values())]:
        slots[level] += 1
    return slots


def choose(n: int, occupied: Mapping[str, int], available: Iterable[str]) -> str | None:
    """Fill a deficit first. Borrow spare slots in proportion to runnable weights."""
    if sum(occupied.values()) >= n:
        return None
    targets = quotas(n)

    def priority(level):
        count = occupied.get(level, 0)
        weight = _WEIGHTS[level]
        return count >= targets[level], count / weight, -weight

    return min(_WEIGHTS.keys() & available, key=priority, default=None)


def classify(scout: dict, decision: dict | None = None) -> str:
    """Apply the latest screening decision to the original scout level."""
    level = scout.get("expected_level")
    status = (decision or {}).get("status")
    if status in ("HOLD", "STOP"):
        return "L3"
    if level == "L5" and status == "PASS" and (decision or {}).get("l5_confirmed") is not True:
        return "L4"
    if level == "L3" and status == "PASS":
        return "L4"
    return level if level in ("L4", "L5") else "L3"

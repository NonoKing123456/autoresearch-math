"""Approved session and portfolio CLI routes. Changing policy requires a drained deploy."""

FLAGSHIP = "gpt-6.3-astra"
REVIEWS = {"redteam": "gpt-6.2-astra", "redteam2": FLAGSHIP}

# Old *queue positions* only. Never accepted for a ticket, claim or signed receipt.
RETIRED_WAITS = {"redteam": frozenset({"gpt-5.5"})}


def requested(role):
    return REVIEWS.get(role, FLAGSHIP)


def wait_route(project):
    """Resolve a recognized G2 wait without mutating its original timestamp or authority."""
    wait = project.get("review_wait")
    if project.get("stage") != "GATE2_VERIFY" or not isinstance(wait, dict):
        return None
    role, old = wait.get("role"), wait.get("model")
    if not isinstance(role, str) or role not in REVIEWS or not isinstance(old, str):
        return None
    if old == REVIEWS[role]:
        return wait
    if old in RETIRED_WAITS.get(role, ()):
        return dict(wait, model=REVIEWS[role], previous_model=old)
    return None


def check_model(role, model):
    """Reject retired models and misplaced Astra overrides, including CLI overrides."""
    name = model.strip().lower()
    if (name.startswith("gpt-5.5") or "astra" in name) and name != requested(role):
        raise ValueError(f"Disallowed model for {role}: {model}. Expected {requested(role)}")
    return model


if not REVIEWS["redteam"] or not FLAGSHIP or REVIEWS["redteam"] == REVIEWS["redteam2"]:
    raise ValueError("Cold reviews require two distinct model IDs")

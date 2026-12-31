"""Independent integer-count audit of three finite identities used in the proof.

Run with ordinary Python 3. No random seed, downloaded data or packages needed.
"""

from collections import Counter
from functools import cache
from itertools import product


ORIGIN = (0, 0, 0)
STEPS = ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))


def add(x, y):
    return tuple(a + b for a, b in zip(x, y))


def minus(x, y):
    return tuple(a - b for a, b in zip(x, y))


def trajectories(length):
    for word in product(STEPS, repeat=length):
        path = [ORIGIN]
        for step in word:
            path.append(add(path[-1], step))
        yield path


@cache
def avoiding(start, forbidden, remaining):
    """Count surviving words, testing times 0 through remaining inclusively."""
    if start in forbidden:
        return 0
    if remaining == 0:
        return 1
    return sum(avoiding(add(start, d), forbidden, remaining - 1) for d in STEPS)


def joint_hits(length, first, second):
    return (6**length - avoiding(ORIGIN, first, length)
            - avoiding(ORIGIN, second, length)
            + avoiding(ORIGIN, first | second, length))


def sausages(path, targets):
    return tuple(frozenset(minus(x, u) for x in path for u in target)
                 for target in targets)


def check_signed_losses():
    # A translated singleton tests translation, the other targets have unequal shapes.
    targets = ((ORIGIN,), ((1, 0, 0),), (ORIGIN, (1, 0, 0)),
               ((1, 0, 0), (0, -1, 0), (0, 0, 1)))
    weights = (2, -3, 5, -4)
    horizon = 3
    path_laws = [Counter(sausages(p, targets) for p in trajectories(n))
                 for n in range(horizon + 1)]

    # For each ordered pair of targets, compute both-hit counts from killed
    # walks on their union. Work on its full reachable translation support.
    all_sites = {x for p in trajectories(horizon) for x in p}
    translations = [[frozenset(add(z, u) for u in target)
                     for z in {minus(x, u) for x in all_sites for u in target}]
                    for target in targets]
    predicted = Counter()
    for a, family in enumerate(translations):
        for b, other in enumerate(translations):
            for first in family:
                # Union targets change on each row. Discard old avoidance states.
                avoiding.cache_clear()
                for second in other:
                    counts = [joint_hits(n, first, second) for n in range(horizon + 1)]
                    for m, l in product(range(horizon + 1), repeat=2):
                        predicted[m, l] += weights[a] * weights[b] * counts[m] * counts[l]

    for m, l in product(range(horizon + 1), repeat=2):
        observed = 0
        for first, count1 in path_laws[m].items():
            for second, count2 in path_laws[l].items():
                loss = sum(w * len(x & y) for w, x, y in zip(weights, first, second))
                observed += count1 * count2 * loss**2
        assert observed == predicted[m, l], (m, l, observed, predicted[m, l])
    avoiding.cache_clear()
    return (horizon + 1)**2


def positive_time_avoidance(start, target, length):
    if length == 0:
        return 1
    return sum(avoiding(add(start, d), target, length - 1) for d in STEPS)


def check_last_exit_covariance():
    # A finite terminal time changes the two marginal means. Using both exact
    # means makes a sign, endpoint or forbidden-target error detectable.
    cases = 0
    for n in range(1, 7):
        total = 6**n
        origin_count = positive_time_avoidance(ORIGIN, frozenset([ORIGIN]), n)
        direct = Counter()
        for path in trajectories(n):
            if ORIGIN not in path[1:]:
                direct.update(k for k in range(1, n + 1) if path[k] not in path[k + 1:])
        for k in range(1, n + 1):
            endpoints = Counter(p[-1] for p in trajectories(k) if ORIGIN not in p[1:])
            tail = n - k
            last_count = 6**k * positive_time_avoidance(ORIGIN, frozenset([ORIGIN]), tail)
            via_pair = 0
            via_single = 0
            for x, count in endpoints.items():
                via_pair += count * positive_time_avoidance(x, frozenset([ORIGIN, x]), tail)
                via_single += count * positive_time_avoidance(x, frozenset([ORIGIN]), tail)
            assert via_single == origin_count, (n, k)
            assert direct[k] == via_pair, (n, k)
            # Direct centered product, from the four possible indicator outcomes.
            both = direct[k]
            counts = (total - origin_count - last_count + both, last_count - both,
                      origin_count - both, both)
            centered = sum(number * (i * total - origin_count) * (j * total - last_count)
                           for (i, j), number in zip(product((0, 1), repeat=2), counts))
            assert centered == total * (total * via_pair - via_single * last_count), (n, k)
            cases += 1
    return cases


def check_other_cubes():
    cube = set(product(range(-4, 5), repeat=3))
    root = (-4, 0, 0)
    holes = ({ORIGIN, (1, 0, 0)}, {ORIGIN, (2, 1, 0)})
    all_holes = holes[0] | holes[1]
    # Enumerates every translation of another cube that can cover a hole.
    offsets = {minus(h, site) for h in all_holes for site in cube}
    tours = [cube - missing for missing in holes]
    for offset in offsets:
        at_risk = {h for h in all_holes if minus(h, offset) in cube}
        for tour in tours:
            for h in at_risk:
                witnesses = [add(h, d) for d in STEPS
                             if minus(add(h, d), offset) in tour]
                assert any(x in cube and x != root for x in witnesses), (offset, h)
    return len(offsets)


if __name__ == "__main__":
    print(f"Passed {check_signed_losses()} exact signed merge second moments, "
          f"{check_last_exit_covariance()} terminal-time covariance cases and "
          f"{check_other_cubes()} covering cube translations for both tours.")

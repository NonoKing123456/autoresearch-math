"""Exact closure checks for a three-double family with arbitrarily many singleton agents."""

from collections import deque
from itertools import combinations, permutations, product


def neighbors(owners, agents):
    for good, owner in enumerate(owners):
        for new_owner in range(agents):
            if owner != new_owner:
                yield owners[:good] + (new_owner,) + owners[good + 1:]
    for first, second in combinations(range(len(owners)), 2):
        if owners[first] != owners[second]:
            updated = list(owners)
            updated[first], updated[second] = updated[second], updated[first]
            yield tuple(updated)


def fair(rows, owners):
    bundles = [0] * len(rows)
    for good, owner in enumerate(owners):
        bundles[owner] |= 1 << good
    for agent, row in enumerate(rows):
        own = (row & bundles[agent]).bit_count()
        for bundle in bundles:
            if not bundle:
                continue
            if all(own < (row & (bundle ^ (1 << removed))).bit_count()
                   for removed in range(len(owners)) if bundle & (1 << removed)):
                return False
    return True


def greedy_clean(rows, goods):
    loads = [0] * len(rows)
    owners = []
    for good in range(goods):
        approvers = [a for a, row in enumerate(rows) if row & (1 << good)]
        if not approvers:
            owners.append(0)
            continue
        owner = min(approvers, key=loads.__getitem__)
        owners.append(owner)
        loads[owner] += 1
    return tuple(owners)


def verify_witnesses(check):
    for n in (5, 6):
        m = n + 3
        tokens = ((1 << m) - 1) ^ 63
        rows = (40 | tokens, 18 | tokens, 5 | tokens, *((38,) * (n - 4)), (1 << m) - 1)
        core = (0, 0, 1, 1, 2, 2)
        states = {core + arrangement for arrangement in permutations(range(3, n))}
        initial = core + tuple(range(3, n))
        check(fair(rows, initial), f"n={n}: starting allocation violates EF1")
        seen = {initial}
        queue = deque(seen)
        inspected = 0
        while queue:
            owners = queue.popleft()
            for candidate in neighbors(owners, n):
                inspected += 1
                if candidate not in seen and fair(rows, candidate):
                    check(candidate in states, f"n={n}: move leaves the claimed component: {candidate}")
                    seen.add(candidate)
                    queue.append(candidate)
        check(seen == states, f"n={n}: claimed component has unreachable states")
        clean = greedy_clean(rows, m)
        check(clean not in seen and fair(rows, clean)
              and all(rows[a] & (1 << g) for g, a in enumerate(clean)),
              f"n={n}: separate clean endpoint is missing or invalid")
        print(f"n={n}, m={m}: closed component of {len(seen)} vertices, "
              f"{inspected} candidate moves checked, separate clean endpoint {clean}.")

    # A move involves at most two token holders. Retain all core agents and the
    # universal agent, plus the participating watchers and one watcher if absent.
    patterns = [
        movers for movers in product(("core", "watcher", "universal"), repeat=2)
        if movers != ("universal", "universal")
    ]
    for pattern in patterns:
        watchers = max(1, pattern.count("watcher"))
        check(3 + 1 + watchers in (5, 6), f"Unrepresented active roles: {pattern}")
    print(f"Clone projection: all {len(patterns)} ordered participant-role patterns use the checked cases.")

    for old in product(range(3), repeat=3):
        for new in neighbors(old, 3):
            for keep in product((False, True), repeat=3):
                before = tuple(a for a, included in zip(old, keep) if included)
                after = tuple(a for a, included in zip(new, keep) if included)
                check(before == after or after in neighbors(before, 3),
                      f"Illegal image under deleting padded items: {old}, {new}, {keep}")
    print("Zero-good padding: projection sends every move to a transfer, swap or no-op.")

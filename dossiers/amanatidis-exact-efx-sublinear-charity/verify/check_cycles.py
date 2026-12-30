"""Combinatorial stress test for Section 3, independent of valuation examples."""

from itertools import product, permutations
from random import Random

# O = ordinary, N = two goods with nontrivial tree, F as in the proof,
# H = three goods with nontrivial tree or at least four goods.
units = dict(O=0, N=1, F=1, H=2)
events = set()


def maximum_matching(roots, labels, pairs):
    # Simple augmenting paths. Return a root-to-label map.
    owner = {}

    def augment(r, seen):
        for g in sorted(labels - seen):
            if not pairs[r, g]:
                continue
            seen.add(g)
            if g not in owner or augment(owner[g], seen):
                owner[g] = r
                return True
        return False

    for r in sorted(roots):
        augment(r, set())
    return {r: g for g, r in owner.items()}


def valid_cycle(cycle, kinds):
    # Each edge is (tail, head, label, is_pair), in forward directed order.
    assert len({e[0] for e in cycle}) == len(cycle)
    needed = []
    for j, (p, t, g, pair) in enumerate(cycle):
        incoming = cycle[j-1]
        assert incoming[1] == p
        if pair and kinds[p] == 'O':
            events.add("ordinary")
            continue
        if pair and kinds[p] == 'F' and not incoming[3] and incoming[2] == g:
            events.add("shared")
            continue
        needed.append(g)
    return len(set(needed)) == len(needed)


def run_path(kinds, k, tails, pairs):
    B = sum(units[x] for x in kinds)
    start = next((r for r, x in enumerate(kinds) if x in 'NH'), None)
    assert k > B or (k == B and start is not None)
    if k > B:
        start = 0
    U = set(range(k))
    R = {r for r, x in enumerate(kinds) if x == 'F'} - {start}
    vertices, path = [start], []
    forced = reuse = None
    while True:
        assert len(U) > len(R)
        if reuse is not None:
            g = reuse
            reuse = None
            assert g not in U and not pairs[vertices[0], g]
        else:
            optimum = maximum_matching(R, U, pairs)
            if forced is None:
                matching = optimum
                g = min(U-set(matching.values()))
            else:
                g, matching = forced
                forced = None
                assert len(matching) == len(optimum)
                assert g in U and g not in matching.values()
                assert pairs[vertices[0], g]
                events.add("prescribed")
        t = vertices[0]
        p, pair = tails[t, g], pairs[t, g]
        edge = (p, t, g, pair)
        if p in vertices:
            j = vertices.index(p)
            if j < len(path):
                events.add("truncated")
            assert valid_cycle([edge] + path[:j], kinds)
            return
        path.insert(0, edge)
        vertices.insert(0, p)
        R.discard(p)
        if not pair or kinds[p] != 'O':
            U.discard(g)
        if pair and kinds[p] == 'F':
            if pairs[p, g]:
                h = matching.pop(p)
                forced = (h, matching)
            else:
                reuse = g


def equality_case(kinds, k, tails, pairs):
    # In the boundary case search for a distinct-label cycle first.
    n = len(kinds)
    assert n == k+1 and kinds.count('O') == 1
    for start in range(n):
        for order in permutations(range(k)):
            visited = {start}
            t = start
            for g in order:
                t = tails[t, g]
                if t in visited:
                    return
                visited.add(t)
    events.add("permutation")
    assert all(tails[r, g] == tails[r, 0] for r in range(n) for g in range(k))
    # Independently try every labeling of the common directed cycle.
    for labels in product(range(k), repeat=n):
        t, cycle = 0, []
        for g in labels:
            p = tails[t, g]
            cycle.insert(0, (p, t, g, pairs[t, g]))
            t = p
        if valid_cycle(cycle, kinds):
            return
    raise AssertionError((kinds, k, tails, pairs))


def small():
    count = 0
    for n in (2, 3):
        for k in range(1, n):
            keys = list(product(range(n), range(k)))
            for kinds in product("ONFH", repeat=n):
                B = sum(units[x] for x in kinds)
                tight = k == B and not set(kinds).intersection("NH")
                if k < B or (tight and n != k+1):
                    continue
                check = equality_case if tight else run_path
                options = [[(p, b) for p in range(n) if p != t
                            for b in ([True, False] if kinds[t] in "FH" else [True])]
                           for t, g in keys]
                for choices in product(*options):
                    tails = {key: c[0] for key, c in zip(keys, choices)}
                    pairs = {key: c[1] for key, c in zip(keys, choices)}
                    check(kinds, k, tails, pairs)
                    count += 1
    return count


if __name__ == '__main__':
    print("Exhaustive graphs through three roots:", small())
    rng = Random(23)
    for _ in range(5000):
        n = rng.randrange(4, 17)
        kinds = rng.choices("ONFH", weights=[5, 1, 4, 1], k=n)
        B = sum(units[x] for x in kinds)
        k = B + (0 if set(kinds).intersection("NH") and rng.randrange(2) else 1)
        keys = list(product(range(n), range(k)))
        tails = {(r, g): (r+rng.randrange(1, n)) % n for r, g in keys}
        pairs = {(r, g): kinds[r] in "ON" or bool(rng.randrange(2)) for r, g in keys}
        run_path(kinds, k, tails, pairs)
    assert events == {"ordinary", "shared", "prescribed", "truncated", "permutation"}
    print("5000 seeded graphs passed, cases exercised:", sorted(events))

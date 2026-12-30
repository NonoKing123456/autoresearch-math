"""Independent cold audit. Run with python verify/audit_a_check.py."""

from functools import cache
from itertools import combinations, product
from math import comb, isqrt
from random import Random


def target(n):
    return n * n // 2 - 2 * n


def endpoint_paths(adj):
    """For nonadjacent endpoints, join their exclusive neighborhoods by an edge."""
    for a, d in combinations(range(len(adj)), 2):
        if d in adj[a]:
            continue
        right = adj[d] - adj[a]
        for b in adj[a] - adj[d]:
            for c in adj[b] & right:
                yield a, b, c, d


def circular_maximum(n):
    """Each byte accumulates a separate graph's count, one per boundary subset."""
    assert comb(n, 4) < 256
    boundary = [(i, i + 1) for i in range(n - 1)] + [(0, n - 1)]
    diagonals = [e for e in combinations(range(n), 2) if e not in boundary]
    bit = {e: 1 << i for i, e in enumerate(diagonals)}
    choices = 1 << n
    lanes = int.from_bytes(bytes([1]) * choices, "little")
    present = {e: int.from_bytes(bytes((s >> i) & 1 for s in range(choices)), "little")
               for i, e in enumerate(boundary)}
    tables = []
    for four in combinations(range(n), 4):
        pairs = list(combinations(four, 2))
        local = sum(bit.get(e, 0) for e in pairs)
        indicators = {}
        for triple in combinations(pairs, 3):
            degrees = [sum(v in e for e in triple) for v in four]
            if sorted(degrees) != [1, 1, 2, 2]:
                continue
            pattern = sum(bit.get(e, 0) for e in triple)
            valid = lanes
            for e in pairs:
                if e in present:
                    valid &= present[e] if e in triple else lanes ^ present[e]
            indicators[pattern] = indicators.get(pattern, 0) | valid
        tables.append((local, indicators))

    conflicts = [sum(bit[c, d] for c, d in diagonals if a < c < b < d or c < a < d < b)
                 for a, b in diagonals]

    def compatible_subsets(available, selected=0):
        yield selected
        while available:
            edge = available & -available
            available ^= edge
            yield from compatible_subsets(available & ~conflicts[edge.bit_length() - 1],
                                          selected | edge)

    best = count = 0
    for selected in compatible_subsets((1 << len(diagonals)) - 1):
        totals = sum(table.get(selected & local, 0) for local, table in tables)
        best = max(best, max(totals.to_bytes(choices, "little")))
        count += choices
    return count, best


def connect(adj, v, w):
    adj[v].add(w)
    adj[w].add(v)


def gap_graph(word):
    adj = [set() for _ in range(len(word) + 2)]
    for i in range(1, len(adj)):
        connect(adj, 0, i)
    for i, letter in enumerate(word, start=1):
        if letter & 1:
            connect(adj, i, i + 1)
        if letter & 2:
            v = len(adj)
            adj.append(set())
            connect(adj, i, v)
            connect(adj, i + 1, v)
    return adj


@cache
def correction(word):
    if not word:
        return 0
    b = sum(g >= 2 for g in word)
    return sum(1 for _ in endpoint_paths(gap_graph(word))) - 2 * b * (len(word) - 1)


def check_gaps(limit):
    # Subtract both proper end truncations to isolate contributions spanning
    # an entire interval. Paths missing the hub use at most three consecutive
    # gaps. In the baseline count through the hub, a disallowed choice beyond
    # the two incident spokes needs a direct edge in the neighboring gap.
    weight = {}
    for length in range(1, 4):
        for w in product(range(4), repeat=length):
            weight[w] = correction(w) - correction(w[:-1]) - correction(w[1:]) + correction(w[1:-1])
    best = {((), 0): 0}
    for length in range(1, limit + 1):
        following = {}
        for (tail, b), value in best.items():
            for g in range(4):
                last = tail + (g,)
                key = (last[-2:], b + (g >= 2))
                score = value + sum(weight[last[i:]] for i in range(len(last)))
                if key not in following or following[key] < score:
                    following[key] = score
        best = following
        if length >= 2:
            for (_, b), score in best.items():
                assert score + 2 * b * (length - 1) <= target(length + 2 + b), (length, b)
    # Cross-check locality directly on longer words, independently of pruning.
    rng = Random(260411525)
    for length in range(2, 31):
        extremizers = [(2,) * length, (2,) * (length - 1) + (0,)]
        for word in extremizers + [tuple(rng.randrange(4) for _ in range(length))]:
            score = sum(weight[word[i:j]] for i in range(length)
                        for j in range(i + 1, min(length, i + 3) + 1))
            assert score == correction(word), word
            if word in extremizers:
                n = length + 2 + word.count(2)
                assert correction(word) + 2 * word.count(2) * (length - 1) == target(n)
    print(f"Gap inequality checked for every word with 2 through {limit} gaps.")


def random_outerplanar(n, rng):
    edges = {(0, n - 1)}
    intervals = [(0, n - 1)]
    while intervals:
        i, j = intervals.pop()
        if j - i < 2:
            continue
        k = rng.choice((i + 1, j - 1, rng.randrange(i + 1, j)))
        edges.update(((i, k), (k, j)))
        intervals.extend(((i, k), (k, j)))
    adj = [set() for _ in range(n)]
    density = rng.choice((0.3, 0.7, 0.95, 1))
    for i, j in sorted(edges):
        if rng.random() < density:
            connect(adj, i, j)
    return adj


def check_deletion(adj, paths, u):
    d = len(adj[u])
    if d < 3:
        return
    defects = {v for v in range(len(adj)) if v != u and v not in adj[u]
               and len(adj[u] & adj[v]) < 2}
    t = len(defects)
    kept = internal = endpoint = both = second = first = 0
    for path in paths:
        if defects.isdisjoint(path):
            kept += 1
        elif u in path[1:3]:
            internal += 1
        elif u in path:
            endpoint += 1
        elif not defects.isdisjoint(path[:2]) and not defects.isdisjoint(path[2:]):
            both += 1
        elif not defects.isdisjoint(path[1:3]):
            second += 1
        else:
            first += 1
    assert kept <= target(len(adj) - t)
    assert internal <= d * t and endpoint <= 16 * t
    assert both <= comb(4 * t, 2) and second <= 48 * t and first <= 32 * t
    assert len(paths) - kept <= t * (d + 8 * t + 96)


def check_high_vertices(adj, paths):
    n = len(adj)
    cutoff = isqrt(n)
    high = sorted((v for v in range(n) if len(adj[v]) > cutoff),
                  key=lambda v: -len(adj[v]))
    if not high:
        assert len(paths) <= 12 * cutoff * n
        return
    hubs = set(high)
    owner = {v: next((h for h in high if v in adj[h]), None)
             for v in range(n) if v not in hubs}
    remaining = sum(h is None for h in owner.values())
    volume = sum(len(adj[h]) for h in high)
    weighted_overlap = sum(len(adj[h]) for v, assigned in owner.items()
                           for h in adj[v] & hubs if h != assigned)
    assert volume <= n - remaining + 8 * len(high) and weighted_overlap <= 6 * volume
    misplaced = ordinary = exceptional = 0
    seen = {v: {owner[z] for z in adj[v] if z in owner and owner[z] is not None}
            for v, h in owner.items() if h is None}
    for a, b, c, d in paths:
        if (b in hubs) == (c in hubs):
            continue
        if c in hubs:
            a, b, c, d = d, c, b, a
        if owner[c] != b:
            misplaced += 1
        elif d in seen and len(seen[d]) == 1:
            ordinary += 1
        else:
            exceptional += 1
    assert misplaced <= weighted_overlap * cutoff
    assert ordinary <= 2 * len(adj[high[0]]) * remaining
    assert exceptional <= 10 * (len(high) - 1) * volume


def check_instances():
    rng = Random(113205)
    for case in range(600):
        adj = random_outerplanar(8 + case % 33, rng)
        paths = list(endpoint_paths(adj))
        check_high_vertices(adj, paths)
        for u in range(len(adj)):
            check_deletion(adj, paths, u)
    print("Checked the mixed-middle-edge and defect bounds on 600 seeded graphs.")


def check_threshold():
    for denominator in (100_000, 100_001, 10**9):
        n0 = (300 * denominator) ** 2
        for n in range(n0, n0 + 4):
            assert 2 * denominator * target(n) >= (denominator - 2) * n * n
            for t in (1, 2, n // 125 - 1, n // 125):
                assert target(n) - target(n - t) > t * (3 * n // 5 + 8 * t + 96)
    print("Checked threshold arithmetic with both parities of n and t.")


if __name__ == "__main__":
    for n in range(4, 11):
        count, value = circular_maximum(n)
        # Little Schroeder numbers count the compatible diagonal systems.
        assert count == (1 << n) * (3, 11, 45, 197, 903, 4279, 20793)[n - 4]
        if n <= 9:
            assert value == (1, 5, 7, 11, 16, 22)[n - 4]
        print(f"n={n}: {count:,} circular graphs, maximum {value}, F(n)={target(n)}", flush=True)
    check_gaps(64)
    check_instances()
    check_threshold()

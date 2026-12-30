"""Finite checks for Sections 4 and 5 of PROOF_NOTE.md, using integer arithmetic."""

from collections import Counter
from itertools import accumulate, product
from math import prod


def matchings(stubs):
    """Generate each perfect matching of distinct half-edges once."""
    if not stubs:
        yield ()
        return
    for i in range(1, len(stubs)):
        for rest in matchings(stubs[1:i] + stubs[i + 1:]):
            yield ((stubs[0], stubs[i]),) + rest


def check_pairings():
    total = prefixes = 0
    loops = parallel = 0
    for deg in product(range(4), repeat=4):
        size = sum(deg)
        if not deg[0] or size % 2:
            continue
        stubs = tuple((v, i) for v, d in enumerate(deg) for i in range(d))
        visits, hits = Counter(), Counter()
        for matching in matchings(stubs):
            total += 1
            mates = dict(matching)
            mates.update((v, u) for u, v in matching)
            seen = (0,)
            active = {s for s in stubs if s[0] == 0}
            used_edges = set()
            while True:
                visits[seen] += 1
                if not active:
                    break
                # Choice uses only the discovered labels and their remaining stubs.
                u = max(active) if len(seen) % 2 else min(active)
                v = mates[u]
                edge = tuple(sorted((u[0], v[0])))
                if v[0] in seen:
                    hits[seen] += 1
                    loops += int(u[0] == v[0])
                    parallel += int(edge in used_edges)
                    break
                used_edges.add(edge)
                active.remove(u)
                active.update(s for s in stubs if s[0] == v[0] and s != v)
                seen += (v[0],)
        count = prod(range(1, size, 2))
        assert visits[(0,)] == count
        for path, number in visits.items():
            prefixes += 1
            j = len(path)
            denom = prod(size - 2 * s + 1 for s in range(1, j))
            assert number * denom == count * prod(deg[v] for v in path[1:])
            old = sum(deg[v] for v in path) - 2 * (j - 1)
            if old:
                assert hits[path] * (size - 2 * j + 1) == number * (old - 1)
                for v in range(len(deg)):
                    if v not in path:
                        assert visits[path + (v,)] * (size - 2 * j + 1) == number * deg[v]
            else:
                assert hits[path] == 0
    assert loops and parallel
    print(f"Pairings {total}, prefixes {prefixes}, loops {loops}, parallel edges {parallel}")


def check_truncation():
    cases = 0
    for length in range(1, 8):
        for degrees in product((1, 2, 4), repeat=length):
            partial = list(accumulate(degrees))
            for k in range(1, partial[-1] + 3):
                assert sum(x for x in partial if x < k) <= min(partial[-1], k) ** 2
                cases += 1
    print(f"Truncation cases {cases}")


def check_spheres():
    # Each state records distances from the center of the previous and current
    # vertices of a nonbacktracking walk. On a tree these walks enumerate a sphere.
    cases = 0
    for b in range(2, 7):
        for radius in range(8):
            states = Counter({(None, radius): 1})
            for j in range(11):
                assert sum(states.values()) == (1 if j == 0 else (b + 1) * b ** (j - 1))
                scaled = 0
                new = Counter()
                for (prev, d), count in states.items():
                    # Multiply w(x)/w(y) by b^(j/2) to avoid square roots.
                    exponent = j + radius - d
                    assert exponent >= 0 and exponent % 2 == 0
                    scaled += count * b ** (exponent // 2)
                    toward = int(d > 0) - int(prev == d - 1)
                    away = b + int(d == 0) - int(prev == d + 1)
                    if toward:
                        new[d, d - 1] += toward * count
                    if away:
                        new[d, d + 1] += away * count
                assert b * scaled <= (b + 1) * (j + 1) * b ** j
                cases += 1
                states = new
    print(f"Sphere cases {cases}")


if __name__ == "__main__":
    check_pairings()
    check_truncation()
    check_spheres()

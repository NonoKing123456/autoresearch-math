"""Exhaustive small tests for the proof note. Uses only Python's standard library."""
from itertools import combinations, permutations, product


def check_construction(a, b, c):
    n = a + b + c + 6
    x, z, y, t, d1, d2 = range(6)
    graph = [set() for _ in range(n)]

    def edge(u, v):
        graph[u].add(v)
        graph[v].add(u)

    edge(x, t)
    offset = 6
    for left, right, count in [(x, z, a), (z, y, b), (y, t, c)]:
        for u in range(offset, offset + count):
            edge(left, u)
            edge(u, right)
        if left != z:
            edge(d1, offset)
            edge(d2, offset + count - 1)
        offset += count
    for d in (d1, d2):
        edge(d, x)
        edge(d, t)

    # Enumerate induced paths with least vertex fixed, closing only at step 7.
    def extend(path):
        start = path[0]
        if len(path) == 7:
            return int(path[1] < path[-1])
        total = 0
        for v in graph[path[-1]]:
            if v < start or v in path:
                continue
            earlier = graph[v].intersection(path[:-1])
            if earlier == ({start} if len(path) == 6 else set()):
                total += extend(path + (v,))
        return total

    observed = sum(extend((i,)) for i in range(n))
    expected = b * ((a + 2) * (c + 2) - 8)
    assert observed >= expected, (a, b, c, observed, expected)
    return observed - expected


def check_colored():
    # Every red/blue/absent assignment on five vertices, including nonplanar ones.
    edges = list(combinations(range(5), 2))
    index = {e: i for i, e in enumerate(edges)}

    def bit(u, v):
        return 1 << index[tuple(sorted((u, v)))]

    paths = []
    for a, b, c, d in permutations(range(5), 4):
        if a < d:
            paths.append((bit(a, b) | bit(b, c) | bit(c, d),
                          bit(a, d), bit(a, c) | bit(b, d)))
    covered = 0
    for state in product(range(3), repeat=len(edges)):
        blue = sum(1 << i for i, s in enumerate(state) if s == 1)
        red = sum(1 << i for i, s in enumerate(state) if s == 2)
        triples = [p for p, r, f in paths
                   if blue & p == p and red & r and not red & f]
        if not triples:
            continue
        assert 27 * len(triples) <= blue.bit_count() ** 3
        pairs = [1 << i | 1 << j for i, j in combinations(range(10), 2)
                 if state[i] == state[j] == 1]
        if all(any(t & pair == pair for t in triples) for pair in pairs):
            assert triples == [blue]
            covered += 1
    return covered


if __name__ == "__main__":
    differences = [check_construction(*abc) for abc in product(range(2, 9), repeat=3)]
    print("Bundle sizes 2 through 8:", len(differences), "instances,",
          "extra cycles beyond the bound:", min(differences), "to", max(differences))
    print("All 59049 colorings checked. Nonempty pair-covered systems:", check_colored())

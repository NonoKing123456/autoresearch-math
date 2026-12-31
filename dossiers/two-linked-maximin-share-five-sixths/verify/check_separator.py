"""Check both separating-triple branches and all their path choices."""
from collections import Counter
from itertools import combinations, permutations

from audit_a_check import Graph, bits
from test_paths import representatives


def components(g, mask):
    while mask:
        piece = g.reach(mask & -mask, mask)
        yield piece
        mask ^= piece


def interiors(g, start, end, allowed):
    """Enumerate vertex sets of interiors of simple paths."""
    def extend(v, used):
        if g.adj[v] & end:
            yield used
        for u in bits(g.adj[v] & allowed & ~used):
            yield from extend(u, used | u)
    return set(extend(start, 0))


def forced_light(g, path, singleton, light):
    return light & ~g.reach(singleton, g.full ^ path)


def verify(g, a, b, c, h, stats):
    light = g.full ^ (a | b | c)
    parts = list(components(g, g.full ^ (h | b | c)))
    if len(parts) != 2:
        stats["connected" if len(parts) == 1 else "at least three"] += 1
        return
    A, B = sorted(parts, key=lambda m: not (m & a))
    assert A & a and B and not B & a
    for part in A, B:
        assert g.neighbors[part] & b and g.neighbors[part] & c
    options = [d for d in components(g, A ^ a)
               if g.neighbors[d] & b and g.neighbors[d] & c]
    if options:
        stats["partition"] += 1
        for d in options:
            r = (A ^ d) | h
            assert g.connected[r] and g.neighbors[r] & c
            assert g.neighbors[r] & d and g.neighbors[r] & B
            for region in d, B:
                choices = interiors(g, b, c, region)
                assert choices
                for path in choices:
                    assert forced_light(g, path | b | c, a, light) == path
            choices = interiors(g, a, c, r ^ a)
            assert choices
            for path in choices:
                assert not forced_light(g, path | a | c, b, light) & ~r
        return

    stats["flow"] += 1
    assert not interiors(g, b, c, A ^ a)
    choices = interiors(g, b, c, B)
    assert all(any(not p & y for p in choices) for y in bits(B))
    disjoint = [(p, q) for p, q in combinations(choices, 2) if not p & q]
    assert disjoint
    other = interiors(g, a, c, A ^ a)
    assert other
    for p, q in disjoint:
        for path in p, q:
            assert forced_light(g, path | b | c, a, light) == path
        for path in other:
            assert not forced_light(g, path | a | c, b, light) & ~A
            stats["flow path triples"] += 1


def main():
    stats = Counter()
    for n in range(4, 8):
        for rows in representatives(n, 3):
            if max(row.bit_count() for row in rows) != n - 1:
                continue
            g = Graph(n, [(i, j) for i, j in combinations(range(n), 2)
                          if rows[i] & (1 << j)])
            if not g.linked():
                continue
            for a, b, c, h in permutations(g.vertices, 4):
                if g.adj[b] & c or g.adj[h] != g.full ^ h:
                    continue
                verify(g, a, b, c, h, stats)
    assert stats["partition"] and stats["flow"]
    print(dict(stats))


if __name__ == "__main__":
    main()

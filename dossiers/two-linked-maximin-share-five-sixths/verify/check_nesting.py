"""Verify the nested-path argument of Theorem 3 by enumeration."""
from collections import Counter
from itertools import combinations, permutations
from audit_a_check import Graph, bits
from check_separator import interiors
from test_paths import representatives


def check(g, a, b, c, k, stats):
    assert g.k_connected(k) and not g.configuration(a, b, c)
    h = g.full ^ b ^ c
    assert len(g.vertices) >= (k - 2)**2 + 4
    choices = interiors(g, b, c, h ^ a)
    # A path has a chord precisely when its interior contains a smaller
    # interior of some other path with the same endpoints.
    induced = [p for p in choices if not any(q != p and q & p == q for q in choices)]
    dist = {a: 0}
    seen = a
    depth = 0
    while seen != h:
        layer = g.neighbors[seen] & h & ~seen
        assert layer
        depth += 1
        dist.update({x: depth for x in bits(layer)})
        seen |= layer
    found = False
    for family in combinations(induced, k - 1):
        if any(p & q for p, q in combinations(family, 2)):
            continue
        found = True
        stats[k] += 1
        ordered = sorted((min(dist[v] for v in bits(p)), p) for p in family)
        for i, (d, u) in enumerate(ordered, 1):
            assert d >= i
            for e, v in ordered[i:]:
                assert d < e and u.bit_count() >= k - 2
                assert not g.reach(a, h ^ u) & v
    assert found


def main():
    stats = Counter()
    for n in range(4, 8):
        for rows in representatives(n, 3):
            g = Graph(n, [(i, j) for i, j in combinations(range(n), 2)
                          if rows[i] & (1 << j)])
            if not g.k_connected(3):
                continue
            for a, b, c in permutations(g.vertices, 3):
                if not g.adj[b] & c and not g.configuration(a, b, c):
                    assert not g.k_connected(4)
                    check(g, a, b, c, 3, stats)
    # A four-connected example at the order threshold with three nested
    # interiors. This tests the structural obstruction only.
    g = Graph(8, [(0, 2), (0, 3), (0, 5), (0, 7), (1, 2), (1, 4), (1, 6),
                  (1, 7), (2, 3), (2, 4), (3, 4), (3, 5), (4, 6), (3, 6),
                  (5, 6), (5, 7), (6, 7)])
    assert not g.linked()
    check(g, 4, 1, 2, 4, stats)
    print("Induced path families checked by connectivity", dict(stats))


if __name__ == "__main__":
    main()

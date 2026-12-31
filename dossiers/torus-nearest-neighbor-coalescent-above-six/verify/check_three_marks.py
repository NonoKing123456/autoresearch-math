"""Exact finite checks of the unnormalized derivative behind (67).

Use rate one per closed edge. This removes a common degree divisor.
The observables have different, signed local tests at their two endpoints.
"""
from functools import lru_cache


def check(n, steps):
    sites = frozenset(range(n))
    edges = sorted({tuple(sorted((i, (i + step) % n)))
                    for i in sites for step in steps})
    m = len(edges)
    bits = {edge: 1 << i for i, edge in enumerate(edges)}

    def bit(i, j):
        return bits[tuple(sorted((i % n, j % n)))]

    def partition(mask, allowed):
        groups = {i: frozenset([i]) for i in allowed}
        for k, (i, j) in enumerate(edges):
            if mask & (1 << k) and i in allowed and j in allowed:
                merged = groups[i] | groups[j]
                for v in merged:
                    groups[v] = merged
        return groups

    def tests(mask):
        a = [1 if mask & bit(i, i + 1) else -1 for i in range(n)]
        b = [int(bool(mask & bit(i, i - 1) and mask & bit(i, i + 1)))
             for i in range(n)]
        return a, b

    @lru_cache(None)
    def exterior_sum(cluster):
        # Sum F_A over a second unrestricted configuration at p=1/2.
        outside = sites - cluster
        targets = [y for i, j in edges for x, y in ((i, j), (j, i))
                   if x in cluster and y in outside]
        if not targets:
            return 0
        total = 0
        for mask in range(1 << m):
            groups = partition(mask, outside)
            total += sum(len(groups[y]) for y in targets)
        return total

    raw = [[0] * n for _ in range(m + 2)]
    gen = [[0] * n for _ in range(m + 1)]
    same = [0] * n
    conditional = [0] * n
    corrections = 0
    for mask in range(1 << m):
        k = mask.bit_count()
        groups = partition(mask, sites)
        a, b = tests(mask)
        for v in sites:
            for w in groups[v]:
                x = (w - v) % n
                raw[k][x] += len(groups[v]) * a[v] * b[w]
                conditional[x] += exterior_sum(groups[v]) * a[v] * b[w]
        for j, (i, h) in enumerate(edges):
            if mask & (1 << j):
                continue
            left, right = groups[i], groups[h]
            merged = left | right
            if left != right:
                for src, dst in ((left, right), (right, left)):
                    for v in src:
                        for w in src:
                            x = (w - v) % n
                            gain = len(dst) * a[v] * b[w]
                            same[x] += gain
                            gen[k][x] += gain
                        for w in dst:
                            gen[k][(w - v) % n] += len(merged) * a[v] * b[w]
            # Test changes are measured on the post-opening component.
            # They also occur when the two endpoints were already connected.
            aa, bb = tests(mask | (1 << j))
            for v in merged:
                for w in merged:
                    diff = aa[v] * bb[w] - a[v] * b[w]
                    gen[k][(w - v) % n] += len(merged) * diff
                    corrections += int(diff != 0)
    # Independent coefficient calculation of (1-p) d/dp of the full observable.
    for k in range(m + 1):
        for x in sites:
            expected = (k + 1) * raw[k + 1][x] - (m - k) * raw[k][x]
            if gen[k][x] != expected:
                raise AssertionError((n, k, x, gen[k][x], expected))
    if conditional != [z * (1 << m) for z in same]:
        raise AssertionError((n, conditional, same))
    if not corrections or not any(same):
        raise AssertionError("degenerate tests")
    print(f"n={n} edges={m} configurations={1 << m} "
          f"derivative coefficients={(m + 1) * n} exterior checks={n} OK")


if __name__ == "__main__":
    check(5, (1, 2))
    check(6, (1, 3))
    check(8, (1,))

"""Exhaust small ordinary networks for the direct proof in Part A, Section 2.

Rows are multisets of neighbors, so parallel ordinary edges are permitted.
We impose (2a) and check red assignments by enumerating injections, without
calling a Hall test or assuming that any such exterior is critical.
"""
from itertools import combinations, combinations_with_replacement, product


def has_cut_bound(rows, m, n):
    # For fixed Y minimize 2(|Y|-|X|)+e(X,Q-Y)-r(Y) over X row by row.
    for mask in range(1, 1 << n):
        bound = 2 * mask.bit_count() - (mask & ((1 << m) - 1)).bit_count()
        for row in rows:
            out = sum(1 for j in row if not mask & (1 << j))
            bound += min(0, out - 2)
        if bound < 1:
            return False
    return True


def test(d, m, p):
    n = p + (m+1)//2
    assert m <= n
    # Enumerate row multisets up to row permutations. A row of size h
    # carries d-h real ports. Any unused positions on that side are free.
    cap = {1: d-1, 3: 1, 5: 0}[m]
    choices = [row for h in range(d-cap, d+1)
               for row in combinations_with_replacement(range(n), h)]
    passed = tests = failures = 0
    labels = set(range(m))
    red_sets = list(map(frozenset, combinations(labels, (m+1)//2)))
    for rows in combinations_with_replacement(choices, p):
        if sum(d-len(row) for row in rows) > cap:
            continue
        degrees = [int(j < m) for j in range(n)]
        for row in rows:
            for j in row:
                degrees[j] += 1
        if min(degrees) < 2 or max(degrees) > d or not has_cut_bound(rows, m, n):
            continue
        passed += 1
        full = {j for j, h in enumerate(degrees) if h == d}
        images = {frozenset(img) for img in product(*rows) if len(set(img)) == p}
        bad = []
        for red in red_sets:
            tests += 1
            if not any(red.isdisjoint(img) and full <= red | img for img in images):
                bad.append(red)
        failures += len(bad)
        if m < 5:
            assert not bad, (rows, bad)
        else:
            assert all(len(a & b) < 2 for a, b in combinations(bad, 2)), (rows, bad)
    assert passed, (d, m, p)
    print(f"d={d} m={m} |P|={p} networks={passed} red sets={tests} failed={failures}")
    return passed, tests, failures


if __name__ == "__main__":
    counts = [test(d, m, p) for d, m, p in
              [(3, 1, 3), (4, 1, 3), (3, 3, 3), (4, 3, 3),
               (3, 5, 2), (3, 5, 3)]]
    print("Totals", *map(sum, zip(*counts)))
    assert counts[-1][2] > 0

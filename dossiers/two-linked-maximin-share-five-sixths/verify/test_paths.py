"""Check the three-set condition on every 2-linked graph through order seven.

Graphs are tuples of neighborhood masks, one per vertex. A connected cut
separating two specified pairs exists exactly when disjoint paths exist,
since two such paths can grow into a connected cut in a connected graph.
Only Python's standard library is needed.
"""
from collections import Counter
from itertools import combinations, permutations, product


def bits(mask):
    while mask:
        v = mask & -mask
        yield v
        mask ^= v


def connected_masks(neighbors):
    """Return tables for connectivity and unions of open neighborhoods."""
    size = 1 << len(neighbors)
    connected = [False] * size
    adj = [0] * size
    for m in range(1, size):
        first = m & -m
        adj[m] = adj[m ^ first] | neighbors[first.bit_length() - 1]
        reached = first
        while True:
            new = (adj[reached] & m) | reached
            if new == reached:
                break
            reached = new
        connected[m] = reached == m
    return connected, adj


def check(g):
    """Return whether the graph is 2-linked. Raise on a missing partition."""
    n = len(g)
    if n < 4 or min(map(int.bit_count, g)) < 3:
        return False
    full = (1 << n) - 1
    conn, adj = connected_masks(g)
    if not conn[full]:
        return False
    cuts = [m for m in range(1, full) if conn[m] and conn[full ^ m]]
    vertices = list(bits(full))
    for b, c in combinations(vertices, 2):
        if adj[b] & c and conn[full ^ b ^ c]:
            continue
        sides = [full ^ m for m in cuts if m & (b | c) == b | c]
        rest = [v for v in vertices if v not in (b, c)]
        for x, y in combinations(rest, 2):
            if not any((x | y) & m == x | y for m in sides):
                return False

    for b, c in combinations(vertices, 2):
        if adj[b] & c:
            continue
        remaining = full ^ b ^ c
        # Both prospective sets P and Q must see both endpoints.
        candidates = []
        m = remaining
        while m:
            if conn[m] and adj[m] & (b | c) == b | c:
                candidates.append(m)
            m = (m - 1) & remaining
        candidates.sort(key=int.bit_count)
        covered = {b: 0, c: 0}
        for index, p in enumerate(candidates):
            for q in candidates[:index]:
                if p & q:
                    continue
                r = remaining ^ p ^ q
                if conn[r] and adj[r] & p and adj[r] & q:
                    for end in (b, c):
                        if adj[r] & end:
                            covered[end] |= r
            if covered[b] == covered[c] == remaining:
                break
        for start, end in ((b, c), (c, b)):
            missing = remaining ^ covered[end]
            if missing:
                a = (missing & -missing).bit_length() - 1
                raise AssertionError((a, start.bit_length()-1, end.bit_length()-1, g))
    return True


def canonical(g):
    """Minimize the upper triangle over all orders of equal-degree vertices."""
    classes = {}
    for i, row in enumerate(g):
        classes.setdefault(row.bit_count(), []).append(i)
    groups = [permutations(classes[d]) for d in sorted(classes)]
    best = None
    for order in product(*groups):
        perm = sum(order, ())
        code = 0
        for i, v in enumerate(perm):
            for u in perm[:i]:
                code = (code << 1) | ((g[v] >> u) & 1)
        if best is None or code < best:
            best = code
    return best


def representatives(n, degree):
    """One graph per isomorphism class with minimum degree at least degree.

    Delete a minimum-degree vertex. Each remaining degree drops by at most
    one, so recursively extending the smaller representatives suffices.
    """
    if n == 0:
        yield ()
        return
    seen = set()
    bit = 1 << (n - 1)
    for g in representatives(n - 1, max(0, degree - 1)):
        for mask in range(bit):
            d = mask.bit_count()
            if d < degree:
                continue
            h = tuple(row | (bit if mask & (1 << i) else 0)
                      for i, row in enumerate(g)) + (mask,)
            if min(map(int.bit_count, h)) < d:
                continue
            key = canonical(h)
            if key not in seen:
                seen.add(key)
                yield h


if __name__ == "__main__":
    counts = Counter(n for n in range(4, 8) for g in representatives(n, 3) if check(g))
    print("All 2-linked graphs passed by order", dict(counts))
    assert counts == {4: 1, 5: 2, 6: 12, 7: 95}

"""Finite checks for PROOF_NOTE.md. Run with Python 3.10+ and no dependencies."""
from collections import defaultdict
from itertools import combinations, permutations
from math import comb

A = (0, 0, 16, 20, 38, 46, 72, 80)


def bound(n):
    q, r = divmod(n, 8)
    return 106*q + A[r]


def graph(n, edges):
    adj = [set() for _ in range(n)]
    for i, j in edges:
        assert i != j and j not in adj[i]
        adj[i].add(j)
        adj[j].add(i)
    assert max(map(len, adj)) <= 5
    return adj


def incidences(adj):
    # Choose the smaller of the two neighbors on the cycle first.
    return [sum(1 for a in adj[v]
                for b in adj[a] - {v}
                for c in adj[b] - {a, v}
                for d in (adj[c] & adj[v]) - {a, b}
                if a < d)
            for v in range(len(adj))]


def witnesses():
    rows = ('12345', '678A', '3468', '567', '79A', '89A', '9A', '89', '9', '', '')
    return {
        1: graph(1, []),
        6: graph(6, combinations(range(6), 2)),
        7: graph(7, [e for e in combinations(range(7), 2)
                     if e not in {(0, 1), (0, 2), (3, 4), (5, 6)}]),
        8: graph(8, [(i, j) for i, j in combinations(range(8), 2)
                     if i < 3 <= j or (i >= 3 and j-i in (1, 4))]),
        10: graph(10, [(i, j) for i, j in combinations(range(10), 2)
                       if j-i in (1, 2, 5, 8, 9)]),
        11: graph(11, [(i, int(j, 16)) for i, row in enumerate(rows) for j in row])
    }


def check_arithmetic():
    for i in range(8):
        for j in range(8):
            assert bound(i) + bound(j) <= bound(i+j)
    for n in range(1, 6):
        assert 12*comb(n, 5) <= bound(n)
    for n in range(6, 14):
        assert 12*n - 6*(n % 2) <= bound(n)
    for n, adj in witnesses().items():
        p = incidences(adj)
        assert sum(p) == 5*bound(n)
        print("witness", n, p, bound(n))
    for k, expected in ((4, 60), (8, 65)):
        adj = graph(8, [(i, j) for i, j in combinations(range(8), 2)
                        if i//k != j//k or j-i not in (1, k-1)])
        assert incidences(adj) == [expected]*8
    parts = [(), (1,), (10,), (11,), (6, 6), (6, 7), (6,), (7,)]
    for r, sizes in enumerate(parts):
        h, remainder = divmod(8+r-sum(sizes), 8)
        assert h >= 0 and not remainder
        assert h*106 + sum(map(bound, sizes)) == bound(8+r)


def representatives(d):
    """First edge mask in each orbit of graphs on d labeled neighbors."""
    pairs = list(combinations(range(d), 2))
    bit = {e: 1 << k for k, e in enumerate(pairs)}
    seen = set()
    for code in range(1 << len(pairs)):
        if code in seen:
            continue
        edges = [e for e in pairs if code & bit[e]]
        for p in permutations(range(d)):
            seen.add(sum(bit[tuple(sorted((p[i], p[j])))] for i, j in edges))
        yield edges


def attachments(adj, mark, threshold):
    """Generate sorted multisets X and the contribution from edges meeting U."""
    d = len(adj)
    deg = list(map(len, adj))
    rem = [4 - deg[i] - (i == mark) for i in range(d)]
    if min(rem) < 0:
        return
    base = sum((deg[i]-1)*(deg[j]-1) - len(adj[i] & adj[j])
               for i in range(d) for j in adj[i] if i < j)
    types = []
    for mask in range(1, 1 << d):
        s = frozenset(i for i in range(d) if mask >> i & 1)
        if all(rem[i] for i in s):
            types.append(s)
    types.sort(key=lambda s: -len(s))  # ties retain increasing mask order
    linear, weight = [], []
    for s in types:
        t = len(s)
        val = sum((t-1)*deg[i] - len(adj[i] & s) for i in s)
        linear.append(val)
        weight.append(2*val + (5-t)*t*t)

    # Per remaining occurrence of i, bound its share of future weight.
    suffix = [[0]*d for _ in range(len(types)+1)]
    for j in reversed(range(len(types))):
        suffix[j] = suffix[j+1].copy()
        s = types[j]
        for i in s:
            suffix[j][i] = max(suffix[j][i], 60*weight[j]//len(s))

    path = []

    def visit(start, need, score):
        if not any(rem):
            if need <= 0:
                yield tuple(path), score
            return
        for j in range(start, len(types)):
            if sum(x*y for x, y in zip(rem, suffix[j])) < 60*need:
                break
            s = types[j]
            if all(rem[i] for i in s):
                for i in s:
                    rem[i] -= 1
                path.append(s)
                yield from visit(j, need-weight[j], score+linear[j])
                path.pop()
                for i in s:
                    rem[i] += 1

    yield from visit(0, 2*(threshold-base), base)


def outer_edges(X, need):
    """Enumerate all edge sets contributing at least need further cycles."""
    n = len(X)
    t = list(map(len, X))
    cap = [5-z for z in t]
    budget = sum(c*z*z for c, z in zip(cap, t)) - 2*need
    cost = [[(len(s)-len(u))**2 + 2*len(s & u) for u in X] for s in X]
    chosen = []

    def visit(i, left):
        if i == n:
            assert left % 2 == 0
            yield tuple(chosen), tuple(cap), left//2
            return
        pool = [j for j in range(i+1, n) if cap[j] and cost[i][j] <= left]
        for k in range(min(cap[i], len(pool)), -1, -1):
            unused = (cap[i]-k)*t[i]**2
            if unused > left:
                break
            for js in combinations(pool, k):
                spend = unused + sum(cost[i][j] for j in js)
                if spend > left:
                    continue
                cap[i] -= k
                for j in js:
                    cap[j] -= 1
                    chosen.append((i, j))
                yield from visit(i+1, left-spend)
                for j in js:
                    cap[j] += 1
                    chosen.pop()
                cap[i] += k

    yield from visit(0, budget)


def ball_graph(d, edges, X, Y):
    # The root is d. Outer vertices start at d+1.
    return graph(d+1+len(X), edges + [(i, d) for i in range(d)]
                 + [(i, d+1+j) for j, s in enumerate(X) for i in s]
                 + [(d+1+i, d+1+j) for i, j in Y])


CASES = [('A', 5, False, 61), ('B', 4, False, 45), ('C', 5, True, 58)]


def check_balls():
    for name, d, marked, threshold in CASES:
        reps = list(representatives(d))
        stats = defaultdict(list)
        count = 0
        for edges in reps:
            adj = graph(d, edges)
            for mark in range(d) if marked else [None]:
                for X, score in attachments(adj, mark, threshold):
                    count += 1
                    for Y, cap, extra in outer_edges(X, threshold-score):
                        g = ball_graph(d, edges, X, Y)
                        n = len(g)
                        assert list(map(len, g)) == (
                            [5-(i == mark) for i in range(d)] + [d] + [5-c for c in cap])
                        p = incidences(g)
                        assert p[d] == threshold + extra and sum(p) % 5 == 0
                        total = sum(p)//5
                        slack = sum(cap)
                        assert max(cap, default=0) == slack
                        assert slack <= 1 or (name, n, slack) == ('A', 11, 3)
                        assert total <= bound(n if slack <= 1 else n-1)
                        stats[n, slack].append((p[d], total))
        print(name, "representatives", len(reps), "multisets", count)
        print("  n slack records min_p max_p max_cycles")
        for (n, slack), records in sorted(stats.items()):
            ps, totals = zip(*records)
            print(" ", n, slack, len(records), min(ps), max(ps), max(totals))


if __name__ == '__main__':
    check_arithmetic()
    check_balls()

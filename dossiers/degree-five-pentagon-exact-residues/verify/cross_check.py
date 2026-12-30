"""Independent cross-check of the finite tables. Standard library only.

Uses unbounded knapsack recursion for the attachment sets. For the outer
edges it works with the weights directly and bounds the sum at each vertex
by choosing the heaviest available edges. Counts cycles by deleting vertices
from the graph and computing the change in the total via closed walks.
"""
from functools import cache
from itertools import combinations, permutations
from collections import defaultdict


def canonical_graphs(d):
    # Rows are bitmasks, pairs are in a different order than in check_main.
    pairs = [(i, j) for j in range(d) for i in range(j)]
    seen = set()
    for code in range(2**len(pairs)):
        edges = [e for k, e in enumerate(pairs) if (code >> k) & 1]
        rows = [0]*d
        for i, j in edges:
            rows[i] += 1 << j
            rows[j] += 1 << i
        key = min(tuple(sum(1 << k for k, j in enumerate(p) if rows[i] >> j & 1)
                        for i in p) for p in permutations(range(d)))
        if key not in seen:
            seen.add(key)
            yield rows


def by_sets(rows, mark, goal):
    d = len(rows)
    sizes = [r.bit_count() for r in rows]
    demands = tuple(4-a-int(i == mark) for i, a in enumerate(sizes))
    if min(demands) < 0:
        return
    # Count the oriented 3-edge paths in the neighbor graph.
    fixed = sum(all((rows[i] >> j) & 1 for i, j in zip(p, p[1:]))
                for p in permutations(range(d), 4)) // 2
    masks = list(range(1, 2**d))
    gains = []
    charge = []
    for m in masks:
        # Count paths in U + one new vertex with that vertex second.
        gain = sum(1 for i, j, k in permutations(range(d), 3)
                   if (m >> i) & (m >> j) & (rows[j] >> k) & 1)
        gains.append(gain)
        t = m.bit_count()
        charge.append(2*gain + t*t*(5-t))

    def remove(rem, k):
        return tuple(v-((masks[k] >> i) & 1) for i, v in enumerate(rem))

    @cache
    def best(rem, k):
        if not any(rem):
            return 0
        if k < 0 or any(v and 2**i > masks[k] for i, v in enumerate(rem)):
            return -10000
        opt = best(rem, k-1)
        rest = remove(rem, k)
        if min(rest) >= 0:
            opt = max(opt, charge[k] + best(rest, k))
        return opt

    def emit(rem, k, budget, score, X):
        if best(rem, k) < budget:
            return
        if not any(rem):
            yield X, score
            return
        assert k >= 0
        yield from emit(rem, k-1, budget, score, X)
        rest = remove(rem, k)
        if min(rest) >= 0:
            yield from emit(rest, k, budget-charge[k], score+gains[k], X+(masks[k],))

    yield from emit(demands, len(masks)-1, 2*(goal-fixed), fixed, ())
    best.cache_clear()


def by_edges(X, need):
    n = len(X)
    cap = [5-s.bit_count() for s in X]
    w = [[s.bit_count()*u.bit_count()-(s & u).bit_count() for s in X] for u in X]
    priority = [sorted((j for j in range(n) if i != j),
                       key=lambda j: -w[i][j]) for i in range(n)]

    def search(i, target, edges):
        if i >= n-1:
            if target <= 0:
                yield edges, -target
            return
        # Even the sum of the independent maxima must cover both ends.
        upper = 0
        for v in range(i, n):
            left = cap[v]
            if not left:
                continue
            for u in priority[v]:
                if u >= i and cap[u]:
                    upper += w[v][u]
                    left -= 1
                    if not left:
                        break
        if upper < 2*target:
            return
        pool = [j for j in range(i+1, n) if cap[j]]
        for k in range(min(len(pool), cap[i])+1):
            for subset in combinations(pool, k):
                value = sum(w[i][j] for j in subset)
                if upper - 2*value < 0:
                    continue
                for j in subset:
                    cap[j] -= 1
                yield from search(i+1, target-value, edges+tuple((i, j) for j in subset))
                for j in subset:
                    cap[j] += 1

    yield from search(0, need, ())


def cycles(neighbors):
    # trace(A^5) via A^2 and A^3. Non-simple walks use a triangle,
    # with either all steps inside (30 walks) or a two-step excursion
    # (10 walks per incident edge outside the triangle).
    n = len(neighbors)
    two = [[len(a & b) for a in neighbors] for b in neighbors]
    trace = sum(two[i][j]*sum(two[i][k] for k in neighbors[j])
                for i in range(n) for j in range(n))
    correction = sum(len(neighbors[i])+len(neighbors[j])+len(neighbors[k])-3
                     for i, j, k in combinations(range(n), 3)
                     if j in neighbors[i] and k in neighbors[i] and k in neighbors[j])
    assert trace % 10 == 0
    return trace//10-correction


def verify(name, d, goal):
    multi = 0
    data = defaultdict(list)
    for rows in canonical_graphs(d):
        for mark in range(d) if name == 'C' else [-1]:
            for X, score in by_sets(rows, mark, goal):
                multi += 1
                for edges, extra in by_edges(X, goal-score):
                    # Root last, so deleting it leaves all labels intact.
                    root = d+len(X)
                    g = [set() for _ in range(root+1)]
                    for v, m in enumerate(rows+list(X)+[2**d-1]):
                        for j in range(d):
                            if (m >> j) & 1:
                                g[v].add(j)
                                g[j].add(v)
                    for i, j in edges:
                        g[i+d].add(j+d)
                        g[j+d].add(i+d)
                    assert all(len(g[i]) == 5-(i == mark) for i in range(d))
                    slack = [5-len(g[i]) for i in range(d, root)]
                    assert all(0 <= c <= 3 for c in slack)
                    assert sum(c > 0 for c in slack) <= 1
                    total = cycles(g)
                    p = total-cycles([s-{root} for s in g[:-1]])
                    assert p == goal+extra
                    data[root+1, sum(slack)].append((p, total))
    print(name, multi)
    for (n, slack), entries in sorted(data.items()):
        ps, cs = zip(*entries)
        print(n, slack, len(entries), min(ps), max(ps), max(cs))


if __name__ == '__main__':
    verify('A', 5, 61)
    verify('B', 4, 45)
    verify('C', 5, 58)

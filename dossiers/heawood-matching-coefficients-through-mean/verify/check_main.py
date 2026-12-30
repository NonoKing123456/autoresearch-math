"""Exact sanity checks for PROOF_NOTE.md. Run with Python 3, no dependencies."""
from collections import Counter, defaultdict
from fractions import Fraction as Q
from functools import lru_cache
from itertools import combinations
from math import comb, gcd


def mul(a, b):
    p = [0] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            p[i + j] += x * y
    return p


def power(p, r):
    a = [1]
    for _ in range(r):
        a = mul(a, p)
    return a


def transformed(p, n):
    a = [0] * (n + 1)
    for k, count in enumerate(p):
        for j in range(n - 2*k + 1):
            a[j + k] += count * comb(n - 2*k, j) * (-2)**j
    return mul(a, power([1, 1], n//2))


def graph(n, edges):
    g = [set() for _ in range(n)]
    for a, b in edges:
        assert a != b and b not in g[a]
        g[a].add(b)
        g[b].add(a)
    assert all(len(s) == 3 for s in g)
    return g


def cyclic(r, offsets):
    return graph(2*r, ((i, r + (i+d) % r) for i in range(r) for d in offsets))


def petersen(r, d):
    return graph(2*r, (edge for i in range(r) for edge in
                       ((i, (i+1) % r), (i, i+r), (i+r, r+(i+d) % r))))


def switched():
    edges = [(i+s, j+s) for s in (0, 14) for i, adj in enumerate(H)
             for j in adj if i < j and (i, j) != (0, 7)]
    order = [0, 14, 7, 21]
    def label(i):
        return order[i//7] + i % 7
    return graph(28, ((label(i), label(j)) for i, j in edges + [(0, 21), (14, 7)]))


def matches(g):
    masks = [sum(1 << v for v in adj) for adj in g]

    @lru_cache(None)
    def rec(s):
        if s == 0:
            return [1]
        u = (s & -s).bit_length() - 1
        rest = s ^ (1 << u)
        a = rec(rest).copy()
        nb = masks[u] & rest
        while nb:
            v = nb & -nb
            nb -= v
            p = rec(rest ^ v)
            if len(a) == len(p):
                a.append(0)
            for i, x in enumerate(p):
                a[i+1] += x
        return a

    result = rec((1 << len(g)) - 1)
    rec.cache_clear()
    return result


def subgraphs(g, bip):
    cycles, theta = Counter(), Counter()
    through = [0]*len(g)
    for u in range(len(g)):
        paths = defaultdict(list)

        def dfs(path):
            v = path[-1]
            if len(path) >= 3 and u in g[v] and u == min(path) and path[1] < v:
                cycles[len(path)] += 1
                if len(path) == 6:
                    for x in path:
                        through[x] += 1
            if bip and u < v and len(path) <= 6:
                paths[v].append(set(path[1:-1]))
            if len(path) < (10 if bip else 6):
                for w in g[v]:
                    if w not in path:
                        dfs(path + [w])
        dfs([u])
        for group in paths.values():
            for a, b, c in combinations(group, 3):
                if len(a)+len(b)+len(c) <= 8 and not (a & b or b & c or a & c):
                    theta[tuple(sorted(len(x)+1 for x in (a, b, c)))] += 1
    assert min(cycles) >= (6 if bip else 5)
    assert max(through) <= (12 if g is H else 10)
    return cycles, theta


H = cyclic(7, (0, 1, 3))
P = matches(H)
assert P == [1, 21, 168, 644, 1218, 1050, 336, 24]
assert sum(P) == 3462
assert Q(sum(i*x for i, x in enumerate(P)), 14*sum(P)) == Q(695, 2308)
assert transformed(P, 14) == [1, 0, 0, 0, 0, 0, 28, 0, 21, 112, -252, 672,
                              994, -336, 5064, -2240, -20832, 34944,
                              150528, 172032, 86016, 16384]
v = Q(1, 4)
assert 2*(4096+Q(1, 2))*v**6/12 < Q(167, 1000)
assert Q(1, 6) - Q(3, 8)*v**2 - Q(23, 5)*v**4 > 0
assert 994 - 336*v - 2240*v**3 - 20832*v**4 > 0
assert 2 + Q(3, 2)*v**2 + 8*v**3 + 48*v**5 < Q(23, 10)
assert 7*Q(23, 10)**2*v**6 < Q(1, 100)
margin = Q(1, 3)-Q(3, 4)*v**2-Q(76, 5)*v**4-40*v**5-Q(177, 1000)
assert margin == Q(529, 48000) > Q(1, 100)


def check(g, bip):
    n = len(g)
    p = matches(g)
    a = transformed(p, n)
    c, t = subgraphs(g, bip)
    assert a[:7] == [1, 0, 0, 0, 0, -c[5], c[6]]
    if bip:
        assert all((u < n//2) != (w < n//2) for u, adj in enumerate(g) for w in adj)
        assert a[7:12] == [0, c[8], 4*t[3,3,3], c[10]-4*t[2,4,4],
                           4*(t[1,5,5]+t[3,3,5])]
        s = 6*c[6]
        assert 16*c[8] <= 96*n - 6*s
        assert 20*c[10] <= 384*n - 12*s
        assert t[2,4,4] >= s - 6*n
        assert t[3,3,3] <= 2*n and t[1,5,5] <= 12*n and t[3,3,5] <= s
    if g is H:
        return 0
    checked = 0
    for r in (14//gcd(14, n), 28//gcd(14, n)):
        for h in (0, 1, 5):
            size = r*n+14*h
            target = power(P, size//14)
            test = mul(power(p, r), power(P, h))
            for k in range(695*size//2308+1):
                assert target[k] >= test[k] + (k >= 6), (n, size, k)
                checked += 1
    return checked


if __name__ == "__main__":
    graphs = [(H, True), (switched(), True)]
    for r in range(8, 14):
        for d in range(3, r):
            if len({x % r for x in (1, -1, d, -d, d-1, 1-d)}) == 6:
                graphs.append((cyclic(r, (0, 1, d)), True))
    for r, d in [(5, 2), (7, 2), (9, 2), (10, 2), (11, 3)]:
        graphs.append((petersen(r, d), False))
    total = sum(check(*item) for item in graphs)
    print(f"Passed exact constants, {len(graphs)} base cases, {total} coefficient comparisons.")

"""Integer certificate for the three closure inclusions in PROOF_NOTE.md."""
from functools import lru_cache
from itertools import combinations, product
from math import gcd

E = (1, 1, 0)
L = (1, 1, 1)
U = [E, (2, 2, 1), (4, 4, 3), (8, 8, 7)]


def J(d, z):
    p, m, c = d
    q, r, b = z
    return p*q + m*r, p*q + m*b + c*(r-b), p*q


def H(d, f):
    p, m, c = d
    q, r, b = f
    return p*q, m*r, m*r - (m-c)*(r-b)


def G(d, z):
    p, m, c = d
    q, r, b = z
    return c*q, c*r + p*q + (m-c)*b, m*b


# (output, left, right, operation, cost increment, first allowed left cost)
rules = [('X', 'D', 'Z', J, 1, 0),
         ('D', 'X', 'D', H, 0, 1),
         ('Z', 'D', 'Z', G, 0, 1)]


def maximal(points):
    out = []
    for p, m, c in sorted(set(points), reverse=True):
        if not any(r >= m and b >= c for q, r, b in out):
            out.append((p, m, c))
    return out


small = {('D', 0): [E], ('Z', 0): [L]}
for n in range(1, 17):
    for t, u, v, op, delta, lo in rules:
        small[t, n] = maximal(op(x, y)
                              for i in range(lo, n-delta+1)
                              for x in small[u, i]
                              for y in small[v, n-delta-i])
    print(n, *(len(small[t, n]) for t in 'XDZ'),
          max(x[1] for x in small['X', n]))


def pair(n, e):
    k = n // 2
    if n % 2:
        return 11*5**(k-1), e*7*3**(k-1)
    return 5**k, e*3**k


def T(n, e):
    a, b = pair(n-1, e)
    return a+b, a+b, a


def vertices(t, n, e):
    if n < 17:
        return small[t, n]
    x = [J(U[i], G(T(n-1-i, e), L)) for i in (0, 1)] + [T(n, e)]
    if t == 'X':
        return x
    if t == 'D':
        a, b = pair(n, e)
        return x + [(a, b, b)]
    return ([G(U[i], G(T(n-i, e), L)) for i in (1, 2, 3)]
            + [G(d, L) for d in x[1:]])


def dot(u, v):
    return u[0]*v[0] + u[1]*v[1] + u[2]*v[2]


@lru_cache(None)
def tests(t, n, e):
    s = 17 + (n-17) % 2
    h = (n-s) // 2
    V = [vertices(t, s, f) for f in (0, 1)]
    dirs = [(1, 0, 0), (0, 1, 0), (0, 0, 1)]
    for points in V:
        for x, y in combinations(points, 2):
            dirs.append(tuple(a-b for a, b in zip(x, y)))
    result = set()
    for (a, b, c), (p, q, r) in combinations(dirs, 2):
        w = (b*r-c*q, c*p-a*r, a*q-b*p)
        if max(w) <= 0:
            w = tuple(-x for x in w)
        if min(w) < 0 or max(w) == 0:
            continue
        w = tuple(x // gcd(*w) for x in w)
        A, B = (max(dot(w, x) for x in points) for points in V)
        result.add((w, (5**h-e*3**h)*A + e*3**h*B))
    return result


def inputs(t, lo):
    for i in range(lo, 19):
        for e in ([1] if i < 17 else [0, 1]):
            for x in vertices(t, i, e):
                yield i, e, x


for t, u, v, op, delta, lo in rules:
    counts = [0, 0]
    comparisons = 0
    for (i, e, x), (j, f, y) in product(inputs(u, lo), inputs(v, 0)):
        n = i+j+delta
        if n < 17:
            continue
        z = op(x, y)
        counts[e*f] += 1
        bounds = tests(t, n, e*f)
        comparisons += len(bounds)
        for w, bound in bounds:
            if dot(w, z) > bound:
                raise ArithmeticError((t, i, j, e, f, x, y, w, bound))
    print(t, *counts, comparisons)

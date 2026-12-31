"""Exact verifier for PROOF_NOTE.md. Python 3.9+, standard library only."""
from fractions import Fraction as Q
from itertools import combinations, combinations_with_replacement, permutations
from math import ceil, comb
from pathlib import Path
from collections import defaultdict

if not __debug__:
    raise RuntimeError("Run without -O. This verifier uses assertions.")


def solve(rows, n):
    """Gauss-Jordan on an augmented system of full column rank."""
    for j in range(n):
        p = next(i for i in range(j, len(rows)) if rows[i][j])
        rows[p], rows[j] = rows[j], rows[p]
        a = rows[j][j]
        rows[j] = [x / a for x in rows[j]]
        for i, row in enumerate(rows):
            if i != j and row[j]:
                rows[i] = [x - row[j]*y for x, y in zip(row, rows[j])]
    assert all(not any(row) for row in rows[n:])
    return [row[-1] for row in rows[:n]]


class K:
    """Q[R]/(12 R^6 - 28 R^4 - 12 R^3 + 3), low degree first."""

    def __init__(self, x):
        if isinstance(x, K):
            self.c = x.c
        elif isinstance(x, (int, Q)):
            self.c = (Q(x),) + (Q(0),)*5
        else:
            self.c = tuple(map(Q, x))
            assert len(self.c) == 6

    def __bool__(self):
        return any(self.c)

    def __add__(self, y):
        return K([a+b for a, b in zip(self.c, K(y).c)])

    __radd__ = __add__

    def __neg__(self):
        return K([-a for a in self.c])

    def __sub__(self, y):
        return self + (-y)

    def __rsub__(self, y):
        return y + (-self)

    def __mul__(self, y):
        if isinstance(y, (int, Q)):
            return K([a*y for a in self.c])
        d = [Q(0)]*11
        for i, a in enumerate(self.c):
            for j, b in enumerate(y.c):
                if a and b:
                    d[i+j] += a*b
        for i in range(10, 5, -1):
            d[i-2] += d[i]*Q(7, 3)
            d[i-3] += d[i]
            d[i-6] -= d[i]/4
        return K(d[:6])

    __rmul__ = __mul__

    def __pow__(self, n):
        if n < 0:
            return (1/self)**(-n)
        a = K(1)
        for _ in range(n):
            a = a * self
        return a

    def inverse(self):
        cols = [(self * R**i).c for i in range(6)]
        a = K(solve([list(row) + [Q(i == 0)] for i, row in enumerate(zip(*cols))], 6))
        assert not (self*a - 1)
        return a

    def __truediv__(self, y):
        return self * (K(y).inverse() if isinstance(y, K) else Q(1, y))

    def __rtruediv__(self, y):
        return self.inverse() * y


R = K([0, 1, 0, 0, 0, 0])
low = Q(170044505966849, 10**14)
high = low + Q(1, 10**14)


def poly(x):
    return 12*x**6 - 28*x**4 - 12*x**3 + 3


def bound(x):
    """Enclose the value of x at rho by rational coefficient-wise bounds."""
    c = K(x).c
    lo = sum(a*(low if a > 0 else high)**i for i, a in enumerate(c))
    hi = sum(a*(high if a > 0 else low)**i for i, a in enumerate(c))
    return max(abs(lo), abs(hi))


V = range(5)
edges = list(combinations(V, 2))
T = (1, 3, 8)   # 0-based edge numbers 02,04,24
scale = 10**8
special = [217, 2126, 2149, 2117, 178, 283, 3246, 73, 3244, 883]


def edge(i, j):
    return () if i == j else (edges.index((min(i, j), max(i, j))),)


def bernstein(l):
    # Average products from a population with l copies of R and 9-l ones.
    weights = [K(0)]
    for k in range(1, 11):
        weights.append(k * sum(comb(l, a)*comb(9-l, k-1-a)*R**a
                               for a in range(k)) / comb(9, k-1))
    out = defaultdict(int)
    for p in permutations(V):
        k = sum(p[i] > p[j] for i, j in edges)
        if k:
            m = tuple(sorted(sum((edge(i, p[i]) for i in V), ())))
            out[m] += weights[k]
    return out


def endpoint(raw):
    z = 2/(2*R**3 + 1)
    h = (1-z)/2
    piv = {}
    out = []
    for m, i in sorted(raw, key=lambda pair: pair[1] == 2):
        u = {(m, i): 1}
        if all(e in T for e in m):
            a = m.count(3)
            b = len(m) - a - int(i == 2)
            w = (-z)**a * h**(b//2)
            if i == 2:
                w = w/2
            elif i not in piv:
                piv[i] = ((m, i), w, b % 2)
                continue
            for j in ((0, 4) if i == 2 else (i,)):
                key, value, parity = piv[j]
                assert parity == b % 2
                u[key] = -w/value
        out.append(u)
    return out


def columns(end):
    blocks = defaultdict(list)
    for d in (1, 2):
        for m in combinations_with_replacement(range(10), d):
            mask = 0
            for e in m:
                a, b = edges[e]
                mask ^= (1 << a) ^ (1 << b)
            for i in V:
                blocks[mask ^ (1 << i)].append((m, i))
    sizes, cols = [], []
    for s in sorted(blocks):
        raw = blocks[s]
        basis = endpoint(raw) if end else [{x: 1} for x in raw]
        sizes.append(len(basis))
        for i, u in enumerate(basis):
            for j, v in enumerate(basis[:i+1]):
                col = defaultdict(int)
                for (m, a), x in u.items():
                    for (n, b), y in v.items():
                        key = tuple(sorted(m + n + edge(a, b)))
                        col[key] += (1 if i == j else 2)*x*y
                cols.append({m: x for m, x in col.items() if x})
    for e in range(10):
        if not end or e not in T:
            sizes.append(1)
            cols.append({(e, e): 1, (e,)*4: -1})
    for e in T:
        sizes.append(1)
        col = {(e, e): 1, tuple(sorted((e, e)+T)): 2}
        for f in T:
            col[tuple(sorted((e, e, f, f)))] = -1
        cols.append(col)
    return sizes, cols


def positive(sizes, seed):
    """Leading principal minors of the integer blocks minus scale/20 I."""
    k = 0
    for n in sizes:
        A = [[0]*n for _ in range(n)]
        for i in range(n):
            for j in range(i+1):
                A[j][i] = A[i][j] = seed[k]
                k += 1
            A[i][i] -= scale//20
        old = 1
        for t in range(n):
            pivot = A[t][t]
            assert pivot > 0
            for i in range(t+1, n):
                for j in range(t+1, n):
                    v = pivot*A[i][j] - A[i][t]*A[t][j]
                    A[i][j], rem = divmod(v, old)
                    assert rem == 0
            old = pivot
    assert k == len(seed)


def subtract(res, col, value):
    for m, a in col.items():
        res[m] -= a*value


def check(l, sizes, cols, seed):
    assert len(seed) == len(cols) == (3247 if l == 9 else 3598)
    assert max(sizes) <= 26
    positive(sizes, seed)
    goal = bernstein(l)
    res = defaultdict(int, goal)
    single = {}
    for j, col in enumerate(cols):
        subtract(res, col, Q(seed[j], scale))
        if len(col) == 1:
            m, a = next(iter(col.items()))
            if not (K(a)-1) or not (K(a)-2):
                single.setdefault(m, j)
    rest = sorted(set(res)-set(single))
    assert len(res) == 202
    assert len(rest) == (13 if l == 9 else 0)
    if l == 9:
        assert rest == sorted(m for m in res if set(m) <= set(T))
    delta = {}
    if rest:
        rows = [[K(cols[j].get(m, 0)) for j in special] + [K(res[m])] for m in rest]
        delta.update(zip(special, solve(rows, len(special))))
        for j, x in delta.items():
            subtract(res, cols[j], x)
    for m, j in single.items():
        assert j not in delta
        delta[j] = K(res[m])/cols[j][m]
    # Fresh expansion with corrected entries. No monomial truncation.
    diff = defaultdict(int, goal)
    for j, col in enumerate(cols):
        subtract(diff, col, Q(seed[j], scale) + delta.get(j, 0))
    assert not any(diff.values())
    error = max(map(bound, delta.values()))
    assert error < Q(1, 10**6)
    print('l=%d   blocks=%d   entries=%d   corrected slots=%d   max |delta| <= %d/10^9' %
          (l, len(sizes), len(seed), len(delta), ceil(error*10**9)))
    return error


if __name__ == '__main__':
    assert poly(low) < 0 < poly(high) and not poly(R)
    for end in (False, True):
        sizes, cols = columns(end)
        if end:
            assert sizes == [24,25,24,17,25,18,17,18,24,17,16,17,17,18,17,15] + [1]*10
        else:
            assert sizes == [26,26,26,18,26,18,18,18,26,18,18,18,18,18,18,15] + [1]*13
        for l in ([9] if end else range(9)):
            path = Path(__file__).with_name('seed%d.txt' % l)
            error = check(l, sizes, cols, list(map(int, path.read_text().split())))
            if l == 0:
                # All coefficients here are integers and marked entries divide by 1 or 2.
                assert (2*scale*error).denominator == 1
                print('l=0 exact maximum correction:', error)
    print('All identities, positive definiteness checks and correction bounds passed.')

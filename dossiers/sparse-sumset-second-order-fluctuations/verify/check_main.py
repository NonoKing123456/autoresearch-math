"""Exact finite checks for the expansion and the overlap dimension bound.

Run with Python 3.10+ and no third-party packages.
"""

from fractions import Fraction
from functools import lru_cache
from itertools import combinations, product
from math import comb


def check_expansion(p, size):
    a, q, v = 1 - p, 1 - p*p, p*(1-p)
    m = lambda n: (n+1)//2
    w = lambda n: q**m(n) * (a if n % 2 == 0 else 1)
    weights = [w(n) for n in range(size)]
    # Evaluate the count of missing sums below size on the entire cube.
    vals = []
    second = Fraction()
    for mask in range(1 << size):
        chosen = [i for i in range(size) if mask >> i & 1]
        y = size - len({i+j for i in chosen for j in chosen if i+j < size})
        vals.append(Fraction(y))
        second += y*y * p**len(chosen) * a**(size-len(chosen))

    # Tensor product of the one-coordinate basis change to (1, X-p).
    for i in range(size):
        bit = 1 << i
        for mask in range(1 << size):
            if mask & bit:
                continue
            x, y = vals[mask], vals[mask | bit]
            vals[mask], vals[mask | bit] = a*x + p*y, y-x
    assert vals[0] == sum(weights)
    assert sum(c*c * v**mask.bit_count() for mask, c in enumerate(vals)) == second

    paired = {}
    for mask, actual in enumerate(vals):
        S = {i for i in range(size) if mask >> i & 1}
        expected = Fraction()
        for n in range(max(S, default=0), size):
            r = sum(i < n-i and n-i in S for i in S)
            d = int(n % 2 == 0 and n//2 in S)
            s = len(S) - 2*r - d
            c = w(n) * (-1/q)**r * (-p/q)**s * (-1/a)**d
            expected += c
            if r >= 2 and s == d == 0:
                assert n == min(S) + max(S)
                paired[r] = paired.get(r, 0) + p*p*c*c*v**(2*r)
        assert actual == expected, (p, S, actual, expected)
        if len(S) == 1:
            i, = S
            diag = q**i if 2*i < size else 0
            assert actual == -p/q * sum(weights[i:]) - diag/(1+p)
        if len(S) == 2:
            i, j = sorted(S)
            pair = w(i+j) if i+j < size else 0
            extra = sum(w(n) for n in (2*i, 2*j) if j <= n < size)
            assert actual == (-pair/q + (p/q)**2*(sum(weights[j:])-pair-extra)
                              + p/(a*q)*extra)
    for r in range(2, size//2+1):
        assert paired.get(r, 0) == p*p*sum(
            w(n)**2 * comb(m(n), r) * (v*v/q**2)**r for n in range(size)
        )


def incidence_patterns(sizes):
    """Enumerate vertex sets up to renaming by counts of each incidence type."""
    m = len(sizes)
    shared = [s for k in range(m, 1, -1) for s in combinations(range(m), k)]
    rows = [[] for _ in sizes]

    def visit(pos, u):
        if pos == len(shared):
            reached = {0}
            for _ in range(m-1):
                vertices = {v for j in reached for v in rows[j]}
                reached.update(j for j in range(m) if vertices.intersection(rows[j]))
            if len(reached) != m:
                return
            # Add private vertices. Each requires one mark at minimum.
            finished = []
            total = u
            for row, size in zip(rows, sizes):
                end = total + size - len(row)
                finished.append(tuple(row) + tuple(range(total, end)))
                total = end
            yield finished, total, total-u
            return
        group = shared[pos]
        cap = min(sizes[i]-len(rows[i]) for i in group)
        for count in range(cap+1):
            for i in group:
                rows[i].extend(range(u, u+count))
            yield from visit(pos+1, u+count)
            if count:
                for i in group:
                    del rows[i][-count:]

    yield from visit(0, 0)


@lru_cache(None)
def pairings(row):
    if not row:
        return ((),)
    return tuple(((row[0], row[j]),) + rest
                 for j in range(1, len(row))
                 for rest in pairings(row[1:j] + row[j+1:]))


def equation_rank(rows, u):
    # Fraction-free elimination over the rationals.
    pivots = {}
    for row in rows:
        a, b = row[0]
        for c, d in row[1:]:
            vec = [0]*u
            vec[a] = vec[b] = 1
            vec[c] = vec[d] = -1
            for j in range(u):
                if not vec[j]:
                    continue
                if j not in pivots:
                    pivots[j] = vec
                    break
                base = pivots[j]
                x, y = base[j], vec[j]
                vec = [x*t - y*s for t, s in zip(vec, base)]
    return len(pivots)


def check_dimensions(sizes):
    # All extra marks only increase the exponent. Include systems even if
    # they would force two vertex labels to be equal.
    checked = equal = 0
    m = len(sizes)
    for sets, u, marks in incidence_patterns(sizes):
        for rows in product(*(pairings(s) for s in sets)):
            dim = u - equation_rank(rows, u)
            twice = 2*m + marks + 2*u - 4*dim
            wick = m == 2 and rows[0] == rows[1] and marks == 0
            assert twice >= 0 and (twice == 0) == wick, (rows, marks, dim)
            checked += 1
            equal += int(wick)
    assert checked
    print(f"row sizes {sizes}: {checked} systems, {equal} equality cases")


if __name__ == "__main__":
    for p in (Fraction(1, 10), Fraction(2, 5), Fraction(3, 4)):
        for size in (1, 2, 5, 8, 10):
            check_expansion(p, size)
    print("All 15 finite-cube checks passed.")
    for sizes in ((4,), (4, 4), (4, 6), (6, 6), (4, 4, 4), (4, 4, 6), (4, 4, 4, 4)):
        check_dimensions(sizes)
    print("All overlap checks passed.")

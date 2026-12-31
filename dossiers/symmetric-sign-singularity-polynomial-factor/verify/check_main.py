"""Exact finite checks for symmetric sign singularity. Python standard library."""
from fractions import Fraction
from itertools import product, combinations
from math import comb, log2, pi
from collections import Counter


def square(n, alphabet=(0, 1)):
    pairs = list(combinations(range(n), 2)) + [(i, i) for i in range(n)]
    for bits in product(alphabet, repeat=len(pairs)):
        a = [[0] * n for _ in range(n)]
        for (i, j), b in zip(pairs, bits):
            a[i][j] = a[j][i] = b
        yield a


def det(a):
    if not a:
        return 1
    if len(a) == 1:
        return a[0][0]
    if len(a) == 2:
        return a[0][0]*a[1][1] - a[0][1]*a[1][0]
    return sum((-1)**i * v * det([row[:i]+row[i+1:] for row in a[1:]])
               for i, v in enumerate(a[0]) if v)


def delete(a, i):
    return [row[:i]+row[i+1:] for j, row in enumerate(a) if j != i]


def direct_counts(n):
    singular = full = 0
    fibers = {}
    pairs = list(combinations(range(n), 2))
    hits = Counter()
    for a in square(n):
        if det(a):
            continue
        singular += 1
        minors = [det(delete(a, i)) for i in range(n)]
        # For a singular symmetric matrix, all principal cofactors are
        # nonzero iff the adjugate has rank one with full support.
        full += all(minors)
        if all(minors):
            triangle = tuple(a[i][j] for i, j in pairs)
            diag = sum(a[i][i] << i for i in range(n))
            fibers.setdefault(triangle, set()).add(diag)
        for i, j in pairs:
            if a[i] == a[j]:
                hits[i, j] += 1
                assert minors[i] == minors[j]
                assert (not minors[i]) == (not any(minors))
        for i in range(n):
            if not any(a[i]):
                assert (not minors[i]) == (not any(minors))
    assert all(hits[p] == 2**(n*(n-1)//2) for p in pairs)
    edge_total = oriented = 0
    for vertices in fibers.values():
        distances = [(u ^ v).bit_count() for u, v in combinations(vertices, 2)]
        assert 1 not in distances
        edges = sum(2*t < n for t in distances)
        edge_total += edges
        assert len(vertices)**2 <= 2*n*(len(vertices) + 2*edges)
        for t in range(2, (n+1)//2):
            oriented += comb(n, t) * sum((v ^ ((1 << t)-1)) in vertices
                                         for v in vertices)
    assert oriented == 2*edge_total
    return singular, full


def completion_mass(n):
    mass = Fraction()
    for b in square(n-1):
        den = det(b)
        if not den:
            continue
        for z in product((0, 1), repeat=n-1):
            nums = []
            for j in range(n-1):
                c = [row.copy() for row in b]
                for i, zi in enumerate(z):
                    c[i][j] = zi
                nums.append(det(c))
            if any(not x or abs(x) > abs(den) for x in nums):
                continue
            corner = sum(x*y for x, y in zip(nums, z))
            if corner in (0, den):
                mass += Fraction(1, 1 + sum(abs(x) == abs(den) for x in nums))
    return mass


def check_rows():
    # Test (14) with all small families of increments, including nonstandard ones.
    words = list(product((-1, 0, 1), repeat=3))
    zero = (0, 0, 0)
    words.remove(zero)
    for family in combinations(words, 3):
        q0 = bad = hits = 0
        for b in product((0, 1), repeat=3):
            values = {0} | {sum(i*j for i, j in zip(b, w)) for w in family}
            q0 += values == {0}
            bad += max(values) - min(values) > 1
            hits += sum(all(z+x in (0, 1) for x in values) for z in (0, 1))
        assert hits == 8 + q0 - bad
        if bad == 0:
            assert det(list(family)) != 0
    # Verify the projection fibers used for hidden choices.
    for h in range(1, 7):
        for signs in product((-1, 1), repeat=h):
            fibers = Counter()
            for u in product((0, 1), repeat=h):
                key = tuple(u[i]-signs[i]*signs[0]*u[0] for i in range(1, h))
                fibers[key] += 1
            assert Counter(fibers.values()) == Counter([2]+[1]*(2**h-2))
    assert 2*comb(10, 5) < 2**9
    assert 1.024 - .498 * log2(513)/2 < -1
    assert 2 - 8*log2(pi/2) < -2
    assert 16*(1/2000)**2 < .001/4


if __name__ == "__main__":
    check_rows()
    for n in range(1, 6):
        singular, full = direct_counts(n)
        mass = completion_mass(n)
        assert n * mass == full
        if n <= 4:
            signs = sum(det(a) == 0 for a in square(n+1, (-1, 1)))
            assert signs == singular * 2**(n+1)
        print(f"N={n}  singular={singular}  full={full}  total border mass={mass}")
    print("All checks passed.")

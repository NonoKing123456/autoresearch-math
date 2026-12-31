"""Exact small-order tests for the deletion, diagonal and discard arguments."""

from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations, product
from math import comb


def squares(n):
    indices = [(i, j) for i in range(n) for j in range(i, n)]
    for bits in product((0, 1), repeat=len(indices)):
        a = [[0] * n for _ in range(n)]
        for (i, j), value in zip(indices, bits):
            a[i][j] = a[j][i] = value
        yield a


def delete(a, i):
    return [row[:i] + row[i + 1:] for j, row in enumerate(a) if j != i]


def kernel(a):
    """Integer elimination followed by exact back substitution."""
    n = len(a)
    m = [row[:] for row in a]
    pivots = []
    for j in range(n):
        i = len(pivots)
        p = next((k for k in range(i, n) if m[k][j]), None)
        if p is None:
            continue
        m[i], m[p] = m[p], m[i]
        for k in range(i + 1, n):
            if m[k][j]:
                m[k] = [m[i][j] * x - m[k][j] * y for x, y in zip(m[k], m[i])]
        pivots.append(j)
    basis = []
    for free in set(range(n)) - set(pivots):
        v = [0] * n
        v[free] = 1
        for i in reversed(range(len(pivots))):
            j = pivots[i]
            v[j] = -Fraction(dot(m[i], v)) / m[i][j]
        assert all(dot(row, v) == 0 for row in a)
        basis.append(v)
    return basis


def dot(u, v):
    return sum(x * y for x, y in zip(u, v))


def check_deletion(n, singular_previous):
    charged = Counter()
    full = defaultdict(list)
    lower = 0
    singular = 0
    for a in squares(n):
        basis = kernel(a)
        if not basis:
            continue
        singular += 1
        pairs = [(i, j) for i, j in combinations(range(n), 2) if a[i] == a[j]]
        lower += bool(pairs)
        if len(basis) >= 2:
            charged.update(pairs)
            charged.update((i, i) for i in range(n) if not any(a[i]))
        elif all(basis[0]):
            key = tuple(a[i][j] for i, j in combinations(range(n), 2))
            full[key].append((a, basis[0]))
            continue
        for i in range(n):
            active = any(v[i] for v in basis)
            if not active and len(basis) > 1:
                continue
            small = kernel(delete(a, i))
            border = a[i][:i] + a[i][i + 1:]
            if active:
                assert len(small) == len(basis) - 1
                assert all(dot(border, v) == 0 for v in small)
            else:
                assert len(small) in (1, 2)
                assert any(dot(border, v) for v in small) == (len(small) == 2)
    for i in range(n):
        for j in range(i, n):
            assert charged[i, j] == singular_previous
    total = 2 ** (n * (n + 1) // 2)
    assert Fraction(lower, total) >= Fraction(comb(n, 2), 2**n) - n**4 * Fraction(4)**(4-n)
    diagonal_checks = check_diagonals(full.values())
    print(f"N={n}: singular={singular}, scaled diagonal checks={diagonal_checks}")
    return singular


def check_diagonals(groups):
    diagonal_checks = 0
    for group in groups:
        for (a, x), (b, y) in combinations(group, 2):
            n = len(a)
            delta = [b[i][i] - a[i][i] for i in range(n)]
            assert sum(map(bool, delta)) >= 2
            for scale in {Fraction(u) / v for u, v in zip(x, y)}:
                w = [u - scale * v for u, v in zip(x, y)]
                assert any(w)
                for i, row in enumerate(a):
                    image = dot(row, w)
                    assert image == delta[i] * scale * y[i]
                    if not w[i] and delta[i]:
                        assert x[i] == delta[i] * image
                diagonal_checks += 1
    return diagonal_checks


def check_singleton_difference():
    rows = ["101110", "000110", "101101", "111111", "110101", "001111"]
    a = [list(map(int, row)) for row in rows]
    b = [row[:] for row in a]
    b[3][3], b[4][4] = 0, 1
    (x,), (y,) = kernel(a), kernel(b)
    assert all(x) and all(y) and sum(u != v for u, v in zip(x, y)) == 1
    assert check_diagonals([[(a, x), (b, y)]]) == 2
    print("Order-six pair with a singleton difference passed both scalings.")


def determinant(a):
    if not a:
        return 1
    return sum((-1)**j * x * determinant([r[:j] + r[j+1:] for r in a[1:]])
               for j, x in enumerate(a[0]) if x)


def check_discards(m):
    # Use distance one to make the competitor rule nonvacuous in small orders.
    # Include every binary competitor, regardless of its admissibility.
    weight = Fraction()
    discarded = corner_hits = ordered_pairs = minors = 0
    for b in squares(m):
        minors += 1
        den = determinant(b)
        if not den:
            continue
        images = {}
        for z in product((0, 1), repeat=m):
            nums = []
            for j in range(m):
                c = [list(r) for r in b]
                for i in range(m):
                    c[i][j] = z[i]
                nums.append(determinant(c))
            images[z] = nums
        for z, v in images.items():
            if not all(v) or max(map(abs, v)) > abs(den) or dot(z, v) not in (0, den):
                continue
            count = sum(sum(x != y for x, y in zip(v, u)) == 1 for u in images.values())
            if not count:
                continue
            weight += Fraction(1, 1 + sum(abs(x) == abs(den) for x in v))
            discarded += 1
            ordered_pairs += count
            for corner in (0, 1):
                a = [r + [zi] for r, zi in zip(b, z)] + [list(z) + [corner]]
                basis = kernel(a)
                corner_hits += len(basis) == 1 and all(basis[0])
    p = Fraction(discarded, minors * 2**m)
    assert weight / minors <= 2**m * p
    assert p == 2 * Fraction(corner_hits, minors * 2**(m + 1))
    assert ordered_pairs >= discarded
    if m == 2:
        assert discarded == 0  # No full endpoint at order three.
    else:
        assert discarded > 0
    print(f"m={m}: discarded={discarded}, pairs={ordered_pairs}, total weight={weight}")


if __name__ == "__main__":
    previous = 0
    for n in range(1, 6):
        previous = check_deletion(n, previous)
    check_singleton_difference()
    for m in range(1, 5):
        check_discards(m)

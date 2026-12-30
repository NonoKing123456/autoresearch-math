"""Independent finite checks for PROOF_NOTE.md. Run with Python 3.10+."""

from fractions import Fraction as F
from itertools import combinations, product
from math import dist, floor, isclose, sqrt


def solve(matrix, rhs):
    """Solve a square system exactly, returning None for singular systems."""
    n = len(rhs)
    a = [list(map(F, row)) + [F(b)] for row, b in zip(matrix, rhs)]
    for j in range(n):
        i = next((i for i in range(j, n) if a[i][j]), None)
        if i is None:
            return None
        a[i], a[j] = a[j], a[i]
        pivot = a[j][j]
        a[j] = [x / pivot for x in a[j]]
        for i in range(n):
            if i != j and a[i][j]:
                a[i] = [x - a[i][j] * y for x, y in zip(a[i], a[j])]
    return tuple(row[-1] for row in a)


def row_optimum(A):
    """Enumerate vertices by positive rows and binding column constraints."""
    m, n = len(A), len(A[0])
    best = -1
    for r in range(1, min(m, n) + 1):
        for rows in combinations(range(m), r):
            for cols in combinations(range(n), r):
                equations = [[A[i][j] for i in rows] + [-1] for j in cols]
                equations.append([1] * r + [0])
                sol = solve(equations, [0] * r + [1])
                if sol is None or min(sol[:-1]) <= 0 or sol[-1] <= best:
                    continue
                p = [F(0)] * m
                for i, w in zip(rows, sol):
                    p[i] = w
                if all(sum(x * w for x, w in zip(c, p)) >= sol[-1] for c in zip(*A)):
                    best, strategy = sol[-1], p
    assert best >= 0
    return best, strategy


def complement_transpose(A):
    return [tuple(1 - x for x in c) for c in zip(*A)]


def equilibrium(A):
    a, p = row_optimum(A)
    b, q = row_optimum(complement_transpose(A))
    assert a + b == 1
    return a, p, q


def kappa(a):
    return (sqrt(a) + 1 - 2 * a) / sqrt(1 - a)


def check_profile(A, a, p, q):
    k = kappa(a)
    R = sqrt(1 + k * k)
    f = [sqrt(x) for x in q]
    zero = [0.0] * len(q)
    scale = (sqrt(a) + sqrt(1 - a) / k) / sqrt(a)
    atoms = [(w / (1 - a), [scale * x * bit for x, bit in zip(f, row)])
             for row, w in zip(A, p) if w]
    atoms.append((2 - 1 / (1 - a), f))
    assert sum(w for w, _ in atoms) == 2
    for j, x in enumerate(f):
        if x:
            assert sum(w for w, point in atoms if point[j] > 0) == 1
    num = sum(w * dist(point, zero) for w, point in atoms)
    den = sum(w * dist(point, f) for w, point in atoms)
    assert isclose(num / den, R, abs_tol=1e-12, rel_tol=0)
    N = 100003
    pop = [(floor(N * w), point) for w, point in atoms]
    pop.append((2 * N + 1 - sum(count for count, _ in pop), zero))
    assert pop[-1][0] >= 1
    for j in range(len(q)):
        assert sum(count for count, point in pop if point[j] > 0) <= N
    rounded = sum(n * dist(x, zero) for n, x in pop) / sum(n * dist(x, f) for n, x in pop)
    assert R - 0.0002 < rounded <= R + 1e-12


def check_games():
    # Duplicating strategies embeds all smaller games in the square ones.
    for d, expected in [(2, {F(0), F(1, 2), F(1)}),
                        (3, {F(0), F(1, 3), F(1, 2), F(2, 3), F(1)})]:
        values = set()
        for A in product(list(product(range(2), repeat=d)), repeat=d):
            a, p, q = equilibrium(A)
            values.add(a)
            if 0 < a <= F(1, 2):
                check_profile(A, a, p, q)
        assert values == expected
        print(f"{2**(d*d)} games in dimension {d}, values", *sorted(values))
    # Nonuniform equilibrium from a complemented identity and two singleton blocks.
    A = [[0, 1, 1], [1, 0, 1], [1, 1, 0]]
    for _ in range(2):
        A = [row + [0] for row in A] + [[0] * len(A) + [1]]
    a, p, q = equilibrium(A)
    assert a == F(2, 7)
    check_profile(A, a, p, q)
    print("Nonuniform game and odd profile passed")


def check_curvature():
    count = 0
    for i, j in combinations(range(1, 201), 2):
        if i + j <= 201:
            continue
        x, y = i / 201, j / 201
        # Solve the derivative equality directly.
        k = ((1 - y)**-0.5 - (1 - x)**-0.5) / (x**-0.5 - y**-0.5)
        gx = ((1 - x)**-1.5 - k * x**-1.5) / 4
        gy = ((1 - y)**-1.5 - k * y**-1.5) / 4
        test = 4 * (x * gx + (1 - y) * gy)
        assert k > 1 and gx < 0 < gy and test < 0
        assert isclose(test, (1 - x)**-1.5 - k * y**-1.5, abs_tol=1e-10)
        count += 1
    print(f"{count} stationary pairs passed")


def check_gap():
    from decimal import Decimal as D, localcontext
    with localcontext() as ctx:
        ctx.prec = 100
        root = D(3).sqrt()
        target = 1 - root / 2
        b = (root - 1) / 2
        v = F(0)
        for r in range(12):
            a = 1 / (7 + v)
            z = D(a.numerator) / a.denominator
            assert abs(z - target) < D(144)**(-r)
            t = z.sqrt()
            delta = 6 * root - 9 - (1 + t - 2 * z)**2 / (1 - z)
            factored = 4 * (t + root - 1) * (t - b)**2 / (1 + t)
            assert delta > 0 and abs(delta - factored) < D("1e-96")
            v = 1 / (2 + 1 / (6 + v))
    print("Gap factorization and rational approximations passed")


if __name__ == "__main__":
    check_curvature()
    check_games()
    check_gap()

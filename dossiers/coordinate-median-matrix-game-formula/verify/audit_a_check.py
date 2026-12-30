"""Cold audit of the fixed-dimensional median formula. Standard library only."""

from decimal import Decimal, localcontext
from fractions import Fraction
from itertools import combinations, combinations_with_replacement, product
from math import dist, floor, fsum, hypot, isclose, sqrt
from random import Random


def kappa(a):
    return (1 + sqrt(a) - 2 * a) / sqrt(1 - a)


def positive_balance(rows):
    """Solve all column equations, rejecting dependent or inconsistent supports."""
    m = len(rows)
    aug = [[Fraction(x) for x in (*column, 1)] for column in zip(*rows)]
    for j in range(m):
        pivot = next((i for i in range(j, len(aug)) if aug[i][j]), None)
        if pivot is None:
            return None
        aug[j], aug[pivot] = aug[pivot], aug[j]
        aug[j] = [x / aug[j][j] for x in aug[j]]
        for i, row in enumerate(aug):
            if i != j and row[j]:
                aug[i] = [x - row[j] * y for x, y in zip(row, aug[j])]
    weights = tuple(aug[j][-1] for j in range(m))
    if min(weights) > 0 and all(row[-1] == 0 for row in aug[m:]):
        return weights
    return None


def check_balanced_thresholds():
    # Independently solve the relaxed inequality *for k* at each test point.
    # The boundary strata and vertices of total mass greater than two matter.
    for d, vertex_count in enumerate((1, 2, 6, 42), start=1):
        types = list(product((0, 1), repeat=d))[1:]
        vertices = []
        for size in range(1, d + 1):
            for indices in combinations(range(len(types)), size):
                weights = positive_balance([types[i] for i in indices])
                if weights:
                    vertices.append(tuple(zip(indices, map(float, weights))))
        assert len(vertices) == vertex_count
        if d > 2:
            assert max(sum(w for _, w in support) for support in vertices) > 2
        scale = 24
        roots = [sqrt(i / scale) for i in range(scale + 1)]
        largest = 0
        for cuts in combinations_with_replacement(range(scale + 1), d - 1):
            z = [hi - lo for lo, hi in zip((0, *cuts), (*cuts, scale))]
            args = [sum(w for bit, w in zip(row, z) if bit) for row in types]
            for support in vertices:
                constant = fsum(w * (1 - roots[scale - args[i]]) for i, w in support)
                slope = fsum(w * roots[args[i]] for i, w in support)
                largest = max(largest, (2 - constant) / slope)
        # Positive game values are >= 1/d. On [1/4,1/2] kappa decreases.
        assert abs(largest - kappa(1 / max(2, d))) < 2e-13, (d, largest)
        print(f"d={d}: {vertex_count} balance vertices, largest required k={largest:.12f}")


def check_curvature():
    # Specify k and x independently. Locate y on the increasing branch by
    # bisection. A symmetric difference tests descent in the objective itself.
    with localcontext() as ctx:
        ctx.prec = 160
        one = Decimal(1)
        for increment, offset in (("1e-25", "1e-15"), ("1e-30", "0.499"),
                                  ("0.17", "1e-22"), ("2", "0.6")):
            k = one + Decimal(increment)
            power = k ** (Decimal(2) / 3)
            c = power / (one + power)
            x = c - Decimal(offset)

            def derivative(u):
                return one / (one - u).sqrt() + k / u.sqrt()

            target = derivative(x)
            lo, hi = c, one
            for _ in range(410):
                mid = (lo + hi) / 2
                if derivative(mid) < target:
                    lo = mid
                else:
                    hi = mid
            y = (lo + hi) / 2
            assert abs(derivative(y) - target) < Decimal("1e-110")
            weight = (one - y) / x
            step = min(x, one - y, y - x) * Decimal("1e-24") / max(one, weight)

            def g(u):
                return one - (one - u).sqrt() + k * u.sqrt()

            def objective(h):
                return weight * g(x + h) + g(y - weight * h)

            assert objective(step) + objective(-step) < 2 * objective(0)
    print("All four independently located stationary pairs admit strict descent")


def check_splitting():
    # Two equal pieces per report suffice: in each coordinate sort all 2N
    # pieces independently and mark the lowest N, resolving ties at random.
    rng = Random(934183)
    for trial in range(1500):
        d = rng.randrange(2, 5)
        n = rng.choice((1, 3, 5, 11))
        reports = [tuple(rng.choice((-2, 0, 0, 0, 3)) for _ in range(d)) for _ in range(n)]
        median = [sorted(col)[n // 2] for col in zip(*reports)]
        centered = [tuple(x - m for x, m in zip(row, median)) for row in reports]
        pieces = centered * 2
        marks = [[0] * d for _ in pieces]
        for j in range(d):
            order = sorted(range(2 * n), key=lambda i: (pieces[i][j], rng.random()))
            for i in order[:n]:
                assert pieces[i][j] <= 0
                marks[i][j] = 1
            assert all(pieces[i][j] >= 0 for i in order[n:])
        # Integer component squares keep both endpoints exact.
        direction = [rng.randrange(4) for _ in range(d)]
        if not any(direction):
            direction[0] = 1
        norm2 = sum(v * v for v in direction)
        f = [v / sqrt(norm2) for v in direction]
        k = kappa(1 / d)
        ratio = hypot(1, k)
        total = 0.0
        for x, row in zip(pieces, marks):
            u = sum(v * v for v, bit in zip(direction, row) if bit) / norm2
            bound = k * sqrt(u) - sqrt(1 - u)
            assert ratio * dist(x, f) - hypot(*x) >= bound - 1e-13, trial
            total += bound
        assert total >= -1e-12, trial
    print("1500 tied, signed, and degenerate profiles pass the split-report bound")


def three_point_optimum(squared):
    # For an angle >=120 degrees its vertex minimizes. Otherwise use the
    # Fermat point, whose three incident segments meet at 120 degrees.
    a, b, c = sorted(squared)
    if c - a - b >= 0 and (c - a - b) ** 2 >= a * b:
        return sqrt(a) + sqrt(b)
    area_term = 4 * a * b - (a + b - c) ** 2
    return sqrt((a + b + c + sqrt(3 * area_term)) / 2)


def check_small_populations():
    for d in (2, 3, 4):
        locations = list(product((-1, 0, 1), repeat=d))
        squared = [[sum((a - b) ** 2 for a, b in zip(x, y)) for x in locations]
                   for y in locations]
        ceiling = hypot(1, kappa(1 / d))
        if d == 2:
            ceiling = sqrt(20) / 4  # stronger fixed-N planar theorem at N=3
        count = 0
        for i, j, k in combinations_with_replacement(range(len(locations)), 3):
            if i == k:
                continue
            reports = (locations[i], locations[j], locations[k])
            median = tuple(sorted(col)[1] for col in zip(*reports))
            optimum = three_point_optimum((squared[i][j], squared[j][k], squared[i][k]))
            assert fsum(dist(x, median) for x in reports) <= ceiling * optimum + 1e-12
            count += 1
        print(f"d={d}: checked {count} odd grid populations against the analytic optimum")


def check_symmetric_optima():
    # Symmetrizing any optimizer gives an optimizer on the unit diagonal.
    # Bisect its right derivative, including the kink at the comparison point.
    for d in (2, 3, 4):
        a = 1 / d
        axis_radius = sqrt(a) + sqrt(1 - a) / kappa(a)
        projection = axis_radius * sqrt(a)
        height = axis_radius * sqrt(1 - a)
        target = hypot(1, kappa(a))
        for scale in (d - 1, 101, 1000003):
            axes = d * (scale // (d - 1))
            center = scale * (d - 2) // (d - 1)
            zeros = 2 * scale + 1 - axes - center

            def cost(s):
                return axes * hypot(s - projection, height) + center * abs(s - 1) + zeros * s

            lo, hi = 0.0, max(1.0, axis_radius)
            for _ in range(90):
                s = (lo + hi) / 2
                right_slope = (axes * (s - projection) / hypot(s - projection, height)
                               + (center if s >= 1 else -center) + zeros)
                if right_slope < 0:
                    lo = s
                else:
                    hi = s
            ratio = cost(0) / min(cost(lo), cost(hi), cost(1))
            assert ratio <= target + 2e-14
            if scale == 1000003:
                assert target - ratio < 2e-5
    print("Odd identity-game profiles pass against independently minimized symmetric costs")


def append_singleton(matrix, row, col, v):
    old = 1 / (1 + v)
    new = v * old
    augmented = [r + [0] for r in matrix] + [[0] * len(col) + [1]]
    return augmented, [old * x for x in row] + [new], [old * x for x in col] + [new], new


def reciprocal(game, h):
    matrix, row, col, v = append_singleton(*game)
    result = ([[1 - x for x in r] for r in zip(*matrix)], col, row, 1 - v)
    for _ in range(1, h):
        result = append_singleton(*result)
    return result


def check_rounded_game(game):
    matrix, row, col, a = game
    assert sum(row) == sum(col) == 1 and min(*row, *col) >= 0
    assert max(sum(x * w for x, w in zip(r, col)) for r in matrix) == a
    assert min(sum(x * w for x, w in zip(c, row)) for c in zip(*matrix)) == a
    active = [j for j, weight in enumerate(col) if weight]
    f = [sqrt(col[j]) for j in active]
    factor = 1 + sqrt((1 - a) / a) / kappa(a)
    atoms = [(p / (1 - a), [factor * r[j] * v for j, v in zip(active, f)])
             for p, r in zip(row, matrix) if p]
    atoms.append((2 - 1 / (1 - a), f))
    target = hypot(1, kappa(a))
    weighted = fsum(float(w) * hypot(*x) for w, x in atoms)
    comparison = fsum(float(w) * dist(x, f) for w, x in atoms)
    assert isclose(weighted / comparison, target, rel_tol=2e-14)
    for scale in (1, 2, 3, 17, 10000019):
        counts = [floor(scale * w) for w, x in atoms]
        zeros = 2 * scale + 1 - sum(counts)
        assert 1 <= zeros <= len(atoms) + 1
        for j in range(len(f)):
            assert sum(n for n, (_, x) in zip(counts, atoms) if x[j] > 0) <= scale
        numerator = fsum(n * hypot(*x) for n, (_, x) in zip(counts, atoms))
        denominator = zeros * hypot(*f) + fsum(n * dist(x, f) for n, (_, x) in zip(counts, atoms))
        if scale == 10000019:
            assert abs(numerator / denominator - target) < 2e-5


def check_gap_games():
    for d in (2, 3, 4):
        uniform = [Fraction(1, d)] * d
        check_rounded_game(([[int(i == j) for j in range(d)] for i in range(d)],
                            uniform, uniform, uniform[0]))
    base = ([[0]], [Fraction(1)], [Fraction(1)], Fraction(0))
    for r in range(4):
        game = reciprocal(base, 7)
        n = 8 * r + 8
        assert len(game[0]) == n and all(len(row) == n for row in game[0])
        check_rounded_game(game)
        # Exact root isolation for a_* in (0,1/2). On this interval its
        # defining quadratic is strictly decreasing.
        a = game[-1]
        radius = Fraction(1, 144 ** r)
        lo, hi = max(0, a - radius), min(Fraction(1, 2), a + radius)
        assert 4 * lo * lo - 8 * lo + 1 > 0 > 4 * hi * hi - 8 * hi + 1
        base = reciprocal(reciprocal(base, 6), 2)
    print("Both rational game guarantees, odd rounding, and root bounds pass through order 32")


if __name__ == "__main__":
    check_balanced_thresholds()
    check_curvature()
    check_splitting()
    check_small_populations()
    check_symmetric_optima()
    check_gap_games()

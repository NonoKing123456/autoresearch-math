"""Cold audit. Run with python verify/audit_a_check.py (standard library).

Check exact moments of the original walk by two independent enumerations.
Separately test the angular and radial normalization of the planar shell law.
"""

from collections import Counter
from itertools import combinations_with_replacement
from math import acosh, asinh, ceil, cos, fsum, hypot, pi, sin, sqrt


def neighbors(x):
    for i in range(len(x)):
        for step in (-1, 1):
            yield x[:i] + (x[i] + step,) + x[i + 1:]


def direct_moments(origin, horizon, reset, move):
    """Unnormalized range moments from explicit paths, including empty paths."""
    moments = [[0, 0, 0] for _ in range(horizon + 1)]

    def visit(x, seen, time, mass):
        size = len(seen)
        row = moments[time]
        row[0] += mass
        row[1] += mass * size
        row[2] += mass * size**2
        if time < horizon:
            visit(origin, seen, time + 1, mass * reset)
            for y in neighbors(x):
                visit(y, seen | {y}, time + 1, mass * move)

    visit(origin, {origin}, 0, 1)
    return moments


def check_moments(d, horizon, reset, move):
    origin = (0,) * d
    step_weight = 2 * d * move
    denominator = reset + step_weight
    expected = direct_moments(origin, horizon, reset, move)

    # G[j][x] counts j-step ordinary paths, weighted by move**j.
    green = [Counter({origin: 1})]
    for _ in range(horizon):
        layer = Counter()
        for x, count in green[-1].items():
            for y in neighbors(x):
                layer[y] += count * move
        green.append(layer)
    sites = sorted(set().union(*green))
    totals = [denominator**n for n in range(horizon + 1)]
    assert totals == [row[0] for row in expected]

    def vacancy(x, y):
        # Formal series version of (2). The first-hit series H obeys
        # H*(G_0 + G_{y-x}) = G_x + G_y, including coincident sites.
        displacement = tuple(b - a for a, b in zip(x, y))
        divisor = [g[origin] + g[displacement] for g in green]
        first_hit, avoid, renewed = [], [], []
        for n, g in enumerate(green):
            numerator = g[x] + g[y] - sum(
                divisor[j] * first_hit[n-j] for j in range(1, n+1)
            )
            hit, remainder = divmod(numerator, divisor[0])
            assert remainder == 0 and hit >= 0
            first_hit.append(hit)
            avoid.append((step_weight * avoid[-1] if n else 1) - hit)
            # A reset after j ordinary steps starts a fresh walk. The
            # no-reset term is the terminal incomplete excursion.
            renewed.append(avoid[n] + reset * sum(
                avoid[j] * renewed[n-1-j] for j in range(n)
            ))
            assert 0 <= renewed[n] <= totals[n]
        return renewed

    singles = {x: vacancy(x, x) for x in sites}
    pairs = 0
    first = [sum(t - v[n] for v in singles.values()) for n, t in enumerate(totals)]
    second = [0] * len(totals)
    for x, y in combinations_with_replacement(sites, 2):
        empty = singles[x] if x == y else vacancy(x, y)
        pairs += 1
        for n, total in enumerate(totals):
            joint = total - singles[x][n] - singles[y][n] + empty[n]
            assert 0 <= joint <= total
            second[n] += joint * (1 if x == y else 2)
    for n, (total, mean_num, second_num) in enumerate(expected):
        assert first[n] == mean_num and second[n] == second_num, (d, n, reset, move)
        assert total * second[n] - first[n]**2 >= 0
    return pairs


def planar_tau(x, y, q):
    """Explicit solution of the planar supporting-point equation."""
    radius = hypot(x, y)
    if radius == 0:
        return 0.0
    wx, wy = x / radius, y / radius
    # sqrt((q/2)^2 + (v wx)^2) + sqrt((q/2)^2 + (v wy)^2) = 1.
    speed = sqrt((1-q*q) / (1 + sqrt(1 - (wx*wx-wy*wy)**2 * (1-q*q))))
    return x * asinh(2*speed*wx/q) + y * asinh(2*speed*wy/q)


def angular_weight(wx, wy):
    # A nonsymmetric cap tests directional averaging and the polar Jacobian.
    return max(0.0, wx + 0.5*wy - 0.2)**2


def check_shells():
    worst = 0.0
    comparisons = 0
    width = 1.5
    for q in (0.32, 0.74):
        assert abs(planar_tau(1, 0, q) - acosh(2/q-1)) < 1e-14
        assert abs(planar_tau(1, 1, q) - 2*acosh(1/q)) < 1e-14

        def integrand(angle):
            wx, wy = cos(angle), sin(angle)
            return angular_weight(wx, wy) / planar_tau(wx, wy, q)**2

        angles = 8192
        target = width * (2*pi/angles) * fsum(
            integrand((i+0.5)*2*pi/angles) for i in range(angles)
        )
        for radius in (120.25, 197.875):
            # +/- acosh(2/q-1) e_i are feasible supporting tilts, yielding
            # a rigorous bounding box for both translated shell sums.
            bound = ceil((radius+width)/acosh(2/q-1)) + 1
            for dx, dy in ((0, 0), (0.37, 0.58), (-0.5, 0.125)):
                terms = []
                for i in range(-bound, bound + 1):
                    for j in range(-bound, bound + 1):
                        x, y = i+dx, j+dy
                        distance = abs(planar_tau(x, y, q) - radius)
                        if distance < width:
                            length = hypot(x, y)
                            terms.append(angular_weight(x/length, y/length)
                                         * (1 - distance/width))
                error = abs(fsum(terms) / (radius*target) - 1)
                worst = max(worst, error)
                comparisons += 1
                # Finite-size diagnostic only. No convergence rate is assumed.
                assert error < 0.08, (q, radius, dx, dy, error)
    print(f"{comparisons} translated angular shell sums, max relative error {worst:.6f}")


if __name__ == "__main__":
    for d, horizon in ((2, 6), (3, 4)):
        for reset, move in ((1, 8), (2*d, 1), (64, 1)):
            count = check_moments(d, horizon, reset, move)
            print(f"d={d}, p={reset}/{reset + 2*d*move}, {count} site pairs, "
                  f"exact range moments agree for n=0..{horizon}")
    check_shells()

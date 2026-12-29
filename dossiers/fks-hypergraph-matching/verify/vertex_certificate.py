from fractions import Fraction as Q
from itertools import combinations, product


def check(condition, detail):
    if not condition:
        print(f"FAILED: {detail}")
        raise SystemExit(1)


def rational_minimum(rows, objective):
    # Form p(T,Y)=aT²+bTY+cY²+dT+eY+f by finite differences.
    f = objective(0, 0)
    a = (objective(2, 0) - 2 * objective(1, 0) + f) / 2
    c = (objective(0, 2) - 2 * objective(0, 1) + f) / 2
    d, e = objective(1, 0) - a - f, objective(0, 1) - c - f
    b = objective(1, 1) - a - c - d - e - f

    def intersect(first, second):
        i, j, k = first
        u, v, w = second
        det = i * v - j * u
        if det:
            return ((j * w - v * k) / det, (u * k - i * w) / det)
        return None

    # Include all intersections, then solve for zero directional derivative
    # along each supporting line and for zero gradient on the full plane.
    candidates = [intersect(x, y) for x, y in combinations(rows, 2)]
    candidates.append(intersect((2 * a, b, d), (b, 2 * c, e)))
    for i, j, k in rows:
        stationary = (2 * a * j - b * i, b * j - 2 * c * i, d * j - e * i)
        candidates.append(intersect((i, j, k), stationary))
    feasible = [point for point in candidates if point is not None and
                all(i * point[0] + j * point[1] + k >= 0 for i, j, k in rows)]
    if not feasible:
        return None
    return min((objective(*point), point) for point in feasible)


def main():
    tau, p = Q(198789, 200000), Q(2, 3)
    q, r = 3 * tau / 7, 4 * tau / 13
    u, c3, c4, lam, theta, xi, eta = map(Q, (
        '1.76157556', '11.8254964', '12.1194763', '.335619623',
        '-.042376416', '.0914535775', '1.91757933'))
    c = Q(1, 10)
    upper_leaf = 1 - (1 - p) / q
    d = 1 - c / upper_leaf
    check(0 < r < q < p < 1 and 0 < c < upper_leaf < Q(1, 2), 'profile and leaf bounds')
    check(lam >= 0 and eta >= 0 and xi >= max(0, theta / 2), 'global correction signs')
    tails = ((1 - 2 * q * c3 / 12) / 3, (1 - 3 * r * c4 / 12) / 4,
             Q(1, 2) - u / 6 + lam - xi)
    check(min(tails) > 0, f'degree tails {tails}')

    def line(function):
        constant = function(Q(0), Q(0))
        return (function(Q(1), Q(0)) - constant,
                function(Q(0), Q(1)) - constant, constant)

    zero = lambda t, y: Q(0)
    domains = pieces = 0
    best = None
    for m, n, l in product(range(6), range(4), range(4)):
        def mass(t, y):
            return p * t + q * y + r * (1 - t - y)

        def k_value(t, y):
            return (mass(t, y) - 1 + q) / q - c

        masses = (lambda t, y: t, lambda t, y: y, lambda t, y: 1 - t - y)
        constraints = list(masses)
        for count, component in zip((m, n, l), masses):
            if count == 0:
                constraints.append(lambda t, y, component=component: -component(t, y))
        if 1 <= m <= 4:
            constraints.append(lambda t, y: mass(t, y) - (1 - p + p * t / m))

        if m == 1:
            cases = [(zero, [lambda t, y: c - t]),
                     (lambda t, y: t - c, [lambda t, y: t - c])]
        elif m in (3, 4):
            cap = 1 if m == 3 else 3
            cases = [(zero, [lambda t, y: -k_value(t, y)]),
                     (lambda t, y: -cap * k_value(t, y),
                      [k_value, lambda t, y: d * t - cap * k_value(t, y)]),
                     (lambda t, y: -d * t, [lambda t, y: cap * k_value(t, y) - d * t])]
        elif m >= 5:
            cases = [(lambda t, y: -d * t, [])]
        else:
            cases = [(zero, [])]

        found = False
        for correction, extra in cases:
            def objective(t, y):
                t, y = Q(t), Q(y)
                z, load = 1 - t - y, mass(t, y)
                total = Q(m, 2) + Q(n, 3) + Q(l, 4) - 1
                total += u * (m * (Q(1, 2) - load) + p * t / 2)
                if n:
                    total += c3 * y * ((1 + 2 * q * y / n) / 3 - load)
                if l:
                    total += c4 * z * ((1 + 3 * r * z / l) / 4 - load)
                if m:
                    total += lam * (m - 2)
                total += (1 if m >= 3 else -1) * (theta * t - xi * m)
                return total + eta * correction(t, y)

            result = rational_minimum([line(bound) for bound in constraints + extra], objective)
            if result is None:
                continue
            found = True
            pieces += 1
            value, point = result
            check(value >= 0, f'negative excess {value} at counts {(m,n,l)}, (T,Y)={point}')
            row = (value, (m, n, l), point)
            if best is None or row < best:
                best = row
        domains += int(found)

    expected = Q(202104780363491468297083, 135996951278657381250000000000)
    check((domains, pieces) == (91, 133), f'domains={domains}, pieces={pieces}')
    check(best[0] == expected and expected > Q(1, 10**6), f'minimum={best}')
    print(f'Appendix A: {domains} degree domains, {pieces} closed pieces, min={best[0]}')
    print(f'Minimizer counts={best[1]}, (T,Y)={best[2]}; all three degree-tail bounds positive')
    print('ALL CHECKS PASSED')


if __name__ == '__main__':
    main()

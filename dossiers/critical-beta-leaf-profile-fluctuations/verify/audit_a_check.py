"""Cold audit. All checks are deterministic and use only the standard library."""

from collections import Counter
from fractions import Fraction
from functools import cache
from itertools import combinations, product
from math import comb, factorial, fsum, log, log1p, pi, sin
from cmath import exp as cexp


@cache
def harmonic(n):
    return sum((Fraction(1, j) for j in range(1, n + 1)), Fraction())


@cache
def shapes(n):
    """Planar split trees with sibling-leaf masks on each path to the root."""
    if n == 1:
        return [(Fraction(1), ((),))]
    result = []
    for i in range(1, n):
        j = n - i
        left_mask = (1 << i) - 1
        right_mask = ((1 << j) - 1) << i
        split = Fraction(n, 2 * i * j) / harmonic(n - 1)
        for (lp, left), (rp, right) in product(shapes(i), shapes(j)):
            paths = tuple(path + (right_mask,) for path in left)
            paths += tuple(tuple(mask << i for mask in path) + (left_mask,)
                           for path in right)
            result.append((split * lp * rp, paths))
    return result


def pruned_tree_law(n, m):
    """Sample an m-subset and a tag in it, pruning every unary vertex."""
    law = Counter()
    for prob, paths in shapes(n):
        counts = Counter()
        for subset in combinations(range(n), m):
            mask = sum(1 << i for i in subset)
            for tag in subset:
                path = paths[tag]
                depth = sum(bool(group & mask) for group in path)
                counts[depth, len(path)] += 1
        for pair, count in counts.items():
            law[pair] += prob * Fraction(count, m * comb(n, m))
    return law


def ordered_partitions(count):
    """Bitmasks of companions assigned to successively later occupied jumps."""
    if count == 0:
        yield ()
        return
    bit = 1 << (count - 1)
    for groups in ordered_partitions(count - 1):
        for i, group in enumerate(groups):
            yield groups[:i] + (group | bit,) + groups[i + 1:]
        for i in range(len(groups) + 1):
            yield groups[:i] + (bit,) + groups[i:]


@cache
def jump_factor(leave, stay):
    # A specified set of companions leaves. Integrate v^leave (1-v)^stay
    # against dv/v. Integration over the preceding elapsed time contributes
    # 1/H_(leave+stay) from the Laplace transform of the tagged subordinator.
    beta = Fraction(factorial(leave - 1) * factorial(stay),
                    factorial(leave + stay))
    return beta / harmonic(leave + stay)


def check_nested_depths(n):
    laws = [Counter() for _ in range(n)]
    for groups in ordered_partitions(n - 1):
        prob = Fraction(1)
        remaining = n - 1
        for mask in groups:
            leave = mask.bit_count()
            remaining -= leave
            prob *= jump_factor(leave, remaining)
        for r, law in enumerate(laws):
            retained = (1 << r) - 1
            depth = sum(bool(mask & retained) for mask in groups)
            law[depth, len(groups)] += prob
    for m, law in enumerate(laws, start=1):
        assert sum(law.values()) == 1
        assert law == pruned_tree_law(n, m), (n, m)


def check_time_averaging():
    # Integrate the complex, unnormalized time average in (17) directly.
    # Eight-point Gauss-Legendre on each quarter of [0,1], for both times.
    positive = [(0.1834346424956498, 0.3626837833783620),
                (0.5255324099163290, 0.3137066458778873),
                (0.7966664774136267, 0.2223810344533745),
                (0.9602898564975363, 0.1012285362903763)]
    rule = [((2 * panel + 1 + sign * x) / 8, w / 8)
            for panel in range(4) for x, w in positive for sign in (-1, 1)]
    h, baseline = 3.0, 40.0
    for sizes in [(0.0, 0.0), (1e-8, 1.0), (1.0, 2.0), (2.0, 1.0)]:
        for theta in (0.0, 1e-8, -0.22, 0.22, 0.7, pi):
            z = complex(-2 * sin(theta / 2)**2, sin(theta))
            direct = sum(w * v * cexp(z * (baseline - h * (x*sizes[0] + y*sizes[1])))
                         for (x, w), (y, v) in product(rule, repeat=2))
            factored = cexp(z * baseline)
            for size in sizes:
                arg = -z * h * size
                if abs(arg) < 1e-4:
                    factor = sum(arg**k / factorial(k + 1) for k in range(6))
                else:
                    factor = (cexp(arg) - 1) / arg
                factored *= factor
            assert abs(direct - factored) <= 1e-12 * abs(factored), (sizes, theta)


def check_entropy_variance():
    # Independently integrate the squared entropy jump times the dislocation
    # measure. The expected integral of the squared parent masses over all
    # time is one. This yields a quantitative check of nondegeneracy and scale.
    def integrand(x):
        # w=x^2/2 on the unordered half. Jacobian x regularizes w=0.
        if x == 0:
            return 0.0
        w = x*x/2
        entropy = -w * log(w) - (1 - w) * log1p(-w)
        return x * entropy**2 / (w * (1 - w))

    intervals = 8192
    area = fsum((4 if j % 2 else 2) * integrand(j/intervals)
                for j in range(1, intervals))
    area = (area + integrand(0.0) + integrand(1.0)) / (3 * intervals)
    a = pi**2 / 6
    b = 2 * 1.2020569031595942854
    assert abs(area - (b - a)) < 1e-12
    assert 0.280 < area / a**2 < 0.281


if __name__ == "__main__":
    for size in range(1, 8):
        check_nested_depths(size)
    print("Exact joint depth laws from pruned trees and ordered jump occupancies agree for all 28 pairs 1 <= m <= n <= 7.")
    check_time_averaging()
    print("Direct two-jump quadrature agrees with the Fourier time factorization in 24 cases.")
    check_entropy_variance()
    print("Entropy quadratic variation agrees with (2*zeta(3)-zeta(2))/zeta(2)^2.")

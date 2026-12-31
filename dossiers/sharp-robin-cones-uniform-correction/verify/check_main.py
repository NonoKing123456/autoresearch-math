"""Exact arithmetic checks for PROOF_NOTE.md. Run with python verify/check_main.py."""

from fractions import Fraction as Q
from math import comb, factorial


def require_equal(actual, expected, case):
    if actual != expected:
        raise AssertionError((case, actual, expected))


def check_coulomb(n, j, A):
    # z=2kr. Up to normalization the squared radial density is
    # z^n exp(-z) times the square of L_{j-1}^{n-1}(z).
    d = 2 * j + n - 2
    k = A / d
    m = j - 1
    # Multiply the polynomial by m! to keep the integrals integral.
    coeff = [(-1)**i * comb(m + n - 1, m - i) * (factorial(m) // factorial(i))
             for i in range(m + 1)]
    square = [0] * (2 * m + 1)
    for i, a in enumerate(coeff):
        for h, b in enumerate(coeff):
            square[i + h] += a * b

    def integral(power):
        return sum(a * factorial(n + i + power) for i, a in enumerate(square))

    norm = integral(0)
    inverse = 2 * k * Q(integral(-1), norm)
    first = Q(integral(1), norm) / (2 * k)
    second = Q(integral(2), norm) / (2 * k)**2
    require_equal(inverse, 2 * k**2 / A, (n, j, "inverse"))
    require_equal(first, (3 * d**2 - n * (n - 2)) / (4 * A), (n, j, "first"))
    if not first**2 <= second <= (A * first + 1) / k**2:
        raise AssertionError((n, j, "second moment", second))


def check_ball(n):
    # For the unit ball use the regular radial solution of -Delta u = mu u
    # normalized by u(0)=1. Solve u'(1)-t*u(1)=0 in truncated series.
    radial = [Q(1)]
    for i in range(1, 4):
        radial.append(-radial[-1] / (2 * i * (n + 2 * i - 2)))

    def product(left, right):
        return [sum(left[i] * right[k - i] for i in range(k + 1)) for k in range(4)]

    def residual(mu):
        result = [Q(0)] * 4
        power = [Q(1), Q(0), Q(0), Q(0)]
        for i, a in enumerate(radial):
            term = product(power, [2 * i * a, -a, Q(0), Q(0)])
            result = [x + y for x, y in zip(result, term)]
            power = product(power, mu)
        return result

    mu = [Q(0)] * 4
    for i in range(1, 4):
        mu[i] = -residual(mu)[i] / (2 * radial[1])
    require_equal(residual(mu), [0] * 4, (n, "Robin residual"))
    require_equal(mu[1], -n, (n, "slope"))
    require_equal(mu[2], Q(-n, n + 2), (n, "b"))
    require_equal(mu[3], Q(-4 * n, (n + 2)**2 * (n + 4)), (n, "c"))

    # With x=tan(theta), the spherical cap area integrates
    # x^(n-1)*(1+x^2)^(-(n+1)/2) from 0 to epsilon. The boundary
    # factor is (epsilon/sqrt(1+epsilon^2))^(n-1).
    area_relative = -Q(n * (n + 1), 2 * (n + 2))
    boundary_relative = -Q(n - 1, 2)
    # The axial exponential gives E_1=-(1+epsilon^2)/epsilon^2.
    constant = -1 + 2 * (boundary_relative - area_relative)
    require_equal(constant, mu[2], (n, "circular cone constant"))


if __name__ == "__main__":
    dimensions = (2, 3, 4, 5, 8, 17)
    indices = (1, 2, 3, 7, 16, 41, 100)
    for n in dimensions:
        check_ball(n)
        for j in indices:
            check_coulomb(n, j, Q(13 * n + j, 7))
    print(f"Passed {len(dimensions) * len(indices)} Coulomb moment cases "
          f"and {len(dimensions)} ball and circular cone cases (exact arithmetic).")

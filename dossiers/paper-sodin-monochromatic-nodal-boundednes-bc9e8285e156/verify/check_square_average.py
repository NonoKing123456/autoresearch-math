"""Exact sanity checks for Appendix C. Run with python -I verify/check_square_average.py."""

from fractions import Fraction as F
from functools import lru_cache
from math import ceil, factorial


def check_constants():
    # e < 3 by summing 1/n! <= 2^(1-n) for n >= 2 (strict for n >= 3).
    assert F(3, 12) == F(1, 4)
    assert 2 * F(1, 4) / (1 - F(1, 4)) == F(2, 3)
    assert 3**13 < 4**12
    assert -13 + 6 == -7
    dimension_bound = 2 * 12 + 3  # (2 ceil(12 r) + 1)/r for r >= 1
    far = F(2, 4**2)
    total = F(4 * dimension_bound, 1120) + far
    assert total == F(31, 140) < F(1, 4)
    assert 2 * F(1, 2)**2 == F(1, 2)
    # Both sides of the ceiling jumps, including one extremely near r=1.
    cases = 0
    for j in (12, 13, 23, 24, 25, 1000, 10**30):
        for offset in (-F(1, 10**40), F(0), F(1, 10**40)):
            r = F(j, 12) + offset
            if r < 1:
                continue
            dimension = 2 * ceil(12 * r) + 1
            for T in (1120*r, 1200*r, 10**9*r):
                delta = 4/T
                assert 0 < delta < 1
                assert dimension*delta + 2/(T*delta)**2 <= total
                cases += 1
    print(f"Multiplier bound {total}, {cases} radius and scale checks")


def check_orthogonality():
    # Generate monic Hermite polynomials by the three-term recurrence.
    # Independently integrate products via Gaussian integration by parts.
    polynomials = [{0: 1}, {1: 1}]
    for n in range(1, 12):
        p = {i+1: c for i, c in polynomials[-1].items()}
        for i, c in polynomials[-2].items():
            p[i] = p.get(i, 0) - n*c
        polynomials.append(p)

    cases = 0
    for rho in (-F(1), -F(3, 7), F(0), F(2, 3), F(1)):
        @lru_cache(None)
        def moment(i, j):
            if i == 0:
                return (j-1)*moment(0, j-2) if j >= 2 else int(j == 0)
            a = (i-1)*moment(i-2, j) if i >= 2 else 0
            b = rho*j*moment(i-1, j-1) if j else 0
            return a+b

        for n, p in enumerate(polynomials):
            for m, q in enumerate(polynomials):
                value = sum(a*b*moment(i, j)
                            for i, a in p.items() for j, b in q.items())
                expected = factorial(n)*rho**n if n == m else 0
                assert value == expected, (rho, m, n, value, expected)
                cases += 1
    print(f"Gaussian degree identity verified in {cases} cases")


if __name__ == "__main__":
    check_constants()
    check_orthogonality()

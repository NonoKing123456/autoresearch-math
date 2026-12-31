"""Exact checks of Section 5. Only the Python standard library is needed."""

from fractions import Fraction
from itertools import product


def check_identity(p, e, H, delta, u, A, B, a, b):
    """Here A and B stand for A' and B' in the level-three calculation."""
    R = 2 - (e + delta) - u
    lhs = a + (1 + p) * (b + u) + p * H
    line1 = A + B + p * (A - R) + (1 + p) * u + p * H
    line2 = 6 - 3 * delta - 3 * u - (1 - p) * A - p * R + (1 + p) * u + p * H
    line3 = 4 + e - 2 * delta - (1 - p) * u + p * H
    assert line1 - lhs == (A + B - a - b) + p * (A - R - b)
    assert line2 - line1 == 3 * (2 - delta - u) - (2 * A + B)
    assert line3 - line2 == (1 - p) * (A - R)
    assert 4 + p - line3 == (p - e - p * H) + 2 * delta + (1 - p) * u
    assert 3 * (1 + p) - (4 + p) == 2 * p - 1


def check_boundary(t):
    # Approach equality in both strict inequalities as t increases.
    p = Fraction(t, 2 * t - 1)
    gap = p - Fraction(1, 2)
    e = p - gap / 2
    delta = 2 * e - 1
    H = gap / (4 * p)
    u = Fraction(1, t)
    R = 2 - e - delta - u
    A = R
    B = 3 * (2 - delta - u) - 2 * A
    a, b = A + B, 0
    assert min(R, B, delta, H) > 0 and e + p * H < p
    check_identity(p, e, H, delta, u, A, B, a, b)
    assert a + (1 + p) * (b + u) + p * H < 4 + p < 3 * (1 + p)


if __name__ == "__main__":
    # The identities are affine in each variable separately. Agreement at
    # all binary vertices implies agreement everywhere by interpolation.
    for vertex in product((0, 1), repeat=9):
        check_identity(*vertex)
    print("All five gap identities passed on all 512 binary vertices.")
    for t in [*range(4, 1001), 10**6, 10**20, 10**100]:
        check_boundary(t)
    print("Strict bounds passed on 1000 rational boundary tests.")

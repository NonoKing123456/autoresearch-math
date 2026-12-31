"""Exact arithmetic checks for the finite remainder under (1b)."""

from fractions import Fraction as Q
from itertools import product


def charge(x):
    delta = abs(x - 1)
    return delta if delta < Q(1, 2) else 1


def check_local(r):
    """Check eligibility, cell charges, and the gain used in (9)."""
    levels = (0, Q(1, r), Q(2, r), Q(3, r), Q(1, 2), 1 - Q(1, r), 1)
    scaled = (Q(1, r), Q(1, 2), Q(1, 2) + Q(1, r), 1 - Q(1, r),
              Q(1), 1 + Q(1, r), Q(3, 2), 2 - Q(1, r))
    count = moves = 0
    for a, b, p, left, right in product(levels, levels, levels, scaled, scaled):
        count += 1
        g = a + b + p - 2
        scaled_gap = 0
        if g > Q(2, r) and max(abs(left-1), abs(right-1)) < Q(1, 2):
            moves += 1
            assert min(left, right) > Q(1, r)
            assert min(p * left, b * right) >= Q(1, r)
            scaled_gap = max(0, (p + a - 1) * left + (b - 1) * right)
        assert g <= scaled_gap + Q(2, r) + charge(left) + charge(right)
    assert 0 < moves < count
    return count, moves


def check_bounds(r):
    n = r * r
    R = Q(r, 2) + Q(3, 4)
    lam = (Q(3, 2) * r - R + 1) / R
    assert lam <= 2 and n / R - lam * r == -r / (4 * R)
    assert 1 + R * 3 * r / n <= 3
    assert 3 * n / ((R - 1) * R) <= 13
    assert 79 * R / n <= Q(42, r)
    assert n / R >= Q(196, 100)*r
    for t in (R + Q(1, n), Q(3*r, 4) - Q(1, n), Q(3*r, 4),
              Q(r), Q(r+1), Q(n)):
        for y in (t/n, (1+t/n)/2, Q(1)):
            v = (1-y) * (1-R/t)
            assert charge(r*y/t) <= 4*abs(t/r-1) + 16*v
    # Check the final maximization on both sides of the vertex.
    c = Q(196, 100)
    for z, rg, sign in product((0, 1, 5, 10/c, 6, 50), (0, 3, 6), (-1, 1)):
        h = r + sign * (4 + 2*z)
        bound = n/R - lam*h + (2-r)*rg + 19 + 16*z - r/R*z*z
        assert bound <= 27 + 100/c - c*(z-10/c)**2 < 79


if __name__ == "__main__":
    for r in (1000, 1001, 10**4, 10**6):
        check_bounds(r)
        count, moves = check_local(r)
        print(f"r={r}: {count} local cases, {moves} feasible moves, bounds passed")

"""Deterministic checks for the moving rectangle in Section 5.

The Poisson intensities checked here concern the proposed limit measure.
No independence of the finite walk's visits is assumed.
"""

from bisect import bisect_left
from itertools import accumulate
from math import exp, isclose, log, pi


def first_index(n, p, q):
    """Compute ceil(n**(p/q)) without floating-point rounding at powers."""
    lo, hi = 0, n
    target = n**p
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if mid**q < target:
            lo = mid
        else:
            hi = mid
    assert (hi - 1)**q < target <= hi**q
    return hi


def void(s, b):
    return exp(-(2 / pi) * (1 - s) * (2 * b))


def check_clock():
    for n in (63, 64, 65, 9999, 10000, 10001, 131071):
        harmonic = list(accumulate(1 / k for k in range(1, n + 1)))
        clock = [value / harmonic[-1] for value in harmonic]
        for p, q in ((1, 10), (1, 3), (1, 2), (2, 3), (9, 10)):
            m = first_index(n, p, q)
            s = clock[m - 1]
            assert bisect_left(clock, s) + 1 == m
            for z in (0.01, 1, 3.5):
                b = z * harmonic[-1] / log(n)
                assert isclose(b / harmonic[-1], z / log(n))
                for factor in (0.99, 1.01):
                    distance = factor * z / log(n)
                    for j in (m - 1, m, n):
                        direct = j**q >= n**p and log(n) * distance <= z
                        mapped = clock[j - 1] >= s and harmonic[-1] * distance <= b
                        assert direct == mapped


def check_squeeze():
    # Use log(k+1) <= H_k <= 1+log(k) to cover extremely large N.
    for n in (10**400 - 1, 10**400, 10**400 + 1):
        for p, q in ((1, 100), (1, 2), (99, 100)):
            eps = p / q
            # At these three adjacent integers, use the known perfect
            # power to bracket the root, then verify both inequalities.
            m = 10**(400 * p // q) + int(n > 10**400)
            assert (m - 1)**q < n**p <= m**q
            low_s = log(m + 1) / (1 + log(n))
            high_s = (1 + log(m)) / log(n + 1)
            h = 0.005
            assert eps - h < low_s <= high_s < eps + h
            for z in (0.01, 1, 3.5):
                low_b = z * log(n + 1) / log(n)
                high_b = z * (1 + log(n)) / log(n)
                assert z - h < low_b <= high_b < z + h
                outer = void(eps - h, z + h)
                inner = void(eps + h, z - h)
                assert outer < void(low_s, high_b) <= void(high_s, low_b) < inner
                assert outer < exp(-4 * (1 - eps) * z / pi) < inner


if __name__ == "__main__":
    check_clock()
    check_squeeze()
    print("Cutoff, spatial scaling, rectangle inclusions and void bounds passed.")

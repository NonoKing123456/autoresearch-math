"""Check the conditional parity formula and both halves of Fourier inversion.

Use finite Bernoulli sums with known distributions. The mixtures deliberately
correlate the exposed count, the exposed parity, and the conditional intensity.
Only the Python standard library is needed.
"""
from cmath import exp
from collections import defaultdict
from itertools import product
from math import cos, pi, prod, sin, sqrt


# (mixture weight, M + 2J, D0, conditional probabilities)
CASES = (
    ((1.0, 7, 0, (0.0, 0.0)),),
    ((0.4, 7, 0, (0.0, 0.25, 1.0)), (0.6, 10, 1, (0.5, 0.01))),
    ((0.3, 5, 0, ()), (0.7, 13, 2, (0.001, 0.03, 0.4, 0.75))),
)


def check(mixture):
    pmf = defaultdict(float)
    for mass, a, d0, ps in mixture:
        for bits in product((0, 1), repeat=len(ps)):
            prob = prod(p if bit else 1 - p for p, bit in zip(ps, bits))
            n = a - sum(bits)
            assert (n + d0 + sum(bits)) % 2 == 1
            pmf[n] += mass * prob
    assert abs(sum(pmf.values()) - 1) < 1e-14
    mu = sum(n * w for n, w in pmf.items())
    # Arbitrary positive scale in the deterministic case.
    scale = sqrt(sum((n - mu)**2 * w for n, w in pmf.items())) or 1

    def transforms(s):
        t = s / scale
        ordinary = sum(w * exp(1j*t*(n-mu)) for n, w in pmf.items())
        direct = sum((-1)**n * w * exp(1j*t*(n-mu)) for n, w in pmf.items())
        conditional = 0j
        for mass, a, d0, ps in mixture:
            factors = prod(1-p-p*exp(-1j*t) for p in ps)
            variance = sum(p*(1-p) for p in ps)
            assert abs(factors) <= exp(-2*cos(t/2)**2 * variance).real + 1e-14
            conditional -= mass * (-1)**d0 * exp(1j*t*(a-mu)) * factors
        assert abs(conditional - direct) < 1e-13
        return ordinary, conditional

    # Combining the two half-period grids gives a full discrete Fourier
    # transform. Its length exceeds every |n-k| below, so there is no aliasing.
    half = 64
    step = pi * scale / half
    grid = [(j-half//2)*step for j in range(half)]
    values = [transforms(s) for s in grid]
    for k in range(-20, 40):
        integral = sum(exp(-1j*s*(k-mu)/scale) * (a + (-1)**k*c)
                       for s, (a, c) in zip(grid, values)) * step/(2*pi)
        assert abs(integral - scale*pmf.get(k, 0)) < 1e-13


if __name__ == "__main__":
    for mixture in CASES:
        check(mixture)
    for p in (0.01, 0.25, 0.5):
        for j in range(201):
            t = j*pi/100
            squared = abs(p*exp(1j*t)+(1-p)*exp(3j*t))**2
            assert squared <= 1-4*p*p*sin(t)**2 + 1e-14
    print("Conditional parity, damping and two-half-period inversion passed.")

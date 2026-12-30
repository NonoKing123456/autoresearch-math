"""Sanity checks for Sections 2 and 6 of PROOF_NOTE.md. Standard library only."""

from fractions import Fraction
from itertools import combinations_with_replacement
from math import exp, hypot, prod
from random import Random


def check_matrices():
    count = 0
    for n in range(2, 8):
        for weights in combinations_with_replacement((0, 1, 2, 3, 10, 10**8), n):
            total = sum(weights)
            if not total:
                continue
            a = [Fraction(n * x, total) for x in weights]
            det = prod(a)
            error = sum((x - 1) ** 2 for x in a)
            assert 0 <= det <= 1
            assert error <= n**3 * (1 - det)
            if det:
                assert sum(1 / x for x in a) >= n
                inv_error = sum((1 / x - 1) ** 2 for x in a)
                assert det**2 * inv_error <= n ** (2 * n - 2) * error
            count += 1
    print(f"{count} exact trace-normalized spectra passed.")


def check_ellipsoids():
    rng = Random(107)
    count = 0
    worst = 0.0
    for n in (2, 3, 4, 9, 32):
        directions = [[float(i == j) for i in range(n)] for j in range(n)]
        for _ in range(80):
            direction = [rng.gauss(0, 1) for _ in range(n)]
            norm = hypot(*direction)
            directions.append([x / norm for x in direction])
        for xi in directions:
            for s in (-0.25, -0.02, -1e-4, 1e-4, 0.02, 0.25):
                axes = [exp(s), exp(-s)] + [1.0] * (n - 2)
                x = [a * z for a, z in zip(axes, xi)]
                normal = [y / a**2 for y, a in zip(x, axes)]
                norm = hypot(*normal)
                normal = [z / norm for z in normal]
                for beta in (1, 1.1, 2, 100, 1e5, 1e12):
                    c = (1 + beta) / (n * (2 + beta))
                    value = 1 / (n * beta) + (1 - sum(y**2 for y in x)) / (2 * n)
                    value += s * c * (x[0] ** 2 - x[1] ** 2)
                    grad = [-y / n for y in x]
                    grad[0] += 2 * s * c * x[0]
                    grad[1] -= 2 * s * c * x[1]
                    flux = sum(g * z for g, z in zip(grad, normal))
                    ratio = n * abs(flux + beta * value) / (beta * s**2)
                    assert ratio < 10, (n, s, beta, xi, ratio)
                    worst = max(worst, ratio)
                    count += 1
    print(f"{count} sampled boundary residuals passed. Max n|residual|/(beta*s^2) = {worst:.6g}")


if __name__ == "__main__":
    check_matrices()
    check_ellipsoids()

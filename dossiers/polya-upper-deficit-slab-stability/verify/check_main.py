"""Numerical and exact sanity checks for PROOF_NOTE.md. Python standard library."""

from fractions import Fraction as Q
from math import fsum, hypot, isclose, pi, tanh
from random import Random


A = pi**2 / 4


def rectangles():
    # On (-L,L) x (-1,1), expand the constant forcing in odd cosine
    # modes of y. Mode k contributes 32/(pi*k)^4 times
    # (1 - tanh(pi*k*L/2)/(pi*k*L/2)) to T/V. Sum the first terms
    # exactly as 1/3 and bound the omitted correction by an integral.
    cutoff = 1001
    for length in (1, 1.01, 2, 4, 8, 64, 1024, 10**6):
        beta = 1 / length
        loss = 64 / pi**5 * fsum(
            tanh(pi * k * length / 2) / k**5 for k in range(1, cutoff + 1, 2)
        )
        tail = 64 / pi**5 / (4 * cutoff**4)
        # loss = (1/3 - T/V)/beta up to the series tail
        for normalized_loss in (loss, loss + tail):
            ratio = A * ((1 + beta**2) * normalized_loss - beta / 3)
            assert 3 / 256 <= normalized_loss <= 2 / 3
            assert 0 < ratio <= 2 * A / 3
        print(f"rectangle L={length:9g}  D/beta={ratio:.9f}")


def boxes():
    # For inradius-one boxes with half-sides b_i the normalized volume
    # of the inner body is prod_i (1-s/b_i). Its negative derivative
    # is p(s)/V. Check the distance argument with exact arithmetic.
    rng = Random(21)
    count = 0
    for n in (2, 3, 4, 6, 9, 12):
        for trial in range(32):
            sides = [1] + [rng.choice([1, 2, 5, 23, 1000, 10**7]) for _ in range(n - 1)]
            if trial == 0:
                sides = [1] * n
            if trial == 1:
                sides = [1] + [8 * (n - 1)] * (n - 1)
            coeff = [Q(1)]
            for b in sides:
                coeff = [x - y / b for x, y in zip(coeff + [Q(0)], [Q(0)] + coeff)]
            p = [-i * coeff[i] for i in range(1, n + 1)]
            beta = p[0] - 1
            assert 0 < beta <= n - 1
            assert sum(c / (i + 1) for i, c in enumerate(p)) == 1
            distance_deficit = Q(1, 3) - sum(c / (i + 3) for i, c in enumerate(p))
            assert distance_deficit >= Q(3, 256 * (n - 1)) * beta

            def loss(s):
                return p[0] - sum(c * s**i for i, c in enumerate(p))

            for s in (Q(1, 3), Q(9, 10), Q(9999, 10000)):
                r = s / (2 * (n - 1))
                assert 0 < loss(r) <= loss(s) / 2
            if beta <= Q(1, 8):
                assert loss(1 - 4 * beta) <= p[0] / 4
                assert loss(Q(1, 2)) <= 2 * beta * p[0]
            count += 1
    print(f"exact box checks passed for {count} cases")


def tapered():
    # Compute area and perimeter independently from vertices. Compare
    # the lower bound in Section 7 to an inscribed box upper bound.
    for n in (2, 3, 5, 12):
        for length in (2, 4, 8, 16, 64, 256, 4096, 65536):
            h = 1 - 1 / length
            vertices = [(0, 1), (-length, h), (-length, -h),
                        (0, -1), (length, -h), (length, h)]
            edges = list(zip(vertices, vertices[1:] + vertices[:1]))
            area = fsum(x * v - y * u for (x, y), (u, v) in edges) / 2
            perimeter = fsum(hypot(x - u, y - v) for (x, y), (u, v) in edges)
            radius = min(
                (x * v - y * u) / hypot(x - u, y - v)
                for (x, y), (u, v) in edges
            )
            direct = radius * (perimeter / area + (n - 2) / length) - 1
            beta = (2 + 4 * h * radius) / (4 * length - 2) + (n - 2) * radius / length
            assert isclose(direct, beta, abs_tol=1e-14)
            assert 0.5 <= beta * length <= n
            assert abs(beta * length - (n - 0.5)) <= n / length
            scale = length ** (-4 / 3)
            lower = (scale / 64 - A * length**-4) * radius**2
            upper = A * (radius**2 * ((1 - scale)**-2 + scale + (n - 2) / length**2) - 1)
            assert lower <= upper
            if length >= 16:
                assert scale / 128 <= lower <= upper <= A * (n + 4) * scale
        print(f"tapered strip checks passed in dimension {n}")


if __name__ == "__main__":
    rectangles()
    boxes()
    tapered()

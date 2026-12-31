"""Numerical checks using the defining maximum and vertex-set Hausdorff distance.

Run with python verify/check_main.py. No third-party packages are needed.
"""

from cmath import exp
from math import cos, pi, sin, sqrt
from random import Random


def det(x, y):
    return x.real * y.imag - x.imag * y.real


def dilation(poly, x, y):
    return max(abs(det(z, y)) + abs(det(x, z)) for z in poly) / abs(det(x, y))


def distance(x, y, a, b):
    # Antipodal symmetry reduces each directed Hausdorff maximum to two points.
    def nearest(z, u, v):
        return min(abs(z - u), abs(z + u), abs(z - v), abs(z + v))

    return max(nearest(x, a, b), nearest(y, a, b),
               nearest(a, x, y), nearest(b, x, y))


def check(n, rng):
    t = pi / n
    c, s = cos(t), sin(t)
    alpha = 2 * t * round(n / 8)
    C, S = cos(alpha), sin(alpha)
    L = C + 0.5 / C
    u0, v0 = s * S / (c * L), s * C / L
    K = c * C * u0
    h = 1 - s * u0 / 2 + u0 * v0 / 4
    sharp = s * min(c * C, S) / (2 * c * h)
    tol = 2e-12
    assert abs(u0 + v0 - s) < tol
    poly = [exp(2j * t * k) for k in range(n)]
    normals = [z * exp(1j * t) for z in poly]
    A = (1 + 0j, 1j * c)
    B = ((1 + 1j * c) / L, (-1 + 1j * c) / L)
    # Both original sets are invariant under conjugation and central inversion.
    orbit = [(z * a, z * b) for z in poly[:n // 2] for a, b in (A, B)]

    def chart(u, v):
        return 1 + u * complex(-s, c), complex(-v, c)

    def rho(x, y):
        return min(distance(x, y, a, b) for a, b in orbit)

    for pair in (A, B, chart(u0, v0), chart(s, s)):
        for z in pair:
            assert abs(max((z * w.conjugate()).real for w in normals) - c) < tol
        assert abs(dilation(poly, *pair) - L) < tol
        assert rho(*pair) < tol

    mid = chart(u0 / 2, v0 / 2)
    gap = dilation(poly, *mid) - L
    radius = rho(*mid)
    assert abs(gap * det(*mid) - K * s / 4) < tol
    assert abs(radius - max(u0, v0) / 2) < tol
    assert abs(gap - sharp * radius) < tol
    best = gap / (t * radius)
    count = 0

    def test(x, y):
        nonlocal best, count
        if abs(det(x, y)) < 1e-12:
            return
        r = rho(x, y)
        d = dilation(poly, x, y) - L
        assert d >= sharp * r - tol, (n, x, y, d, sharp * r)
        if r * t > 1e-9:
            best = min(best, d / (r * t))
        count += 1

    # Sample the edge rectangle, the A-to-B segment and its reflection.
    for k in range(17):
        for j in range(17):
            test(*chart(s * k / 8, s * (j / 8 - 1)))
    for a in [k / 40 for k in range(41)] + [10.0 ** -k for k in range(2, 12)]:
        for z in (a, 1 - a):
            x, y = chart(z * u0, z * v0)
            gap_on_segment = dilation(poly, x, y) - L
            assert abs(det(x, y) * gap_on_segment - K * s * z * (1 - z)) < tol
            for offset in (0, 1e-8, -1e-8):
                u, v = z * u0, (z + offset) * v0
                test(*chart(u, v))
                test(*chart(s - v, s - u))

    # Place the second point on arbitrary edges, including neighboring charts.
    for j in range(200):
        k = n // 4 + j % 6 - 2 if j < 100 else rng.randrange(n)
        a = rng.random()
        y = (1 - a) * poly[k] + a * poly[(k + 1) % n]
        test(chart(2 * s * rng.random(), 0)[0], y)
    print(f"{n:5d} {count:6d} {sharp/t:12.8f} {best:12.8f} {gap/(t*radius):12.8f}")


if __name__ == "__main__":
    print("    n  cases      sharp/t  sample min/t   midpoint/t")
    rng = Random(73)
    for n in (10, 14, 18, 22, 26, 30, 50, 54, 130, 134, 514, 518):
        check(n, rng)
    print(f"Target limit {1/(2*sqrt(2)):.8f}")

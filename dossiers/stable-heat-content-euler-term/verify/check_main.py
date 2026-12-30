"""Deterministic checks of the second variation and the switching estimate.

Run with Python 3. No external packages or project imports are required.
"""

from math import asin, cos, fsum, hypot, pi, sin, sqrt


def hull_area(points):
    """Monotone chain, including repeated points and collinear input."""
    points = sorted(set(points))
    if len(points) < 3:
        return 0.0

    def cross(a, b):
        return a[0] * b[1] - a[1] * b[0]

    def chain(seq):
        out = []
        for p in seq:
            while len(out) >= 2:
                a, b = out[-2:]
                if cross(a, b) + cross(b, p) + cross(p, a) > 0:
                    break
                out.pop()
            out.append(p)
        return out[:-1]

    ring = chain(points) + chain(reversed(points))
    return abs(fsum(cross(a, b) for a, b in zip(ring, ring[1:] + ring[:1]))) / 2


def circle_residual(points, eps, outer, inner=0.0, samples=32768):
    """Compute (linear term - loss)/eps^2 by intersecting radial intervals.

    Rotating the constellation preserves both terms in a round domain.
    """
    assert (0, 0) in points
    scaled = [(eps*x, eps*y) for x, y in points]
    radius = max(hypot(x, y) for x, y in scaled)
    assert 2*radius < outer - inner and (inner == 0 or radius < inner)

    def radial(theta):
        c, s = cos(theta), sin(theta)
        ho = hi = do = di = 0.0
        for x, y in scaled:
            p, q2 = x*c + y*s, (y*c - x*s)**2
            ho = max(ho, p)
            do = max(do, p + q2/(outer + sqrt(outer**2 - q2)))
            if inner:
                hi = max(hi, -p)
                di = max(di, -p - q2/(inner + sqrt(inner**2 - q2)))
        return outer*(ho-do) + do**2/2 + inner*(hi-di) - di**2/2

    step = 2*pi / samples
    return step * fsum(radial(step*(k+0.5)) for k in range(samples)) / eps**2


def check_circles():
    cases = [
        [(0, 0)],
        [(0, 0), (1, 0), (-1, 0)],
        [(0, 0), (1, 0), (0, 1)],
        [(0, 0), (1, 0), (1, 1), (0, 1), (0.25, 0.5), (0, 0)],
        [(0, 0), (2, 1), (-1, 1), (1, -1), (0.125, 0.25)],
    ]
    for points in cases:
        area = hull_area(points)
        for inner in [0.0, 1.0]:
            limit = area if inner == 0 else 0
            values = [circle_residual(points, eps, 3.0, inner)
                      for eps in (0.08, 0.01, 0.001)]
            print(f"inner={inner:g}  target={limit:g}  residuals={values}")
            assert abs(values[-1] - limit) < 0.015
    # Exact area difference of two disks with centers d apart.
    d, b = 0.4, 3.0
    loss = 2*b*b*asin(d/(2*b)) + d*sqrt(4*b*b - d*d)/2
    exact = (2*b*d - loss)/d**2
    assert abs(circle_residual([(0, 0), (1, 0)], d, b) - exact) < 2e-7


def check_switch():
    # Test the scalar inequality for both curvature signs and either
    # ordering of the cluster radius r and the quadratic scale j^2.
    def shift(x, a):
        return max(x+a, 0) - max(x, 0)

    for j in (0.4, 0.05, 0.001):
        for r in (j**3, j**2, 0.3*j, 2*j):
            for sign in (-1, 1):
                for k in range(4096):
                    angle = 2*pi*k / 4096
                    p = j*cos(angle)
                    a = sign*(j*sin(angle))**2
                    for delta in (-2*r, 2*r):
                        value = abs(shift(p+delta, a) - shift(p, a))
                        bound = min(2*r, abs(a)) if abs(p) <= abs(a)+2*r else 0
                        assert value <= bound + 1e-14


if __name__ == "__main__":
    check_circles()
    check_switch()
    print("All checks passed.")

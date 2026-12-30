"""Numerical checks of PROOF_NOTE.md using only the Python standard library.

Run with python verify/check_main.py. Integrate the original distance over
polygon edges, independently of the asymptotic splitting in the proof.
The tolerances are for diagnostics, not rigorous interval enclosures.
"""

from itertools import combinations
from math import asinh, dist, fsum, hypot, log
from random import Random


def integrate_unit(func, tol=5e-16):
    """Adaptive Simpson integration with error estimation by bisection."""
    def refine(a, b, fa, fm, fb, budget, depth):
        m = (a + b) / 2
        fl, fr = func((a + m) / 2), func((m + b) / 2)
        coarse = (b - a) * (fa + 4 * fm + fb) / 6
        fine = (b - a) * (fa + 4 * fl + 2 * fm + 4 * fr + fb) / 12
        if abs(fine - coarse) <= 15 * budget:
            return fine + (fine - coarse) / 15
        if depth == 0:
            raise ArithmeticError("quadrature did not converge")
        return (refine(a, m, fa, fl, fm, budget / 2, depth - 1)
                + refine(m, b, fm, fr, fb, budget / 2, depth - 1))

    return refine(0., 1., func(0.), func(.5), func(1.), tol, 30)


def edge_pair(first, second):
    """Integrate over the second segment exactly for each outer point."""
    # Keep the shorter edge outside to avoid subtracting nearly equal
    # primitives and to scale the quadrature error by its small length.
    if dist(*first) > dist(*second):
        first, second = second, first
    (x, y), (xx, yy) = first
    (a, b), (aa, bb) = second
    length = dist(*second)
    ux, uy = (aa - a) / length, (bb - b) / length

    def inner(t):
        dx, dy = (x - a) + t * (xx - x), (y - b) + t * (yy - y)
        along = dx * ux + dy * uy
        height = abs(dx * uy - dy * ux)

        def primitive(z):
            term = height**2 * asinh(z / height) if height else 0
            return (z * hypot(z, height) + term) / 2

        return primitive(length - along) + primitive(along)

    return dist(*first) * integrate_unit(inner)


def horizontal_pair(first, second):
    """Average projected distance for identical or disjoint x intervals."""
    a, b = sorted(p[0] for p in first)
    c, d = sorted(p[0] for p in second)
    if (a, b) == (c, d):
        mean = (b - a) / 3
    else:
        assert b <= c or d <= a
        mean = abs(a + b - c - d) / 2
    return dist(*first) * dist(*second) * mean


def measure(vertices, width_moment):
    edges = list(zip(vertices, vertices[1:] + vertices[:1]))
    area = abs(fsum(x * v - y * u for (x, y), (u, v) in edges)) / 2
    per = fsum(dist(*edge) for edge in edges)
    energy = fsum([dist(*e)**3 / 3 for e in edges]
                  + [2 * edge_pair(e, f) for e, f in combinations(edges, 2)])
    horiz = fsum(horizontal_pair(e, f) for e in edges for f in edges)
    a = area / per**2
    transverse = (energy - horiz) / area**2 - 2 * width_moment * log(1 / area)
    loss = (per**3 / 6 - horiz) / area**2
    constant = (energy - per**3 / 6) / per**3 / a**2 - 4 * width_moment * log(1 / a)
    return transverse, loss, constant


def capped(w, left, right, cap_ratio):
    # Width w on the central interval. Upper graph heights there range
    # from w*left to w*right. Each end tapers linearly to a single point.
    d = w**2 if cap_ratio == 0 else cap_ratio * w
    vertices = [(0., 0.), (d, w * left), (1 - d, w * right), (1., 0.),
                (1 - d, w * (right - 1)), (d, w * (left - 1))]
    assert max(dist(p, q) for p, q in combinations(vertices, 2)) == 1.
    for (x, y), (u, v), (r, s) in zip(vertices, vertices[1:] + vertices[:1],
                                       vertices[2:] + vertices[:2]):
        assert (u - x) * (s - v) < (v - y) * (r - u)
    return vertices


def check_caps():
    rng = Random(891)
    for n in range(1, 21):
        for _ in range(100):
            slopes = sorted((10**rng.uniform(-10, 10) for _ in range(n)), reverse=True)
            t = rise = mass = moment = 0.
            for v in slopes:
                dt = 10**rng.uniform(-10, 0)
                dm = dt * v**2 / (hypot(1, v) + 1)
                rise += v * dt
                mass += dm
                moment += dm * (t + dt / 2)
                t += dt
            ratio = (mass**2 + 4 * moment) / rise**2
            assert ratio <= 1 + 1e-13
            if n == 1:
                assert abs(ratio - 1) < 1e-13
    print("Passed 2000 monotone step-function cap tests.")


def check_family(name, builder, width_moment, transverse, loss):
    target = (transverse, loss, 2 * (transverse - loss) - 4 * width_moment * log(4))
    print(f"{name:20}   T finite part    horizontal loss    D/a^2 finite part")
    for w in [1e-2, 1e-3, 1e-4, 1e-5]:
        values = measure(builder(w), width_moment)
        print(f"  w={w:.0e}             " + "   ".join(f"{z:15.8f}" for z in values))
    print("  predicted limit       " + "   ".join(f"{z:15.8f}" for z in target))
    assert max(abs(z - goal) for z, goal in zip(values, target)) < .005


if __name__ == "__main__":
    check_caps()
    base = 2 * log(2) - 1
    check_family("rectangle", lambda w: [(0., 0.), (1., 0.), (1., w), (0., w)],
                 1, base, 2)
    for left, right, ratio in [(.5, .5, 0.), (.05, .95, 0.), (.84, .27, .7)]:
        tilt = 2 * (right - left)**2 / 3

        def end_cost(u):
            # The limiting excess masses divided by w are m1 and m2.
            m1 = hypot(ratio, u) - ratio
            m2 = hypot(ratio, 1 - u) - ratio
            return (m1 + m2)**2 + 2 * ratio * (m1 + m2)

        check_family(f"caps {left},{right},{ratio}",
                     lambda w: capped(w, left, right, ratio), 1, base + tilt,
                     end_cost(left) + end_cost(right) + tilt)
    # For the diamond H(x)=4 min(x,1-x), C=0, and integral H^2=4/3.
    check_family("diamond", lambda w: [(0., 0.), (.5, w), (1., 0.), (.5, -w)],
                 4 / 3, 8 * log(2) - 16 / 3, 8 / 3)
    print("All checks passed.")

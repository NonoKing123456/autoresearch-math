"""Exact cold audit, including direct triangle projections and local optimality tests."""

from fractions import Fraction as F
from itertools import combinations, permutations, product
from math import isqrt, lcm, prod
from random import Random


def triangle_projection(point, vertices, mass):
    """Project onto a filled triangle in the metric diag(1, mass)."""
    def inner(a, b):
        return a[0]*b[0] + mass*a[1]*b[1]

    def cross(a, b):
        return a[0]*b[1] - a[1]*b[0]

    if mass == 0:
        coordinates = [v[0] for v in vertices]
        return min(max(coordinates), max(min(coordinates), point[0])), F(0)
    edges = list(zip(vertices, vertices[1:] + vertices[:1]))
    signs = [cross(subtract(b, a), subtract(point, a)) for a, b in edges]
    if min(signs) >= 0 or max(signs) <= 0:
        return point
    candidates = []
    for a, b in edges:
        direction = subtract(b, a)
        parameter = inner(subtract(point, a), direction) / inner(direction, direction)
        parameter = max(0, min(1, parameter))
        candidate = tuple(v + parameter*d for v, d in zip(a, direction))
        delta = subtract(point, candidate)
        candidates.append((inner(delta, delta), candidate))
    return min(candidates)[1]


def audit_adjacent_trajectories():
    """Run GD on an explicit triangle, without prescribing the observed gradients."""
    rng = Random(260731)
    for case in range(240):
        prefix = [F(rng.randrange(9), 4) for _ in range(rng.randrange(5))]
        suffix = [F(rng.randrange(9), 4) for _ in range(rng.randrange(5))]
        if case % 5 == 0:
            suffix = [F(0)] * (case % 4)
        a = 1 + sum(prefix)
        b = 1 + 2*sum(suffix)
        x = F(rng.randrange(1, 21), rng.randrange(1, 12))
        c = (F(1), F(1, 10**12), 1-F(1, 10**12), F(rng.randrange(1, 100), 100))[case % 4]
        y = b*c/x
        mass = x*(b-x*y)/(b+y)
        vertices = [(F(1), F(1)), (-x, F(1)), (c, -y/b)]
        # Zero is on the edge joining the last two vertices. Thus the
        # conjugate of squared norm/2 restricted to the triangle has min 0.
        start = (F(a), a+1+x)
        point = start
        for step in [*prefix, 1+x, 1+y, *suffix]:
            gradient = triangle_projection(point, vertices, mass)
            point = tuple(v-step*g for v, g in zip(point, gradient))
        g, k = triangle_projection(point, vertices, mass)
        doubled = 2*point[0]*g - g*g + mass*(2*point[1]*k-k*k)
        assert doubled == (x*x+mass)*y*y/b, (case, prefix, suffix)
        assert doubled/(start[0]**2+mass*start[1]**2) == (
            (x*x+mass)*y*y/(b*(a*a+mass*(a+1+x)**2))
        )
    print("240 full GD trajectories with exact triangle projection passed.")


def audit_active_witnesses():
    """Certify a strictly increasing scalar lower bound in every local direction."""
    # Near the three-step candidate the four smooth scalar witnesses are
    # 1/(7+2(x+y+z)), (xyz)^2, (yz/(2+x))^2 and y^2/((2+x)^2(3+2z)).
    # The third uses the function with derivative min(w,1), from 2+x:
    # the final point yz stays strictly between zero and one locally.
    # At (d-1,d,1/2), d^2=2, all four equal (1-d/2)^2.
    # Their log-gradients, each multiplied by a positive scalar, are below.
    bounds = F(14142, 10000), F(14143, 10000)
    assert bounds[0]**2 < 2 < bounds[1]**2

    def rows(d):
        return [(-1, -1, -1), (d/2, (d-1)/2, 2-d),
                (-d/2, (1+d)/2, 2+d), (-4*d, 4*(1+d), -2-d)]

    def det3(a, b, c):
        return (a[0]*(b[1]*c[2]-b[2]*c[1]) + a[1]*(b[2]*c[0]-b[0]*c[2])
                + a[2]*(b[0]*c[1]-b[1]*c[0]))

    # Each row is affine in d. Independent endpoint choices enclose
    # each determinant by multilinearity, including its value at sqrt(2).
    # Same-sign nonzero signed minors give a strictly positive linear
    # dependence of four vectors spanning R^3. Their maximum directional
    # derivative is therefore positive in every nonzero direction.
    signs = set()
    for omitted in range(4):
        indices = [i for i in range(4) if i != omitted]
        for endpoints in product(bounds, repeat=3):
            vectors = [rows(d)[i] for d, i in zip(endpoints, indices)]
            minor = (-1)**omitted * det3(*vectors)
            assert minor != 0
            signs.add(minor > 0)
    assert len(signs) == 1
    print("Four active scalar witnesses exclude every nonzero first-order direction at n=3.")


def subtract(a, b):
    return tuple(x - y for x, y in zip(a, b))


def determinant(rows):
    """Fraction-free elimination, with row swaps for zero pivots."""
    m = [list(row) for row in rows]
    sign = previous = 1
    for k in range(len(m) - 1):
        pivot = next((i for i in range(k, len(m)) if m[i][k]), None)
        if pivot is None:
            return 0
        if pivot != k:
            m[k], m[pivot] = m[pivot], m[k]
            sign *= -1
        for i in range(k + 1, len(m)):
            for j in range(k + 1, len(m)):
                m[i][j] = (m[k][k] * m[i][j] - m[i][k] * m[k][j]) // previous
        previous = m[k][k]
    return sign * m[-1][-1]


def vertices(rows):
    # Each row represents c + a.g >= 0 in four gradient variables.
    for active in combinations(rows, 4):
        a = [r[1:] for r in active]
        den = determinant(a)
        if den == 0:
            continue
        nums = [determinant([r[:j] + (-b[0],) + r[j+1:]
                             for r, b in zip(a, active)]) for j in range(4)]
        if all((r[0] * den + sum(x * n for x, n in zip(r[1:], nums))) * den >= 0
               for r in rows):
            yield tuple(F(n, den) for n in nums)


def segment_max(a, b):
    # Maximize 2*x*g-g^2 on a segment of the (terminal point, gradient) plane.
    x, g = a
    dx, dg = subtract(b, a)
    linear = 2 * (x * dg + g * dx - g * dg)
    quadratic = 2 * dx * dg - dg * dg
    ts = [0, 1]
    if quadratic < 0:
        ts.append(max(0, min(1, -linear / (2 * quadratic))))
    return 2 * x * g - g*g + max(t * (linear + t * quadratic) for t in ts)


def scalar_envelope(h):
    # Affine expressions [constant, g0, g1, g2, g3] for g_i and x_i-g_i.
    # In one dimension both g and x-g are nondecreasing. All their common
    # weak orderings, including ties and the star, occur in these 5! cases.
    gradients = [tuple(int(j == i + 1) for j in range(5)) for i in range(4)]
    star = (0,) * 5
    points = [(1, 0, 0, 0, 0)]
    for step, g in zip(h, gradients):
        points.append(subtract(points[-1], [step * u for u in g]))
    residuals = [subtract(x, g) for x, g in zip(points, gradients)]
    order_data = (gradients + [star], residuals + [star])
    best = F(0)
    for order in permutations(range(5)):
        rows = []
        for i, j in zip(order, order[1:]):
            for values in order_data:
                row = subtract(values[j], values[i])
                scale = lcm(*(x.denominator for x in row))
                rows.append(tuple(int(x * scale) for x in row))
        # Bounded by |g_i| <= |x_i| and the iteration from x0=1.
        image = set()
        for g in vertices(rows):
            xn = 1 - sum(step * v for step, v in zip(h, g))
            image.add((xn, g[-1]))
        for a in image:
            best = max(best, segment_max(a, a))
        # The Hessian of 2*x*g-g^2 is indefinite. The maximum over a
        # polygon is on an edge. All edges (also segments) are tested.
        for a, b in combinations(image, 2):
            best = max(best, segment_max(a, b))
    return best


def clipped_value(h, start, lower, upper):
    # A primitive of projection to [lower,upper] is x*g-g^2/2.
    x = start
    for step in h:
        x -= step * min(upper, max(lower, x))
    g = min(upper, max(lower, x))
    return (2*x*g - g*g) / start**2


def planar_value(h):
    x, y = h[0] - 1, h[1] - 1
    b = 1 + 2 * h[2]
    mass = x * (b - x*y) / (b + y)
    assert mass >= 0
    vertices = [(0, 0), (1, 1), (-x, 1), (x*y/b, -y/b)]
    start = (F(1), 2+x)
    point = start

    def dot(u, v):
        return u[0]*v[0] + mass*u[1]*v[1]

    # Independently find a projected vertex at each observed point by
    # testing the normal-cone inequality against every hull generator.
    for i in range(4):
        g = next(v for v in vertices if all(
            dot(subtract(point, v), subtract(w, v)) <= 0 for w in vertices))
        if i < 3:
            point = subtract(point, [h[i]*s for s in g])
    return (2 * dot(point, g) - dot(g, g)) / dot(start, start)


def exceeds_three_step_rate(v):
    # q^2 = 3/2 - sqrt(2).
    gap = F(3, 2) - v
    return gap <= 0 or gap**2 < 2


def stress_pairs():
    # The normalized proposed two-step rate solves the polynomial below in
    # (13/100, 14/100), on which its derivative is strictly negative.
    def poly(r):
        return 16*r**4 + 8*r**3 + 17*r**2 - 10*r + 1

    lo, hi = F("0.13"), F("0.14")
    assert poly(lo) > 0 > poly(hi)
    assert 64*hi**3 + 24*hi**2 + 34*hi < 10
    entries = list(map(F, ["-5", "-1", "0", "0.5", "1", "1.41", "1.5",
                           "1.87", "2", "2.5", "6"]))
    pairs = list(product(entries, repeat=2))
    for scale in [10**3, 10**9]:
        root = isqrt(2*scale**2)
        other = isqrt(9*scale**2 + 8*root*scale)
        for i, j in product([-1, 0, 1], repeat=2):
            pairs.append((F(root+i, scale), F(3*scale+other+j, 4*scale)))
    for h in pairs:
        cap = F(1) / (1 + 2*sum(max(0, v) for v in h))
        values = [clipped_value(h, F(1), 0, cap), prod((1-v)**2 for v in h)]
        if min(h) >= 0:
            for i, s in enumerate(h):
                if s > 1:
                    low = (1-s) / (1+2*sum(h[i+1:]))
                    values.append(clipped_value(h, 1+sum(h[:i]), low, 1))
        v = max(values)
        assert v >= hi or (v > lo and poly(v) < 0), h
    print(f"Strict two-step lower witnesses for {len(pairs)} rational pairs.")


def stress_triples():
    steps = list(map(F, ["-6", "-1", "0", "0.5", "1", "1.41", "1.5",
                         "1.83", "2.41", "3", "5"]))
    triples = list(product(steps, repeat=3))
    # Rational perturbations near the optimizer and the two §9.3 endpoints.
    for scale in [10**3, 10**9]:
        d = F(isqrt(2 * scale**2), scale)
        for base in [(d, 1+d, F(3, 2)),
                     (2*d-1, 1+(1+d)/2, 2-d/2),
                     (2*d-1, 2-d/2, 1+(1+d)/2)]:
            for shift in product([-1, 0, 1], repeat=3):
                triples.append(tuple(a + F(v, scale) for a, v in zip(base, shift)))
    for h in triples:
        cap = F(1) / (1 + 2*sum(max(0, v) for v in h))
        values = [clipped_value(h, F(1), 0, cap)]
        for k in [F(1), F(1, 2)]:
            values.append(k * prod(1-k*s for s in h)**2)
        if min(h) >= 0:
            for i, s in enumerate(h):
                if s > 1:
                    low = (1-s) / (1+2*sum(h[i+1:]))
                    values.append(clipped_value(h, 1+sum(h[:i]), low, 1))
            values.append(clipped_value(h, 1+h[0], -100, 1))
            if h[0] > 1:
                values.append(clipped_value(h, F(1), (1-h[0])/(1+h[1]), 1))
            if min(h[:2]) > 1 and (h[0]-1)*(h[1]-1) <= 1+2*h[2]:
                values.append(planar_value(h))
        assert exceeds_three_step_rate(max(values)), h
    print(f"Strict three-step lower witnesses for {len(triples)} rational triples.")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    for steps, exact, planar in [
        (["1.8", "2.49", "1.23"], F(25, 301), F(22201, 133159)),
        (["1.5", "2.42", "1.41"], F(50, 583), F(10082, 99725)),
    ]:
        h = tuple(map(F, steps))
        assert clipped_value(h, F(1), 0, exact) == exact == scalar_envelope(h)
        assert planar_value(h) == planar and exceeds_three_step_rate(planar)
        assert (F(3, 2) - exact)**2 > 2
        print(f"All 120 scalar orderings: exact value {exact}; planar witness {planar}.")
    stress_pairs()
    stress_triples()
    audit_adjacent_trajectories()
    audit_active_witnesses()

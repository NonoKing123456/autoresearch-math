"""Independent, deterministic numerical audit. Run with python -IS verify/audit_a_check.py.

All polygon calculations use 80-digit Decimal arithmetic. Distances are for
the displayed placements. The lower-bound stress test uses a feasible fit:
if the bound holds there, it holds at the minimum distance for that polygon.
"""
from decimal import Decimal as D, getcontext
from itertools import combinations
from random import Random

getcontext().prec = 80
ZERO, ONE = D(0), D(1)
ELL = ONE / D(3).sqrt()
EPS = D("1e-65")


def sub(p, q):
    return p[0] - q[0], p[1] - q[1]


def dot(p, q):
    return p[0] * q[0] + p[1] * q[1]


def cross(p, q):
    return p[0] * q[1] - p[1] * q[0]


def hull(points):
    def chain(ordered):
        result = []
        for p in ordered:
            while len(result) > 1 and cross(sub(result[-1], result[-2]), sub(p, result[-1])) <= 0:
                result.pop()
            result.append(p)
        return result

    points = sorted(set(points))
    return chain(points)[:-1] + chain(reversed(points))[:-1]


def edges(poly):
    return zip(poly, poly[1:] + poly[:1])


def area(poly):
    return abs(sum(cross(p, q) for p, q in edges(poly))) / 2


def width(poly):
    # Project onto every edge normal, keeping it unnormalized until the end.
    spans = []
    for p, q in edges(poly):
        edge = sub(q, p)
        heights = [cross(edge, x) for x in poly]
        spans.append((max(heights) - min(heights)) / dot(edge, edge).sqrt())
    return min(spans)


def distance(p, poly):
    interior = True
    candidates = []
    for a, b in edges(poly):
        edge, v = sub(b, a), sub(p, a)
        interior &= cross(edge, v) >= 0
        s = min(ONE, max(ZERO, dot(edge, v) / dot(edge, edge)))
        residual = sub(v, (s * edge[0], s * edge[1]))
        candidates.append(dot(residual, residual))
    return ZERO if interior else min(candidates).sqrt()


def hausdorff(a, b):
    return max(max(distance(p, b) for p in a), max(distance(q, a) for q in b))


def triangle(shift, horizontal=ZERO, tangent_half_angle=ZERO):
    v = tangent_half_angle
    c, s = (1-v*v)/(1+v*v), 2*v/(1+v*v)
    return [(horizontal+c*x-s*y, -shift+s*x+c*y)
            for x, y in [(-ELL, ZERO), (ELL, ZERO), (ZERO, ONE)]]


def kite_parameters(t):
    # Recover the two dimensions using monotone bisection of projected widths.
    def root(lo, hi, f):
        assert f(lo) < 0 < f(hi)
        for _ in range(250):
            mid = (lo + hi) / 2
            if f(mid) < 0:
                lo = mid
            else:
                hi = mid
        return (lo + hi) / 2

    h = ONE - t
    radius = root(ELL, ELL + t, lambda x: 2*h*x - (x*x+h*h).sqrt())
    depth = root(t, 2*t, lambda x: (h+x)**2 - ONE - (x/radius)**2)
    return radius, depth


def check_kite(t, radius, depth):
    body = hull([(-radius, ZERO), (radius, ZERO), (ZERO, -depth), (ZERO, ONE-t)])
    assert abs(width(body)-ONE) < EPS
    # Find a feasible axial fit from actual vertex-to-polygon distances.
    lo, hi = ZERO, t
    for _ in range(160):
        mid = (lo+hi)/2
        trial = triangle(mid)
        if distance((ZERO, -depth), trial) > distance(trial[0], body):
            lo = mid
        else:
            hi = mid
    shift = (lo+hi)/2
    d = hausdorff(body, triangle(shift))
    ratio = (area(body)/ELL-ONE-2*d/3)/(d*d)
    assert abs(ratio-D(64)/9) < 5*t
    assert abs((d-t/2)/t**2-D(7)/12) < 2*t
    # Coupled rotations/translations can have competing effects at cubic order.
    for a in (-1, 0, 1):
        for b in (-2, -1, 0, 1, 2):
            for c in (-1, 0, 1):
                trial = triangle(shift+c*t**3, a*t/8, b*t*t/8)
                assert hausdorff(body, trial) >= d-3*t**3
    return ratio


def random_competitor(t, radius, depth, rng, index):
    def number():
        return D(rng.randrange(-1000, 1001))/1000

    # Perturb all three altitudes and the two upper sides, allowing small
    # additional caps. The lower boundary has multiple competing supports.
    base = radius + number()*t*t/3
    apex_x = number()*t*t/3
    h = ONE-t
    points = [(-base, ZERO), (base, ZERO), (apex_x, h)]
    for sign in (-1, 1):
        for f in (D("0.21"), D("0.74")):
            points.append((sign*base*(1-f)+f*apex_x, f*h+(ONE+number())*t*t/12))
    b = depth+number()*t*t
    center = number()*t
    half_face = (ONE+abs(number()))*t if index % 2 == 0 else ZERO
    points.extend((base*(center+sign*half_face), -b) for sign in (-1, 1))
    for f in (D("-0.8"), D("-0.3"), D("0.36"), D("0.91")):
        points.append((base*f, -b*(1-abs(f))+number()*t*t))
    body = hull(points)
    scale = width(body)
    body = [(x/scale, y/scale) for x, y in body]
    base, h, b = base/scale, h/scale, b/scale
    deficit = ONE-h
    p = [(-base, ZERO), (base, ZERO), (apex_x/scale, h)]
    assert max(area(list(tri)) for tri in combinations(body, 3)) <= area(p)+EPS
    assert abs(width(body)-ONE) < EPS and deficit > 0
    deepest = [x for x, y in body if y == -b]
    assert len(deepest) == (2 if half_face else 1)
    assert max(map(abs, deepest)) < 5*deficit*base
    cap = hull([v for v in body if v[1] <= 0])
    cap_height = area(cap)/base
    assert cap_height >= deficit+D("1.5")*deficit**2-10*deficit**3
    d = hausdorff(body, triangle((b+deficit**2/3)/2))
    assert d <= b/2-deficit**2/6+10*deficit**3
    excess = area(body)/ELL-ONE
    assert excess >= 2*d/3+64*d*d/9-12*deficit**3
    return len(deepest)


def main():
    rng = Random(29941)
    count = faces = 0
    for exponent in (2, 3, 5, 8, 12):
        t = ONE / 10**exponent
        radius, depth = kite_parameters(t)
        ratio = check_kite(t, radius, depth)
        for i in range(40):
            faces += random_competitor(t, radius, depth, rng, i) == 2
            count += 1
        print(f"t=1e-{exponent}: axial normalized quadratic coefficient {ratio:.12f}")
    print(f"{count} asymmetric width-one polygons passed, including {faces} flat deepest faces")


if __name__ == "__main__":
    main()

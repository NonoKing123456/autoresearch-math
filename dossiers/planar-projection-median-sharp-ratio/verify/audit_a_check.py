"""Independent audit of the projection-median proof. Run with Python 3.9+.

Constants and the certificate's cosine table are checked with exact arithmetic.
The event integrals use binary64 arithmetic independently of the certificate.
"""

from fractions import Fraction
from itertools import combinations, combinations_with_replacement
from math import acos, atan, atan2, ceil, cos, factorial, floor, fsum, hypot, isqrt, pi, sin, sqrt, tan
from pathlib import Path
from random import Random
from runpy import run_path


C = hypot(1, 2 / pi)
DELTA = 4 / pi - C
RNG = Random(9348701)


def check_constants():
    def atan_interval(q):
        x = Fraction(1, q)
        lower = sum((-1)**j * x**(2*j + 1) / (2*j + 1) for j in range(18))
        return lower, lower + x**37 / 37

    a, b = atan_interval(5)
    d, e = atan_interval(239)
    lo, hi = 16*a - 4*e, 16*b - 4*d
    floor_pi = 314159265358979323846
    assert floor_pi < 10**20 * lo < 10**20 * hi < floor_pi + 1
    assert Fraction("0.6366197723") < 2/hi < 2/lo < Fraction("0.6366197724")
    assert Fraction("1.1854470")**2 < 1 + 4/hi**2 < 1 + 4/lo**2 < Fraction("1.19")**2
    assert (4/lo - Fraction("0.0877925"))**2 < 1 + 4/hi**2
    assert (4/hi)**2 > 1 + 4/lo**2
    assert Fraction("1.58")**28 / factorial(28) < Fraction(1, 10**22)


def check_cosine_table():
    observed = run_path(str(Path(__file__).with_name("check_main.py")))
    m, s, table = (observed[key] for key in ("M", "S", "COS"))
    assert m == 65536 and s == 2**32 and len(table) == 2*m
    scale = 2**96
    grid = [(scale, scale), (-scale, -scale)]
    n = 1
    while n < m:
        # Refine cos(k*pi/n) to cos(k*pi/(2n)) by the positive half-angle
        # square root on [0,pi/2] and exact reflection on [pi/2,pi].
        refined = [(0, 0)] * (2*n+1)
        refined[::2] = grid
        for k in range(1, n, 2):
            lo, hi = grid[k]
            low_root = isqrt(scale*(scale+lo)//2)
            high_root = 1 + isqrt(scale*(scale+hi)//2)
            refined[k] = low_root, high_root
            refined[2*n-k] = -high_root, -low_root
        grid = refined
        n *= 2
    for k, z in enumerate(table):
        lo, hi = grid[min(k, 2*m-k)]
        assert (z-2)*scale < lo*s <= hi*s < (z+2)*scale, k
    print(f"All {len(table)} cosine entries enclosed independently by integer square roots")


def direction(t):
    return complex(cos(t), sin(t))


def dot(x, y):
    return (x.conjugate() * y).real


def order_events(points):
    cuts = {0.0, pi}
    for p, q in combinations(points, 2):
        z = p - q
        if z:
            cuts.add((atan2(z.imag, z.real) + pi/2) % pi)
    return cuts


def projection_median(points):
    # On a rank interval the midpoint median is the projection of one fixed
    # point (the average of the two central inputs for an even population).
    cuts = sorted(order_events(points))
    terms = []
    for a, b in zip(cuts, cuts[1:]):
        u = direction((a+b)/2)
        ordered = sorted(points, key=lambda p: dot(u, p))
        n = len(ordered)
        p = (ordered[n//2] + ordered[(n-1)//2]) / 2
        width = b-a
        terms.append((width*p + sin(width)*u*u*p.conjugate()) / pi)
    return complex(fsum(t.real for t in terms), fsum(t.imag for t in terms))


def triangle_surplus(points, vectors):
    """Integrate 2 E[min_r sum(w_i loss_i)] directly and subtract its baseline."""
    distances = [abs(points[(i+1)%3] - points[(i+2)%3]) for i in range(3)]
    perimeter = sum(distances)
    lambdas = []
    for i, p in enumerate(points):
        a, b = points[(i+1)%3] - p, points[(i+2)%3] - p
        product, inner = abs(a)*abs(b), dot(a, b)
        cross = (a.conjugate()*b).imag
        # Rationalized semiperimeter difference at a nearly flat angle.
        numerator = cross**2/(product-inner) if inner < 0 else product+inner
        lambdas.append(perimeter/(2*numerator))
    weights = [lambdas[(i+1)%3] + lambdas[(i+2)%3] for i in range(3)]
    tilt = sum(w*v for w, v in zip(weights, vectors))
    cuts = order_events(points)
    # A between-projections slope is u.tilt plus 2*prefix_weight-total.
    # Include every nonempty proper prefix, regardless of projection order.
    for size in (1, 2):
        for prefix in combinations(weights, size):
            target = sum(weights) - 2*sum(prefix)
            if abs(tilt) and abs(target) <= abs(tilt):
                offset = acos(target/abs(tilt))
                phase = atan2(tilt.imag, tilt.real)
                for t in (phase-offset, phase+offset):
                    cuts.add(t % pi)  # Complementary prefixes give the opposite sign.
    cuts = sorted(cuts)
    terms = []
    for a, b in zip(cuts, cuts[1:]):
        u = direction((a+b)/2)

        def loss_at(q):
            gaps = [dot(p-q, u) for p in points]
            return fsum(w*(abs(g)-g*dot(v, u)) for w, v, g in zip(weights, vectors, gaps))

        winner = min(points, key=loss_at)
        width = b-a
        for w, v, p in zip(weights, vectors, points):
            gap = p-winner
            x, y = dot(u, gap), dot(1j*u, gap)
            absolute = 2*sin(width/2)*abs(x)
            product = ((width+sin(width))*x*dot(u, v)
                       + (width-sin(width))*y*dot(1j*u, v))/2
            terms.append(2*w*(absolute-product)/pi)
    baseline = DELTA * fsum(w*d for w, d in zip(lambdas, distances))
    return fsum([*terms, -baseline])


def check_triangles():
    equilateral = [direction(2*i*pi/3) for i in range(3)]
    eq = triangle_surplus(equilateral, equilateral)
    assert abs(eq - 3*(C-2/sqrt(3))) < 3e-14
    shapes = [
        (-1+0j, 1+0j, complex(x, h))
        for x in (-1, -.999, -.5, 0, .5, .999, 1)
        for h in (.0004, .005, .25, 1, sqrt(3), 9)
    ]
    for _ in range(120):
        shapes.append((0j, 1+0j, complex(RNG.uniform(-2, 2), 10**RNG.uniform(-2, 1))))
    values = [eq]
    for points in shapes:
        angle = RNG.uniform(-pi, pi)
        center = sum(points)/3
        edge = (points[0]-points[1])/abs(points[0]-points[1])
        # First pair attains equality in the two-point inequality.
        v0, v1 = edge*(1+2j/pi)/C, edge*(-1+2j/pi)/C
        families = [
            [v0, v1, direction(angle)], [v0, v1, v1],
            [direction(angle)]*3,
            [(p-center)/abs(p-center) for p in points],
            [direction(RNG.uniform(-pi, pi)) for _ in points],
        ]
        for vectors in families:
            value = triangle_surplus(points, vectors)
            assert value >= DELTA-1e-7, (points, vectors, value)
            values.append(value)
    print(f"{len(values)} direct triangle integrals passed, smallest surplus {min(values):.12f}")


def check_multisets():
    for n in range(2, 19):
        xs = sorted(RNG.randrange(-9, 10) for _ in range(n))
        axis = direction(RNG.uniform(-pi, pi))
        origin = 3-4j
        q = projection_median([origin+x*axis for x in xs])
        expected = origin + axis*(xs[(n-1)//2]+xs[n//2])/2
        assert abs(q-expected) < 1e-13
    for n in range(1, 11):
        half = [complex(RNG.randrange(11), RNG.randrange(11)) for _ in range(n)]
        for points in (half+[-p for p in half], half+[-p for p in half]+[0j]):
            assert abs(projection_median(points)) < 1e-13

    for r in (.01, .5, 1, 10, 1000):
        # The singleton has triangle angle 2 atan(1/r). Multiplicity does
        # not change the odd projected median. Taking two identical copies
        # of the whole multiset exercises the even case as well.
        expected = 2*r*atan(1/r)/pi
        for m in (1, 2, 11):
            points = [1j, -1j]*m + [complex(r)]
            for population in (points, points*2):
                assert abs(projection_median(population)-expected) < 2e-12

    r, m = 10000, 10**11
    q = projection_median([1j, -1j, complex(r)]).real
    # By symmetry an optimum is on the x-axis. The left derivative
    # of 2m sqrt(1+x^2)+|r-x| vanishes at the following interior point.
    x = 1/sqrt(4*m*m-1)
    def cost(z):
        return 2*m*hypot(1, z) + abs(r-z)
    ratio = cost(q)/cost(x)
    assert 0 < C-ratio < 2e-8, ratio
    print(f"Multiset checks passed, near-sharp example ratio {ratio:.12f}")


def sector_reference(points, vectors, weights, k):
    """Direct quadrature of the common minimum minus the separate pair minima.

    Construct the sector from Cartesian edges. Cut at every candidate change
    of minimizer before applying quadrature. No formulas for P_L,P_M,P_R or
    fixed-point routines enter this reference value.
    """
    i, j = (k+1) % 3, (k+2) % 3
    ray, other = points[i]-points[k], points[j]-points[k]
    cross = (ray.conjugate()*other).imag
    start = atan2(ray.imag, ray.real) + pi/2
    finish = start + atan2(cross, dot(ray, other))
    assert finish > start
    cuts = {start, finish}

    def add_roots(v, target):
        if abs(v) and abs(target) <= abs(v):
            phase = atan2(v.imag, v.real)
            for sign in (-1, 1):
                angle = phase + sign*acos(target/abs(v))
                event = start + (angle-start) % (2*pi)
                if start < event < finish:
                    cuts.add(event)

    # weights[h] is the multiplier of the pair opposite vertex h.
    pairs = [((h+1) % 3, (h+2) % 3) for h in range(3)]
    vertex_weights = [sum(weights[h] for h in range(3) if h != v) for v in range(3)]
    tilt = sum(w*v for w, v in zip(vertex_weights, vectors))
    for left, right in pairs:
        add_roots(vectors[left]+vectors[right], 0)
    for prefix in ([i], [i, k]):
        add_roots(tilt, sum(vertex_weights)-2*sum(vertex_weights[h] for h in prefix))

    def excess(angle):
        axis = direction(angle)
        projections = [dot(axis, p) for p in points]
        slopes = [dot(axis, v) for v in vectors]
        excesses = [0.0]*3
        for w, (a, b) in zip(weights, pairs):
            costs = []
            for center in projections:
                gaps = [projections[z]-center for z in (a, b)]
                costs.append(sum(abs(d)-d*slopes[z] for d, z in zip(gaps, (a, b))))
            best = min(costs[a], costs[b])
            for z in range(3):
                excesses[z] += w*(costs[z]-best)
        return 2*min(excesses)/pi

    # On a switch-free arc the integrand is a trigonometric polynomial of
    # degree at most two. Short arcs and a four-point Gauss rule keep the
    # numerical cross-check accurate even for highly obtuse triangles.
    cuts = sorted(cuts)
    pieces = []
    for a, b in zip(cuts, cuts[1:]):
        count = ceil((b-a)/(pi/24))
        radius = (b-a)/(2*count)
        for part in range(count):
            center = a+(2*part+1)*radius
            for node, weight in ((0.3399810435848563, 0.6521451548625461),
                                 (0.8611363115940526, 0.3478548451374539)):
                pieces.append(radius*weight*(excess(center-node*radius)+excess(center+node*radius)))
    return fsum(pieces)


def check_sector_lower_bounds():
    cert = run_path(str(Path(__file__).with_name("check_main.py")))
    mesh, scale = cert["M"], cert["S"]
    rng = Random(1359217)
    cases = [(0.375, 0.1875*mesh), (0.45, 1.75), (mesh//6, 0.31*mesh),
             (mesh/6, 5*mesh/12), (mesh/3, mesh/3)]
    for _ in range(45):
        first = rng.uniform(1, mesh/3)
        cases.append((first, rng.uniform(first, (mesh-first)/2)))
    for index, (first, second) in enumerate(cases):
        def box(x):
            pad = (0, 1, 19, 677)[index % 4]
            return max(0, floor(x)-pad), min(2*mesh, ceil(x)+pad)

        a = [pi*x/mesh for x in (first, second, mesh-first-second)]
        # Unit base avoids huge coordinates. The law of sines and the
        # incircle tangent formula then give weights in the same units.
        points = [0j, 1+0j, sin(a[1])/sin(a[2])*direction(a[0])]
        radius = sin(a[0])*sin(a[1])/(sin(a[0])+sin(a[1])+sin(a[2]))
        weights = [tan(angle/2)/(2*radius) for angle in a]
        phases = ([0, mesh, 2*mesh] if index % 5 == 0 else
                  [rng.uniform(0, 2*mesh) for _ in range(3)])
        vectors = [direction(pi*x/mesh) for x in phases]
        angles = [box(first), box(second)]
        angles.append((max(0, mesh-sum(x[1] for x in angles)),
                       mesh-sum(x[0] for x in angles)))
        lengths = [cert["tangent_length"](angle) for angle in angles]
        ratios = [[0 if hi is None else lo*scale//hi for _, hi in lengths]
                  for lo, _ in lengths]
        for k, i, j in cert["TRIPLES"]:
            value = sector_reference(points, vectors, weights, k)
            bound = cert["sector"](k, i, j, angles, list(map(box, phases)),
                                   ratios, (12, 24, 64)[index % 3])/scale
            tolerance = 2e-13*(1+max(weights)*max(abs(p) for p in points))
            assert -tolerance <= bound <= value+tolerance, (index, k, bound, value)
    print(f"{3*len(cases)} interval sector bounds checked against direct minimization")


def small_optimum(points):
    """Unweighted Euclidean median cost for two, three, or four inputs."""
    at_vertex = min(sum(abs(q-p) for p in points) for q in points)
    if len(points) == 2:
        return at_vertex
    if len(points) == 3:
        for k, q in enumerate(points):
            a, b = points[(k+1)%3]-q, points[(k+2)%3]-q
            if 2*dot(a, b) <= -abs(a)*abs(b):
                return at_vertex
        squared_sides = sum(abs(p-q)**2 for p, q in combinations(points, 2))
        twice_area = abs(((points[1]-points[0]).conjugate()*(points[2]-points[0])).imag)
        return sqrt(squared_sides/2 + sqrt(3)*twice_area)
    # A crossing matching attains its segment-length lower bound. If
    # there is no crossing, an input lies in the triangle of the others
    # and minimizes the sum. Collinear and repeated points admit a vertex
    # optimum as well. Grid coordinates make the orientation tests exact.
    def orientation(p, q, r):
        return ((q-p).conjugate()*(r-p)).imag

    for k in (1, 2, 3):
        a, b = points[0], points[k]
        d, e = (points[t] for t in (1, 2, 3) if t != k)
        if orientation(a, b, d)*orientation(a, b, e) < 0 and \
                orientation(d, e, a)*orientation(d, e, b) < 0:
            return abs(a-b)+abs(d-e)
    return at_vertex


def check_grid_multisets():
    grid = [complex(x, y) for x in range(3) for y in range(3)]
    count = 0
    for n in (2, 3, 4):
        for points in combinations_with_replacement(grid, n):
            if points[0] == points[-1]:
                continue
            # Integration by parts: 2 E[u m] is also the angular average
            # of the active median input (central pair midpoint for even n).
            terms = []
            cuts = sorted(order_events(points))
            for a, b in zip(cuts, cuts[1:]):
                u = direction((a+b)/2)
                ordered = sorted(points, key=lambda p: dot(u, p))
                middle = (ordered[(n-1)//2]+ordered[n//2])/2
                terms.append((b-a)*middle/pi)
            q = sum(terms)
            assert abs(q-projection_median(points)) < 2e-14
            cost = sum(abs(q-p) for p in points)
            optimum = small_optimum(points)
            assert optimum-1e-13 <= cost <= C*optimum+1e-13, (points, cost, optimum)
            count += 1
    print(f"{count} exhaustive positive-diameter grid multisets checked against exact cost formulas")


if __name__ == "__main__":
    check_constants()
    check_cosine_table()
    check_triangles()
    check_multisets()
    check_sector_lower_bounds()
    check_grid_multisets()

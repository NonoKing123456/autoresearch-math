"""Seeded checks of the cylinder proof using only the Python standard library."""

from itertools import combinations
from math import atan, atan2, ceil, cos, hypot, isclose, log2, pi, sin, sqrt
from random import Random


def difference(p, q):
    return p[0] - q[0], p[1] - q[1], p[2] - q[2]


def cross(p, q):
    x, y, z = p
    u, v, w = q
    return y*w - z*v, z*u - x*w, x*v - y*u


def dot(p, q):
    return p[0]*q[0] + p[1]*q[1] + p[2]*q[2]


def facets(points):
    """Enumerate strict supporting triangles and their outward plane equations."""
    assert len(points) >= 4
    for ids in combinations(range(len(points)), 3):
        i, j, k = ids
        p = points[i]
        normal = cross(difference(points[j], p), difference(points[k], p))
        offset = dot(normal, p)
        side = 0
        for t, x in enumerate(points):
            if t in ids:
                continue
            delta = dot(normal, x) - offset
            assert delta != 0, "coplanar fixture"
            if side * delta < 0:
                break
            side = 1 if delta > 0 else -1
        else:
            yield ids, tuple(-side*v for v in normal), -side*offset


def graph(triangle):
    """Solve q = A + B*u + C*z through three (u,z,q) points."""
    p, x, y = triangle
    normal = cross(difference(x, p), difference(y, p))
    u, v, w = normal
    assert w != 0
    return dot(normal, p)/w, -u/w, -v/w


def cap_parameters(a, A, B, C):
    alpha = atan(B/a)
    return a*alpha, C*cos(alpha), 2*a*a*sin(alpha/2)**2 + (A+abs(C))*cos(alpha)


def check_caps():
    """Compare global normals with (14)-(15), also testing (5) and the void box."""
    rng = Random(90731)
    counts = [0]*4
    # Exhaustive triple enumeration keeps these samples small.
    for n in (4, 9, 17, 32):
        a = n**(1/3)
        T = 2*pi*a
        for _ in range(10):
            sample = [(rng.uniform(0, T), sqrt(rng.random()), rng.uniform(-1, 1))
                      for _ in range(n)]
            xyz = [(r*cos(t/a), r*sin(t/a), z) for t, r, z in sample]
            faces = list(facets(xyz))
            vertices = {i for ids, _, _ in faces for i in ids}
            assert len(faces) == 2*len(vertices)-4
            for ids, (x, y, v), offset in faces:
                m = hypot(x, y)
                center = a*atan2(y, x)
                b = a*a*v/m
                d = a*a*(1-offset/m)+abs(b)
                w = min(a, sqrt(d))
                ell = min(2, d/abs(b)) if b else 2
                counts[2*int(w == a) + int(ell == 2)] += 1
                s, l = 2.**ceil(log2(w)), 2.**ceil(log2(ell))
                assert s*s/64 + (s/16)**2/2 + abs(b)*l/8 < d
                shift = rng.uniform(-.75, .75)*a
                triangle = []
                for i, (t, r, z) in enumerate(sample):
                    delta = (t-center+T/2) % T-T/2
                    h = a*a*(1-r)
                    axial = 1-z if b >= 0 else 1+z
                    gap = h+2*a*a*r*sin(delta/(2*a))**2 + abs(b)*axial-d
                    assert gap > -1e-8*max(d, 1)
                    if i in ids:
                        assert abs(gap) < 1e-8*max(d, 1)
                        assert abs(delta) <= 5*s and h <= s*s and axial <= l
                        u = (delta+shift)/a
                        triangle.append((a*r*sin(u), z, a*a*(1-r*cos(u))))
                actual = cap_parameters(a, *graph(triangle))
                for got, want in zip(actual, (shift, b, d)):
                    assert isclose(got, want, abs_tol=1e-7, rel_tol=1e-7)
    assert min(counts) > 0
    print("Facet counts by width and axial saturation", counts)


def local_triples(points, a, R):
    """Select empty lower planes with centers in [-2,2), keeping original indices."""
    result = set()
    for ids in combinations(points, 3):
        A, B, C = graph(points[i] for i in ids)
        if a is None:
            center, d = B, A+B*B/2+abs(C)
        else:
            center, _, d = cap_parameters(a, A, B, C)
        if -2 <= center < 2 and d <= R*R:
            if all(q > A+B*u+C*z for i, (u, z, q) in points.items() if i not in ids):
                result.add(ids)
    return result


def check_local_limit():
    """Compare actual supporting triples in coupled windows with the line process."""
    rng = Random(927)
    R, M, a = 2., 14., 10000.
    total = 0
    for _ in range(100):
        # Exponential arrivals of a unit-rate process give a Poisson count.
        limit, finite = {}, {}
        time = rng.expovariate(1)
        while time < 2*M*R**2/pi:
            t, h, z = rng.uniform(-M, M), rng.uniform(0, R**2), rng.uniform(-1, 1)
            i = len(limit)
            limit[i] = (t, z, h+t*t/2)
            r = 1-h/a**2
            if rng.random() < r:
                finite[i] = (a*r*sin(t/a), z, h+2*a*a*r*sin(t/(2*a))**2)
            time += rng.expovariate(1)
        expected = local_triples(limit, None, R)
        actual = local_triples(finite, a, R)
        assert actual == expected, (actual, expected)
        total += len(expected)
    assert total > 0
    print("Matching local triples across 100 windows", total)


def check_insertion():
    """Test (18) and the effect on both vertices and facets."""
    rng = Random(379)
    reference = [(-1., -.5, 2.), (1., -.5, 2.), (0., .5, 2.), (0., 0., 1.)]
    for _ in range(200):
        guards = [tuple(x+rng.uniform(-.01, .01) for x in g) for g in reference]
        p = guards.pop()
        x, y, z = [difference(g, p) for g in guards]
        rows = [cross(y, z), cross(z, x), cross(x, y)]
        determinant = dot(x, rows[0])
        other = []
        for _ in range(80):
            q = 10**rng.uniform(3, 5)
            t = (sqrt(2*q)*rng.uniform(-1, 1), rng.uniform(-1, 1), q)
            coeff = [dot(row, difference(t, p))/determinant for row in rows]
            assert min(coeff) > 0 and sum(coeff) > 1
            other.append(t)
        # With guards alone, the old triangle counts twice and the new
        # tetrahedron retains that triangle on one side.
        tetra = {ids for ids, _, _ in facets(guards + [p])}
        assert tetra == set(combinations(range(4), 3))
        assert len(tetra) - 2 == 2
        for size in (1, 10):
            old = guards + other[:size]
            before = {ids for ids, _, _ in facets(old)}
            after = {ids for ids, _, _ in facets(old + [p])}
            added = {(i, j, len(old)) for i, j in combinations(range(3), 2)}
            assert before - after == {(0, 1, 2)}
            assert after - before == added
            vertices = {i for ids in before for i in ids}
            assert {i for ids in after for i in ids} == vertices | {len(old)}
            assert len(after) == len(before) + 2
    print("Guarded insertions passed for 0, 1 and 10 other points", 200 * 3)


if __name__ == "__main__":
    check_caps()
    check_insertion()
    check_local_limit()

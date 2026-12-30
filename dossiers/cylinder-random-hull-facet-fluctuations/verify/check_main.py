"""Deterministic sanity checks for PROOF_NOTE.md using only the standard library."""
from collections import Counter
from itertools import combinations
from math import atan, exp, fsum, hypot, isclose, log1p, pi, prod, sqrt
from random import Random


def integrate(f, a=0, b=1, steps=128):
    """Composite midpoint rule, used only to check broad two-sided bounds."""
    dx = (b-a)/steps
    return dx*fsum(f(a+(i+0.5)*dx) for i in range(steps))


def disk_area(depth):
    # Disk segment by the integral of the chord. Use the scaled variable for
    # small depths, to avoid subtracting two almost equal quantities.
    if depth >= 2:
        return pi
    if depth > 1:
        return pi - disk_area(2-depth)
    # Substitute t = u^2 in the scaled chord integral.
    return depth**1.5 * integrate(lambda u: 4*u*u*sqrt(2-depth*u*u))


def check_end_layers():
    ratios = []
    for h in [1e-10, 0.001, 0.2, 1, 1.99, 2, 3, 10, 1e5, 1e15]:
        for slope_ratio in [0, 1e-5, 0.2, 1, 1.01, 1e3, 1e19]:
            reach = 1 / max(1, slope_ratio)
            # Integrate over z_e / reach. Include the depth-2 transition.
            k = min(1, slope_ratio)
            if h*(1-k) >= 2:
                v = reach*pi
            elif h > 2:
                # Integrate the narrow transition in depth coordinates.
                partial = integrate(disk_area, h*(1-k), 2)
                v = reach*(partial + pi*(h-2))/(h*k)
            else:
                v = reach*integrate(lambda t: disk_area(h * (1-k*t)))
            ratios.append(v / (reach * min(h**1.5, 1)))
            # Direct integral of (6), normalized by H^(3/2) times reach.
            scaled_mass = 4*sqrt(2)/3 * integrate(lambda t: (1-k*t)**1.5)
            assert 0.75 < scaled_mass < 1.89
    assert min(ratios) > 0.4 and max(ratios) <= pi + 1e-7
    print("Normalized disk cap volume range", min(ratios), max(ratios))


def minus(p, q):
    return tuple(x-y for x, y in zip(p, q))


def dot(p, q):
    return sum(x*y for x, y in zip(p, q))


def normal(points, face):
    i, j, k = face
    a, b, c = minus(points[j], points[i])
    d, e, f = minus(points[k], points[i])
    return b*f-c*e, c*d-a*f, a*e-b*d


def incremental_hull(points):
    """Use integer determinants to add each point to the first tetrahedron."""
    faces = set(combinations(range(4), 3))
    # Four times a fixed interior point.
    center = tuple(map(sum, zip(*points[:4])))
    for k in range(4, len(points)):
        visible = set()
        for face in faces:
            axis = normal(points, face)
            level = dot(axis, points[face[0]])
            test = (dot(axis, center)-4*level)*(dot(axis, points[k])-level)
            assert test != 0
            if test < 0:
                visible.add(face)
        # Edges in just one visible face form the horizon.
        edges = Counter(e for face in visible for e in combinations(face, 2))
        faces.difference_update(visible)
        faces.update((i, j, k) for (i, j), mult in edges.items() if mult == 1)
    return faces


def check_facet_count():
    rng = Random(128037)
    scale = 10**6
    for count in (4, 12, 25, 45):
        lattice = []
        while len(lattice) < count:
            x, y = (rng.randrange(-scale, scale) for _ in range(2))
            if x*x+y*y < scale**2:
                lattice.append((x, y, rng.randrange(1, scale)))
        points = [tuple(x/scale for x in p) for p in lattice]
        found = set()
        for ids in combinations(range(count), 3):
            axis = normal(lattice, ids)
            length = hypot(*axis[:2])
            for sign in (-1, 1):
                a, b, c = (sign*x/length for x in axis)
                d = dot((a, b, c), points[ids[0]])
                h = 1 - d + max(c, 0)
                assert h > 0
                values = [1-a*x-b*y+abs(c)*(1-z if c > 0 else z)
                          for x, y, z in points]
                assert all(isclose(values[i], h, abs_tol=1e-12) for i in ids)
                if all(val >= h for i, val in enumerate(values) if i not in ids):
                    assert ids not in found
                    found.add(ids)
        assert found == incremental_hull(lattice)
        assert len(found) == 2*len(set().union(*found))-4
        print("Disk cylinder sample", count, "facets", len(found))


def check_scaling():
    for a, b, c in [(0, 1, 0), (3, -2, 0.01), (-5, 3, -2), (1, -6, 12)]:
        H = b+a*a/2+max(0, c)
        for T in (50, 500, 5000):
            # In the disk x=u/T, y=1-v/T^2, so the oriented normal
            # has components a*T, T^2 and c.
            norm = hypot(a*T, T*T)
            center = T * atan(a/T)
            h = ((a*T)**2/(norm+T*T)+b+max(0, c))/norm
            assert abs(center-a) <= (abs(a)**3+1)/T**2
            assert abs(T*T*h-H) <= (abs(a)**4+abs(H)*a*a+1)/T**2
    print("Center and squared-width scaling passed")


def check_binomial_weights():
    # Weight discrepancy divided by n^(k-1) exp(-np/2). Evaluate in logs.
    worst = 0
    for n in (24, 50, 100, 1000, 10000, 1000000):
        for k in range(3, 7):
            factorial_ratio = prod(1-i/n for i in range(k))
            grid = (10**(-i/50) for i in range(601))
            for p in [0, 1, 0.5, 0.99999, *grid]:
                fixed = 0 if p == 1 else factorial_ratio * exp((n-k)*log1p(-p)+n*p/2)
                worst = max(worst, n*abs(fixed-exp(-n*p/2)))
    assert worst < 30
    print("Largest normalized weight discrepancy on grid", worst)


if __name__ == "__main__":
    check_end_layers()
    check_facet_count()
    check_scaling()
    check_binomial_weights()


"""Independent exact audit, Python 3.8+. No imports from the proof verifiers."""

from fractions import Fraction
from functools import lru_cache
from itertools import combinations, product
from math import comb, factorial, isqrt
from random import Random


def cross(u, v):
    return u[0] * v[1] - u[1] * v[0]


def dot(u, v):
    return u[0] * v[0] + u[1] * v[1]


def hull(points):
    """Extreme vertices in counterclockwise order; collinear samples are allowed."""
    def half(ordered):
        chain = []
        for p in ordered:
            while len(chain) >= 2:
                a, b = chain[-2:]
                if cross((b[0]-a[0], b[1]-a[1]), (p[0]-a[0], p[1]-a[1])) > 0:
                    break
                chain.pop()
            chain.append(p)
        return chain

    points = sorted(set(points))
    if len(points) < 2:
        return points
    return half(points)[:-1] + half(reversed(points))[:-1]


def segment_sum(generators):
    # All endpoints, without sorting directions or using an edge walk.
    points = [(0, 0)]
    for x, y in generators:
        points = hull([(a + s*x, b + s*y) for a, b in points for s in (-1, 1)])
    return [(Fraction(x, 2), Fraction(y, 2)) for x, y in points]


def deficit(vertices, check_green=False):
    """Full bilinear deficit in the basis x^2, y^2, (x+y)^2."""
    edges = list(zip(vertices, vertices[1:] + vertices[:1]))
    area2 = sum(cross(a, b) for a, b in edges)  # Green's area formula
    assert area2 > 0 and all(cross(a, b) > 0 for a, b in edges)

    @lru_cache(maxsize=None)
    def moment(direction, k):
        # On the cone of edge [a,b], x = s*a+t*b has gauge s+t.
        # Binomial expansion and independent exponential integrals give
        # binom(k,i)*i!*(k-i)! = k! for each mixed power.
        integral = 0
        for a, b in edges:
            u, v = dot(direction, a), dot(direction, b)
            integral += cross(a, b) * sum(u**j * v**(k-j) for j in range(k+1))
        if check_green and direction != (0, 0):
            # A second calculation integrates (direction.x)^k over the body.
            # Use the flux of direction*(direction.x)^(k+1) and the uniform
            # to exponential moment multiplier. After cancelling factorials
            # the two boundary sums must differ by |direction|^2.
            flux = 0
            for a, b in edges:
                edge = (b[0]-a[0], b[1]-a[1])
                u, v = dot(direction, a), dot(direction, b)
                flux += cross(direction, edge) * sum(u**j * v**(k+1-j) for j in range(k+2))
            assert flux == dot(direction, direction) * integral
        return Fraction(factorial(k) * integral, area2)

    directions = [(1, 0), (0, 1), (1, 1)]
    matrix = []
    for u in directions:
        row = []
        for v in directions:
            plus = (u[0]+v[0], u[1]+v[1])
            minus = (u[0]-v[0], u[1]-v[1])
            covariance = (moment(plus, 2) - moment(minus, 2)) / 4
            mixed = (moment(plus, 4) + moment(minus, 4)
                     - 2*moment(u, 4) - 2*moment(v, 4)) / 12
            row.append(5*covariance**2 + moment(u, 2)*moment(v, 2) - mixed)
        matrix.append(row)
    return area2, matrix


def determinant(matrix):
    (a, b, c), (_, d, e), (_, _, f) = matrix
    return a*(d*f-e*e) - b*(b*f-c*e) + c*(b*e-c*d)


def certificate_value(vertices, check_green=False):
    if len(vertices) < 3:
        return Fraction(0)
    area2, matrix = deficit(vertices, check_green)
    # N is the deficit times (2A)^2 / 9 in the note's coordinates.
    # Our basis change has determinant -2 and thus multiplies det by 4.
    return (Fraction(area2**2, 9)**3) * determinant(matrix) / 800


def check_inertia(vertices):
    _, matrix = deficit(vertices)
    assert matrix == list(map(list, zip(*matrix)))
    minors = [matrix[i][i]*matrix[j][j]-matrix[i][j]**2
              for i, j in combinations(range(3), 2)]
    diagonal = [matrix[i][i] for i in range(3)]
    if len(vertices) == 4:
        assert max(diagonal) > 0 and min(diagonal) >= 0
        assert minors == [0, 0, 0] and determinant(matrix) == 0
    else:
        assert len(vertices) >= 6 and len(vertices) % 2 == 0
        assert min(diagonal) > 0 and min(minors) > 0 and determinant(matrix) > 0


def check_polygons():
    diamond = hull([(1, 0), (0, 1), (-1, 0), (0, -1)])
    assert deficit(diamond)[1] == [[0, 0, 0], [0, 0, 0], [0, 0, 24]]
    rng = Random(19760321)
    for _ in range(48):
        points = [(rng.randrange(-100, 101), rng.randrange(-100, 101)) for _ in range(20)]
        vertices = hull(points + [(-x, -y) for x, y in points])
        check_inertia(vertices)
        # This orientation-reversing map has determinant -5. F has weight 12.
        image = hull([(2*x+y, x-2*y) for x, y in vertices])
        assert certificate_value(image) == 5**12 * certificate_value(vertices)
        a, b = vertices[:2]
        check_inertia(segment_sum([a, b, (0, 0), (-a[0], -a[1])]))

    for k in (3, 60, 200):
        t = Fraction(1, 2**k)
        for generators in ([(1, 0), (1, t), (1, 2*t)],
                           [(1, 0), (0, t), (-1, t)]):
            vertices = segment_sum(generators)
            check_inertia(vertices)
            brackets = [cross(a, b) for a, b in combinations(generators, 2)]
            bound = Fraction(TRIPLE, factorial(8)**3)
            for bracket in brackets:
                bound *= bracket**4
            assert certificate_value(vertices) >= bound > 0
    print("Exact Laplace kernel, polygon inertia, affine scaling and thin-body tests passed.")


def check_group_bound():
    groups = [[(2, 0), (12, 5)], [(3, 4), (0, 7)], [(-5, 12), (-4, 3)]]
    lengths = [[isqrt(dot(g, g)) for g in group] for group in groups]
    assert all(n*n == dot(g, g) for group, ns in zip(groups, lengths)
               for g, n in zip(group, ns))
    gamma = min(Fraction(cross(g, h), n*m) for i, j in combinations(range(3), 2)
                for g, n in zip(groups[i], lengths[i]) for h, m in zip(groups[j], lengths[j]))
    bound = Fraction(TRIPLE, factorial(8)**3) * gamma**12
    for ns in lengths:
        bound *= sum(ns)**8
    generators = [g for group in groups for g in group] + [(1, 1), (-13, 1)]
    assert certificate_value(segment_sum(generators)) >= bound > 0
    print("Separated three-group bound passed with six retained and two omitted directions.")


def check_coefficient():
    # Order-8 forward differences in each scale single out multidegree (8,8,8).
    # Include zero scales and lower-dimensional sums on the grid boundary.
    weights = [(-1)**i * comb(8, i) for i in range(9)]
    total = 0
    for a, b, c in product(range(9), repeat=3):
        value = certificate_value(segment_sum([(a, 0), (b, b), (0, c)]), check_green=True)
        total += weights[a]*weights[b]*weights[c]*value
    assert total == TRIPLE, total
    print("Recovered mixed coefficient times (8!)^3:", total)


TRIPLE = 580666408304640

if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O so assertions are active")
    check_polygons()
    check_group_bound()
    check_coefficient()

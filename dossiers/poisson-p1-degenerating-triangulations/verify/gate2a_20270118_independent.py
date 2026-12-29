"""Independent exact Gate 2A checks. Run with Python 3 and only its standard library."""

from collections import Counter
from fractions import Fraction as F
from itertools import combinations, product
from math import comb, factorial

ZERO = F(0)
ONE = F(1)
MODES = ((0, 0), (1, 1), (0, 1))
DEGREES = ((2, 4), (4, 2), (3, 3))


def check(condition, description, *details):
    if not condition:
        print("FAIL", description, *details)
        raise SystemExit(1)


def sub(p, q):
    return tuple(a - b for a, b in zip(p, q))


def dot(p, q):
    return sum((a * b for a, b in zip(p, q)), ZERO)


def cross(p, q):
    return p[0] * q[1] - p[1] * q[0]


def area(triangle):
    p, q, v = triangle
    return abs(cross(sub(q, p), sub(v, p))) / 2


def point(x, y):
    return F(x), F(y)


def centroid(triangle):
    return tuple(sum(coords, ZERO) / 3 for coords in zip(*triangle))


def secant(x, f, j):
    return (f[j + 1] - f[j]) / (x[j + 1] - x[j]) - (f[j] - f[j - 1]) / (
        x[j] - x[j - 1]
    )


def cap_checks():
    count = 0
    for a, b, left, right, y0 in product(
        map(F, ("1/8", "1/3", "1", "3", "8")),
        map(F, ("1/8", "1/3", "1", "3", "8")),
        map(F, ("-1", "-1/3", "0", "1/3", "1")),
        map(F, ("-1", "-1/3", "0", "1/3", "1")),
        map(F, (-2, 0, 3)),
    ):
        if left == right:
            continue
        triangle = ((-a, y0 - a * left), (ZERO, y0), (b, y0 + b * right))
        x, y = tuple(zip(*triangle))
        length = a + b
        height = abs(cross(sub(triangle[2], triangle[0]), sub(triangle[1], triangle[0]))) / length
        weight = (a * b) ** 2 / height
        curvature = secant(x, y, 1)
        check(abs(curvature) == length * height / (a * b), "cap vertical secant", triangle)
        check(curvature ** 2 / area(triangle) == 2 * length / weight, "cap reciprocal weight", triangle)
        for center in (point(0, 0), point(2, -1)):
            values = [dot(sub(p, center), sub(p, center)) for p in triangle]
            residual = secant(x, values, 1) - 2 * (centroid(triangle)[1] - center[1]) * curvature
            expected = length + (a * left ** 2 + b * right ** 2 + 2 * length * left * right) / 3
            check(residual == expected and residual >= length / 3, "isotropic cap force", triangle, center)
            count += 1

    x = tuple(map(F, ("0", "1/7", "1/3", "1/2", "5/4", "3/2", "2", "11/4", "4")))
    q = tuple(map(F, ("0", "0", "1/5", "3/4", "1", "1/3", "1/9", "0", "0")))
    q_secant = {j: secant(x, q, j) for j in range(1, len(x) - 1)}
    check(sum(q_secant.values(), ZERO) == 0, "adjoint annihilates constants")
    for column in range(len(x)):
        basis = [F(j == column) for j in range(len(x))]
        value = sum((q[j] * secant(x, basis, j) for j in q_secant), ZERO)
        check(value == q_secant.get(column, ZERO), "secant adjoint", column)

    count_mass = 0
    for lo, hi in zip(x, x[1:]):
        for left, right in product(map(F, ("-3", "0", "1/3", "7/2")), repeat=2):
            mid = (left + right) / 2
            exact = (hi - lo) * (left ** 2 + 4 * mid ** 2 + right ** 2) / 6
            check(exact == (hi - lo) * (left ** 2 + left * right + right ** 2) / 3
                  and exact >= (hi - lo) * (left ** 2 + right ** 2) / 6, "segment mass")
            count_mass += 1
    print(f"CAP force and reciprocal weights {count} cases, adjoint {len(x)} columns, masses {count_mass}")


def intersection(row, other):
    a, b, c = row
    d, e, f = other
    determinant = a * e - b * d
    if determinant == 0:
        return None
    return (c * e - b * f) / determinant, (a * f - d * c) / determinant


def interval_integral(edges, density, u, v):
    return sum(
        (max(ZERO, min(v, right) - max(u, left)) * w
         for left, right, w in zip(edges, edges[1:], density)), ZERO
    )


def maximum_excess(edges, weights, h, bound):
    inverse = [ONE / weight for weight in weights]

    def value(p):
        u, v = p
        return (interval_integral(edges, weights, u, v)
                * interval_integral(edges, inverse, u, v) - bound * (v - u) ** 2)

    best = None
    for i in range(len(weights)):
        for j in range(i, len(weights)):
            rows = [(-ONE, ZERO, -edges[i]), (ONE, ZERO, edges[i + 1]),
                    (ZERO, -ONE, -edges[j]), (ZERO, ONE, edges[j + 1]),
                    (ONE, -ONE, -h), (-ONE, ONE, 4 * h)]

            def feasible(p):
                return all(dot(row[:2], p) <= row[2] for row in rows)

            corners = set()
            for row, other in combinations(rows, 2):
                p = intersection(row, other)
                if p is not None and feasible(p):
                    corners.add(p)
            candidates = set(corners)
            # Checking all vertex chords includes every boundary edge and only feasible points.
            for first, second in combinations(corners, 2):
                mid = tuple((u + v) / 2 for u, v in zip(first, second))
                f0, fmid, f1 = map(value, (first, mid, second))
                a = 2 * (f0 + f1 - 2 * fmid)
                b = f1 - f0 - a
                if a < 0:
                    t = -b / (2 * a)
                    if 0 < t < 1:
                        candidates.add(tuple(u + t * (v - u) for u, v in zip(first, second)))

            if corners:
                u0, v0 = edges[i], edges[j]
                m = (-weights[i], weights[j])
                n = (-inverse[i], inverse[j])
                integral_w = interval_integral(edges, weights, u0, v0)
                integral_v = interval_integral(edges, inverse, u0, v0)
                delta = (-ONE, ONE)
                lines = []
                for k in range(2):
                    coeff = [m[k] * n[l] + n[k] * m[l] - 2 * bound * delta[k] * delta[l]
                             for l in range(2)]
                    gradient = m[k] * integral_v + n[k] * integral_w - 2 * bound * (v0 - u0) * delta[k]
                    lines.append((*coeff, dot(coeff, (u0, v0)) - gradient))
                stationary = intersection(*lines)
                if stationary is not None and feasible(stationary):
                    candidates.add(stationary)
            for p in candidates:
                v = value(p)
                best = v if best is None else max(best, v)
    return best


def balance_checks():
    edges = list(map(F, (0, 1, 2)))
    weights = list(map(F, (1, 9)))
    bound = F(25, 9)
    best = maximum_excess(edges, weights, ONE, bound)
    rejected = maximum_excess(edges, weights, ONE, bound - F(1, 1000))
    check(best == 0 and rejected == F(1, 250), "sharp two-cell balance", best, rejected)
    check(maximum_excess([ZERO, F(1, 3)], [F(7)], ONE, ONE) is None, "empty interval domain")
    check(maximum_excess([ZERO, ONE], [F(7)], ONE, ONE) == 0, "one admissible interval")

    edges = list(map(F, ("0", "1/2", "7/4", "3", "14/3", "6", "8")))
    weights = list(map(F, (1, 2, 7, 4, 3, 8)))
    bound = F(81, 32)
    exact = maximum_excess(edges, weights, ONE, bound)
    check(exact is not None and exact <= 0, "multicell balance", exact)
    inverse = [ONE / weight for weight in weights]
    grid = [F(i, 12) for i in range(97)]
    sampled = 0
    for u, v in combinations(grid, 2):
        length = v - u
        if ONE <= length <= 8:
            size = int(length)
            cuts = [u + length * i / size for i in range(size + 1)]
            direct = [interval_integral(edges, weights, l, r) for l, r in zip(cuts, cuts[1:])]
            reciprocal = [interval_integral(edges, inverse, l, r) for l, r in zip(cuts, cuts[1:])]
            for i in range(size - 1):
                check(max(direct[i], direct[i + 1]) <= 16 * bound * min(direct[i], direct[i + 1]),
                      "adjacent block ratio", u, v)
            joined = sum(direct, ZERO) * sum(reciprocal, ZERO)
            check(joined <= 4 * bound * (16 * bound) ** size * length ** 2, "extended balance", u, v)
            if length <= 4:
                check(joined - bound * length ** 2 <= exact, "quadratic envelope", u, v)
            sampled += 1
    print(f"BALANCE sharp 25/9, tighter excess {rejected}, empty and point sets, {sampled} exact interval cross-checks")


def gram(triangles):
    # Weighted Gram-Schmidt on every hat gradient, including dependent hats.
    # This projects without choosing a gauge or solving the author's normal equations.
    weights = [area(triangle) for triangle in triangles for _ in range(2)]
    vertices = sorted({p for triangle in triangles for p in triangle})

    def inner(u, v):
        return sum((w * a * b for w, a, b in zip(weights, u, v)), ZERO)

    basis = []
    for vertex in vertices:
        column = []
        for p, q, r in triangles:
            e, f = sub(q, p), sub(r, p)
            rhs_q, rhs_r = F(q == vertex) - F(p == vertex), F(r == vertex) - F(p == vertex)
            determinant = cross(e, f)
            column.extend(((rhs_q * f[1] - e[1] * rhs_r) / determinant,
                           (e[0] * rhs_r - rhs_q * f[0]) / determinant))
        for ortho, norm in basis:
            scale = inner(column, ortho) / norm
            column = [a - scale * b for a, b in zip(column, ortho)]
        norm = inner(column, column)
        if norm:
            basis.append((column, norm))

    residuals = [[], [], []]
    for triangle in triangles:
        x, y = centroid(triangle)
        for residual, pair in zip(residuals, ((x, ZERO), (ZERO, y), (y, x))):
            residual.extend(pair)
    for column in residuals:
        for ortho, norm in basis:
            scale = inner(column, ortho) / norm
            column[:] = [a - scale * b for a, b in zip(column, ortho)]
        check(all(inner(column, ortho) == 0 for ortho, _ in basis), "gradient orthogonality")
    return [[inner(u, v) for v in residuals] for u in residuals]


def determinant(a):
    if not a:
        return ONE
    return sum(((-1) ** j * entry * determinant([row[:j] + row[j + 1:] for row in a[1:]])
                for j, entry in enumerate(a[0])), ZERO)


def score_at_most(g, level):
    d = (1, 1, 2)
    a = [[(level * d[i] if i == j else ZERO) - g[i][j] for j in range(3)] for i in range(3)]
    return all(determinant([[a[i][j] for j in indices] for i in indices]) >= 0
               for size in range(1, 4) for indices in combinations(range(3), size))


def sign_sqrt2(a, b):
    if a == 0:
        return (b > 0) - (b < 0)
    if b == 0 or (a > 0) == (b > 0):
        return (a > 0) - (a < 0)
    comparison = a * a - 2 * b * b
    return ((comparison > 0) - (comparison < 0)) * ((a > 0) - (a < 0))


def score_checks():
    a, b = point(0, 0), point(2, 0)
    triangles = [(a, b, point(0, 1)), (a, b, point(1, F(-1, 7)))]
    g = gram(triangles)
    vector = (F(-1, 3), ZERO, F(8, 21))
    check(g == [[u * v / 8 for v in vector] for u in vector], "rational two-triangle Gram")
    check(score_at_most(g, F(9, 392)) and not score_at_most(g, F(9, 392) - F(1, 10000)),
          "rational threshold")
    check((g[0][0] + 2 * g[0][1] + g[1][1]) / 2 == F(1, 144), "isotropic threshold")
    check(score_at_most(gram([]), ZERO), "empty patch")
    print("PATCH rational score 9/392, isotropic score 1/144, tighter threshold rejected")

    labelled = {}
    for x, y in product(range(12), repeat=2):
        a, b, c, d = point(x, y), point(x + 1, y), point(x + 1, y + 1), point(x, y + 1)
        labelled[x, y, 0] = (a, b, c)
        labelled[x, y, 1] = (a, c, d)
    expect = {
        (4, 5, 0), (4, 5, 1), (4, 6, 0), (5, 4, 0), (5, 4, 1),
        (5, 5, 0), (5, 5, 1), (5, 6, 0), (5, 6, 1), (6, 4, 1),
        (6, 5, 0), (6, 5, 1), (6, 6, 0), (6, 6, 1),
    }
    polygon = [point(0, 0), point(12, 0), point(12, 12), point(0, 12)]
    expected_gram = [
        [F(2009, 12240), F(-241, 12240), F(13, 45)],
        [F(-241, 12240), F(2009, 12240), F(13, 45)],
        [F(13, 45), F(13, 45), F(52, 45)],
    ]
    # 8h <= 12 and 8(2h) > 12. Any grid index in the square is between 0 and 12.
    check(64 * 2 <= 12 ** 2 < 256 * 2, "exhaustive radius range")
    for winding in (polygon, list(reversed(polygon))):
        inner = point(6, 6)
        sides = []
        for p, q in zip(winding, winding[1:] + winding[:1]):
            e = sub(q, p)
            n = (-e[1], e[0])
            if dot(n, sub(inner, p)) < 0:
                n = tuple(-c for c in n)
            sides.append((p, n))
        patches = []
        for i, j in product(range(13), repeat=2):
            k = point(i, j)
            permitted = True
            for p, n in sides:
                a, b = -dot(n, p), dot(n, k)
                permitted &= sign_sqrt2(a, b) >= 0
                permitted &= sign_sqrt2(a * a + 2 * b * b - 32 * dot(n, n), 2 * a * b) >= 0
            if permitted:
                patches.append((i, j))
        check(patches == [(4, 4)], "all admissible grid centers", patches)
        k = point(*patches[0])
        labels = set()
        for label, triangle in labelled.items():
            c = centroid(triangle)
            if sign_sqrt2(dot(c, c) + 2 * dot(k, k) - 2, -2 * dot(c, k)) < 0:
                labels.add(label)
        check(labels == expect, "irrational centroid selection", sorted(labels))
        g = gram([labelled[label] for label in sorted(labels)])
        check(g == expected_gram, "irrational fixture rational residual Gram", g)
        check(score_at_most(g, F(4)) and not score_at_most(g, F(1, 2))
              and g[2][2] / 2 == F(26, 45), "irrational fixture exact thresholds")
    print("PATCH h=sqrt(2): both windings select only (4h,4h), 14 labels, level 4 passes, level 1/2 rejected by shear 26/45")


def polynomial(d, k, derivative=0):
    """Coefficients of the degree-d box convolution on (k,k+1), in the global variable."""
    if k < 0 or k > d or derivative > d:
        return [ZERO]
    degree = d - derivative
    return [sum((F((-1) ** j * comb(d + 1, j) * comb(degree, a) * (-j) ** (degree - a),
                   factorial(degree)) for j in range(k + 1)), ZERO) for a in range(degree + 1)]


def evaluate(coefficients, x):
    value = ZERO
    for coefficient in reversed(coefficients):
        value = coefficient + x * value
    return value


def translate(coefficients, offset):
    return [sum((coefficient * comb(j, k) * offset ** (j - k)
                 for j, coefficient in enumerate(coefficients) if j >= k), ZERO)
            for k in range(len(coefficients))]


def spline(d, t, derivative=0):
    return evaluate(polynomial(d, int(t // 1), derivative), t)


def spline_checks():
    for d in range(1, 5):
        pieces = [translate(polynomial(d, j), j) for j in range(d + 1)]
        for order in range(d + 1):
            total = sum((piece[order] for piece in pieces), ZERO)
            moment = sum(((F(d + 1, 2) - j) * piece[order] for j, piece in enumerate(pieces)), ZERO)
            check(total == (order == 0) and moment == (order == 1), "translate polynomial", d, order)
        for j in range(-2, d + 3):
            for derivative in range(1, min(d, 2) + 1):
                direct = polynomial(d, j, derivative)
                lo = polynomial(d - derivative, j)
                hi = translate(polynomial(d - derivative, j - 1), -1)
                second = translate(polynomial(d - derivative, j - 2), -2) if derivative == 2 else [ZERO]
                for power in range(d - derivative + 1):
                    def at(coefficients):
                        return coefficients[power] if power < len(coefficients) else ZERO
                    check(at(direct) == at(lo) - derivative * at(hi) + at(second),
                          "spline derivative stencil on full knot interval", d, j, derivative, power)
        for j in range(d + 2):
            for derivative in range(d):
                check(evaluate(polynomial(d, j - 1, derivative), F(j))
                      == evaluate(polynomial(d, j, derivative), F(j)),
                      "matching spline traces", d, j, derivative)

    for d, m in product(range(1, 5), range(-32, 97)):
        t = F(m, 16)
        k = t // 1
        pairs = [(i, spline(d, t - i)) for i in range(k - d, k + 1)]
        check(sum((value for _, value in pairs), ZERO) == 1
              and sum(((i + F(d + 1, 2)) * value for i, value in pairs), ZERO) == t,
              "translate sample", d, m)

    coefficients = {(i, j): F(2 * i * i - 3 * i * j + j ** 3 + 5, 7)
                    for i, j in product(range(-2, 3), repeat=2)}
    def difference(i, j, mode):
        first, second = MODES[mode]
        offsets = [tuple(int(axis == direction) for axis in range(2)) for direction in (first, second)]
        return sum(((-1) ** (a + b) * coefficients.get(
            (i - a * offsets[0][0] - b * offsets[1][0], j - a * offsets[0][1] - b * offsets[1][1]), ZERO)
            for a, b in product(range(2), repeat=2)), ZERO)

    grid = [F(k, 4) for k in (-9, -5, -2, 1, 3, 5, 9, 15, 19)]
    for x, y in product(grid, repeat=2):
        for mode, (dx, dy) in enumerate(((2, 0), (0, 2), (1, 1))):
            direct = sum((a * spline(4, x - i, dx) * spline(4, y - j, dy)
                          for (i, j), a in coefficients.items()), ZERO)
            degree_x, degree_y = DEGREES[mode]
            shifted = sum((difference(i, j, mode) * spline(degree_x, x - i) * spline(degree_y, y - j)
                           for i, j in product(range(-2, 5), repeat=2)), ZERO)
            check(direct == shifted, "tensor Hessian", x, y, mode)

    # The three matrix entries of the product rule are checked as coefficient identities.
    # A monomial of d times a monomial of phi suffices by bilinearity.
    for px, py, dx, dy in product(range(5), range(5), range(3), range(3)):
        if dx + dy > 2:
            continue
        p, d = (px, py), (dx, dy)
        for j, k in MODES:
            full = (p[j] + d[j]) * (p[k] + d[k] - (j == k))
            terms = (d[j] * (d[k] - (j == k)) + p[j] * (p[k] - (j == k))
                     + d[j] * p[k] + p[j] * d[k])
            check(full == terms, "broken product Hessian coefficient", p, d, j, k)
    print("SPLINE identities by polynomial coefficient on every knot interval, 516 translate cases, 243 Hessian entries, product rule")


def square_corners(lo, hi):
    return list(product(*zip(lo, hi)))


def triangle_distance_sq(p, triangle):
    if all(cross(sub(right, left), sub(p, left)) >= 0
           for left, right in zip(triangle, triangle[1:] + triangle[:1])):
        return ZERO
    distances = []
    for left, right in zip(triangle, triangle[1:] + triangle[:1]):
        edge = sub(right, left)
        offset = sub(p, left)
        t = max(ZERO, min(ONE, dot(offset, edge) / dot(edge, edge)))
        residual = tuple(a - t * b for a, b in zip(offset, edge))
        distances.append(dot(residual, residual))
    return min(distances)


def spline_geometry():
    bases = (point(256, 256), point(276, 256))
    triangles = [tuple((x + dx, y + dy) for dx, dy in (point(0, 0), point(F(1, 2), 0), point(0, F(1, 2))))
                 for x, y in bases]
    for g, r in enumerate(map(F, (16, 32))):
        base, triangle, s = bases[g], triangles[g], r / 16
        check(triangle_distance_sq(point(262, 256), triangle) < r * r / 4, "neighborhood overlap", g)
        check(F(39, 2) > r / 2 and min(*base, *(768 - x - F(1, 2) for x in base)) >= 5 * r,
              "clearance and foreign-group buffer", g)
        check((r - 1) ** 2 > r * r / 2, "square is in patch", g)
        # The padded-cell fixture extends one cell farther to the right than
        # the range for candidate active rectangles.
        ranges = [range(int(c // s) - 6, int(c // s) + 3) for c in base]
        active = padded = 0
        for index in product(*ranges):
            center = tuple(s * i for i in index)
            for mode, degrees in enumerate(DEGREES):
                high = tuple(c + s * (degree + 1) for c, degree in zip(center, degrees))
                nearest = tuple(max(v, b) for v, b in zip(center, base))
                if any(v > hi for v, hi in zip(nearest, high)) or sum(sub(nearest, base), ZERO) > F(1, 2):
                    continue
                active += 1
                check(all(4 * r <= c <= 768 - 4 * r for c in center), "active center clearance", center)
                check(all(triangle_distance_sq(c, triangle) < r * r / 4 for c in square_corners(center, high)),
                      "active spline rectangle buffer", center, mode)
                for mask in product(range(2), repeat=2):
                    shifts = [0, 0]
                    for axis, use in zip(MODES[mode], mask):
                        shifts[axis] += use
                    check(all(0 <= 2 - k and 3 - k <= d + 1 for k, d in zip(shifts, degrees)),
                          "backward averages inside spline support", mode, shifts)

            cell_high = tuple(c + s for c in center)
            if all(lo <= b + F(1, 2) + r / 8 and hi >= b - r / 8
                   for lo, hi, b in zip(center, cell_high, base)):
                padded += 1
                lower = tuple(c - 2 * s for c in center)
                upper = tuple(c + 3 * s for c in center)
                check(all(triangle_distance_sq(c, triangle) < r * r / 4 for c in square_corners(lower, upper)),
                      "padded average squares stay in buffer", center)
        check((active, padded) == (73, 36), "geometry fixture counts", g, active, padded)
        print(f"SUPPORT r={r}: {active} active mode rectangles and {padded} padded cells, shifts and clearance verified")


def add_quad(triangles, x0, x1, y0, y1, top):
    p, q, r, t = (x0, y0), (x1, y1), (x1, top), (x0, top)
    triangles.extend(((p, q, r), (p, r, t)))


def rectangles(triangles, xs, ys):
    for (x0, x1), (y0, y1) in product(zip(xs, xs[1:]), zip(ys, ys[1:])):
        add_quad(triangles, x0, x1, y0, y0, y1)


def mesh_family(n, boundary):
    s = F(1, 8 * n)
    a, b = F(1, 4), F(3, 4)
    m = 4 * n
    y0, y_top = (s, 2 * s) if boundary else (F(1, 2), F(1, 2) + 2 * s)
    exceptional = 2 * n + 1
    nodes = [(a + j * s, y0 + (ZERO if j % 2 == 0 else s ** 8 if boundary else
                               s ** 3 if j == exceptional else s)) for j in range(m + 1)]
    caps = [tuple(nodes[j - 1:j + 2]) for j in range(1, m)]
    upper = [nodes[0], *nodes[1:m:2], nodes[-1]]
    others = []
    heights = [j * s for j in range(8 * n + 1)]
    rectangles(others, [x for x, _ in nodes[::2]], [y for y in heights if y <= y0])
    for (x0, y_left), (x1, y_right) in zip(upper, upper[1:]):
        add_quad(others, x0, x1, y_left, y_right, y_top)
    rectangles(others, [x for x, _ in upper], [y for y in heights if y >= y_top])
    side_heights = [y for y in heights if boundary or y != y0 + s]
    rectangles(others, [j * s for j in range(2 * n + 1)], side_heights)
    rectangles(others, [b + j * s for j in range(2 * n + 1)], side_heights)
    incidence = Counter()
    total_area = ZERO
    hsq = ZERO
    for triangle in caps + others:
        signed = cross(sub(triangle[1], triangle[0]), sub(triangle[2], triangle[0]))
        check(signed != 0, "positive mesh area", n, boundary, triangle)
        total_area += abs(signed) / 2
        for p, q in combinations(triangle, 2):
            incidence[tuple(sorted((p, q)))] += 1
            edge = sub(p, q)
            hsq = max(hsq, dot(edge, edge))
    check(total_area == 1, "total mesh area", n, boundary, total_area)
    for (p, q), count in incidence.items():
        on_boundary = any(p[k] == q[k] and p[k] in (0, 1) for k in range(2))
        check(count == (1 if on_boundary else 2), "mesh full-face incidence", n, boundary, p, q)
    if boundary:
        check(hsq == 5 * s ** 2 and all(area(t) >= s ** 2 / 4 for t in others),
              "boundary band size and background area", n, hsq)
        for cap in caps:
            check(area(cap) == s ** 9 and centroid(cap)[1] ** 2 < 9 * hsq,
                  "boundary band cap area and patch exclusion", cap)
        # Squared Cauchy-Schwarz coefficient for total adjacent secant jumps.
        check((2 * s ** 7) ** 2 * len(caps) / s ** 9 <= 2 * s ** 4,
              "boundary lower-bound secant constant", n)
    else:
        check(4 * s ** 2 <= hsq <= 9 * s ** 2 and all(area(t) >= s ** 2 / 2 for t in others),
              "high-contrast family size and background area", n, hsq)
        for j, cap in enumerate(caps, 1):
            height = area(cap) / s
            expected = s ** 3 if j == exceptional else s * (1 + s ** 2) / 2 if abs(j - exceptional) == 1 else s
            check(height == expected, "interior cap height", n, j, height)
            modified = s ** 3 if j == exceptional else s ** 4 / height
            check(s ** 3 <= modified <= 2 * s ** 3, "modified cap weight", n, j)
    return len(caps) + len(others)


def supplementary_checks():
    boundary_counts = [mesh_family(n, True) for n in (1, 2, 4, 8)]
    check(boundary_counts == [113, 421, 1613, 6301], "boundary mesh fixture counts", boundary_counts)
    interior_counts = [mesh_family(n, False) for n in (4, 8, 16)]
    print(f"MESH boundary sizes {boundary_counts}, interior sizes {interior_counts}, areas, incidence, heights and scales")

    # For any leading coefficient c, eliminate the constant and linear components on (0,1).
    # The residual is c(x^2-x+1/6), and the L^5 scaling follows by rescaling x.
    residual = (F(1, 6), -ONE, ONE)
    check(all(sum((coeff / (power + j + 1) for power, coeff in enumerate(residual)), ZERO) == 0
              for j in (0, 1)), "quadratic residual is orthogonal to affine functions")
    norm_sq = sum((a * b / (i + j + 1) for i, a in enumerate(residual)
                   for j, b in enumerate(residual)), ZERO)
    check(norm_sq == F(1, 180), "quadratic residual sharp norm", norm_sq)

    def edge_integral(p, q):
        return sum(((-1) ** j * comb(q, j) * F(1, 2) ** (q - j)
                    * (F(1, 2) ** (p + j + 2) / (p + j + 2)
                       + F(1, 4) * F(1, 2) ** (p + j + 1) / (p + j + 1))
                    for j in range(q + 1)), ZERO)

    for s in (2, 3, 6, 12):
        moments = [edge_integral(p, q) / (denominator * s ** 6)
                   for p, q, denominator in ((2, 4, 1536), (4, 2, 1536), (3, 3, -576))]
        check(moments[0] == F(1, 47185920 * s ** 6) and sum(moments, ZERO) == 0,
              "grazing-edge cancellation", s, moments)
    points = [point(0, 0), point(-16, 0), point(16, 0), point(0, -16), point(0, 16)]
    points.extend(product((F(-48, 5), F(48, 5)), (F(-64, 5), F(64, 5))))

    def array(i, j):
        if all((i + x) ** 2 + (j + y) ** 2 <= 32 ** 2 for x, y in product((2, 3), repeat=2)):
            return 2 + 3 * (i + F(5, 2)) - 5 * (j + F(5, 2))
        return F(i * i + 7 * j * j + i * j + 11)

    stencils = 0
    for x, y in points:
        x_floor, y_floor = x // 1, y // 1
        value = sum((array(i, j) * spline(4, x - i) * spline(4, y - j)
                     for i, j in product(range(x_floor - 4, x_floor + 1), range(y_floor - 4, y_floor + 1))),
                    ZERO)
        check(value == 2 + 3 * x - 5 * y, "affine buffer reproduction", x, y)
        for (j, k), (d1, d2) in zip(MODES, DEGREES):
            for i1, i2 in product(range(x_floor - d1 - 1, x_floor + 1),
                                  range(y_floor - d2 - 1, y_floor + 1)):
                if not (0 <= x - i1 <= d1 + 1 and 0 <= y - i2 <= d2 + 1):
                    continue
                a, b = int(j == 0), int(k == 0)
                stencil = array(i1, i2) - array(i1 - a, i2 - 1 + a) - array(i1 - b, i2 - 1 + b)
                stencil += array(i1 - a - b, i2 - 2 + a + b)
                check(stencil == 0, "affine buffer zero Hessian stencil", x, y, i1, i2)
                stencils += 1
    check(stencils == 549, "affine buffer fixture count", stencils)
    print(f"TRANSFER projection constant {norm_sq}, 4 grazing-edge cancellations, 9 affine evaluations and {stencils} zero stencils")


def main():
    cap_checks()
    balance_checks()
    score_checks()
    spline_checks()
    spline_geometry()
    supplementary_checks()
    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    main()

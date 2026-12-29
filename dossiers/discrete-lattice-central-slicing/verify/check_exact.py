"""Independent exact checks of the planar appendix and cross-polytope examples."""

from collections import defaultdict
from fractions import Fraction
from itertools import combinations, product
from math import factorial, gcd


def check(condition, description, *data):
    if not condition:
        print("FAIL", description, *data)
        raise SystemExit(1)


def add(p, q):
    return tuple(a + b for a, b in zip(p, q))


def scale(c, p):
    return tuple(c * a for a in p)


def subtract(p, q):
    return add(p, scale(-1, q))


def dot(p, q):
    return sum((a * b for a, b in zip(p, q)), Fraction(0))


def cross(p, q):
    return p[0] * q[1] - p[1] * q[0]


def floor(q):
    return q.numerator // q.denominator


def nearest(q):
    return floor(q + Fraction(1, 2))


def edges(points):
    # An oriented edge has all other vertices strictly on its left.
    boundary = [
        (p, q)
        for p, q in product(points, repeat=2)
        if p != q
        and all(cross(subtract(q, p), subtract(v, p)) > 0
                for v in points if v != p and v != q)
    ]
    check(len(boundary) == 4, "quadrilateral boundary", points, boundary)
    return boundary


def gauge(point, boundary):
    # Each oriented edge supplies one inequality with a positive intercept.
    return max(Fraction(cross(point, subtract(q, p)), cross(p, q)) for p, q in boundary)


def section_endpoint(normal, tangent, boundary):
    endpoints = set()
    for p, q in boundary:
        left, right = dot(normal, p), dot(normal, q)
        if left == 0:
            endpoints.add(p)
        if left * right < 0:
            weight = left / (left - right)
            endpoints.add(add(p, scale(weight, subtract(q, p))))
    check(len(endpoints) == 2, "line clips in two distinct endpoints", normal, endpoints)
    coefficients = {dot(x, tangent) / dot(tangent, tangent) for x in endpoints}
    endpoint = max(coefficients)
    check(endpoint > 0 and coefficients == {-endpoint, endpoint},
          "symmetric section endpoints", normal, endpoints)
    return endpoint


def minimum_normals(p, q, vertices):
    max_support = min(max(abs(p[i]), abs(q[i])) for i in range(2))
    determinant = abs(cross(p, q))
    # Cramer's rule bounds the coordinates of any minimizing normal directly.
    limit_x = max_support * (abs(p[1]) + abs(q[1])) // determinant
    limit_y = max_support * (abs(p[0]) + abs(q[0])) // determinant
    supports = {
        y: max(dot(y, point) for point in vertices)
        for y in product(range(-limit_x, limit_x + 1), range(-limit_y, limit_y + 1))
        if y != (0, 0)
    }
    check(bool(supports), "nonempty normal search", p, q)
    width_half = min(supports.values())
    check(width_half <= max_support, "coordinate normal bound", p, q, width_half)
    return width_half, sorted(y for y in supports if supports[y] == width_half)


def lattice_points(vertices, boundary):
    bounds = [floor(max(abs(p[i]) for p in vertices)) for i in range(2)]
    return {
        x for x in product(*(range(-b, b + 1) for b in bounds))
        if gauge(x, boundary) <= 1
    }


def check_rounding(normal, tangent, support, endpoint, vertices, boundary, grid):
    bound = max(map(abs, normal))
    lifts = (
        b for b in product(range(-bound, bound + 1), repeat=2) if dot(normal, b) == 1
    )
    lift = next(lifts, None)
    check(lift is not None, "unit layer lift", normal)
    extremal = next(point for point in vertices if dot(normal, point) == support)
    layer_error = 1 / (2 * support)
    section_error = 1 / (2 * endpoint)
    for point in grid:
        k = nearest(dot(point, normal))
        layer_displacement = scale((dot(point, normal) - k) / support, extremal)
        in_section = subtract(subtract(point, layer_displacement), scale(k, lift))
        t = dot(in_section, tangent) / dot(tangent, tangent)
        check(in_section == scale(t, tangent), "rounded point lies in section", normal, point)
        lattice_point = add(scale(k, lift), scale(nearest(t), tangent))
        error = gauge(subtract(point, lattice_point), boundary)
        check(error <= layer_error + section_error <= 3 / (2 * support),
              "rounding gauge bound", normal, point, error)


def check_scaled_counts(normal, tangent, support, vertices, area, endpoint):
    for factor in (Fraction(4), Fraction(13, 3)):
        scaled = tuple(scale(factor, p) for p in vertices)
        points = lattice_points(scaled, edges(scaled))
        central_count = sum(1 for p in points if dot(p, normal) == 0)
        scaled_support, scaled_endpoint = factor * support, factor * endpoint
        scaled_area = factor**2 * area
        check(central_count == 2 * floor(scaled_endpoint) + 1,
              "scaled central count", normal, tangent, factor, central_count)
        check(scaled_support >= 4 and 3 / (2 * scaled_support) <= Fraction(1, 2),
              "planar large-width threshold", normal, factor)
        for count, normalized_volume, dimension in (
            (len(points), scaled_area, 2), (central_count, 2 * scaled_endpoint, 1),
        ):
            check(Fraction(1, 2)**dimension * normalized_volume <= count
                  <= Fraction(3, 2)**dimension * normalized_volume,
                  "cell count sandwich", normal, factor, dimension, count)
        check(Fraction(len(points), central_count) <= 9 * scaled_support,
              "large-width count ratio", normal, factor)


def planar_checks():
    positive = [p for p in product(range(-2, 3), repeat=2) if p > (0, 0)]
    grid = tuple(product((Fraction(i, 12) for i in range(12)), repeat=2))
    bodies = normals = samples = scaled_cases = 0
    for p, q in combinations(positive, 2):
        if cross(p, q) == 0:
            continue
        bodies += 1
        vertices = (p, q, scale(-1, p), scale(-1, q))
        boundary = edges(vertices)
        area = sum((cross(left, right) for left, right in boundary), Fraction(0)) / 2
        check(area == 2 * abs(cross(p, q)), "area", p, q, area)
        points = lattice_points(vertices, boundary)
        support, minimizing = minimum_normals(p, q, vertices)
        for normal in minimizing:
            normals += 1
            check(gcd(*normal) == 1, "primitive normal", p, q, normal)
            tangent = (-normal[1], normal[0])
            endpoint = section_endpoint(normal, tangent, boundary)
            check(2 * endpoint >= support, "section width", p, q, normal)
            check(area <= 4 * support * endpoint, "volume slicing bound", p, q, normal)
            central = {x for x in points if dot(x, normal) == 0}
            check(len(central) == 2 * floor(endpoint) + 1, "central count", p, q, normal)
            parity_classes = defaultdict(list)
            for x in sorted(points):
                parity_classes[dot(x, normal), x[0] % 2, x[1] % 2].append(x)
            for members in parity_classes.values():
                anchor = members[0]
                images = {scale(Fraction(1, 2), subtract(x, anchor)) for x in members}
                check(images <= central and len(images) == len(members),
                      "parity injection", p, q, normal, members)
            check(len(points) <= (2 * floor(support) + 1) * 2 * len(central),
                  "planar count ratio", p, q, normal)
            check_rounding(normal, tangent, support, endpoint, vertices, boundary, grid)
            samples += len(grid)
            check_scaled_counts(normal, tangent, support, vertices, area, endpoint)
            scaled_cases += 2
    check((bodies, normals, samples) == (62, 280, 40320),
          "appendix coverage totals", bodies, normals, samples)
    print(f"Planar appendix: {bodies} bodies, {normals} signed minimizing normals, "
          f"{samples} exact rounding checks")
    print(f"Scaled planar cases: {scaled_cases} exact cell-sandwich and count-ratio checks")


def cross_polytope_checks():
    for n in range(2, 9):
        points = [p for p in product((-1, 0, 1), repeat=n) if sum(map(abs, p)) <= 1]
        # A normal is characterized for these points by which entries vanish.
        counts = [
            sum(1 for p in points if dot(normal, p) == 0)
            for normal in product((0, 1), repeat=n) if any(normal)
        ]
        check(len(points) == 2 * n + 1 and max(counts) == 2 * n - 1,
              "cross-polytope counts", n, len(points), max(counts))
        # The first three terms of the series for e give e > 5/2.
        ratio_power = Fraction(2 * n + 1, 2 * n - 1)**n * Fraction(factorial(n), 2**n)
        check(ratio_power >= Fraction(n, 5)**n, "rational lower witness", n)
    print("Cross-polytopes: exact counts and n/(2e) lower witnesses in dimensions 2–8")


if __name__ == "__main__":
    planar_checks()
    cross_polytope_checks()
    print("ALL CHECKS PASSED")

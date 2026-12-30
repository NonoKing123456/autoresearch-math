"""Independent audit of the cap bound and sharpness family. Standard library only."""

from decimal import Decimal, localcontext
from itertools import combinations_with_replacement, product


def turn(a, b, c):
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])


def hull(points):
    def chain(ordered):
        vertices = []
        for point in ordered:
            while len(vertices) >= 2 and turn(vertices[-2], vertices[-1], point) <= 0:
                vertices.pop()
            vertices.append(point)
        return vertices[:-1]

    ordered = sorted(set(points))
    return chain(ordered) + chain(reversed(ordered))


def edges(vertices):
    return zip(vertices, vertices[1:] + vertices[:1])


def twice_area(vertices):
    return sum(a[0] * b[1] - a[1] * b[0] for a, b in edges(vertices))


def check_lattice_caps(size=5):
    # x and t both have length "size"; use positive coordinates for depth.
    # Any cap on this lattice can be shrunk to two exposed support points,
    # one deepest point and the base, preserving H+ and H- and reducing area.
    nodes = list(product(range(-size, size + 1), range(size + 1)))
    cases = 0
    tight = 0
    for p in range(-size, size + 1):
        # The largest admissible tilt is size / denominator. The sum of the
        # two supports is convex in the tilt and has zero gain at tilt zero.
        denominator = size + abs(p)
        base = [(-size, 0), (size, 0), (p, size)]
        for a, b in combinations_with_replacement(nodes, 2):
            points = base + [a, b]
            surplus = twice_area(hull(points)) - 2 * size**2
            hi = max(denominator * f + size * u for u, f in points)
            lo = max(denominator * f - size * u for u, f in points)
            gain = hi + lo - 2 * size * denominator
            margin = denominator * surplus - size * gain
            assert gain >= 0 and margin >= 0, (points, margin)
            tight += margin == 0 and gain > 0
            cases += 1
    assert tight > 0
    print(f"{cases} exact cap configurations passed; {tight} positive-gain equalities.")


def norm2(vector):
    return vector[0]**2 + vector[1]**2


def difference(a, b):
    return a[0] - b[0], a[1] - b[1]


def point_distance(point, polygon):
    if all(turn(a, b, point) >= 0 for a, b in edges(polygon)):
        return Decimal(0)
    candidates = []
    for a, b in edges(polygon):
        dx, dy = difference(b, a)
        px, py = difference(point, a)
        fraction = (px * dx + py * dy) / norm2((dx, dy))
        fraction = max(0, min(1, fraction))
        candidates.append(norm2((px - fraction * dx, py - fraction * dy)))
    return min(candidates).sqrt()


def hausdorff(first, second):
    return max(max(point_distance(point, second) for point in first),
               max(point_distance(point, first) for point in second))


def check_kites():
    # z = t/y, k = x/y. Equating the two measured edge widths before
    # scaling gives 4(k^2 + z^2) = (1+z)^2(1+k^2).
    with localcontext() as ctx:
        ctx.prec = 140
        one = Decimal(1)
        root3 = Decimal(3).sqrt()
        a = one / root3
        target = Decimal(64) / 9
        for exponent in (2, 4, 8, 16, 24, 32):
            z = one.scaleb(-exponent)
            k = ((1 + 3*z) / (3 + z)).sqrt()
            x = (1 + k*k).sqrt() / 2
            y = x / k
            t = z * y
            body = [(-x, 0), (0, -t), (x, 0), (0, y)]
            for left, right in edges(body):
                length = norm2(difference(right, left)).sqrt()
                width = max(turn(left, right, v) for v in body) / length
                assert abs(width - 1) < one.scaleb(-130)

            # Balance the bottom-to-base distance against the distance from
            # each comparison base vertex to its lower kite edge. For a
            # horizontal base the two half-plane bounds also bound every
            # translation: their average cancels the horizontal translation.
            slope = t / x
            radius = a * slope / (1 + (1 + slope*slope).sqrt())
            d = t - radius
            triangle = [(-a, -d), (a, -d), (0, 1-d)]
            measured = hausdorff(triangle, body)
            assert abs(measured - radius) < one.scaleb(-130)
            deficit = root3 * twice_area(body) / 2 - 1
            area_term = (deficit - t/3) / t**2
            distance_term = (measured - t/2) / t**2
            coefficient = (deficit - 2*measured/3) / measured**2
            assert abs(area_term - Decimal(5)/3) < 3*t
            assert abs(distance_term + one/6) < t
            assert abs(coefficient - target) < 10*t
            print(f"z=1e-{exponent:02d}: aligned normalized coefficient "
                  f"{coefficient:.22f}")


if __name__ == "__main__":
    check_lattice_caps()
    check_kites()

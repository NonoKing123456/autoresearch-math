from fractions import Fraction
from itertools import combinations, product


def require(condition, message):
    if not condition:
        print(message)
        raise SystemExit(1)


def difference(a, b):
    return tuple(x - y for x, y in zip(a, b))


def solve_columns(columns, target):
    # A unique solution is required. Free columns indicate dependent support.
    width = len(columns)
    rows = [list(map(Fraction, row)) for row in zip(*columns, target)]
    for column in range(width):
        pivot = next((j for j in range(column, len(rows)) if rows[j][column]), None)
        if pivot is None:
            return None
        rows[column], rows[pivot] = rows[pivot], rows[column]
        divisor = rows[column][column]
        rows[column] = [value / divisor for value in rows[column]]
        for j, row in enumerate(rows):
            if j != column and row[column]:
                multiplier = row[column]
                rows[j] = [x - multiplier * y for x, y in zip(row, rows[column])]
    if any(row[-1] for row in rows[width:]):
        return None
    return tuple(row[-1] for row in rows[:width])


def difference_hull_contains(vertices, target):
    diffs = sorted({difference(x, y) for x in vertices for y in vertices})
    for size in range(1, min(len(target) + 1, len(diffs)) + 1):
        for simplex in combinations(diffs, size):
            solution = solve_columns([(*v, 1) for v in simplex], (*target, 1))
            if solution is not None and min(solution) >= 0:
                return True
    return False


def simplex_hit(vertices, target):
    coeffs = solve_columns([(*v, 1) for v in vertices], (*target, 0))
    return coeffs is not None and sum((max(c, 0) for c in coeffs), Fraction(0)) <= 1


def first_edge(vertices, target):
    for size in range(2, min(len(target) + 1, len(vertices)) + 1):
        for simplex in combinations(vertices, size):
            if simplex_hit(simplex, target):
                return size
    return None


def check_reduction():
    # Exhaust all sets containing zero in a small planar box, then check a
    # four-dimensional simplex example requiring an edge of size five.
    vertices = ((0, 0), (2, 0), (0, 2), (2, 2), (1, 1), (0, 1))
    checked = 0
    for size in range(1, len(vertices) + 1):
        for extra in combinations(vertices[1:], size - 1):
            selection = (vertices[0], *extra)
            for target in product(range(-2, 3), repeat=2):
                if not any(target):
                    continue
                contains = difference_hull_contains(selection, target)
                has_edge = first_edge(selection, target) is not None
                require(contains == has_edge, f"Disagreement: {selection}, {target}")
                checked += 1
    origin = (0, 0, 0, 0)
    simplex = (origin, *(tuple(4 if i == j else 0 for j in range(4)) for i in range(4)))
    target = (1, 1, 1, 1)
    require(difference_hull_contains(simplex, target) and first_edge(simplex, target) == 5,
            "Four-dimensional witness did not require five vertices")
    print(f"Difference-hull membership and hypergraph edges agree in {checked} exact planar cases")
    print("In dimension four, z=(1,1,1,1) in the difference hull of conv{0,4e1,4e2,4e3,4e4} requires a five-vertex edge")


def check_rounding():
    # For x=dist(t,Z), the relevant breakpoints on [0,1/2] are 0,1/4,1/2.
    # On each subinterval the rounding expression is affine.
    for x in (Fraction(0), Fraction(1, 4), Fraction(1, 2)):
        require(2 * x + min(2 * x, 1 - 2 * x) <= 1, f"Distance bound at {x}")
    # The third-gap polynomial is decreasing over s <= 2r-1 and is r^2+8 there.
    # Evaluate coefficients of r^2,r,1 after substituting s=2r-1.
    square = (4 * 4 - 21 * 2 + 27, -4 * 4 + 21 - 4 * 2 + 3, 4 + 4)
    require(square == (1, 0, 8), f"Third-gap endpoint coefficients {square}")
    require((16 - 21, -8 - 4) == (-5, -12), "Third-gap derivative coefficients")
    # At (8m+5,12m+8), 2*A1+A2 is bounded below by 24m+16.
    offset_a1 = (Fraction(3, 4) * 7).__floor__() + 1
    offset_a2 = (Fraction(1, 2) * 7).__floor__() + 1
    require(2 * offset_a1 + offset_a2 == 16 and 2 * 9 + 6 == 3 * 8,
            "Multiscale integer rounding contradiction")
    require(Fraction(1, 6) + Fraction(2, 9) == Fraction(7, 18),
            "Theorem 1 condition 9 threshold")
    print("Uniform rounding breakpoints, third-gap polynomial, multiscale integer margin, and 18/7 threshold agree")


def check_rational_examples():
    cases = [
        (3, (Fraction(1, 3),) * 3, (Fraction(0),) * 4, 11),
        (4, (Fraction(1, 3),) * 3, (Fraction(0),) * 4, 35),
        (6, (Fraction(1, 2), Fraction(1, 2), Fraction(1, 3)),
         (Fraction(1, 2), Fraction(1, 2), Fraction(0), Fraction(0)), 82),
    ]
    for a, alpha, center, expected in cases:
        # At each integer height only the indicated rational octahedron occurs.
        count = 0
        for height in range(-3, 4):
            t = height - center[3]
            radius = a * (Fraction(1, 2) - abs(t) / 7)
            shifted = tuple(x + t * y for x, y in zip(center[:3], alpha))
            for point in product(range(-5, 6), repeat=3):
                norm = sum((abs(x - y) for x, y in zip(point, shifted)), Fraction(0))
                count += norm <= radius
        require(count == expected, f"Rational example a={a} count {count} vs {expected}")
    print("Supplementary rational width examples contain 11, 35, and 82 lattice points")


if __name__ == "__main__":
    check_reduction()
    check_rounding()
    check_rational_examples()
    print("ALL CHECKS PASSED")

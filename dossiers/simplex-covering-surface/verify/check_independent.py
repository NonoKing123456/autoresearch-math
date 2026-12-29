from fractions import Fraction as F
from itertools import combinations, permutations, product
from math import gcd, lcm, prod
from random import Random


def check(condition, label, detail=None):
    if not condition:
        print(f"FAIL {label}: {detail!r}", flush=True)
        raise SystemExit(1)


def dot(left, right):
    return sum((a * b for a, b in zip(left, right)), F(0))


def frac(value):
    return value % 1


def matrix_columns(columns):
    return tuple(zip(*columns))


def reduce_matrix(matrix):
    size = len(matrix)
    rows = [list(map(F, row)) + [F(i == j) for j in range(size)]
            for i, row in enumerate(matrix)]
    determinant = F(1)
    for column in range(size):
        pivot_row = next((i for i in range(column, size) if rows[i][column]), None)
        if pivot_row is None:
            return F(0), None
        if pivot_row != column:
            rows[pivot_row], rows[column] = rows[column], rows[pivot_row]
            determinant = -determinant
        pivot = rows[column][column]
        determinant *= pivot
        rows[column] = [value / pivot for value in rows[column]]
        for i in range(size):
            if i != column and rows[i][column]:
                factor = rows[i][column]
                rows[i] = [a - factor * b for a, b in zip(rows[i], rows[column])]
    return determinant, tuple(tuple(row[size:]) for row in rows)


def event_times(speed, phase):
    return tuple(frac((k - phase) / speed) for k in range(speed))


def verify_events(speeds, weights, phases):
    events = [event_times(a, x) for a, x in zip(speeds, phases)]
    times = sorted(set().union(*map(set, events)))
    costs = {t: sum((c * frac(x + a * t) for a, c, x in zip(speeds, weights, phases)), F(0))
             for t in times}
    slope = dot(speeds, weights)
    pairwise = F(0)
    penalty = F(0)
    for i, j in combinations(range(len(speeds)), 2):
        a, b = speeds[i], speeds[j]
        common = gcd(a, b)
        phase_difference = (a // common) * phases[j] - (b // common) * phases[i]
        forward = sum((frac(phases[j] + b * t) for t in events[i]), F(0))
        reverse = sum((frac(phases[i] + a * t) for t in events[j]), F(0))
        check(forward == F(a - common, 2) + common * frac(phase_difference),
              "pairwise phase sum", (speeds, phases, i, j))
        coincidences = len(set(events[i]).intersection(events[j]))
        check(coincidences == common * (frac(phase_difference) == 0),
              "pairwise coincidences", (speeds, phases, i, j))
        pairwise += weights[i] * weights[j] * (forward + reverse)
        penalty += weights[i] * weights[j] * coincidences

    target = (slope * sum(weights, F(0)) - dot(speeds, tuple(c * c for c in weights))) / 2
    weighted = sum((c * costs[t] for c, coordinate_times in zip(weights, events)
                    for t in coordinate_times), F(0))
    check(weighted == pairwise == target - penalty, "weighted event identity",
          (speeds, weights, phases))
    integrated_cost = F(0)
    squared_jumps = F(0)
    for start, end in zip(times, times[1:] + [times[0] + 1]):
        end_phase = frac(end)
        jump = sum((weight for weight, coordinate_times in zip(weights, events)
                    if end_phase in coordinate_times), F(0))
        width = end - start
        before_jump = costs[start] + slope * width
        check(before_jump == costs[end_phase] + jump, "cyclic jump recurrence",
              (speeds, weights, phases, end_phase))
        integrated_cost += width * (costs[start] + before_jump) / 2
        squared_jumps += jump * jump
    check(integrated_cost == sum(weights, F(0)) / 2 and
          2 * slope * integrated_cost == 2 * weighted + squared_jumps,
          "period mean and square identity", (speeds, weights, phases))
    minimum = min(costs.values())
    bound = target / slope
    check(minimum <= bound, "event minimum bound", (speeds, weights, phases))
    check((minimum == bound) == (penalty == 0 and len(set(costs.values())) == 1),
          "all equality conditions", (speeds, weights, phases))
    return penalty > 0, minimum == bound


def run_events():
    random = Random(50271039)
    count = coincident = equality = 0
    choices = tuple(product((1, 2), (F(1), F(2)), (F(0), F(1, 2))))
    for size in range(2, 7):
        exhaustive = product(choices, repeat=size) if size <= 4 else ()
        sampled = (tuple((random.randint(1, 6), F(random.randint(1, 8), random.randint(1, 6)),
                          F(random.randint(-11, 11), random.randint(1, 11)))
                         for _ in range(size)) for _ in range(96))
        for cases in (exhaustive, sampled):
            for coordinates in cases:
                grouped, equal = verify_events(*zip(*coordinates))
                count += 1
                coincident += grouped
                equality += equal
    check(0 < coincident < count and equality > 0, "event coverage counters")
    print(f"Events: pair sums, jump recurrence, period mean, square identity and equality passed in "
          f"{count} exact cases, including {coincident} with coincident events and {equality} attaining R.",
          flush=True)


def primitive_rays(vertices):
    rays = []
    weights = []
    for vertex in vertices:
        denominator = lcm(*(value.denominator for value in vertex))
        integral = tuple(int(denominator * value) for value in vertex)
        common = gcd(*integral)
        check(common > 0, "nonzero vertex", vertex)
        rays.append(tuple(value // common for value in integral))
        weights.append(F(denominator, common))
    return tuple(rays), tuple(weights)


def primitive_relation(rays):
    minors = [int(reduce_matrix(matrix_columns(rays[:i] + rays[i + 1:]))[0]) * (-1)**i
              for i in range(len(rays))]
    common = gcd(*minors)
    check(common > 0 and (all(m > 0 for m in minors) or all(m < 0 for m in minors)),
          "positive dependence", rays)
    return tuple(abs(m) // common for m in minors), common


def integer_projection(ray, vertices):
    # Apply unimodular Euclidean row operations to all vertices and to the ray.
    coordinates = [list(row) for row in zip(ray, *vertices)]
    for j in range(1, len(ray)):
        while coordinates[j][0]:
            quotient = coordinates[0][0] // coordinates[j][0]
            coordinates[0], coordinates[j] = coordinates[j], [
                a - quotient * b for a, b in zip(coordinates[0], coordinates[j])]
    check(abs(coordinates[0][0]) == 1 and all(row[0] == 0 for row in coordinates[1:]),
          "primitive lattice projection", ray)
    return tuple(tuple(row[i + 1] for row in coordinates[1:]) for i in range(len(vertices)))


def verify_geometry(vertices):
    affine = matrix_columns(tuple(vertex + (F(1),) for vertex in vertices))
    determinant, barycentric = reduce_matrix(affine)
    check(barycentric is not None and all(row[-1] > 0 for row in barycentric),
          "simplex contains origin in its interior", vertices)
    facets = tuple(tuple(-value / row[-1] for value in row[:-1]) for row in barycentric)
    rays, weights = primitive_rays(vertices)
    alpha, index = primitive_relation(rays)
    slope = dot(alpha, weights)
    volume = abs(determinant)
    projected_sum = F(0)
    for i, ray in enumerate(rays):
        projected = integer_projection(ray, vertices)
        facet = projected[:i] + projected[i + 1:]
        area, inverse = reduce_matrix(matrix_columns(tuple(v + (F(1),) for v in facet)))
        check(inverse is not None and all(dot(row, projected[i] + (F(1),)) >= 0 for row in inverse),
              "projected vertices lie in projected opposite facet", (vertices, i))
        forward = max(dot(normal, ray) for normal in facets)
        backward = max(-dot(normal, ray) for normal in facets)
        length = 1 / forward + 1 / backward
        check(abs(area) * length == volume and 1 / length == weights[i] * (1 - alpha[i] * weights[i] / slope),
              "exact volume and chord relation", (vertices, i))
        projected_sum += abs(area)
    bound = projected_sum / (2 * volume)
    check(bound == (sum(weights, F(0)) - dot(alpha, tuple(c * c for c in weights)) / slope) / 2,
          "surface ratio", vertices)
    return facets, rays, weights, alpha, index, bound


def ceiling(value):
    return -(-value.numerator // value.denominator)


def gauge(facets, x):
    return max(dot(normal, x) for normal in facets)


def exact_radius(vertices, facets):
    """Maximize the least gauge of lattice translates by a rational arrangement."""
    dimension = len(facets) - 1
    corners = tuple(product((0, 1), repeat=dimension))
    bounds = []
    divisions = 4
    for grid in product(range(divisions), repeat=dimension):
        tile = tuple(tuple(F(a + b, divisions) for a, b in zip(grid, corner)) for corner in corners)
        bounds.append(min(max(gauge(facets, tuple(a - b for a, b in zip(x, n))) for x in tile)
                          for n in corners))
    cap = max(bounds)
    lower = tuple(sum((a for a in row if a < 0), F(0)) for row in facets)
    upper = tuple(sum((a for a in row if a > 0), F(0)) for row in facets)
    ranges = []
    for column in zip(*vertices):
        left = -cap * max(column)
        right = 1 - cap * min(column)
        ranges.append(range(ceiling(left), right.numerator // right.denominator + 1))

    offsets = [tuple(dot(row, n) for row in facets) for n in product(*ranges)]
    offsets = [shift for shift in offsets if all(lo - t <= cap for lo, t in zip(lower, shift))]
    directions = [(tuple(int(i == j) for j in range(dimension + 1)), (F(0), F(1)))
                  for i in range(dimension)]
    directions.append(((0,) * dimension + (1,), (F(0), cap)))
    directions.extend((tuple(row) + (-1,), tuple(sorted({shift[i] for shift in offsets
                      if lower[i] - shift[i] <= cap and upper[i] - shift[i] >= 0})))
                      for i, row in enumerate(facets))

    maximum = F(0)
    tested = set()
    for group in combinations(directions, dimension + 1):
        _, inverse = reduce_matrix(tuple(row for row, _ in group))
        if inverse is None:
            continue
        for rhs in product(*(values for _, values in group)):
            level = dot(inverse[-1], rhs)
            if not maximum < level <= cap:
                continue
            x = tuple(dot(row, rhs) for row in inverse[:-1])
            if not all(0 <= value <= 1 for value in x) or (x, level) in tested:
                continue
            tested.add((x, level))
            values = tuple(dot(row, x) for row in facets)
            if all(any(value - offset >= level for value, offset in zip(values, shift))
                   for shift in offsets):
                maximum = level
    check(maximum > 0, "positive radius found by arrangement", vertices)
    return maximum


def equality_orbit(rays, weights, alpha, index):
    """Enumerate distinct jump lists and test fibers of the natural quotient map."""
    det, inverse = reduce_matrix(matrix_columns(rays[:-1]))
    extra = tuple(dot(row, rays[-1]) for row in inverse)
    order = lcm(*(value.denominator for value in extra))
    check(order == alpha[-1] and abs(det) == index * order, "lattice index", rays)
    tail = tuple(i for i, count in enumerate(alpha) for _ in range(count - (i == 0)))
    slope = dot(alpha, weights)
    fibers = {}
    for perm in sorted(set(permutations(tail))):
        phases = [[] for _ in rays]
        time = F(0)
        phases[0].append(time)
        for i in perm:
            time += weights[i] / slope
            phases[i].append(time)
        if any((second - first) != F(1, count) for times, count in zip(phases, alpha)
               for first, second in zip(times, times[1:] + [times[0] + 1])):
            continue
        lift = tuple(-count * times[0] for times, count in zip(phases, alpha))
        _, equal = verify_events(alpha, weights, lift)
        check(equal, "realized equality event order", (rays, weights, perm))
        point = tuple(dot(row, lift) for row in matrix_columns(rays))
        ambient = tuple(map(frac, point))
        coordinates = tuple(dot(row, point) for row in inverse)
        lattice_class = min(tuple(frac(a + k * b) for a, b in zip(coordinates, extra))
                            for k in range(order))
        fibers.setdefault(ambient, set()).add(lattice_class)
    return any(len(fiber) == index for fiber in fibers.values()), sum(map(len, fibers.values()))


def axis_rays(negative):
    dimension = len(negative)
    return (tuple(-value for value in negative),) + tuple(
        tuple(int(i == j) for i in range(dimension)) for j in range(dimension))


def run_geometry():
    random = Random(700463)
    cases = 0
    for dimension in range(1, 7):
        for _ in range(20):
            rays = axis_rays(tuple(random.randint(1, 5) for _ in range(dimension)))
            for _ in range(dimension + 1):
                if dimension > 1:
                    i, j = random.sample(range(dimension), 2)
                    factor = random.randint(-2, 2)
                    rays = tuple(tuple(value + factor * ray[j] if k == i else value
                                       for k, value in enumerate(ray)) for ray in rays)
            weights = tuple(F(random.randint(1, 8), random.randint(1, 6)) for _ in rays)
            vertices = tuple(tuple(value / weight for value in ray) for ray, weight in zip(rays, weights))
            verify_geometry(vertices)
            cases += 1
    print(f"Geometry: {cases} rational simplices in dimensions 1-6 passed exact projection and chord checks.",
          flush=True)


def run_radii():
    fixtures = (
        ("interval", axis_rays((1,)), (F(2, 3), F(5, 4)), True),
        ("axis triangle", axis_rays((1, 1)), (F(1), F(3, 2), F(4, 3)), True),
        ("repeated event, equality", ((1, 0), (0, 1), (-2, -1)), (F(1), F(1), F(1)), True),
        ("repeated event, strict", ((1, 0), (0, 1), (-2, -1)), (F(1), F(1), F(2)), False),
        ("proper sublattice", ((1, 0), (1, 2), (-3, -2)), (F(1), F(1), F(1)), False),
        ("proper sublattice, no equality classes", ((1, 0), (1, 2), (-3, -2)),
         (F(2), F(1), F(2)), False),
        ("axis tetrahedron", axis_rays((1, 1, 1)), (F(1),) * 4, True),
    )
    for name, rays, weights, expected in fixtures:
        vertices = tuple(tuple(value / weight for value in ray) for ray, weight in zip(rays, weights))
        facets, rays, weights, alpha, index, bound = verify_geometry(vertices)
        radius = exact_radius(vertices, facets)
        predicted, classes = equality_orbit(rays, weights, alpha, index)
        check(radius <= bound and (radius == bound) == predicted == expected,
              "radius and equality-orbit agreement", (name, radius, bound, predicted, classes))
        if name == "proper sublattice":
            check(index > 1 and classes > 0, "proper orbit obstruction exercised", (index, classes))
        print(f"Radius {name}: mu={radius}, R={bound}, lattice index={index}, equality classes={classes}.",
              flush=True)


if __name__ == "__main__":
    run_events()
    run_geometry()
    run_radii()
    print("ALL CHECKS PASSED")

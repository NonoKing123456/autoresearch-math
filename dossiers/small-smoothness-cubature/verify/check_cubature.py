"""Exact arithmetic checks for Theorem 1 and Corollary 2."""

from collections import Counter
from fractions import Fraction
from itertools import combinations, product
from math import comb, factorial, prod


def require(condition, message):
    if not condition:
        print(f"FAIL: {message}", flush=True)
        raise SystemExit(1)


def compositions(total, dimension):
    for bars in combinations(range(1, total + dimension), dimension - 1):
        positions = (0, *bars, total + dimension)
        yield tuple(right - left - 1 for left, right in zip(positions, positions[1:]))


def check_layers():
    instances = 0
    count_fixtures = 0
    rate_fixtures = 0
    for dimension in range(2, 9):
        for budget_log in range(2, 4097):
            shapes_scale = budget_log ** (dimension - 1)
            last = shapes_scale.bit_length() - 1
            require(2**last <= shapes_scale < 2 ** (last + 1), "last layer")
            if budget_log in (3, 17, 128, 4096):
                ratio = Fraction(shapes_scale, 2**last)
                for smoothness in (Fraction(1, 7), Fraction(3, 7), Fraction(1, 2)):
                    exponent = 1 - 2 * smoothness
                    # Raise the squared norm ratio to a positive integer power.
                    raised_ratio = ratio ** exponent.numerator
                    require(1 <= raised_ratio <= 2**exponent.denominator, "subcritical rate scale")
                    rate_fixtures += 1
            for layer in range(last + 1):
                degree = budget_log + layer + 2 * dimension + 1
                group_size = 2**layer
                require(
                    Fraction(2) ** (budget_log + layer + dimension - degree)
                    == Fraction(2) ** (-dimension - 1),
                    "excluded volume at the full node budget",
                )
                if budget_log >= 16 * dimension**2:
                    require(2 * (degree - 3 * dimension) >= budget_log, "lower layer degree")
                    require(degree <= 2 * budget_log, "upper layer degree")
                if not 3 * dimension <= degree <= 2 * budget_log:
                    continue
                residual = degree - 3 * dimension
                count = comb(residual + dimension - 1, dimension - 1)
                if residual <= 8:
                    explicit_count = sum(1 for _ in compositions(residual, dimension))
                    require(explicit_count == count, "explicit composition count")
                    count_fixtures += 1
                if budget_log >= 16 * dimension**2:
                    scaled_count = factorial(dimension - 1) * count
                    require(
                        shapes_scale <= 2 ** (dimension - 1) * scaled_count
                        and scaled_count <= 2 ** (dimension - 1) * shapes_scale,
                        "uniform two-sided layer size",
                    )
                full, remainder = divmod(count, group_size)
                groups = full + (remainder > 0)
                require(count <= groups * group_size < count + group_size, "group rounding")
                require(groups * group_size <= (3 ** (dimension - 1) + 1) * shapes_scale,
                        "group count upper bound")
                # At r=1/2 every layer has the same normalized group cost scale.
                require(2 ** (degree - budget_log) == group_size * 2 ** (2 * dimension + 1),
                        "critical layer cost")
                instances += 1
    print(f"PASS layers: {instances} budget/layer cases, {count_fixtures} enumerated composition counts, "
          f"{rate_fixtures} exact rate-scale cases")


def box_union_volume(boxes):
    result = Fraction(0)
    for size in range(1, len(boxes) + 1):
        for subset in combinations(boxes, size):
            lengths = [max(Fraction(0), min(hi for _, hi in axis) - max(lo for lo, _ in axis))
                       for axis in zip(*subset)]
            result += (-1) ** (size - 1) * prod(lengths)
    return result


def check_test_geometry():
    cases = 0
    quarter = Fraction(1, 4)
    for dimension in (2, 3):
        nodes = (tuple(Fraction(1, 4) + Fraction(i, 32) for i in range(dimension)),
                 (Fraction(1, 2),) * dimension, (Fraction(0),) * dimension,
                 (Fraction(1),) * dimension)
        for budget_log in range(4, 7):
            for layer in range(3):
                degree = budget_log + layer + 2 * dimension + 1
                shapes = [tuple(3 + entry for entry in shape)
                          for shape in compositions(degree - 3 * dimension, dimension)]
                size = 2**layer
                for group in (shapes[:size], shapes[-size:]):
                    radii = [tuple(Fraction(1, 2**entry) for entry in shape) for shape in group]
                    require(all(radius <= Fraction(1, 8) for row in radii for radius in row),
                            "test support after convolution")
                    boxes = [tuple((max(quarter, z - radius), min(3 * quarter, z + radius))
                                   for z, radius in zip(node, row))
                             for node, row in product(nodes, radii)]
                    boxes = [box for box in boxes if all(lo < hi for lo, hi in box)]
                    excluded_volume = box_union_volume(boxes)
                    core_volume = (2 * quarter)**dimension
                    require(0 <= excluded_volume <= core_volume / 2, "exact clipped union volume")
                    cases += 1
    print(f"PASS excluded boxes: {cases} exact clipped box unions")


def weight_powers(offset):
    # The two powers count displacement in opposite directions independently.
    displacement = sum(offset)
    length = sum(map(abs, offset))
    return (length - displacement) // 2, (length + displacement) // 2


def polynomial_value(coefficients, x, y):
    return sum((count * x**i * y**j for (i, j), count in coefficients.items()), Fraction(0))


def check_block_weights():
    cases = 0
    factors = ((Fraction(1, 3), Fraction(5, 7)), (Fraction(7, 9), Fraction(8, 9)))
    maximum = 8
    for dimension in (2, 3):
        shapes = [shape for layer in range(maximum + 1) for shape in compositions(layer, dimension)]
        require(len(set(shapes)) == len(shapes), "shape uniqueness across layers")
        cube = Counter(weight_powers(offset) for offset in product(range(-maximum, maximum + 1),
                                                                  repeat=dimension))
        for x, y in factors:
            finite_1d = 1 + sum((x**i + y**i for i in range(1, maximum + 1)), Fraction(0))
            infinite_1d = 1 + x / (1 - x) + y / (1 - y)
            require(polynomial_value(cube, x, y) == finite_1d**dimension < infinite_1d**dimension,
                    "factorized geometric sum with exact tails")
        for block in product(range(maximum + 1), repeat=dimension):
            simplex = Counter()
            for shape in shapes:
                difference = tuple(a - s for a, s in zip(block, shape))
                negative, positive = weight_powers(difference)
                decay = sum(max(0, a - s) for a, s in zip(block, shape))
                # Compare the constant and r coefficients of the power of 2.
                raw_power = (-decay, sum(block) - sum(shape))
                factored_power = (-positive, positive - negative)
                require(raw_power == factored_power, "Fourier block reweighting")
                simplex[negative, positive] += 1
            require(all(count <= cube[powers] for powers, count in simplex.items()),
                    "coefficientwise majorization by rectangular offsets")
            cases += 1
    print(f"PASS block weights: {cases} simplex-to-box coefficient comparisons for all positive bases")


def frolov_polynomial(dimension):
    coefficients = [1]
    for index in range(1, dimension + 1):
        center = 4 * index
        old = coefficients
        coefficients = [-center * old[0],
                        *(old[i - 1] - center * old[i] for i in range(1, len(old))), old[-1]]
    coefficients[0] += 2
    return coefficients


def evaluate(polynomial, argument):
    value = 0
    for coefficient in reversed(polynomial):
        value = argument * value + coefficient
    return value


def determinant(matrix):
    rows = [[Fraction(entry) for entry in row] for row in matrix]
    value = Fraction(1)
    for col in range(len(rows)):
        pivot = next((k for k in range(col, len(rows)) if rows[k][col] != 0), None)
        if pivot is None:
            return Fraction(0)
        if pivot != col:
            rows[pivot], rows[col] = rows[col], rows[pivot]
            value = -value
        value *= rows[col][col]
        for k in range(col + 1, len(rows)):
            multiplier = rows[k][col] / rows[col][col]
            for j in range(col + 1, len(rows)):
                rows[k][j] -= multiplier * rows[col][j]
    return value


def check_lattice_polynomials():
    for dimension in range(2, 13):
        polynomial = frolov_polynomial(dimension)
        require(polynomial[-1] == 1 and polynomial[0] % 4 == 2
                and all(c % 2 == 0 for c in polynomial[:-1]), "Eisenstein at 2")
        for center in range(4, 4 * dimension + 1, 4):
            require(evaluate(polynomial, center - 1) * evaluate(polynomial, center + 1) < 0,
                    "real-root bracket")
        # Apply the multiplication-by-t companion action to the basis vector 1.
        orbit = [(1, *(0 for _ in range(dimension - 1)))]
        for _ in range(2 * dimension - 2):
            vector = orbit[-1]
            orbit.append(tuple(a - vector[-1] * b for a, b in zip((0, *vector[:-1]), polynomial)))
        dual_gram = [[orbit[i + j][-1] for j in range(dimension)] for i in range(dimension)]
        require(determinant(dual_gram) == (-1) ** (dimension * (dimension - 1) // 2),
                "integral dual-lattice index")
    print("PASS admissible lattices: root brackets, Eisenstein and unit dual-pairing determinant in d=2..12")


def unit_cube_points(dimension, denominator, shift):
    # A is the determinant-one shear (Az)_1=z_1+z_2, (Az)_i=z_i for i>1.
    def limits(offset):
        return range(ceil_fraction(-offset * denominator), (1 - offset) * denominator // 1 + 1)

    points = {}
    for remaining in product(*(limits(offset) for offset in shift[1:])):
        for first in limits(shift[0] + Fraction(remaining[0], denominator)):
            image = (first + remaining[0], *remaining)
            point = tuple(offset + Fraction(entry, denominator) for offset, entry in zip(shift, image))
            points[first, *remaining] = point
    return points


def ceil_fraction(value):
    return -((-value) // 1)


def check_affine_lattice_maps():
    cases = 0
    for dimension in (2, 3):
        for denominator in (4, 5):
            shift = tuple(Fraction((-1)**i, 5 * denominator) for i in range(dimension))
            shifted = unit_cube_points(dimension, denominator, shift)
            require(all(len(point) == dimension and all(0 <= x <= 1 for x in point)
                        for point in shifted.values()), "shifted nodes in cube")
            # b=(-1,...,-1) has shear coordinates (0,-denominator,...,-denominator).
            base = (0, *(-denominator for _ in range(dimension - 1)))
            finer = unit_cube_points(dimension, 4 * denominator, (Fraction(0),) * dimension)
            reconstructed = {}
            for index, point in finer.items():
                transformed = tuple(-1 + offset + 4 * x for offset, x in zip(shift, point))
                if all(0 <= x <= 1 for x in transformed):
                    reconstructed[tuple(a + b for a, b in zip(base, index))] = transformed
            require(reconstructed == shifted, "translated-rule reindexing")
            # In the periodic lift, the coarse coordinates lie in [-1,1]^d.
            coarse = unit_cube_points(dimension, 2 * denominator, (Fraction(0),) * dimension)
            lifted = unit_cube_points(dimension, 2 * denominator, (Fraction(1, 2),) * dimension)
            left_indices = set(coarse)
            right_indices = {tuple(i - b for i, b in zip(index, base)) for index in lifted}
            require(left_indices == right_indices, "periodic-lift shifted lattice")
            require(Fraction(4**dimension, (4 * denominator)**dimension)
                    == Fraction(2**dimension, (2 * denominator)**dimension)
                    == Fraction(1, denominator**dimension), "Jacobian and rule weight scaling")
            cases += 1
    print(f"PASS affine rules: {cases} exact translated and periodic-lift reindexings with weight scaling")


def main():
    check_layers()
    check_test_geometry()
    check_block_weights()
    check_lattice_polynomials()
    check_affine_lattice_maps()
    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    main()

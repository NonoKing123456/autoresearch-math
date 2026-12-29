"""Independent exact checks for the six-facet theorem and its appendices."""

from collections import Counter
from fractions import Fraction
from functools import cache
from itertools import combinations, product
from math import comb


def require(condition, message):
    if not condition:
        print(f"FAIL: {message}", flush=True)
        raise SystemExit(1)


def integer_det(rows):
    """Fraction-free elimination with row pivoting."""
    matrix = [list(row) for row in rows]
    size = len(matrix)
    previous = sign = 1
    for column in range(size - 1):
        pivot_row = next(
            (row for row in range(column, size) if matrix[row][column]), None
        )
        if pivot_row is None:
            return 0
        if pivot_row != column:
            matrix[column], matrix[pivot_row] = matrix[pivot_row], matrix[column]
            sign = -sign
        pivot = matrix[column][column]
        for row in range(column + 1, size):
            for j in range(column + 1, size):
                numerator = matrix[row][j] * pivot - matrix[row][column] * matrix[column][j]
                matrix[row][j], remainder = divmod(numerator, previous)
                require(remainder == 0, "fraction-free elimination division")
            matrix[row][column] = 0
        previous = pivot
    return sign * matrix[-1][-1]


def rref(rows, pivot_columns):
    matrix = [list(map(Fraction, row)) for row in rows]
    pivots = []
    for column in range(pivot_columns):
        next_row = len(pivots)
        pivot = next((i for i in range(next_row, len(matrix)) if matrix[i][column]), None)
        if pivot is None:
            continue
        matrix[next_row], matrix[pivot] = matrix[pivot], matrix[next_row]
        base = [value / matrix[next_row][column] for value in matrix[next_row]]
        matrix[next_row] = base
        for i, row in enumerate(matrix):
            if i != next_row and row[column]:
                matrix[i] = [value - row[column] * b for value, b in zip(row, base)]
        pivots.append(column)
    return matrix, pivots


def rational_det(rows):
    denominators = []
    cleared = []
    for row in rows:
        scale = 1
        for value in row:
            scale *= Fraction(value).denominator
        denominators.append(scale)
        cleared.append([int(scale * value) for value in row])
    scale = 1
    for denominator in denominators:
        scale *= denominator
    return Fraction(integer_det(cleared), scale)


def dot(first, second):
    return sum((a * b for a, b in zip(first, second)), Fraction(0))


def cofactor_profiles(cube):
    # Compute each affine minor once, independently of the six-label loop.
    minors = {
        labels: integer_det([(1, *cube[i]) for i in labels])
        for labels in combinations(range(len(cube)), 5)
    }
    counts = Counter()
    for labels in combinations(range(len(cube)), 6):
        cofactors = [
            (-1) ** i * minors[labels[:i] + labels[i + 1:]] for i in range(6)
        ]
        for axis in range(-1, 4):
            entries = [1 if axis == -1 else cube[i][axis] for i in labels]
            require(sum(c * entry for c, entry in zip(cofactors, entries)) == 0,
                    f"cofactor kernel identity on {labels}")
        counts[max(tuple(sorted(cofactors)), tuple(sorted(-c for c in cofactors)))] += 1
    expected = {
        (0, 0, 0, 0, 0, 0): 600,
        (-2, -2, -1, 1, 1, 3): 96,
        (-2, -2, 0, 0, 2, 2): 240,
        (-2, -1, -1, -1, 2, 3): 64,
        (-2, -1, -1, 1, 1, 2): 384,
        (-1, -1, -1, -1, 1, 3): 16,
        (-1, -1, -1, -1, 2, 2): 96,
        (-1, -1, -1, 0, 1, 2): 1280,
        (-1, -1, -1, 1, 1, 1): 432,
        (-1, -1, 0, 0, 1, 1): 4800,
    }
    require(counts == expected, f"cofactor profiles {sorted(counts.items())}")
    for profile in sorted(counts):
        magnitudes = sorted(map(abs, profile))
        require(magnitudes[-1] <= 3 and magnitudes[-2] <= 2,
                f"singleton-sign bound for {profile}")
    total = sum(counts.values())
    zero = counts.pop((0,) * 6)
    print(f"COFACTORS: {total} subsets, {zero} zero, {len(counts)} nonzero profiles "
          "with exact table counts")
    require(max(map(abs, minors.values())) == 3, "maximum five-label determinant")
    print(f"FIVE LABELS: {len(minors)} subsets, maximum absolute determinant 3")
    return sorted(counts)


def add_scaled(target, source, scale=1):
    for monomial, coefficient in source.items():
        updated = target.get(monomial, 0) + scale * coefficient
        if updated:
            target[monomial] = updated
        else:
            target.pop(monomial, None)


def multiply(first, second):
    result = {}
    for left, a in first.items():
        for right, b in second.items():
            key = tuple(x + y for x, y in zip(left, right))
            result[key] = result.get(key, 0) + a * b
    return {monomial: coefficient for monomial, coefficient in result.items() if coefficient}


def polynomial_product(factors, size):
    result = {(0,) * size: 1}
    for factor in factors:
        result = multiply(result, factor)
    return result


def variable(size, index, power=1):
    return tuple(power if j == index else 0 for j in range(size))


def pair_factor(size, first, second, first_coefficient=1):
    return {variable(size, first): first_coefficient, variable(size, second): 1}


def divide_by_difference(polynomial, high, low):
    """Divide exactly by x_high - x_low, treating x_high as the main variable."""
    remainder = polynomial.copy()
    quotient = {}
    while remainder:
        leading = max(remainder, key=lambda monomial: monomial[high])
        require(leading[high] > 0, f"nonzero remainder for divisor x{high}-x{low}")
        coefficient = remainder.pop(leading)
        shifted = list(leading)
        shifted[high] -= 1
        quotient[tuple(shifted)] = coefficient
        shifted[low] += 1
        add_scaled(remainder, {tuple(shifted): coefficient})
    return quotient


@cache
def density_numerator(p, q):
    """Combine the simple poles for the sum of p exponential variables.

    If their scales are a_i, its density on t > 0 is the sum of
    a_i^(p-2) exp(-t/a_i) / prod_{l!=i}(a_i-a_l).
    Integrating against the other sum's density multiplies each term by
    prod_j a_i/(a_i+b_j). Clearing cross sums leaves a divided difference.
    Cancel its Vandermonde exactly before allowing coincident magnitudes.
    """
    size = p + q
    alternating = {}
    for i in range(p):
        others = [j for j in range(p) if j != i]
        factors = [{variable(size, i, size - 2): 1}]
        factors += [pair_factor(size, j, k, -1) for j, k in combinations(others, 2)]
        factors += [pair_factor(size, j, k) for j in others for k in range(p, size)]
        add_scaled(alternating, polynomial_product(factors, size), (-1) ** (p - 1 - i))
    for j, k in combinations(range(p), 2):
        alternating = divide_by_difference(alternating, k, j)
    return alternating


def check_recurrence():
    # Check the independently derived numerator against the claimed identity
    # before ordering magnitudes. Include the singleton bases and every pair.
    comparisons = 0
    for size in range(2, 7):
        for p in range(1, size):
            q = size - p
            left, right = tuple(range(p)), tuple(range(p, size))
            numerator = density_numerator(p, q)
            if p == 1 or q == 1:
                lone = 0 if p == 1 else p
                require(numerator == {variable(size, lone, size - 2): 1},
                        f"singleton density at split {(p, q)}")
                comparisons += 1
                continue
            variables = tuple({variable(size, i): 1} for i in range(size))
            for i, j in product(left, right):
                other_left = tuple(k for k in left if k != i)
                other_right = tuple(k for k in right if k != j)
                first = substitute(density_numerator(p, q - 1),
                                   tuple(variables[k] for k in (*left, *other_right)), size)
                second = substitute(density_numerator(p - 1, q),
                                    tuple(variables[k] for k in (*other_left, *right)), size)
                first = multiply(first, polynomial_product(
                    [variables[i], *(pair_factor(size, k, j) for k in other_left)], size))
                second = multiply(second, polynomial_product(
                    [variables[j], *(pair_factor(size, i, k) for k in other_right)], size))
                add_scaled(first, second)
                require(first == numerator, f"density recurrence at {(p, q, i, j)}")
                comparisons += 1
    print(f"DENSITY: {comparisons} exact identities for singleton bases and all recurrence pivots")


def substitute(polynomial, expressions, size):
    @cache
    def power(index, exponent):
        if exponent == 0:
            return {(0,) * size: 1}
        return multiply(power(index, exponent - 1), expressions[index])

    result = {}
    for monomial, coefficient in polynomial.items():
        factors = [power(i, e) for i, e in enumerate(monomial) if e]
        add_scaled(result, polynomial_product(factors, size), coefficient)
    return result


def coefficient_certificate(profiles):
    case_count = positive_count = zero_count = 0
    word_counts = Counter()
    for size in range(4, 7):
        magnitudes = [
            {variable(size, j): 1 for j in range(i, size)} for i in range(size)
        ]
        for signs in product((-1, 1), repeat=size):
            left = tuple(i for i, sign in enumerate(signs) if sign == 1)
            right = tuple(i for i, sign in enumerate(signs) if sign == -1)
            if min(len(left), len(right)) < 2:
                continue
            word_counts[size] += 1
            opposite = next(i for i in range(size) if signs[i] != signs[0])
            factors = []
            for i, j in product(left, right):
                pair = magnitudes[i].copy()
                add_scaled(pair, magnitudes[j])
                factors.append(pair)
            denominator = polynomial_product(factors, size)
            if len(left) > len(right):
                left, right = right, left
            numerator = substitute(density_numerator(len(left), len(right)),
                                   tuple(magnitudes[i] for i in (*left, *right)), size)
            # Sort the signed values, including zero slots for omitted coordinates.
            # Pair this order with increasing cofactors to maximize the dot product.
            increasing_h = sorted(range(6), key=lambda i: (
                signs[i] if i < size else 0,
                (size - i) * signs[i] if i < size else 0,
            ))
            degree = len(factors) + 1
            for profile in profiles:
                maximum = {}
                for cofactor, i in zip(profile, increasing_h):
                    if i < size:
                        add_scaled(maximum, magnitudes[i], cofactor * signs[i])
                gap = multiply(magnitudes[0], denominator)
                gap = {monomial: 6 * coefficient for monomial, coefficient in gap.items()}
                add_scaled(gap, multiply(magnitudes[opposite], denominator), -1)
                add_scaled(gap, multiply(magnitudes[0], multiply(maximum, numerator)), -2)
                bad = next(((m, c) for m, c in gap.items() if c < 0 or sum(m) != degree),
                           None)
                require(bad is None, f"coefficient {bad} at profile {profile}, signs {signs}")
                case_count += 1
                positive_count += len(gap)
                zero_count += comb(degree + size - 1, size - 1) - len(gap)
    require(word_counts == {4: 6, 5: 20, 6: 50}, f"word counts {word_counts}")
    totals = (case_count, positive_count, zero_count)
    require(totals == (684, 920671, 222833), f"coefficient totals {totals}")
    print(f"COEFFICIENTS: {case_count} polynomials, {positive_count} positive, "
          f"{zero_count} zero, 0 negative")


def check_witness(cube):
    label_vertices = [(0,) * 4] + [tuple(int(i != j) for j in range(4)) for i in range(4)]
    vertices = [tuple(8 * x - 5 for x in label) for label in label_vertices]
    label_determinant = integer_det(label_vertices[1:])
    edge_determinant = integer_det([
        tuple(x - y for x, y in zip(vertex, vertices[0])) for vertex in vertices[1:]
    ])
    volume = Fraction(abs(edge_determinant), 24)
    require(label_determinant == -3 and volume == 512, "equality witness volumes")
    # Invert the homogeneous vertex matrix to recover the five facet half-spaces.
    augmented = [[(1, *vertex)[i] for vertex in vertices] +
                 [int(i == j) for j in range(5)] for i in range(5)]
    inverse, pivots = rref(augmented, 5)
    require(pivots == list(range(5)), "witness barycentric inverse")
    barycentric = [row[5:] for row in inverse]
    for i, half_space in enumerate(barycentric):
        retained = [vertex for j, vertex in enumerate(vertices) if j != i]
        centroid = tuple(Fraction(sum(axis), 4) for axis in zip(*retained))
        expected = (1,) * 4 if i == 0 else tuple(1 if j == i - 1 else -1 for j in range(4))
        require(centroid == expected and dot(half_space, (1, *centroid)) == 0,
                f"centroid of witness facet {i}")
        require(dot(half_space, (1, *vertices[i])) == 1 and
                all(dot(half_space, (1, *vertex)) == 0 for vertex in retained),
                f"witness facet {i} supporting hyperplane")
        for corner in cube:
            require(dot(half_space, (1, *(2 * x - 1 for x in corner))) >= 0,
                    f"cube inclusion at facet {i}, corner {corner}")
    # For the standard simplex, the projection zonotope endpoints, scaled
    # by 3!, are all binary vectors and their negatives.
    maximal_det = max(abs(integer_det(rows)) for rows in combinations(cube, 4))
    simplex_f = Fraction(maximal_det, 6 ** 4) / Fraction(1, 24) ** 3
    require(simplex_f == 32, f"direct simplex projection determinant gives {simplex_f}")
    print(f"WITNESS: volume {volume}, 5 prescribed centroids, 80 cube inequalities, "
          f"binary determinant {label_determinant}, simplex F_4={simplex_f}")


def projective_tests():
    cases = (
        ("012479e", "01", "92399/4050", "2509118/54675",
         "137016220056856927/1189689120000000000000"),
        ("0127bcf", "0f", "6353/120", "153/10", "1267384573/12393000000000"),
        ("0127bde", "12", "45623/12150", "185402/18225",
         "5218962943319/62573175000000000"),
    )
    for case, free, leading, block_det, bound_det in cases:
        labels = [tuple(1 if int(digit, 16) & bit else -1 for bit in (8, 4, 2, 1))
                  for digit in case]
        known = [i for i, digit in enumerate(case) if digit in free]
        unknown = [i for i, digit in enumerate(case) if digit not in free]
        # Solve for alpha directly. The two given r entries determine alpha's
        # corresponding entries, and the remaining matrix is affine in labels.
        coefficients = list(zip(*[(1, *label) for label in labels]))
        alpha_columns = []
        for j in range(4):
            fixed = {i: Fraction(3, 40) * labels[i][j] for i in known}
            system = [[row[i] for i in unknown] +
                      [int(k == j + 1) - sum((row[i] * fixed[i] for i in known), Fraction(0))]
                      for k, row in enumerate(coefficients)]
            reduced, pivots = rref(system, 5)
            require(pivots == list(range(5)), f"nonsingular moment system {case}, axis {j}")
            solved = dict(zip(unknown, (row[-1] for row in reduced)))
            alpha_columns.append([(fixed | solved)[i] for i in range(7)])
        alpha = list(zip(*alpha_columns))
        u = [dot(row, label) / 4 for row, label in zip(alpha, labels)]
        center = [Fraction(4, 5) * dot(u, axis) for axis in zip(*labels)]
        weights = [value - dot(row, center) / 4 for value, row in zip(u, alpha)]
        b_rows = [(1, *(x - y for x, y in zip(label, center))) for label in labels]
        q_rows = [(weight, *row) for weight, row in zip(weights, alpha)]
        reduced, pivots = rref(zip(*q_rows), 7)
        require(len(pivots) == 5, f"projective null-space rank {case}")
        directions = list(zip(*(b[1:] for b in b_rows)))
        for column in range(7):
            if column not in pivots:
                vector = [Fraction(0)] * 7
                vector[column] = Fraction(1)
                for row, pivot in enumerate(pivots):
                    vector[pivot] = -reduced[row][column]
                directions.append(vector)
        # tr((b_i q_i)(b_j q_j)) = (q_i b_j)(q_j b_i).
        pairing = [[dot(q, b) for b in b_rows] for q in q_rows]
        gram = [[sum((a[i] * b[j] * pairing[i][j] * pairing[j][i]
                     for i, j in product(range(7), repeat=2)), Fraction(0))
                 for b in directions] for a in directions]
        lower = [row[4:] for row in gram[4:]]
        det_lower = rational_det(lower)
        require(lower[0][0] == Fraction(leading) > 0, f"projective leading minor {case}")
        require(det_lower == Fraction(block_det) > 0, f"projective block determinant {case}")
        det_bound = rational_det(gram) / (30 ** 4 * det_lower)
        require(det_bound == Fraction(bound_det) < Fraction(1, 8100),
                f"projective determinant bound {case}: {det_bound}")
        print(f"PROJECTIVE {case}: G22[0,0]={lower[0][0]}, det G22={det_lower}, "
              f"det W={det_bound} < 1/8100")


def main():
    cube = list(product((0, 1), repeat=4))
    profiles = cofactor_profiles(cube)
    check_recurrence()
    coefficient_certificate(profiles)
    check_witness(cube)
    projective_tests()
    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    main()

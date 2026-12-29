from fractions import Fraction
from itertools import product
from math import comb, factorial, prod


def require(condition, details):
    if not condition:
        print(f"FAILED {details}")
        raise SystemExit(1)


def compositions(total, dimension):
    if dimension == 1:
        yield (total,)
        return
    for first in range(total + 1):
        for rest in compositions(total - first, dimension - 1):
            yield (first, *rest)


def check_lower_counts():
    layers = 0
    for dimension in range(2, 9):
        degree = dimension - 1
        for logarithm in range(2, 4097):
            size = logarithm ** degree
            for layer in range(size.bit_length()):
                level = logarithm + layer + 2 * dimension + 1
                if not 3 * dimension <= level <= 2 * logarithm:
                    continue
                reduced_level = level - 3 * dimension
                numerator = prod(reduced_level + i for i in range(1, dimension))
                shapes, remainder = divmod(numerator, factorial(degree))
                group_capacity = 1 << layer
                full_groups, leftover = divmod(shapes, group_capacity)
                context = (dimension, logarithm, layer)
                require(remainder == 0 and 0 < shapes <= (3 * logarithm) ** degree,
                        ("lower shape count", context))
                require(group_capacity * (full_groups + int(leftover != 0))
                        <= (3 ** degree + 1) * size, ("group count", context))
                # Use units of 2**level for the volume and node budget 2**logarithm.
                excluded_units = (1 << logarithm) * group_capacity * (1 << dimension)
                require(excluded_units * (1 << (dimension + 1)) == 1 << level,
                        ("excluded volume", context))
                if logarithm <= 16 and dimension <= 4:
                    explicit_shapes = 0
                    for _ in compositions(reduced_level, dimension):
                        explicit_shapes += 1
                    require(explicit_shapes == shapes, ("enumerated shapes", context))
                layers += 1
    print(f"LOWER COUNTS {layers} layers, exclusion bound 2^(-d-1)")


def check_offset_weights():
    cases = 0
    for dimension in (2, 3):
        shapes = [shape for total in range(9) for shape in compositions(total, dimension)]
        for denominator, base in ((3, Fraction(5, 4)), (2, Fraction(7, 5))):
            coordinate_weight = {
                offset: base ** (-(denominator - 1) * max(offset, 0) - max(-offset, 0))
                for offset in range(-8, 9)
            }
            # Reconstruct the bilateral geometric sum from its two ratios.
            positive_ratio = base ** (1 - denominator)
            negative_ratio = 1 / base
            bilateral_sum = (
                1 + positive_ratio / (1 - positive_ratio)
                + negative_ratio / (1 - negative_ratio)
            )
            for point in product(range(9), repeat=dimension):
                total = sum(
                    (prod(coordinate_weight[a - s] for a, s in zip(point, shape))
                     for shape in shapes),
                    Fraction(0),
                )
                require(total <= bilateral_sum ** dimension,
                        ("offset weight sum", dimension, denominator, point))
                cases += 1
    print(f"OFFSET WEIGHTS {cases} finite sums with rational bases")


def check_upper_counts_and_tail():
    layers = 0
    tails = 0
    for dimension in range(2, 9):
        degree = dimension - 1
        for exponent in range(4, 15):
            logarithm = 1 << exponent
            size = logarithm ** degree
            largest_layer = size.bit_length() - 1
            require(1 << largest_layer <= size < 1 << (largest_layer + 1),
                    ("split scale", dimension, exponent))
            for shift in (0, 3, 8):
                first_layer = logarithm - shift
                for layer in range(largest_layer + 1):
                    count = comb(first_layer + layer + degree, degree)
                    require(count <= (3 * logarithm) ** degree,
                            ("upper layer shape count", dimension, exponent, shift, layer))
                    layers += 1
                for index in range(1, 65):
                    level = first_layer + largest_layer + index
                    count = comb(level + degree, degree)
                    require(count <= (3 * logarithm * (1 + index)) ** degree,
                            ("tail shape count", dimension, exponent, shift, index))
                    tails += 1
        for ratio in (Fraction(2, 3), Fraction(7, 8)):
            prefix = sum(((1 + index) ** degree * ratio ** index
                          for index in range(1, 65)), Fraction(0))
            require(prefix <= factorial(degree) / (1 - ratio) ** dimension,
                    ("geometric tail", dimension, ratio))
    print(f"UPPER COUNTS {layers} initial layers and {tails} tail layers, 14 rational tails")


def check_fourier_phase():
    cases = 0
    shift = (Fraction(-2, 5), Fraction(3, 7))
    point = (Fraction(1, 4), Fraction(2, 3))
    for scale in (Fraction(1, 2), Fraction(1, 3)):
        for lattice_index in product(range(-2, 3), repeat=2):
            y0, y1 = (value + index for value, index in zip(point, lattice_index))
            x0 = scale * (y0 + y1 / 3) + shift[0]
            x1 = scale * y1 + shift[1]
            for ell0, ell1 in product(range(-2, 3), repeat=2):
                # Solve T^T u = ell directly by forward substitution.
                dual0 = ell0 / scale
                dual1 = ell1 / scale - dual0 / 3
                input_phase = ell0 * y0 + ell1 * y1
                output_phase = dual0 * (x0 - shift[0]) + dual1 * (x1 - shift[1])
                require(input_phase == output_phase,
                        ("affine phase", scale, lattice_index, ell0, ell1))
                cases += 1
    print(f"FOURIER PHASE {cases} exact translated phase identities")


def determinant(matrix):
    rows = [[Fraction(value) for value in row] for row in matrix]
    answer = Fraction(1)
    for column in range(len(rows)):
        pivot = next((row for row in range(column, len(rows)) if rows[row][column]), None)
        if pivot is None:
            return Fraction(0)
        if pivot != column:
            rows[column], rows[pivot] = rows[pivot], rows[column]
            answer = -answer
        pivot_value = rows[column][column]
        answer *= pivot_value
        for row in range(column + 1, len(rows)):
            factor = rows[row][column] / pivot_value
            for index in range(column + 1, len(rows)):
                rows[row][index] -= factor * rows[column][index]
    return answer


def lattice_polynomial(dimension):
    coefficients = [1]
    for index in range(1, dimension + 1):
        updated = [0] * (len(coefficients) + 1)
        for power, coefficient in enumerate(coefficients):
            updated[power] -= 4 * index * coefficient
            updated[power + 1] += coefficient
        coefficients = updated
    coefficients[0] += 2
    return coefficients


def evaluate(coefficients, value):
    result = 0
    for coefficient in reversed(coefficients):
        result = value * result + coefficient
    return result


def multiply_by_variable(vector, polynomial):
    return [previous - vector[-1] * coefficient
            for previous, coefficient in zip([0, *vector[:-1]], polynomial[:-1])]


def check_lattice_construction():
    root_brackets = 0
    norms = 0
    for dimension in range(2, 13):
        polynomial = lattice_polynomial(dimension)
        require(polynomial[-1] == 1 and polynomial[0] % 4 == 2
                and all(value % 2 == 0 for value in polynomial[:-1]),
                ("Eisenstein conditions", dimension))
        for index in range(1, dimension + 1):
            require(evaluate(polynomial, 4 * index - 1)
                    * evaluate(polynomial, 4 * index + 1) < 0,
                    ("sign-changing interval", dimension, index))
            root_brackets += 1
        # The pairing on the integral quotient takes the top coefficient of a product.
        power = [1] + [0] * (dimension - 1)
        top_coefficients = []
        for _ in range(2 * dimension - 1):
            top_coefficients.append(power[-1])
            power = multiply_by_variable(power, polynomial)
        pairing = [[top_coefficients[i + j] for j in range(dimension)]
                   for i in range(dimension)]
        expected = (-1) ** (dimension * (dimension - 1) // 2)
        require(determinant(pairing) == expected, ("unimodular pairing", dimension))
        # Norms of nonzero linear polynomials equal their quotient multiplication determinants.
        for a, b in product(range(-2, 3), repeat=2):
            if a == b == 0:
                continue
            columns = []
            basis_vector = [1] + [0] * (dimension - 1)
            for _ in range(dimension):
                shifted = multiply_by_variable(basis_vector, polynomial)
                columns.append([a * x + b * y for x, y in zip(basis_vector, shifted)])
                basis_vector = shifted
            norm = determinant(zip(*columns))
            if b:
                expected_norm = (-b) ** dimension * evaluate(polynomial, Fraction(-a, b))
            else:
                expected_norm = a ** dimension
            require(norm == expected_norm and norm.denominator == 1 and abs(norm) >= 1,
                    ("quotient norm", dimension, a, b))
            norms += 1
    print(f"LATTICE CONSTRUCTION 11 dimensions, {root_brackets} root brackets, {norms} exact norms")


def main():
    check_lower_counts()
    check_offset_weights()
    check_upper_counts_and_tail()
    check_fourier_phase()
    check_lattice_construction()
    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    main()

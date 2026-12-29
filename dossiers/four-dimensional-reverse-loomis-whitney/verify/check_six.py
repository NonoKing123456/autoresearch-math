"""Independent exact checks of the four-dimensional six-facet proof."""

from collections import Counter, defaultdict
from fractions import Fraction
from functools import lru_cache
from itertools import combinations, permutations, product
from math import comb, lcm, prod


EXPECTED = {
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
CUBE = tuple(product(range(2), repeat=4))


def require(condition, message):
    if not condition:
        print(f"FAIL: {message}", flush=True)
        raise SystemExit(1)


def determinant(rows):
    """Integer determinant by fraction-free elimination with pivoting."""
    rows = [list(row) for row in rows]
    size = len(rows)
    previous = sign = 1
    for column in range(size - 1):
        pivot_row = next(
            (row for row in range(column, size) if rows[row][column]), None
        )
        if pivot_row is None:
            return 0
        if pivot_row != column:
            rows[column], rows[pivot_row] = rows[pivot_row], rows[column]
            sign = -sign
        pivot = rows[column][column]
        for row in range(column + 1, size):
            for col in range(column + 1, size):
                numerator = pivot * rows[row][col] - rows[row][column] * rows[column][col]
                quotient, remainder = divmod(numerator, previous)
                require(remainder == 0, "nonexact determinant division")
                rows[row][col] = quotient
            rows[row][column] = 0
        previous = pivot
    return sign * rows[-1][-1]


def cofactors(vertices):
    rows = tuple((1, *vertex) for vertex in vertices)
    result = tuple(
        (-1) ** index * determinant(rows[:index] + rows[index + 1 :])
        for index in range(6)
    )
    require(
        all(sum(coef * value for coef, value in zip(result, column)) == 0
            for column in zip(*rows)),
        f"cofactors do not annihilate {vertices}",
    )
    return result


def check_profiles():
    counts = Counter()
    examples = {}
    for vertices in combinations(CUBE, 6):
        vector = cofactors(vertices)
        profile = max(tuple(sorted(vector)), tuple(sorted(-coef for coef in vector)))
        counts[profile] += 1
        if any(profile):
            examples.setdefault(profile, (vertices, vector))
        magnitudes = sorted(map(abs, vector), reverse=True)
        require(magnitudes[0] <= 3 and magnitudes[1] <= 2, f"singleton bound: {vector}")
    require(counts == EXPECTED, f"profile counts: {sorted(counts.items())}")
    print(
        f"COFACTORS: {sum(counts.values())} subsets, "
        f"{counts[(0,) * 6]} zero vectors, {len(examples)} nonzero profiles, "
        "all multiplicities match Appendix F and ordered magnitudes are bounded by (3,2,2,2,2,2)"
    )
    return examples


def add(*polynomials):
    result = defaultdict(int)
    for polynomial in polynomials:
        for powers, coefficient in polynomial.items():
            result[powers] += coefficient
    return {powers: coefficient for powers, coefficient in result.items() if coefficient}


def scale(polynomial, coefficient):
    return {powers: coefficient * value for powers, value in polynomial.items() if coefficient * value}


def multiply(left, right):
    result = defaultdict(int)
    for left_powers, left_value in left.items():
        for right_powers, right_value in right.items():
            powers = tuple(a + b for a, b in zip(left_powers, right_powers))
            result[powers] += left_value * right_value
    return {powers: coefficient for powers, coefficient in result.items() if coefficient}


def multiply_all(factors, one):
    result = one
    for factor in factors:
        result = multiply(result, factor)
    return result


def exact_polynomial_quotient(numerator, denominator):
    """Divide in lexicographic monomial order and require zero remainder."""
    remainder = dict(numerator)
    quotient = {}
    leading = max(denominator)
    while remainder:
        powers = max(remainder)
        shifted = tuple(a - b for a, b in zip(powers, leading))
        coefficient, residue = divmod(remainder[powers], denominator[leading])
        require(min(shifted) >= 0 and residue == 0, "nonexact density polynomial division")
        quotient[shifted] = coefficient
        for divisor_powers, divisor_value in denominator.items():
            target = tuple(a + b for a, b in zip(shifted, divisor_powers))
            value = remainder.get(target, 0) - coefficient * divisor_value
            if value:
                remainder[target] = value
            else:
                remainder.pop(target, None)
    return quotient


@lru_cache(maxsize=None)
def density_numerator(first, second, size):
    """Clear the cross-sums in the partial fraction formula for the density."""
    if len(first) > len(second):
        return density_numerator(second, first, size)
    one = {(0,) * size: 1}

    def variable(index, exponent=1):
        return {tuple(exponent if col == index else 0 for col in range(size)): 1}

    def vandermonde(indices):
        return multiply_all(
            (add(variable(i), scale(variable(j), -1)) for i, j in combinations(indices, 2)),
            one,
        )

    terms = []
    for position, index in enumerate(first):
        others = tuple(i for i in first if i != index)
        cross_terms = (add(variable(i), variable(j)) for i in others for j in second)
        term = multiply(variable(index, len(first) + len(second) - 2), vandermonde(others))
        terms.append(scale(multiply_all(cross_terms, term), (-1) ** position))
    return exact_polynomial_quotient(add(*terms), vandermonde(first))


def expand_in_gaps(polynomial, size, gaps):
    one = {(0,) * size: 1}

    @lru_cache(maxsize=None)
    def power(index, exponent):
        if exponent == 0:
            return one
        return multiply(gaps[index], power(index, exponent - 1))

    terms = []
    for powers, coefficient in polynomial.items():
        terms.append(
            multiply_all(
                (power(index, exponent) for index, exponent in enumerate(powers) if exponent),
                scale(one, coefficient),
            )
        )
    return add(*terms)


def maximum_linear_form(assignments, signs, gap_monomials):
    # Check the extremizing assignment by all distinct cofactor permutations.
    prefixes = []
    for assignment in assignments:
        total = 0
        row = []
        for index, sign in enumerate(signs):
            total += sign * assignment[index]
            row.append(total)
        prefixes.append(tuple(row))
    maxima = tuple(map(max, zip(*prefixes)))
    require(maxima in prefixes, f"no simultaneous linear maximum for {signs}")
    return {powers: coefficient for powers, coefficient in zip(gap_monomials, maxima) if coefficient}


def check_polynomials(profiles):
    counts = Counter()
    slots = positive = 0
    assignments = {profile: sorted(set(permutations(profile))) for profile in profiles}
    for size in range(4, 7):
        one = {(0,) * size: 1}
        monomials = tuple(tuple(int(i == j) for j in range(size)) for i in range(size))
        gaps = tuple({powers: 1 for powers in monomials[i:]} for i in range(size))
        for signs in product((-1, 1), repeat=size):
            first = tuple(i for i, sign in enumerate(signs) if sign == 1)
            second = tuple(i for i, sign in enumerate(signs) if sign == -1)
            if min(len(first), len(second)) < 2:
                continue
            opposite = next(i for i, sign in enumerate(signs) if sign != signs[0])
            degree = len(first) * len(second) + 1
            denominator = multiply_all((add(gaps[i], gaps[j]) for i in first for j in second), one)
            numerator = expand_in_gaps(density_numerator(first, second, size), size, gaps)
            require(
                numerator and all(sum(powers) == degree - 2 for powers in numerator),
                f"density numerator degree for {signs}",
            )
            threshold = multiply(add(scale(gaps[0], 6), scale(gaps[opposite], -1)), denominator)
            for profile, choices in assignments.items():
                linear = maximum_linear_form(choices, signs, monomials)
                penalty = scale(multiply(multiply(gaps[0], linear), numerator), -2)
                certificate = add(threshold, penalty)
                for powers, coefficient in certificate.items():
                    require(sum(powers) == degree, f"unexpected certificate degree: {profile}, {signs}, {powers}")
                    require(coefficient > 0, f"negative coefficient: {profile}, {signs}, {powers}, {coefficient}")
                counts[size] += 1
                slots += comb(degree + size - 1, size - 1)
                positive += len(certificate)
    require(counts == {4: 54, 5: 180, 6: 450}, f"certificate case counts: {counts}")
    print(
        f"GAP CERTIFICATE: {sum(counts.values())} cases "
        f"({counts[4]}/{counts[5]}/{counts[6]} by support size), "
        f"{slots} coefficient slots, {positive} positive and {slots - positive} zero"
    )


def rational_determinant(columns):
    scales = [lcm(*(entry.denominator for entry in column)) for column in columns]
    rows = zip(*[tuple(int(entry * factor) for entry in column)
                 for column, factor in zip(columns, scales)])
    return Fraction(determinant(rows), prod(scales))


def volume_from_section_vertices(labels, signed_weights):
    # A slice vertex is either an original simplex vertex or a crossing of an edge.
    vertices = []
    active = []
    for i, weight in enumerate(signed_weights):
        if weight == 0:
            vertices.append(tuple(map(Fraction, labels[i])))
            active.append({i})
    for i, j in combinations(range(6), 2):
        if signed_weights[i] * signed_weights[j] < 0:
            left, right = abs(signed_weights[i]), abs(signed_weights[j])
            vertices.append(tuple(Fraction(right*a + left*b, left + right)
                                  for a, b in zip(labels[i], labels[j])))
            active.append({i, j})

    @lru_cache(maxsize=None)
    def pulling(face):
        if len(face) == 1:
            return (tuple(face),)
        candidates = {frozenset(v for v in face if i not in active[v]) for i in range(6)}
        candidates.difference_update((face, frozenset()))
        anchor = min(face)
        facets = [side for side in candidates if anchor not in side
                  and not any(side < other for other in candidates)]
        return tuple((anchor, *simplex) for side in facets for simplex in pulling(side))

    total = Fraction(0)
    simplices = pulling(frozenset(range(len(vertices))))
    require(simplices, "section pulling triangulation has no simplices")
    for anchor, *others in simplices:
        require(len(others) == 4, f"wrong simplex dimension for {signed_weights}")
        columns = [tuple(x - y for x, y in zip(vertices[other], vertices[anchor])) for other in others]
        total += abs(rational_determinant(columns))
    return total


def check_section_geometry(examples):
    weights = (
        (1, -1, 0, 0, 0, 0),
        (1, -2, -3, 0, 0, 0),
        (1, -2, -3, -4, -5, -6),
        (2, 2, -2, -2, 0, 0),
        (3, -1, -2, 4, -5, 0),
        (2, -3, 2, -3, 2, -3),
        (1, 2, 3, -4, -5, -6),
        (1, -2, -3, -4, 5, -6),
    )
    tested = support_sizes = 0
    types = set()
    for labels, vector in examples.values():
        for signed in weights:
            cofactor_dot = abs(sum(a*b for a, b in zip(signed, vector)))
            if cofactor_dot == 0:
                continue
            reduced = tuple(weight for weight in signed if weight)
            first = tuple(i for i, weight in enumerate(reduced) if weight > 0)
            second = tuple(i for i, weight in enumerate(reduced) if weight < 0)
            magnitudes = tuple(map(abs, reduced))
            numerator = density_numerator(first, second, len(reduced))
            evaluated = sum(value * prod(r**e for r, e in zip(magnitudes, powers))
                            for powers, value in numerator.items())
            denominator = prod(magnitudes[i] + magnitudes[j] for i in first for j in second)
            predicted = Fraction(cofactor_dot * evaluated, denominator)
            actual = volume_from_section_vertices(labels, signed)
            require(actual == predicted, f"E1 density versus geometry: {labels}, {signed}, {actual}, {predicted}")
            maximum_index = max(range(6), key=lambda i: abs(signed[i]))
            maximum = abs(signed[maximum_index])
            opposite = max(abs(weight) for weight in signed if weight * signed[maximum_index] < 0)
            require(actual <= 3 - Fraction(opposite, 2 * maximum), f"geometric gap: {labels}, {signed}")
            tested += 1
            types.add(tuple(sorted((len(first), len(second)))))
            support_sizes |= 1 << len(reduced)
    require(support_sizes == sum(1 << k for k in range(2, 7)), "missing section support size")
    require(types == {(1, 1), (1, 2), (1, 5), (2, 2), (2, 3), (2, 4), (3, 3)}, f"section sign types: {types}")
    print(f"SECTION GEOMETRY: {tested} nondegenerate rational sections, support sizes 2–6, exact agreement with E1 and gap")


def check_sharpness():
    counts = Counter(abs(determinant(tuple((1, *v) for v in vertices)))
                     for vertices in combinations(CUBE, 5))
    require(sum(counts.values()) == comb(16, 5) and max(counts) == 3, f"five-label determinants: {counts}")

    # Endpoint sums for the standard simplex projection body, scaled by 6.
    area_vectors = [(1, 1, 1, 1)]
    area_vectors.extend(tuple(-int(i == j) for j in range(4)) for i in range(4))
    endpoint_sums = sorted({
        tuple(sum(flag * row[j] for flag, row in zip(flags, area_vectors)) for j in range(4))
        for flags in product(range(2), repeat=5)
    })
    maximum_determinant = max(abs(determinant(rows)) for rows in combinations(endpoint_sums, 4))
    simplex_f = Fraction(maximum_determinant, 6**4) / Fraction(1, 24)**3
    require(simplex_f == 32, f"simplex F4: {simplex_f}")

    vertices = [(-5,) * 4]
    vertices.extend(tuple(8 * int(i != j) - 5 for j in range(4)) for i in range(4))
    volume = Fraction(abs(determinant(tuple((1, *row) for row in vertices))), 24)
    require(volume == 512, f"cube-centroid witness volume: {volume}")
    for missing in range(5):
        normal = (1,) * 4 if missing == 0 else tuple(3 * int(j == missing - 1) - 1 for j in range(4))
        facet = [row for index, row in enumerate(vertices) if index != missing]
        offset = sum(abs(entry) for entry in normal)
        require(all(sum(a*b for a, b in zip(row, normal)) == offset for row in facet)
                and sum(a*b for a, b in zip(vertices[missing], normal)) < offset,
                f"witness facet and cube containment: {missing}")
        centroid = tuple(Fraction(sum(column), 4) for column in zip(*facet))
        require(centroid == tuple(1 if entry > 0 else -1 for entry in normal),
                f"witness centroid: {missing}, {centroid}")
    print(
        f"SHARPNESS: {sum(counts.values())} five-label subsets, maximum determinant 3, "
        f"simplex F4={simplex_f}, cube-centroid simplex volume {volume}"
    )


def main():
    profiles = check_profiles()
    check_polynomials(profiles)
    check_section_geometry(profiles)
    check_sharpness()
    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    main()

"""Exact Gate 2 checks derived from the moment and character definitions."""

from collections import Counter, defaultdict
from fractions import Fraction
from functools import cache
from itertools import combinations, permutations, product
from math import comb, factorial, prod


ZERO = (0,)
ONE = (1,)


def require(condition, context):
    if not condition:
        print(f"FAIL {context}")
        raise SystemExit(1)


def normalize(coefficients):
    while len(coefficients) > 1 and coefficients[-1] == 0:
        coefficients.pop()
    return tuple(coefficients) if coefficients else ZERO


def linear_combination(terms):
    result = [0]
    for scalar, polynomial in terms:
        if scalar == 0 or polynomial == ZERO:
            continue
        if len(result) < len(polynomial):
            result.extend([0] * (len(polynomial) - len(result)))
        for degree, coefficient in enumerate(polynomial):
            result[degree] += scalar * coefficient
    return normalize(result)


def multiply(left, right):
    if left == ZERO or right == ZERO:
        return ZERO
    coefficients = [0] * (len(left) + len(right) - 1)
    for i, a in enumerate(left):
        if a:
            for j, b in enumerate(right):
                coefficients[i + j] += a * b
    return normalize(coefficients)


def nonnegative(polynomial):
    return min(polynomial) >= 0


@cache
def moment(index):
    return tuple(comb(index, h) ** 2 for h in range(index + 1))


@cache
def moment_product(indices):
    if not indices:
        return ONE
    return multiply(moment(indices[-1]), moment_product(indices[:-1]))


@cache
def pascal_polynomial(index, height):
    if height > index:
        return ZERO
    return tuple(comb(index, u) * comb(index, u + height)
                 for u in range(index - height + 1))


@cache
def partitions(size, limit):
    if size == 0:
        return ((),)
    return tuple((part,) + tail for part in range(min(size, limit), 0, -1)
                 for tail in partitions(size - part, part))


def permutation_sign(permutation):
    sign = 1
    for i, a in enumerate(permutation):
        for b in permutation[i + 1:]:
            if a > b:
                sign = -sign
    return sign


def cycle_type(permutation):
    visited = set()
    lengths = []
    for i in range(len(permutation)):
        if i in visited:
            continue
        length = 0
        while i not in visited:
            visited.add(i)
            length += 1
            i = permutation[i]
        lengths.append(length)
    return tuple(sorted(lengths, reverse=True))


@cache
def alternant_coefficient(cycles, exponents):
    """Coefficient in Vandermonde times the product of cycle power sums."""
    if not cycles:
        descending = tuple(range(len(exponents) - 1, -1, -1))
        if tuple(sorted(exponents, reverse=True)) != descending:
            return 0
        return permutation_sign(tuple(len(exponents) - 1 - e for e in exponents))

    length, rest = cycles[0], cycles[1:]
    coefficient = 0
    for i, exponent in enumerate(exponents):
        if exponent >= length:
            reduced = exponents[:i] + (exponent - length,) + exponents[i + 1:]
            coefficient += alternant_coefficient(rest, reduced)
    return coefficient


@cache
def character(shape, cycles):
    # Frobenius's formula uses the coefficient at lambda + (ell-1,...,0).
    exponents = tuple(part + len(shape) - 1 - i for i, part in enumerate(shape))
    return alternant_coefficient(cycles, exponents)


def class_size(rank, cycles):
    return factorial(rank) // prod(length ** count * factorial(count)
                                   for length, count in Counter(cycles).items())


@cache
def subgroup_classes(content):
    if not content:
        return {(): 1}
    first, rest = content[0], content[1:]
    distribution = Counter()
    for cycles in partitions(first, first):
        for tail, multiplicity in subgroup_classes(rest).items():
            combined = tuple(sorted(cycles + tail, reverse=True))
            distribution[combined] += class_size(first, cycles) * multiplicity
    return distribution


def dominates(shape, content):
    balance = 0
    for i in range(max(len(shape), len(content))):
        balance += (shape[i] if i < len(shape) else 0)
        balance -= (content[i] if i < len(content) else 0)
        if balance < 0:
            return False
    return True


def check_characters():
    orthogonality_checks = hook_checks = invariant_checks = 0
    for rank in range(1, 9):
        shapes = partitions(rank, rank)
        for left, right in combinations_with_diagonal(shapes):
            pairing = sum((Fraction(class_size(rank, cycles), factorial(rank))
                           * character(left, cycles) * character(right, cycles)
                           for cycles in shapes), Fraction(0))
            require(pairing == int(left == right), ("character orthogonality", left, right))
            orthogonality_checks += 1

        if rank >= 2:
            hook = (2,) + (1,) * (rank - 2)
            for cycles in shapes:
                expected = (-1) ** (rank - len(cycles)) * (cycles.count(1) - 1)
                require(character(hook, cycles) == expected, ("hook character", hook, cycles))
                hook_checks += 1

        for content in shapes:
            order = prod(factorial(block) for block in content)
            for shape in shapes:
                dimension = sum((Fraction(count, order) * character(shape, cycles)
                                 for cycles, count in subgroup_classes(content).items()),
                                Fraction(0))
                require(dimension.denominator == 1 and dimension >= 0,
                        ("fixed-space dimension", shape, content, dimension))
                require(dimension == 0 or dominates(shape, content),
                        ("fixed-space dominance", shape, content, dimension))
                require(shape != content or dimension == 1,
                        ("diagonal fixed-space dimension", shape, dimension))
                invariant_checks += 1

    print(f"CHARACTERS ranks=1..8 orthogonality_pairs={orthogonality_checks} "
          f"hook_cycle_types={hook_checks} fixed_space_pairs={invariant_checks}")


def combinations_with_diagonal(items):
    for i, left in enumerate(items):
        for right in items[i:]:
            yield left, right


def minor_product_columns(perms):
    """Generate determinant products by changing disjoint pairs in a monomial."""
    pairings = tuple(combinations(range(4), 2))
    block_collections = [(pair,) for pair in pairings]
    block_collections.extend((first, second) for first, second in combinations(pairings, 2)
                             if set(first).isdisjoint(second))
    positions = {permutation: i for i, permutation in enumerate(perms)}
    columns = []
    for blocks in block_collections:
        for permutation in perms:
            if any(permutation[i] > permutation[j] for i, j in blocks):
                continue
            column = [0] * len(perms)
            for switches in product((False, True), repeat=len(blocks)):
                image = list(permutation)
                sign = 1
                for (i, j), switch in zip(blocks, switches):
                    if switch:
                        image[i], image[j] = image[j], image[i]
                        sign = -sign
                column[positions[tuple(image)]] = sign
            columns.append(tuple(column))
    return columns


def nonnegative_solution(columns, target):
    """Solve column*weights=target with an exact phase-one simplex tableau."""
    rows = len(target)
    variable_count = len(columns)
    basis = list(range(variable_count, variable_count + rows))
    costs = [0] * variable_count + [1] * rows
    tableau = []
    for i, value in enumerate(target):
        sign = -1 if value < 0 else 1
        tableau.append([Fraction(sign * column[i]) for column in columns]
                       + [Fraction(int(i == j)) for j in range(rows)]
                       + [Fraction(abs(value))])

    # Bland's rule selects both pivots. The last tableau column is the RHS.
    while True:
        entering = None
        for j, cost in enumerate(costs):
            reduced = Fraction(cost) - sum((costs[b] * row[j]
                                            for b, row in zip(basis, tableau)), Fraction(0))
            if reduced < 0:
                entering = j
                break
        if entering is None:
            break
        ratios = [(row[-1] / row[entering], basis[i], i)
                  for i, row in enumerate(tableau) if row[entering] > 0]
        require(bool(ratios), "phase-one simplex has no leaving variable")
        _, _, leaving = min(ratios)
        pivot_row = [value / tableau[leaving][entering] for value in tableau[leaving]]
        for i, row in enumerate(tableau):
            if i != leaving and row[entering] != 0:
                tableau[i] = [value - row[entering] * pivot
                              for value, pivot in zip(row, pivot_row)]
        tableau[leaving] = pivot_row
        basis[leaving] = entering

    artificial = sum((costs[b] * row[-1] for b, row in zip(basis, tableau)), Fraction(0))
    require(artificial == 0, ("phase-one infeasible", target, artificial))
    weights = [Fraction(0)] * variable_count
    for b, row in zip(basis, tableau):
        if b < variable_count:
            weights[b] = row[-1]
    return weights


def check_order_four():
    perms = tuple(permutations(range(4)))
    columns = minor_product_columns(perms)
    for shape in ((3, 1), (2, 2)):
        target = [character(shape, cycle_type(permutation)) for permutation in perms]
        weights = nonnegative_solution(columns, target)
        require(all(weight >= 0 for weight in weights), ("negative minor-product weight", shape))
        for i, permutation in enumerate(perms):
            coefficient = sum((column[i] * weight for column, weight in zip(columns, weights)),
                              Fraction(0))
            require(coefficient == target[i], ("generic immanant coefficient", shape, permutation))
        print(f"ORDER_FOUR shape={shape} monomials={len(perms)} candidates={len(columns)} "
              f"positive_weights={len([w for w in weights if w > 0])} "
              f"weight_denominators={sorted({w.denominator for w in weights if w > 0})}")


def production_entry(row, column):
    if column == row + 1:
        return ONE
    if column == row:
        return (1, 1)
    if column == row - 1:
        return (0, 2 if column == 0 else 1)
    return ZERO


def height_weight(height):
    return (0,) * height + (1 if height == 0 else 2,)


def check_factorization(size):
    basis = tuple(tuple(pascal_polynomial(i, h) for h in range(size)) for i in range(size))
    production = tuple(tuple(production_entry(i, j) for j in range(size)) for i in range(size))
    hankel = tuple(tuple(moment(i + j) for j in range(size)) for i in range(size))
    for i, j in product(range(size), repeat=2):
        expanded = linear_combination((1, multiply(multiply(basis[i][h], height_weight(h)),
                                                   basis[j][h])) for h in range(size))
        require(expanded == hankel[i][j], ("moment factorization", i, j))
        if i > 0:
            next_row = linear_combination((1, multiply(basis[i - 1][h], production[h][j]))
                                          for h in range(size))
            require(next_row == basis[i][j], ("production recurrence", i, j))
    print(f"FACTORIZATION size={size} moment_entries={size ** 2} "
          f"recurrence_entries={size * (size - 1)}")
    return production, basis, hankel


def check_matrix(name, matrix):
    size = len(matrix)

    @cache
    def minor(rows, columns):
        if not rows:
            return ONE
        return linear_combination(
            ((-1) ** p, multiply(matrix[rows[0]][column],
                                  minor(rows[1:], columns[:p] + columns[p + 1:])))
            for p, column in enumerate(columns) if matrix[rows[0]][column] != ZERO)

    minors = deletions = 0
    for rank in range(1, size + 1):
        indices = tuple(combinations(range(size), rank))
        for rows, columns in product(indices, repeat=2):
            polynomial = minor(rows, columns)
            require(nonnegative(polynomial), ("minor", name, rows, columns, polynomial))
            minors += 1
            for p, (row, column) in enumerate(zip(rows, columns)):
                complementary = minor(rows[:p] + rows[p + 1:], columns[:p] + columns[p + 1:])
                difference = linear_combination(((1, multiply(matrix[row][column], complementary)),
                                                 (-1, polynomial)))
                require(nonnegative(difference),
                        ("deletion inequality", name, rows, columns, p, difference))
                deletions += 1
    print(f"MINORS matrix={name} size={size} minors={minors} deletions={deletions}")


def immanants(rows, columns, permutation_classes, shapes):
    grouped = defaultdict(Counter)
    for permutation, cycles in permutation_classes:
        indices = tuple(sorted(row + columns[j] for row, j in zip(rows, permutation)))
        grouped[cycles][indices] += 1

    class_polynomials = {cycles: linear_combination((count, moment_product(indices))
                                                     for indices, count in counts.items())
                         for cycles, counts in grouped.items()}
    return {shape: linear_combination((character(shape, cycles), polynomial)
                                      for cycles, polynomial in class_polynomials.items())
            for shape in shapes}


def check_immanants(rank, index_count):
    permutations_by_class = [(permutation, cycle_type(permutation))
                             for permutation in permutations(range(rank))]
    shapes = partitions(rank, rank)
    endpoints = {}
    for shape in shapes:
        least = int(sum((i * part for i, part in enumerate(shape)), Fraction(0)))
        lower_bound = 2 ** (rank - shape[0]) * prod(factorial(part) for part in shape)
        endpoints[shape] = least, lower_bound

    indices = tuple(combinations(range(index_count), rank))
    determinant_shape = (1,) * rank
    hook_shape = (2,) + (1,) * (rank - 2)
    positive_shapes = set(shapes if rank <= 4 else ((rank,), determinant_shape, hook_shape))
    for i, rows in enumerate(indices):
        for columns in indices[i:]:
            # Transposition inverts the indexing permutation and preserves its cycle type.
            degree = int(sum(rows + columns, Fraction(0)))
            polynomials = immanants(rows, columns, permutations_by_class, shapes)
            for shape, polynomial in polynomials.items():
                least, lower_bound = endpoints[shape]
                greatest = degree - least
                context = (rank, rows, columns, shape)
                require(len(polynomial) == greatest + 1, ("greatest exponent", context, polynomial))
                require(not any(polynomial[:least]) and polynomial[least] >= lower_bound,
                        ("least exponent and its lower bound", context, polynomial))
                require(polynomial[least:] == polynomial[least:][::-1],
                        ("reciprocity", context, polynomial))
                if shape in positive_shapes:
                    require(nonnegative(polynomial), ("immanant positivity", context, polynomial))
            if rank >= 2:
                difference = linear_combination(((1, polynomials[hook_shape]),
                                                 (1 - rank, polynomials[determinant_shape])))
                require(nonnegative(difference), ("hook inequality", rank, rows, columns, difference))

    pairs = len(indices) * (len(indices) + 1) // 2
    hook_checks = pairs if rank >= 2 else 0
    print(f"IMMANANTS rank={rank} indices=0..{index_count - 1} pairs_up_to_transpose={pairs} "
          f"endpoint_checks={pairs * len(shapes)} positivity_checks={pairs * len(positive_shapes)} "
          f"hook_checks={hook_checks}")


def main():
    check_characters()
    check_order_four()
    check_factorization(10)
    matrices = check_factorization(6)
    for name, matrix in zip(("P", "B", "H"), matrices):
        check_matrix(name, matrix)
    for rank in range(1, 8):
        check_immanants(rank, 9 if rank <= 4 else 7)
    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    main()

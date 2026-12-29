from itertools import combinations, product
from math import comb


def require(condition, details):
    if not condition:
        print(f"FAIL {details}")
        raise SystemExit(1)


def skew(n, upper_entry):
    matrix = [[0] * n for _ in range(n)]
    for i, j in combinations(range(n), 2):
        matrix[i][j] = upper_entry(i, j)
        matrix[j][i] = -matrix[i][j]
    return matrix


def principal(matrix, indices):
    return [[matrix[i][j] for j in indices] for i in indices]


def pfaffian(matrix):
    n = len(matrix)
    if not n:
        return 1
    work = [row[:] for row in matrix]
    previous = sign = 1
    for k in range(0, n, 2):
        partner = next((i for i in range(k + 1, n) if work[k][i]), None)
        if partner is None:
            return 0
        if partner != k + 1:
            work[partner], work[k + 1] = work[k + 1], work[partner]
            for row in work:
                row[partner], row[k + 1] = row[k + 1], row[partner]
            sign = -sign
        pivot = work[k][k + 1]
        for i in range(k + 2, n):
            for j in range(i + 1, n):
                numerator = (pivot * work[i][j] - work[k][i] * work[k + 1][j]
                             + work[k][j] * work[k + 1][i])
                quotient, remainder = divmod(numerator, previous)
                require(remainder == 0, ("nonintegral Pfaffian step", k, i, j))
                work[i][j], work[j][i] = quotient, -quotient
        previous = pivot
    return sign * previous


def determinant(matrix):
    """Row-pivoted integer Bareiss elimination, with a separate update rule."""
    n = len(matrix)
    work = [row[:] for row in matrix]
    previous = sign = 1
    for k in range(n - 1):
        pivot_row = next((i for i in range(k, n) if work[i][k]), None)
        if pivot_row is None:
            return 0
        if pivot_row != k:
            work[k], work[pivot_row] = work[pivot_row], work[k]
            sign = -sign
        pivot = work[k][k]
        for i in range(k + 1, n):
            for j in range(k + 1, n):
                numerator = pivot * work[i][j] - work[i][k] * work[k][j]
                quotient, remainder = divmod(numerator, previous)
                require(remainder == 0, ("nonintegral determinant step", k, i, j))
                work[i][j] = quotient
            work[i][k] = 0
        previous = pivot
    return sign * work[-1][-1]


def check_type_one():
    for length in range(1, 192, 2):
        for first in (-1, 1):
            matrix = skew(length + 1, lambda i, j: first * (-1) ** (j - 1) if i == 0 else 1)
            actual = pfaffian(matrix)
            require(actual == first * length, ("step 3", length, first, actual))
    print("Step 3: 192 tournaments, both starting signs, odd chain lengths 1..191", flush=True)


def type_two(t, signs):
    a_u, a_v, b_u, b_v, c = signs
    between = ((1, 1, a_u), (1, 1, a_v), (b_u, b_v, c))
    within = ((0, 1, -1), (0, 0, 1))

    def entry(i, j):
        block_i, vertex_i = divmod(i, 3)
        block_j, vertex_j = divmod(j, 3)
        return (within if block_i == block_j else between)[vertex_i][vertex_j]

    return skew(3 * t, entry)


def check_type_two():
    for a, b, c in product((-1, 1), repeat=3):
        q = 4 + 2 * a + 2 * b + c
        for t in range(2, 65, 2):
            matrix = type_two(t, (a, a, b, b, c))
            actual = abs(pfaffian(matrix))
            require(actual == abs(q) ** (t // 2), ("step 5", t, a, b, c, actual))
    print("Step 5: 256 tournaments, all eight signs, even triple counts 2..64", flush=True)

    cases = 0
    for signs in product((-1, 1), repeat=5):
        a_u, a_v, b_u, b_v, _ = signs
        if a_u == a_v and b_u == b_v:
            continue
        for t in range(2, 65):
            matrix = type_two(t, signs)
            if a_u != a_v:
                subset = [3 * t - 1] + [3 * i + j for i in range(t - 1) for j in (0, 1)][:-1]
                require(abs(pfaffian(principal(matrix, subset))) == 2 * t - 3,
                        ("step 4 terminal", t, signs))
                cases += 1
            if b_u != b_v:
                subset = [2] + [3 * i + j for i in range(1, t) for j in (0, 1)][:-1]
                require(abs(pfaffian(principal(matrix, subset))) == 2 * t - 3,
                        ("step 4 initial", t, signs))
                cases += 1
    print(f"Step 4: {cases} alternating minors over all five-sign patterns, triple counts 2..64", flush=True)


def check_exceptional():
    for h in range(1, 129):
        for c in (-1, 1):
            triples = type_two(2 * h, (-1, -1, -1, -1, c))
            subset = [3 * i + (2 if i % 2 else 0) for i in range(2 * h)]
            selected = principal(triples, subset)
            switched = skew(2 * h, lambda i, j: (-1) ** (i + j) * selected[i][j])
            require(all(switched[i][j] == (c if i % 2 and j % 2 else 1)
                        for i, j in combinations(range(2 * h), 2)), ("switched entries", h, c))
            if c == -1:
                expected = sum(comb(h, 2 * j) * 2 ** j for j in range(h // 2 + 1))
                actual = pfaffian(switched)
                require(actual == expected, ("step 6 negative", h, actual, expected))
                require(abs(pfaffian(selected)) == expected, ("step 6 original minor", h))
            else:
                # Keep a source with the first 2h-1 chosen vertices, before switching.
                source_minor = skew(2 * h, lambda i, j: 1 if i == 0 else selected[i - 1][j - 1])
                require(abs(pfaffian(source_minor)) == 2 * h - 1, ("step 6 source", h))
    print("Step 6: both exceptional signs at h=1..128, including original minors with the source", flush=True)


def check_obstruction():
    signs = "+++-+++-++++--+---+--+---+---+-+---+---+++-++---+----+---+---++---"
    positions = list(combinations(range(12), 2))
    require(len(signs) == len(positions), ("obstruction string length", len(signs)))
    entries = dict(zip(positions, [1 if char == "+" else -1 for char in signs]))
    matrix = skew(12, lambda i, j: entries[i, j])
    maxima = []
    checked = 0
    for order in range(2, 13, 2):
        maximum = 0
        for indices in combinations(range(12), order):
            minor = principal(matrix, indices)
            det = determinant(minor)
            require(det == pfaffian(minor) ** 2, ("obstruction cross-check", indices, det))
            maximum = max(maximum, det)
            checked += 1
        maxima.append(maximum)
    require(maxima == [1, 9, 25, 49, 81, 121], ("obstruction maxima", maxima))
    print(f"12-vertex obstruction: {checked} nonempty even minors, determinant maxima {maxima}")


if __name__ == "__main__":
    check_type_one()
    check_type_two()
    check_exceptional()
    check_obstruction()
    print("ALL CHECKS PASSED")

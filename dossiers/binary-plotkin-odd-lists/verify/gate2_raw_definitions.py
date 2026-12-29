from fractions import Fraction as F
from functools import reduce
from itertools import combinations, combinations_with_replacement, permutations, product
from math import comb, prod
from operator import xor


TAU = F(5, 16)
SIGNS = (-1, 1)
PAIRS = tuple(combinations(range(5), 2))
COLUMNS = tuple(product(SIGNS, repeat=5))


def require(condition, witness):
    if not condition:
        print(f'FAILED: {witness}', flush=True)
        raise SystemExit(1)


def exact_sum(values):
    return sum(values, F(0))


def determinant(matrix):
    """Fraction-free elimination with row pivoting."""
    rows = [list(row) for row in matrix]
    sign = previous = 1
    for i in range(len(rows) - 1):
        pivot_row = next((j for j in range(i, len(rows)) if rows[j][i]), None)
        if pivot_row is None:
            return 0
        if pivot_row != i:
            rows[i], rows[pivot_row] = rows[pivot_row], rows[i]
            sign = -sign
        pivot = rows[i][i]
        for j in range(i + 1, len(rows)):
            for k in range(i + 1, len(rows)):
                value = pivot * rows[j][k] - rows[j][i] * rows[i][k]
                quotient, remainder = divmod(value, previous)
                require(remainder == 0, ('fraction-free determinant', matrix, i, j, k))
                rows[j][k] = quotient
            rows[j][i] = 0
        previous = pivot
    return sign * rows[-1][-1]


def forms(column):
    pair = tuple(column[a] * column[b] for a, b in PAIRS)
    h = tuple(
        sum(value for (a, b), value in zip(PAIRS, pair) if i not in (a, b))
        - prod(column[j] for j in range(5) if j != i)
        for i in range(5)
    )
    return pair, h, tuple(sum(h) - 2 * value for value in h)


def check_dual():
    # Intersect the arrangement in four coordinates after scaling weights by 2.
    subsets = tuple((i,) for i in range(5))
    equations = []
    for indices, rhs in [(s, 0) for s in subsets] + [(s, 1) for s in subsets + PAIRS]:
        last = int(4 in indices)
        equations.append((tuple(int(j in indices) - last for j in range(4)), rhs - 2 * last))
    vertices = set()
    systems = 0
    for active in combinations(equations, 4):
        systems += 1
        rows = tuple(row for row, _ in active)
        denominator = determinant(rows)
        if denominator == 0:
            continue
        coordinates = []
        for i in range(4):
            numerator = determinant(tuple(row[:i] + (value,) + row[i + 1:] for row, value in active))
            coordinates.append(F(numerator, 2 * denominator))
        weights = tuple(coordinates) + (1 - exact_sum(coordinates),)
        if min(weights) >= 0:
            vertices.add(weights)

    cost_for_weight = {}
    for i in range(5):
        cost_for_weight[tuple(F(int(j == i)) for j in range(5))] = ('zero', i)
        cost_for_weight[tuple(F(int(j != i), 4) for j in range(5))] = ('four', i)
        cost_for_weight[tuple(F(1 + int(j == i), 6) for j in range(5))] = ('heavy', i)
    for i, pair in enumerate(PAIRS):
        cost_for_weight[tuple(F(int(j in pair), 2) for j in range(5))] = ('pair', i)
    require(systems == 4845 and vertices == cost_for_weight.keys(),
            ('dual vertex set', systems, vertices ^ cost_for_weight.keys()))
    comparisons = 0
    for column in COLUMNS:
        pair, h, mixed = forms(column)
        for weights in vertices:
            family, i = cost_for_weight[weights]
            if family == 'pair':
                expected = F(1 - pair[i], 4)
            elif family == 'four':
                expected = TAU - F(h[i], 16)
            elif family == 'heavy':
                expected = TAU - F(mixed[i], 48)
            else:
                expected = F(0)
            cost = min(exact_sum(w for w, z in zip(weights, column) if z == sign) for sign in SIGNS)
            require(cost == expected, ('column cost', weights, column, cost, expected))
            comparisons += 1
    print(f'DUAL: {systems} active sets, 25 vertices in orbits 5/10/5/5, {comparisons} exact column equalities', flush=True)


def mean_word(words):
    return tuple(exact_sum(col) / len(words) for col in zip(*words))


def inner(x, y):
    return exact_sum(a * b for a, b in zip(x, y)) / len(x)


def subtract(x, y):
    return tuple(a - b for a, b in zip(x, y))


def covariance(words):
    mean = mean_word(words)
    centered = tuple(subtract(word, mean) for word in words)
    return tuple(
        tuple(exact_sum(a * b for a, b in zip(col, other)) / (len(words) * len(words[0]))
              for other in zip(*centered))
        for col in zip(*centered)
    )


def frobenius_squared(matrix):
    return exact_sum(value ** 2 for row in matrix for value in row)


def subcodes(n):
    cube = tuple(product(SIGNS, repeat=n))
    for size in range(1, len(cube) + 1):
        yield from combinations(cube, size)


def check_majority():
    bias_identities = 0
    for k in range(2, 33):
        size = 2 * k + 1
        # Expand the binomial polynomial in ordinary powers before differentiating.
        coefficients = [F(0)] * (size + 1)
        for j in range(size + 1):
            for a in range(size - j + 1):
                coefficients[j + a] += F(min(j, size - j) * comb(size, j) * comb(size - j, a) * (-1)**a, size)
        expected_second = [0] * (size - 1)
        for a in range(k):
            expected_second[k - 1 + a] = -2 * k * comb(2 * k - 1, k - 1) * comb(k - 1, a) * (-1)**a
        require([j * (j - 1) * coefficients[j] for j in range(2, size + 1)] == expected_second,
                ('majority second derivative', size))
        tau = F(1, 2) - F(comb(2 * k, k), 2**size)
        for i in range(33):
            p = F(i, 32)
            value = exact_sum(c * p**j for j, c in enumerate(coefficients))
            require(value <= 4 * tau * p * (1 - p) and (i != 16 or value == tau), ('majority bias', size, p))
            bias_identities += 1
        scale = 4 * size**2
        b = tau / size**4
        big_b = 4 * size * (size * (size - 1)**2 / tau + 2**size)
        require(0 < tau < F(1, 2) and tau / scale > 0 and big_b > 1, ('list constants', size))
        require(size * (size - 1)**2 / (tau * big_b) + F(2**size, 1) / big_b**2 <= F(1, 4 * size),
                ('variance to tail', size))
        for m in range(scale, scale + 4 * size**2):
            q = F(m // (2 * size**2), m)
            require(1 / F(scale) <= q <= F(1, 2) and 4 * q / size**2 >= F(1, size**4),
                    ('split floor and gain', size, m))
        for u in (F(1, 128), F(1, 3), F(1)):
            require(1 / u - 1 / (u + b * u**2) >= b / (1 + b), ('reciprocal drop', size, u))
    cube = tuple(product(SIGNS, repeat=3))
    examples = (cube[:3], cube[::2], (cube[0], cube[3], cube[5], cube[6]), cube[1:7])
    tuples_checked = 0
    for words in examples:
        # Direct tuple enumeration never evaluates the multilinear covariance expansion.
        d_sum = [0] * 5
        d_squared_sum = [0] * 5
        for sample in product(words, repeat=5):
            majority = tuple(1 if sum(col) > 0 else -1 for col in zip(*sample))
            for i, word in enumerate(sample):
                distance = sum(a != b for a, b in zip(word, majority))
                d_sum[i] += distance
                d_squared_sum[i] += distance**2
            tuples_checked += 1
        count = len(words)**5
        mu = mean_word(words)
        t = inner(mu, mu)
        sigma_squared = frobenius_squared(covariance(words))
        for a, b in zip(d_sum, d_squared_sum):
            mean = F(a, 3 * count)
            variance = F(b, 9 * count) - mean**2
            residual = max(F(0), variance - 32 * sigma_squared)
            require(mean <= TAU * (1 - t) and residual**2 <= (80 * t)**2 * sigma_squared,
                    ('tuple mean and variance', words, mean, variance))
    print(f'MAJORITY: 31 exact second-derivative identities, {bias_identities} bias values, {tuples_checked} direct tuples, split and variance constants', flush=True)


def check_paths():
    form_values = {column: forms(column) for column in COLUMNS}
    for column, (_, h, _) in form_values.items():
        split = min(column[1:].count(-1), column[1:].count(1))
        require(h[0] == (5, 1, -3)[split], ('path four-sign split', column))
    flips = 0
    for column in COLUMNS:
        for index in (3, 4):
            if column[index] == 1:
                continue
            other = column[:index] + (1,) + column[index + 1:]
            for old, new, bound in zip(form_values[column], form_values[other], (2, 4, 16)):
                for a, b in zip(old, new):
                    require(abs(a - b) <= bound, ('path leaf flip', column, other, a, b, bound))
                    flips += 1

    # Recover monomial coefficients from sign evaluations, independent of expansion by hand.
    for h_index in range(1, 5):
        observed = tuple(
            F(sum(h[h_index] * prod(z[i] for i in subset) for z, (_, h, _) in form_values.items()), 32)
            for subset in PAIRS
        )
        require(observed == tuple(int(h_index not in p) for p in PAIRS), ('path fixed pair counts', h_index))
    for i in range(5):
        pair_weights = tuple(
            F(sum(mixed[i] * z[a] * z[b] for z, (_, _, mixed) in form_values.items()), 32)
            for a, b in PAIRS
        )
        require(pair_weights == tuple(3 if i in pair else 1 for pair in PAIRS)
                and sum(w for pair, w in zip(PAIRS, pair_weights) if max(pair) >= 3) <= 18,
                ('path mixed pair weights', i, pair_weights))

    triple_alphabet = tuple(product(SIGNS, repeat=3))
    laws = 0
    for n in (3, 4):
        for law in combinations_with_replacement(triple_alphabet, n):
            p = F(sum(b * c for _, b, c in law), n)
            mu = F(sum(b + c for _, b, c in law), 2 * n)
            expectation = exact_sum(
                F(1, n) * (1 + mu * d) * (1 + mu * e) / 4 * form_values[(a, b, c, d, e)][1][0]
                for a, b, c in law for d, e in product(SIGNS, repeat=2)
            )
            require(expectation == p + 5 * mu**2 - p * mu**2 >= p + 4 * mu**2, ('path pooled law', law))
            laws += 1

    for beta, eps, gamma in product((F(1, 2), F(1, 4), F(1, 4096)),
                                   (F(1, 64), F(1, 127), F(1, 8192)),
                                   (F(1, 2), F(1, 64), F(1, 4096))):
        v = beta / 32
        margins = (F(1, 4) + 4 * eps - v, (beta - 5 * v - v**2 + 16 * eps) / 2,
                   (2 * beta + gamma - 4 * v) / 2, (2 * beta - 23 * v) / 8)
        require(min(margins) >= beta / 8 and 5 + 16 * eps <= 6 and 2 * v**2 == beta**2 / 512,
                ('path margins', beta, eps, gamma))
        require(-16 * eps + gamma >= -F(1, 4) - 4 * eps
                and (1 + 2 * beta - 16 * eps + gamma) / 4 >= F(3, 16), ('path fixed pairs', beta, eps, gamma))
        if beta <= F(1, 4):
            gamma = min(beta, 8 * eps)
            n = 32 / beta**2
            neighbor = -16 * eps + gamma + 8 * (1 + 16 * eps - gamma) / n
            ceiling = beta + 8 * (1 - beta) / n
            require(neighbor <= 5 * beta**2 / 16 and ceiling <= beta + beta**2 / 4 <= F(17, 64)
                    and 1 + 16 / (11 * beta**2) <= 7 / (4 * beta**2)
                    and F(47, 128) * n > (F(1, 4) + 2 * eps) * (n - 8), ('path retention', beta, eps))
    require(F(3, 16) * 56 - 7 == F(1, 16) * 56 and 8 * TAU == F(5, 2)
            and 16**8 * 2**8 == 2**40, 'path shortening constants')
    print(f'PATH: {flips} exact leaf-flip comparisons, {laws} pooled laws, fixed-pair margins and expurgation constants', flush=True)


def binary_span(basis):
    span = {0}
    for item in basis:
        span |= {value ^ item for value in span}
    return span


def character(value, dual):
    return (-1)**((value & dual).bit_count() % 2)


def check_affine():
    nonzero = set(range(1, 16))
    circuits = {c for c in combinations(sorted(nonzero), 5)
                if reduce(xor, c) == 0 and all(len(binary_span(b)) == 16 for b in combinations(c, 4))}
    require(len(circuits) == 168, ('circuit count', len(circuits)))
    exchanges = 0
    for circuit in sorted(circuits):
        require(set(circuit) | {a ^ b for a, b in combinations(circuit, 2)} == nonzero,
                ('circuit direction partition', circuit))
        for omitted in circuit:
            remaining = tuple(item for item in circuit if item != omitted)
            internal = dict.fromkeys(remaining, 0)
            adjacent = dict.fromkeys(combinations(remaining, 2), 0)
            for a, b, c, d in permutations(remaining):
                replacement = tuple(sorted((a, a ^ b, b ^ c, c ^ d, d)))
                require(replacement in circuits, ('invalid exchange', circuit, omitted, a, b, c, d))
                for item in (b, c):
                    internal[item] += 1
                for pair in ((a, b), (b, c), (c, d)):
                    adjacent[tuple(sorted(pair))] += 1
                exchanges += 1
            require(set(internal.values()) == set(adjacent.values()) == {12}, ('exchange multiplicity', remaining))

    space = tuple(range(8))
    spectra = 0
    for length in (1, 2, 3):
        for columns in combinations_with_replacement(space, length):
            g = tuple(F(sum(character(v, c) for c in columns), length) for v in space)
            roots = {v for v in g if v < -F(1, 64)}
            kappa = prod((r / (1 - r))**2 for r in roots)
            values = tuple(prod(((v - r) / (1 - r))**2 for r in roots) for v in g)
            coefficients = tuple(exact_sum(values[v] * character(v, c) for v in space) / 8 for c in space)
            average = exact_sum(values[x] * values[y] * values[x ^ y] for x, y in product(space, repeat=2)) / 64
            require(min(coefficients) >= 0 and coefficients[0] >= kappa and average >= kappa**3
                    and average == exact_sum(c**3 for c in coefficients), ('character product', columns))
            spectra += 1

    cube_tests = 0
    for mask in range(1 << len(space)):
        contained = {x for x in space if mask & (1 << x)}
        count = sum({x, x ^ h, x ^ k, x ^ h ^ k} <= contained for x, h, k in product(space, repeat=3))
        require(8 * count >= len(contained)**4, ('affine cube count', mask, count))
        cube_tests += 1
    grids = 0
    for n, eps in product(range(9, 257), (F(1, 64), F(1, 127), F(1, 1024))):
        crossings = 0
        for distance in range(n - 7):
            original = 1 - F(2 * distance, n)
            short = 1 - F(2 * distance, n - 8)
            require((short < -eps) == (original < -eps + 8 * (1 + eps) / n) and short <= original,
                    ('affine shortening', n, eps, distance))
            crossings += original >= -eps > short
        require(crossings <= 5 and (TAU + 5 * eps / 16) * (n - 8) + F(5, 2) <= (TAU + eps) * n,
                ('affine crossing or rounding', n, eps, crossings))
        grids += 1
    print(f'AFFINE: {len(circuits)} circuits, {exchanges} exchanges, {spectra} character multisets, '
          f'{cube_tests} subset cube counts, {grids} shortening grids', flush=True)


def moments(words):
    denominator = len(words)**2
    values = tuple(inner(a, b) for a, b in product(words, repeat=2))
    second = exact_sum(x**2 for x in values) / denominator
    third = exact_sum(x**3 for x in values) / denominator
    positive_third = exact_sum(max(x, F(0))**3 for x in values) / denominator
    return second, third, positive_third


def project(word, direction):
    if direction is None:
        return (F(0),) * len(word)
    coefficient = inner(word, direction) / inner(direction, direction)
    return tuple(coefficient * a for a in direction)


def check_covariance():
    moment_codes = 0
    for n in (1, 2, 3):
        for code in subcodes(n):
            mu = mean_word(code)
            centered = tuple(subtract(word, mu) for word in code)
            sigma_squared = frobenius_squared(covariance(code))
            for words in (code, centered):
                second, third, positive = moments(words)
                target_third = exact_sum(
                    (exact_sum(prod(word[i] for i in indices) for word in words) / len(words))**2
                    for indices in product(range(n), repeat=3)
                ) / n**3
                require(second >= sigma_squared and (words is code or second == sigma_squared)
                        and third == target_third >= 0 and second**3 <= (2 * positive)**2,
                        ('pair moments', code, words, second, third, positive))
            moment_codes += 1

    projection_codes = 0
    for code in subcodes(3):
        mu = mean_word(code)
        total = covariance(code)
        groups = tuple(tuple(word for word in code if word[0] == s) for s in SIGNS)
        group_data = [(F(len(group), len(code)), covariance(group), subtract(mean_word(group), mu))
                      for group in groups if group]
        for i, j in product(range(3), repeat=2):
            require(total[i][j] == exact_sum(p * (matrix[i][j] + delta[i] * delta[j] / 3)
                                              for p, matrix, delta in group_data), ('covariance partition', code, i, j))
        for direction in (None, (1, 0, 0), (1, -1, 1)):
            head = tuple(project(word, direction) for word in code)
            tail = tuple(subtract(x, y) for x, y in zip(code, head))
            sh = frobenius_squared(covariance(head))
            st = frobenius_squared(covariance(tail))
            mu_tail = mean_word(tail)
            centered_tail = tuple(subtract(word, mu_tail) for word in tail)
            second, third, positive = moments(tail)
            require(moments(centered_tail)[0] == st and max(F(0), frobenius_squared(total) - sh - st)**2 <= 4 * sh * st
                    and second >= st and third >= 0 and st**3 <= 4 * positive**2,
                    ('projected covariance', code, direction, sh, st))
            projection_codes += 1
    big_b = 20 * (80 / TAU + 32)
    c = TAU / (64 * big_b)
    require(big_b == 5760 and c <= F(1, 64) and c * 16 / TAU == 1 / (4 * big_b)
            and 4 < 3**3 and F(1, 32) / F(1, 4)**2 == F(1, 2)
            and 1 + 2 / F(1, 4) == 9 and F(1, 8) < TAU
            and (F(1, 2)**2 + F(1, 2)**2) / 4 == F(1, 8), 'projection and trace-tail constants')
    print(f'COVARIANCE: {moment_codes} codes for pair moments, {projection_codes} projected code cases, '
          '255 covariance partitions, B5=5760 and trace-tail constants', flush=True)


def main():
    check_dual()
    check_majority()
    check_paths()
    check_affine()
    check_covariance()
    print('ALL CHECKS PASSED', flush=True)


if __name__ == '__main__':
    main()

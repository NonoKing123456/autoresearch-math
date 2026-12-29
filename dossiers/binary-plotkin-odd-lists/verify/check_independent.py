from collections import Counter
from fractions import Fraction as F
from itertools import combinations, combinations_with_replacement, permutations, product
from math import comb, prod
from typing import NamedTuple


TAU = F(5, 16)
CUBE = tuple(product((-1, 1), repeat=3))
COLUMNS = tuple(product((-1, 1), repeat=5))
INDICES = tuple(range(5))
PAIRS = tuple(combinations(INDICES, 2))
CHECKS = 0


def require(condition, context):
    global CHECKS
    CHECKS += 1
    if not condition:
        print(f"FAILED: {context}", flush=True)
        raise SystemExit(1)


def exact_sum(values):
    return sum(values, F(0))


def mean(values):
    values = tuple(values)
    return exact_sum(values) / len(values)


def dot(left, right):
    return mean(a * b for a, b in zip(left, right))


def column_means(rows):
    return tuple(map(mean, zip(*rows)))


def fail_majority(signs, index):
    return signs[index] * sum(signs) < 0


def majority_mean(size, p):
    return exact_sum(
        F(comb(size, plus) * min(plus, size - plus), size)
        * p**plus * (1 - p)**(size - plus)
        for plus in range(size + 1)
    )


def majority():
    for k in range(1, 17):
        size = 2 * k + 1
        tau = F(1, 2) - F(comb(2 * k, k), 2**size)
        require(majority_mean(size, F(1, 2)) == tau, ("fair", size))
        # Integrate the curvature in the bias coordinate and compare entire polynomials.
        # The direct binomial coefficients below come from expanding (1+v)^j(1-v)^(L-j).
        for power in range(size + 1):
            direct = F(0)
            for plus in range(size + 1):
                times = range(max(0, power - (size - plus)), min(plus, power) + 1)
                coefficient = sum(comb(plus, i) * comb(size - plus, power - i)
                                  * (-1)**(power - i) for i in times)
                direct += F(comb(size, plus) * min(plus, size - plus)
                            * coefficient, size * 2**size)
            if power == 0:
                integrated = tau
            elif power % 2 or power > 2 * k:
                integrated = F(0)
            else:
                degree = (power - 2) // 2
                integrated = -F(2 * k * comb(2 * k - 1, k - 1)
                                * (-1)**degree * comb(k - 1, degree),
                                4**k * power * (power - 1))
            require(direct == integrated, ("majority polynomial", size, power))
        for step in range(17):
            p = F(step, 16)
            require(majority_mean(size, p) <= tau * (1 - (2 * p - 1)**2),
                    ("majority bias", size, p))
        b = tau / size**4
        for step in range(1, 65):
            u = F(step, 64)
            minimum_next = u + b * u**2
            require(1 / u - 1 / minimum_next >= b / (1 + b),
                    ("reciprocal", size, u))
            count = (1 + b) // (b * u) + 1
            require(count * b / (1 + b) > 1 / u, ("iteration", size, u))

    codes = ((0, 1, 2, 3, 4), (1, 2, 3, 4, 5), (0, 2, 4, 6), (0, 3, 5, 6))
    tested = 0
    for code in codes:
        rows = tuple(CUBE[i] for i in code)
        mu = column_means(rows)
        for size in (3, 5):
            for index in range(size):
                # Build all tuple conditional means bottom-up from raw majority counts.
                conditional = {
                    prefix: mean(fail_majority(signs, index)
                                 for signs in zip(*(rows[i] for i in prefix)))
                    for prefix in product(range(len(rows)), repeat=size)
                }
                for shown in reversed(range(size)):
                    for prefix in product(range(len(rows)), repeat=shown):
                        prior = mean(conditional[prefix + (i,)] for i in range(len(rows)))
                        conditional[prefix] = prior
                        coefficients = []
                        for col in range(3):
                            p = (1 + mu[col]) / 2
                            fixed = tuple(rows[i][col] for i in prefix)
                            signs = product((-1, 1), repeat=size - shown - 1)
                            coefficient = exact_sum(
                                F(int(fail_majority(fixed + (1,) + tail, index))
                                  - int(fail_majority(fixed + (-1,) + tail, index)), 2)
                                * prod(p if z == 1 else 1 - p for z in tail)
                                for tail in signs
                            )
                            coefficients.append(coefficient)
                        for i, row in enumerate(rows):
                            difference = tuple(x - y for x, y in zip(row, mu))
                            require(conditional[prefix + (i,)] - prior
                                    == dot(coefficients, difference),
                                    ("prefix", code, size, index, prefix, i))
                            tested += 1
                if size == 5:
                    actual = mean([
                        (value - conditional[()])**2
                        for prefix, value in conditional.items() if len(prefix) == size
                    ])
                    sigma2 = covariance_norm2(rows)
                    first = 2**size * sigma2
                    second = size * (size - 1)**2 * dot(mu, mu)
                    require(max(F(0), actual - first)**2 <= second**2 * sigma2,
                            ("majority variance", code, index))
                    # Independently compute the ANOVA decomposition by inclusion-exclusion.
                    component_variance = F(0)
                    subsets = tuple(combinations(range(size), s) for s in range(1, size + 1))
                    subsets = tuple(s for level in subsets for s in level)
                    component = {(): {(): conditional[()]}}
                    leaves = {p: val for p, val in conditional.items() if len(p) == size}
                    for subset in subsets:
                        buckets = {}
                        for word, value in leaves.items():
                            key = tuple(word[i] for i in subset)
                            buckets[key] = buckets.get(key, F(0)) + value
                        position = {j: i for i, j in enumerate(subset)}
                        proper = [part for part in component if set(part) < set(subset)]
                        values = {
                            key: value / len(rows)**(size - len(subset)) - exact_sum(
                                component[part][tuple(key[position[i]] for i in part)]
                                for part in proper
                            )
                            for key, value in buckets.items()
                        }
                        require(exact_sum(values.values()) == 0,
                                ("centered ANOVA component", code, index, subset))
                        component[subset] = values
                        component_variance += mean(v**2 for v in values.values())
                    require(component_variance == actual, ("ANOVA variance", code, index))
    print(f"Majority: exact polynomial coefficients for odd L=3..33, "
          f"{tested} prefix increments, 20 variance decompositions and reciprocal constants")


def solve(equations):
    matrix = [list(map(F, row)) for row in equations]
    for column in range(len(matrix)):
        candidates = (i for i in range(column, len(matrix)) if matrix[i][column])
        pivot = next(candidates, None)
        if pivot is None:
            return None
        matrix[pivot], matrix[column] = matrix[column], matrix[pivot]
        scale = matrix[column][column]
        matrix[column] = [v / scale for v in matrix[column]]
        for i, row in enumerate(matrix):
            if i != column and row[column]:
                factor = row[column]
                matrix[i] = [a - factor * b for a, b in zip(row, matrix[column])]
    return tuple(row[-1] for row in matrix)


class Forms(NamedTuple):
    pair: tuple
    quartic: tuple
    h: tuple
    mixed: tuple


def forms(signs):
    pair = tuple(signs[i] * signs[j] for i, j in PAIRS)
    quartic = tuple(prod(signs[j] for j in INDICES if j != i) for i in INDICES)
    h = tuple(sum(value for ij, value in zip(PAIRS, pair) if i not in ij) - quartic[i]
              for i in INDICES)
    return Forms(pair, quartic, h, tuple(sum(h) - 2 * value for value in h))


def five_radius(rows):
    stats = tuple(map(forms, zip(*rows)))
    all_costs = [(1 - mean(s.pair[i] for s in stats)) / 4 for i in range(10)]
    all_costs += [TAU - mean(s.h[i] for s in stats) / 16 for i in INDICES]
    all_costs += [TAU - mean(s.mixed[i] for s in stats) / 48 for i in INDICES]
    return max(all_costs)


def integral_distance(rows, center):
    return max(sum(x != y for x, y in zip(row, center)) for row in rows)


def dual():
    singletons = [tuple(int(i == j) for i in INDICES) for j in INDICES]
    boundaries = [coordinates + (value,) for coordinates in singletons for value in (F(0), F(1, 2))]
    boundaries += [tuple(int(i in pair) for i in INDICES) + (F(1, 2),) for pair in PAIRS]
    vertices = set()
    for active in combinations(boundaries, 4):
        solution = solve(((1, 1, 1, 1, 1, 1),) + active)
        if solution is not None and min(solution) >= 0:
            vertices.add(solution)
    distribution = Counter(tuple(sorted(w)) for w in vertices)
    expected = {
        tuple(map(F, (0, 0, 0, 0, 1))): 5,
        (F(0),) * 3 + (F(1, 2),) * 2: 10,
        (F(0),) + (F(1, 4),) * 4: 5,
        (F(1, 6),) * 4 + (F(1, 3),): 5,
    }
    require(distribution == expected, ("dual vertices", distribution))
    for signs in COLUMNS:
        data = forms(signs)
        for w in vertices:
            actual = min(exact_sum(v for v, z in zip(w, signs) if z == 1),
                         exact_sum(v for v, z in zip(w, signs) if z == -1))
            support = tuple(i for i in INDICES if w[i] > 0)
            if len(support) == 1:
                expected_cost = F(0)
            elif len(support) == 2:
                expected_cost = F(1 - data.pair[PAIRS.index(support)], 4)
            elif len(support) == 4:
                missing = next(i for i in INDICES if i not in support)
                expected_cost = TAU - F(data.h[missing], 16)
            else:
                special = w.index(max(w))
                expected_cost = TAU - F(data.mixed[special], 48)
            require(actual == expected_cost, ("dual column cost", signs, w))
    for rows in combinations(CUBE, 5):
        boundary = [tuple(int(j == i) for j in range(3)) + (0, z)
                    for i in range(3) for z in (-1, 1)]
        boundary += [tuple(row) + (6, 3) for row in rows]
        best = F(1)
        for active in combinations(boundary, 4):
            point = solve(active)
            if point is None or min(point[:3]) < -1 or max(point[:3]) > 1:
                continue
            if all(exact_sum(x * y for x, y in zip(row, point[:3])) + 6 * point[3]
                   >= 3 for row in rows):
                best = min(best, point[3])
        require(best == five_radius(rows), ("primal and dual radius", rows, best))
        integral = F(min(integral_distance(rows, y) for y in CUBE), 3)
        require(best <= integral <= best + F(5, 6), ("rounding", rows))
    print("Five-word radius: all 4845 active sets, 25 vertices, 800 column-cost "
          "comparisons, and 56 independent primal LP and integral-radius comparisons")


def count_vectors(total, slots):
    if slots == 1:
        yield (total,)
    else:
        for count in range(total + 1):
            for rest in count_vectors(total - count, slots - 1):
                yield (count,) + rest


def expurgation():
    matching_groups = ((0, 1), (2, 3), (4,))
    quartics = tuple(tuple(j for j in INDICES if i != j) for i in INDICES)
    monomials = PAIRS + quartics
    matching_columns = tuple(product(tuple(product((-1, 1), repeat=2)), repeat=3))
    pair_laws = 0
    outcomes = []
    for draws in matching_columns:
        x = draws[0] + draws[1] + (draws[2][0],)
        data = forms(x)
        outcomes.append((draws, data.pair + data.quartic))
    categories = tuple(product((-1, 1), repeat=2))
    category_id = {pair: j for j, pair in enumerate(categories)}
    for total in (4, 7):
        for counts in count_vectors(total, 4):
            law = tuple(F(c, total) for c in counts)
            expected = [F(0)] * len(monomials)
            for draws, values in outcomes:
                weight = prod(law[category_id[draw]] for draw in draws)
                for i, value in enumerate(values):
                    expected[i] += weight * value
            for i, indices in enumerate(monomials):
                direct = prod(
                    exact_sum(probability * prod(z[pos] for pos, j in enumerate(group)
                                                 if j in indices)
                              for z, probability in zip(categories, law))
                    for group in matching_groups
                )
                require(expected[i] == direct, ("pair law", counts, indices))
            pair_laws += 1

    for i in INDICES:
        remaining = sum(3 if i in ij else 1 for ij in ((0, 1), (2, 3)))
        require(remaining == (4 if i != 4 else 2), ("matched edge multiplicity", i))
        require(sum(3 if i in ij else 1 for ij in PAIRS) + 5 == 23,
                ("matching coefficient norm", i))
    require(1 + 3 * 552**2 == 914113, "matching exponent")
    # The margins are affine in eta and gamma, so rectangle corners suffice.
    for eta, gamma in product((F(0), F(1, 64)), repeat=2):
        alpha = F(1, 2) - 8 * eta + 4 * gamma
        slack = (F(1, 4) + 4 * eta - F(1, 64),
                 alpha - F(6, 64) + 16 * eta,
                 4 * alpha - 1 - F(18, 64) + 48 * eta,
                 2 * alpha - F(20, 64) + 48 * eta)
        require(min(slack) >= F(1, 8), ("matching margins", eta, gamma, slack))
    require(F(5, 16) * 32 <= F(1, 2) * (32 - 7), "matching shortening at endpoint")
    require(F(5, 16) < F(1, 2), "matching shortening slope")

    for index in (3, 4):
        for signs in COLUMNS:
            flipped = signs[:index] + (-signs[index],) + signs[index + 1:]
            first, second = forms(signs), forms(flipped)
            for name, maximum in (("pair", 2), ("h", 4), ("mixed", 16)):
                require(all(abs(x - y) <= maximum
                            for x, y in zip(getattr(first, name), getattr(second, name))),
                        ("one-leaf sensitivities", name, index, signs))
    for signs in COLUMNS:
        require(forms(signs).h[0] == (5, 1, -3)[min(signs[1:].count(1), signs[1:].count(-1))],
                ("path h1 column range", signs))
    path_laws = 0
    for total in (3, 4):
        for counts in count_vectors(total, 8):
            law = tuple(F(x, total) for x in counts)
            wing = exact_sum(p * (z[1] + z[2]) for z, p in zip(CUBE, law)) / 2
            pair = exact_sum(p * z[1] * z[2] for z, p in zip(CUBE, law))
            observed = exact_sum(
                p * (1 + x * wing) * (1 + y * wing) * forms(z + (x, y)).h[0] / 4
                for z, p in zip(CUBE, law) for x, y in categories
            )
            require(observed == pair + (5 - pair) * wing**2 >= pair + 4 * wing**2,
                    ("pooled path expectation", counts))
            path_laws += 1

    # Lower-bound each margin by its coefficient of beta on the whole domain.
    beta_max = F(1, 2)
    normalized_slopes = (
        (F(1, 4) / beta_max - F(1, 32)),
        (1 - F(5, 32) - beta_max / 32**2) / 2,
        (2 - F(4, 32)) / 2,
        (2 - F(23, 32)) / 8,
    )
    require(min(normalized_slopes) >= F(1, 8), ("normalized path margins", normalized_slopes))
    require(F(1, 4) - 12 * F(1, 64) >= 0, "fixed pair threshold")
    require((1 - 16 * F(1, 64)) / 4 == F(3, 16), "path unanimous fraction")
    require(F(3 * 56, 16) - 7 >= F(56, 16), "path shortening at endpoint")
    require(F(3, 16) > F(1, 16), "path shortening slope")
    require(8 * TAU == F(5, 2), "rounding credit")
    require(2 * F(1, 32)**2 / F(1, 256) == F(1, 2), "path energy budget")
    require((1 + 16 * F(1, 64)) / 4 == F(5, 16), "neighbor ceiling coefficient")
    require(1 + F(64, 11) <= 7, "degree denominator coefficient")
    print(f"Expurgation: {pair_laws} pair laws, {path_laws} path laws, all column "
          "sensitivities, and full-domain slack and shortening constants")


def bit_span(vectors):
    span = {0}
    for v in vectors:
        span |= {x ^ v for x in span}
    return span


def character(v, ch):
    return (-1)**((v & ch).bit_count() % 2)


def affine():
    circuits = {c for c in combinations(range(1, 16), 5)
                if len(bit_span(c)) == 16 and xor_all(c) == 0}
    require(len(circuits) == 168, "number of four-dimensional circuits")
    exchanges = 0
    for circuit in sorted(circuits):
        pair_sums = {x ^ y for x, y in combinations(circuit, 2)}
        require(set(circuit) | pair_sums == set(range(1, 16)), ("nonzero directions", circuit))
        for omit in circuit:
            rest = tuple(x for x in circuit if x != omit)
            inside, adjacent = Counter(), Counter()
            for path in permutations(rest):
                edges = tuple(zip(path, path[1:]))
                replacement = (path[0],) + tuple(x ^ y for x, y in edges) + (path[-1],)
                require(tuple(sorted(replacement)) in circuits, ("circuit exchange", circuit, path))
                inside.update(path[1:-1])
                adjacent.update(tuple(sorted(edge)) for edge in edges)
                exchanges += 1
            require(inside == Counter(dict.fromkeys(rest, 12)),
                    ("exchange internal occurrence", circuit, omit))
            require(adjacent == Counter(dict.fromkeys(combinations(rest, 2), 12)),
                    ("exchange adjacency occurrence", circuit, omit))
    fourier_laws = 0
    for width in (1, 2, 3):
        for chars in combinations_with_replacement(range(8), width):
            corr = [mean(character(v, ch) for ch in chars) for v in range(8)]
            roots = sorted({-v for v in corr if v < -F(1, 8)})
            kernel = [prod(((v + a) / (1 + a))**2 for a in roots) for v in corr]
            coefficients = [mean(kernel[v] * character(v, ch) for v in range(8))
                            for ch in range(8)]
            constant = prod((a / (1 + a))**2 for a in roots)
            require(min(coefficients) >= 0 and coefficients[0] >= constant,
                    ("character coefficient", chars))
            direct = mean(kernel[x] * kernel[y] * kernel[x ^ y]
                          for x, y in product(range(8), repeat=2))
            require(direct == exact_sum(c**3 for c in coefficients) >= constant**3,
                    ("direction product", chars))
            fourier_laws += 1

    for mask in range(256):
        selected = {v for v in range(8) if mask & (1 << v)}
        count = sum({x, x ^ h, x ^ k, x ^ h ^ k} <= selected
                    for x, h, k in product(range(8), repeat=3))
        require(8 * count >= len(selected)**4, ("dense cube count", mask))
    grid_cases = 0
    for n, epsilon in product(range(9, 257), (F(1, 64), F(1, 127), F(1, 1024))):
        extras = 0
        for weight in range(n - 7):
            g = 1 - F(2 * weight, n)
            short = 1 - F(2 * weight, n - 8)
            cutoff = -epsilon + F(8, n) * (1 + epsilon)
            require((short < -epsilon) == (g < cutoff) and short <= g,
                    ("shortening grid", n, epsilon, weight))
            extras += short < -epsilon <= g
        require(extras <= 5, ("extra bad levels", n, epsilon))
        grid_cases += 1
    require(8 * (1 + F(1, 64)) < 5 * 2, "universal grid length")
    require(5 * F(1, 64) / 16 < F(1, 64) / 2, "long-length rounding margin")
    print(f"Affine extraction: {len(circuits)} circuits, {exchanges} exchanges, "
          f"{fourier_laws} character laws, 256 cube subsets, and {grid_cases} shortening grids")


def xor_all(vectors):
    value = 0
    for v in vectors:
        value ^= v
    return value


def covariance(rows):
    mu = column_means(rows)
    n = len(mu)
    return tuple(tuple(mean((x[i] - mu[i]) * (x[j] - mu[j]) for x in rows) / n
                       for j in range(n)) for i in range(n))


def covariance_norm2(rows):
    return exact_sum(v**2 for row in covariance(rows) for v in row)


def centered(rows):
    mu = column_means(rows)
    return [tuple(x - a for x, a in zip(row, mu)) for row in rows]


def covariance_and_projection():
    tested = 0
    for n in (1, 2, 3):
        cube = tuple(product((-1, 1), repeat=n))
        for size in range(1, len(cube) + 1):
            for rows in combinations(cube, size):
                sigma2 = covariance_norm2(rows)
                if n == 3:
                    mu = column_means(rows)
                    cov = covariance(rows)
                    blocks = [[x for x in rows if x[0] == z] for z in (-1, 1)]
                    split = [(F(len(block), size), covariance(block), column_means(block))
                             for block in blocks if block]
                    for i, j in product(range(n), repeat=2):
                        require(cov[i][j] == exact_sum(
                            p * (within[i][j] + (local[i] - mu[i]) * (local[j] - mu[j]) / n)
                            for p, within, local in split),
                            ("total covariance", rows, i, j))
                directions = (None, (1, 0, 0), (1, -1, 1)) if n == 3 else (None,)
                for direction in directions:
                    if direction is None:
                        head = [(F(0),) * n for x in rows]
                    else:
                        head = [tuple(dot(x, direction) / dot(direction, direction) * y
                                      for y in direction) for x in rows]
                    tail = [tuple(x - y for x, y in zip(row, h)) for row, h in zip(rows, head)]
                    p2, q2 = covariance_norm2(head), covariance_norm2(tail)
                    require(max(F(0), sigma2 - p2 - q2)**2 <= 4 * p2 * q2,
                            ("Frobenius triangle", rows, direction))
                    cp = centered(tail)
                    centered_pairs = [dot(x, y) for x, y in product(cp, repeat=2)]
                    require(mean(g**2 for g in centered_pairs) == q2,
                            ("centered second identity", rows, direction))
                    for vectors in (tail, cp):
                        pairs = [dot(x, y) for x, y in product(vectors, repeat=2)]
                        second = mean(g**2 for g in pairs)
                        third = mean(g**3 for g in pairs)
                        positive = mean(max(F(0), g)**3 for g in pairs)
                        tensor_third = exact_sum(
                            mean(row[i] * row[j] * row[k] for row in vectors)**2
                            for i, j, k in product(range(n), repeat=3)
                        ) / n**3
                        require(second >= q2 and third == tensor_third >= 0,
                                ("pair moment identities", rows, direction))
                        require(q2**3 <= second**3 <= 4 * positive**2,
                                ("positive-part cubic upper bound", rows, direction))
                    tested += 1

    bound = 4 * 5 * (F(5 * 4**2) / TAU + 2**5)
    require(bound == 5760, "B5")
    c = TAU / (64 * bound)
    require(c <= F(1, 8)**2, "shell displacement")
    require(c * 16 / TAU == 1 / (4 * bound), "projected normalized allowance")
    require(4 < 3**3, "tail cubic allowance")
    require((1 + F(1, 64)) * 39 / 160 <= F(1, 2), "small-cell mass")
    require(4 * comb(5, 2) == 40 and c < 1 / (4 * bound), "representative threshold")
    print(f"Covariance and projection: {tested} exact code-projection cases including "
          "765 projected cases at length three, and 255 total covariance decompositions")


if __name__ == "__main__":
    dual()
    expurgation()
    affine()
    majority()
    covariance_and_projection()
    print(f"Executed {CHECKS} exact conditions")
    print("ALL CHECKS PASSED")


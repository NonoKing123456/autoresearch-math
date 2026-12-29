"""Exact finite checks accompanying INDEPENDENT_DERIVATION.md."""

from collections import defaultdict
from fractions import Fraction
from itertools import product
from math import comb, factorial, prod


def require(condition, context):
    if not condition:
        print(f"FAIL {context}")
        raise SystemExit(1)


def compositions(total, length):
    if length == 1:
        yield (total,)
        return
    for first in range(total + 1):
        for rest in compositions(total - first, length - 1):
            yield (first,) + rest


def add(left, right):
    return tuple(a + b for a, b in zip(left, right))


def subtract(left, right):
    return tuple(a - b for a, b in zip(left, right))


def monomial_values(exponents, coordinates):
    return prod(c**count for c, count in zip(coordinates, exponents))


def monomial_norm_squared(exponents):
    return Fraction(prod(factorial(count) for count in exponents),
                    factorial(sum(exponents)))


def inner(left, right):
    return sum((coefficient * right.get(alpha, 0) * monomial_norm_squared(alpha)
                for alpha, coefficient in left.items()), Fraction(0))


def multiply_coordinate(vector, i):
    output = {}
    for alpha, coefficient in vector.items():
        shifted = list(alpha)
        shifted[i] += 1
        output[tuple(shifted)] = coefficient
    return output


def weight(alpha, support):
    return tuple(sum(count * exponent for count, exponent in zip(alpha, axis))
                 for axis in zip(*support))


def degree_lines(degree, support, coordinates):
    lines = defaultdict(dict)
    for alpha in compositions(degree, len(coordinates)):
        lines[weight(alpha, support)][alpha] = (
            monomial_values(alpha, coordinates) / monomial_norm_squared(alpha)
        )
    return dict(lines)


def projection_checks():
    simplex = (((0, 0), (2, 0), (0, 3), (0, 0)), (1, 2, 3, 4), 16)
    skew = (((3, -2), (5, -1), (4, 1), (6, 2), (8, 3), (5, -1)),
            (1, -2, 3, 2, -1, 1), 7)
    cusp = (((0,), (2,), (3,), (5,)), (1, 1, 1, 1), 10)
    projection_count = 0
    simplex_count = 0
    for support, coordinates, max_degree in (simplex, skew, cusp):
        lines = [degree_lines(n, support, coordinates) for n in range(max_degree + 2)]
        squared_norms = [{b: inner(v, v) for b, v in layer.items()} for layer in lines]
        for n in range(max_degree + 1):
            incoming = defaultdict(Fraction)
            outgoing = {}
            for b, line in lines[n].items():
                source_norm = squared_norms[n][b]
                for i, a in enumerate(support):
                    target = add(b, a)
                    shifted = multiply_coordinate(line, i)
                    target_norm = squared_norms[n + 1][target]
                    overlap = inner(shifted, lines[n + 1][target])
                    shift_squared = overlap**2 / (source_norm * target_norm)
                    outgoing[b, i] = shift_squared
                    coordinate_counts = [(beta[i], coefficient**2 * monomial_norm_squared(beta))
                                         for beta, coefficient in lines[n + 1][target].items()]
                    mean = sum((k * mass for k, mass in coordinate_counts), Fraction(0)) / target_norm
                    variance = sum((mass * (k - mean)**2 for k, mass in coordinate_counts),
                                   Fraction(0)) / target_norm
                    defect = inner(shifted, shifted) / source_norm - shift_squared
                    require(mean > 0 and defect == variance / ((n + 1) * mean),
                            ('full toric defect', support, n, b, i, defect))
                    previous = subtract(b, a)
                    if n and previous in lines[n - 1]:
                        previous_shift = multiply_coordinate(lines[n - 1][previous], i)
                        incoming[b, i] = (inner(previous_shift, line)**2 /
                                           (squared_norms[n - 1][previous] * source_norm))
                    gamma = outgoing[b, i] - incoming[b, i]
                    formula = coordinates[i]**2 * (source_norm / target_norm)
                    if n:
                        formula -= coordinates[i]**2 * squared_norms[n - 1].get(previous, 0) / source_norm
                    require(gamma == formula, ('projection eigenvalue', support, n, b, i, gamma, formula))
                    projection_count += 1
                    if n and support == simplex[0]:
                        k1, k2 = b[0] // 2, b[1] // 3
                        counts = (n - k1 - k2, k1, k2)
                        group = (0, 1, 2, 0)[i]
                        expected = Fraction(coordinates[i]**2 * (n - counts[group]),
                                            (17, 4, 9)[group] * n * (n + 1))
                        require(gamma == expected, ('repeated vertex', n, b, i, gamma, expected))
                        simplex_count += 1
    print(f"Projection and full toric defect identities agreed on {projection_count} blocks and labels.")
    print(f"Repeated-vertex closed formula agreed on {simplex_count} degree-weight-label triples.")


def kernel_fiber_checks():
    # The move spans the integer kernel of the affine support matrix in each fixture.
    fixtures = [(((0,), (0,), (1,)), (1, -1, 0), (240, 260, 12)),
                (((0, 0), (1, 0), (0, 1), (2, 3)), (4, -2, -3, 1), (1080, 560, 820, 300))]
    translation_count = 0
    moment_count = 0
    for support, move, pair_sum in fixtures:
        require(sum(move) == 0 and weight(move, support) == (0,) * len(support[0]),
                ('kernel move', support, move))
        cost = 1 + 2 * sum(abs(k) for k in move)
        kinds = 2
        extent = min(s // (2 * abs(g)) for s, g in zip(pair_sum, move) if g)
        fiber = {t: tuple(s // 2 + t * g for s, g in zip(pair_sum, move))
                 for t in range(-extent, extent + 1)}
        weights = {t: prod(comb(s, x) for s, x in zip(pair_sum, alpha))
                   for t, alpha in fiber.items()}
        total = sum(weights.values())
        for i, (g, s) in enumerate(zip(move, pair_sum)):
            second_moment = Fraction(sum((2 * alpha[i] - s)**2 * weights[t]
                                         for t, alpha in fiber.items()), total)
            require(second_moment <= (256 * cost**2 + 32 * kinds) * s,
                    ('conditional moment', support, i, second_moment))
            moment_count += 1
            if not g:
                continue
            for radius in (16 * cost, 20 * cost, 28 * cost):
                step = radius // (4 * cost)
                mapped = set()
                for t, alpha in fiber.items():
                    if 2 * alpha[i] - s < radius:
                        continue
                    target = t - step * (1 if g > 0 else -1)
                    require(target in fiber and target not in mapped,
                            ('inward map', support, i, radius, t, target))
                    mapped.add(target)
                    ratio = Fraction(weights[target], weights[t])
                    require(ratio >= (1 + Fraction(radius, 4 * s))**step >=
                            Fraction(radius**4, 4096 * cost**2 * s**2),
                            ('rational translation weight', support, i, radius, t))
                    translation_count += 1
    require(translation_count > 0, 'empty translation test')
    print(f"Inward maps and rational weight bounds agreed on {translation_count} translated fiber points.")
    print(f"Conditional second-moment bounds agreed on {moment_count} coordinate fibers.")


def convolve(left, right):
    coefficients = defaultdict(Fraction)
    for a, p in left.items():
        for b, q in right.items():
            coefficients[add(a, b)] += p * q
    return {a: p for a, p in coefficients.items() if p}


def coefficients_from_counts(degree, support, weights):
    coefficients = defaultdict(Fraction)
    for alpha in compositions(degree, len(weights)):
        coefficients[weight(alpha, support)] += (
            monomial_values(alpha, weights) / monomial_norm_squared(alpha)
        )
    return dict(coefficients)


def tilted_checks():
    # The affine image has difference-lattice index 5 in Z^2.
    support = ((3, -2), (5, -1), (4, 1), (6, 2), (8, 3), (5, -1))
    weights = (2, 1, 3, 5, 2, 3)
    comparisons = 0
    for tilt in ((Fraction(1), Fraction(1)), (Fraction(2, 3), Fraction(3, 2))):
        tilted_weights = tuple(w * monomial_values(a, tilt) for w, a in zip(weights, support))
        normalization = sum(tilted_weights, Fraction(0))
        probabilities = tuple(w / normalization for w in tilted_weights)
        law = defaultdict(Fraction)
        for a, p in zip(support, probabilities):
            law[a] += p
        identity = {(0, 0): Fraction(1)}
        powers = [identity]
        for _ in range(7):
            powers.append(convolve(powers[-1], law))
        coefficients = [coefficients_from_counts(n, support, weights) for n in range(8)]
        for n in range(2, 7):
            for b, b_zero in powers[n].items():
                for i, a in enumerate(support):
                    b_minus = powers[n - 1].get(subtract(b, a), Fraction(0))
                    b_plus = powers[n + 1][add(b, a)]
                    raw = weights[i] * (coefficients[n][b] / coefficients[n + 1][add(b, a)] -
                                        coefficients[n - 1].get(subtract(b, a), 0) / coefficients[n][b])
                    signed_offsets = defaultdict(Fraction, {k: -v for k, v in identity.items()})
                    for point, mass in law.items():
                        signed_offsets[subtract(point, a)] += mass
                    target = subtract(b, a)
                    first = convolve(powers[n - 1], signed_offsets)
                    second = convolve(first, signed_offsets)
                    j_one = first.get(target, Fraction(0))
                    j_two = second.get(target, Fraction(0))
                    determinant = b_zero**2 - b_minus * b_plus
                    require(j_one == b_zero - b_minus and j_two == b_plus - 2 * b_zero + b_minus
                            and determinant == j_one**2 - b_minus * j_two
                            and raw == probabilities[i] * determinant / (b_zero * b_plus),
                            ('tilted coefficients', tilt, n, b, i))
                    comparisons += 1
    print(f"Tilt cancellation and signed Fourier coefficient identities agreed on {comparisons} triples.")


def segment_checks():
    counts = []
    for scale in (8, 16, 32, 64, 128):
        cutoff = Fraction(1, scale)
        direct = 1  # The degree-zero eigenvalue is one.
        for n in range(1, scale):
            for k in range(n + 1):
                mass = comb(n, k)
                prior = comb(n - 1, k - 1) if k else 0
                eigenvalue = Fraction(mass, comb(n + 1, k + 1)) - Fraction(prior, mass)
                require(eigenvalue == Fraction(n - k, n * (n + 1)), ('segment eigenvalue', n, k))
                direct += eigenvalue > cutoff
        predicted = 1 + sum(n - n * (n + 1) // scale for n in range(1, scale))
        lower = 1 + Fraction((scale - 1) * (scale - 2), 6)
        require(direct == predicted and lower <= direct < lower + scale - 1,
                ('segment count', scale, direct, predicted, lower))
        counts.append((scale, direct))
    integral = sum((Fraction((-1)**k * comb(2, k), k + 1) for k in range(3)), Fraction(0)) / 2
    require(integral == Fraction(1, 6), ('lattice-normalized segment integral', integral))
    print(f"Strict segment counts (N, M_N) = {counts}. Normalized Weyl constant = {integral}.")


def cusp_coefficient(n, b):
    # Expand the two binomial factors independently. The second exponent must have parity b.
    total = 0
    for second in range(b % 2, n + 1, 2):
        first = (b - 3 * second) // 2
        if 0 <= first <= n:
            total += comb(n, first) * comb(n, second)
    return total


def cusp_checks():
    for n in range(1, 514):
        for b in (1, 5 * n - 1):
            require(cusp_coefficient(n, b) == 0, ('cusp hole', n, b))
    labels = (0, 2, 3, 5)
    mean = sum((Fraction(a, 4) for a in labels), Fraction(0))
    variance = sum(((a - mean)**2 / 4 for a in labels), Fraction(0))
    symbols = tuple((a - mean)**2 / (4 * variance) for a in labels)
    require(symbols == tuple(Fraction(k, 52) for k in (25, 1, 1, 25)),
            ('cusp symbols', symbols))
    for n, (i, a) in product((64, 128, 256, 512), enumerate(labels)):
        b = 5 * n // 2
        mass = cusp_coefficient(n, b)
        gamma = (Fraction(mass, cusp_coefficient(n + 1, b + a)) -
                 Fraction(cusp_coefficient(n - 1, b - a), mass))
        error = abs(n * gamma - symbols[i])
        require(error <= Fraction(2, n), ('cusp interior error', n, i, error))
    print("Both persistent cusp holes agreed in degrees 1–513, and all 16 interior error bounds held.")


if __name__ == '__main__':
    projection_checks()
    kernel_fiber_checks()
    tilted_checks()
    segment_checks()
    cusp_checks()
    print('ALL CHECKS PASSED')

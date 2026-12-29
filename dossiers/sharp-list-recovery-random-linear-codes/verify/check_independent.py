from collections import Counter
from fractions import Fraction
from functools import lru_cache
from itertools import combinations, product
from math import comb, prod


def require(condition, *details):
    if not condition:
        print('FAILED:', *details)
        raise SystemExit(1)


class Field:
    def __init__(self, q):
        self.q = q
        self.elements = range(q)
        self.vectors = {n: tuple(product(self.elements, repeat=n)) for n in range(3)}
        # In GF(4) the nonzero powers of a generator are 1, a, a+1.
        powers = (1, 2, 3)
        self.add = tuple(tuple((x + y) % q if q == 3 else x ^ y
                               for y in self.elements) for x in self.elements)
        self.mul = tuple(tuple(x * y % q if q == 3 else
                               powers[(powers.index(x) + powers.index(y)) % 3] if x and y else 0
                               for y in self.elements) for x in self.elements)

    def translate(self, x, y):
        return tuple(self.add[a][b] for a, b in zip(x, y))

    def scale(self, scalar, vector):
        return tuple(self.mul[scalar][value] for value in vector)


SCALE = 1 << 64


def reduced_log(y):
    # Integrate the geometric series after the change of variable (y-1)/(y+1).
    # The tail is bounded using the common bound v <= 1/3 on the reduced range.
    v = (y - 1) / (y + 1)
    square = v * v
    power = v
    lower = Fraction(0)
    for i in range(24):
        lower += 2 * power / (2 * i + 1)
        power *= square
    return lower, lower + Fraction(9, 4 * 49) * power


LN2 = reduced_log(Fraction(2))


@lru_cache(maxsize=None)
def log_bounds(integer):
    exponent = integer.bit_length() - 1
    low, high = reduced_log(Fraction(integer, 1 << exponent))
    low = SCALE * (low + exponent * LN2[0])
    high = SCALE * (high + exponent * LN2[1])
    return low.numerator // low.denominator, -((-high.numerator) // high.denominator)


def entropy_bounds(counts):
    # Return bounds scaled by SCALE, retaining exact fractions in the averages.
    positive = Counter(count for count in counts if count > 0)
    total = sum(count * freq for count, freq in positive.items())
    log_total = log_bounds(total)
    upper_sum = sum((count * freq * log_bounds(count)[1] for count, freq in positive.items()), 0)
    lower_sum = sum((count * freq * log_bounds(count)[0] for count, freq in positive.items()), 0)
    return log_total[0] - Fraction(upper_sum, total), log_total[1] - Fraction(lower_sum, total)


def uniform_images(field, columns, outputs):
    ranks = []
    for mask in product((False, True), repeat=len(columns)):
        active = tuple(column for column, use in zip(columns, mask) if use)
        # Build the linear image by successive Minkowski sums of individual lines.
        image = Counter({(0,) * outputs: 1})
        for column in active:
            extended = Counter()
            for point, count in image.items():
                for scalar in field.elements:
                    extended[field.translate(point, field.scale(scalar, column))] += count
            image = extended
        rank = next((r for r in range(outputs + 1) if field.q ** r == len(image)), None)
        require(rank is not None, 'image cardinality', field.q, columns, mask, len(image))
        require(set(image.values()) == {field.q ** (len(active) - rank)},
                'uniform on image', field.q, columns, mask)
        projection_found = False
        for rows in combinations(range(outputs), rank):
            projected = Counter()
            for point, count in image.items():
                projected[tuple(point[i] for i in rows)] += count
            if len(projected) == field.q ** rank and set(projected.values()) == set(image.values()):
                projection_found = True
                break
        require(projection_found, 'uniform coordinate projection', field.q, columns, mask)
        ranks.append(rank)
    full_rank = ranks[-1]
    require(2 * sum(ranks) >= len(ranks) * full_rank, 'mean active rank', field.q, columns)
    return full_rank, len(ranks)


def tilted_output_counts(field, columns, output_size, weights):
    # Start with the pivot law, then push forward and convolve each input separately.
    bins = {point: prod(weights[a] for a in point) for point in field.vectors[output_size]}
    for column in columns:
        noise = Counter()
        for scalar, weight in enumerate(weights):
            noise[field.scale(scalar, column)] += weight
        convolved = Counter()
        for point, count in bins.items():
            for shift, weight in noise.items():
                convolved[field.translate(point, shift)] += count * weight
        bins = convolved
    return bins


def check_noise(fields):
    masks = 0
    strict = 0
    identities = 0
    minimum = None
    for field in fields:
        q = field.q
        for outputs, inputs in product((1, 2), repeat=2):
            for columns in product(field.vectors[outputs], repeat=inputs):
                rank, count = uniform_images(field, columns, outputs)
                masks += count
                for ell in range(2, q):
                    for symbols in combinations(field.elements, ell):
                        weights = tuple(ell + q * (a in symbols) for a in field.elements)
                        bins = tilted_output_counts(field, columns, outputs, weights)
                        require(sum(bins.values()) == (2 * q * ell) ** (outputs + inputs),
                                'mass conservation', q, columns, symbols)
                        if rank == 0:
                            require(all(value == (2 * q * ell) ** inputs *
                                        prod(weights[a] for a in point) for point, value in bins.items()),
                                    'rank-zero law', q, columns, symbols)
                            identities += 1
                            continue
                        low, _ = entropy_bounds(bins.values())
                        _, symbol_high = entropy_bounds(weights)
                        target_high = (outputs - Fraction(rank, 2)) * symbol_high + (
                            Fraction(rank, 2) * log_bounds(q)[1])
                        gap = (low - target_high) / SCALE
                        require(gap > 0, 'C2 entropy', q, columns, symbols, gap)
                        minimum = gap if minimum is None else min(minimum, gap)
                        strict += 1
    require((masks, strict, identities) == (1512, 3174, 52), 'Appendix F case counts',
            masks, strict, identities)
    print(f'Active noise: {masks} masks passed uniform-image, coordinate-projection, and mean-rank tests.')
    floor = (minimum * 1_000_000).numerator // (minimum * 1_000_000).denominator
    print(f'C2 entropy: {strict} strict bounds, {identities} exact product laws; '
          f'minimum certified gap >= {floor}/1000000 natural-log units.')


def check_subset_containment():
    cases = 0
    for q, n in product((3, 4), (1, 2)):
        ambient = range(q ** n)
        for k in range(n + 1):
            size = q ** k
            contained = Counter()
            for code in combinations(ambient, size):
                for s in range(1, 4):
                    contained.update(combinations(code, s))
            total = comb(len(ambient), size)
            for s in range(1, 4):
                expected = comb(len(ambient) - s, size - s) if size >= s else 0
                for witness in combinations(ambient, s):
                    count = contained[witness]
                    require(count == expected, 'subset containment count', q, n, k, witness, count, expected)
                    require(Fraction(count, total) <= Fraction(1, q ** ((n - k) * s)),
                            'subset containment bound', q, n, k, witness)
                    cases += 1
    require(cases == 2517, 'subset case count', cases)
    print(f'Subset containment: {cases} exact counts and probability bounds passed.')


def check_linear_containment(fields):
    cases = 0
    for field in fields:
        q = field.q
        for n in (1, 2):
            vectors = field.vectors[n]
            span = frozenset(vectors)
            zero = (0,) * n
            lines = {frozenset(field.scale(a, v) for a in field.elements) for v in vectors if v != zero}
            spaces = {0: {frozenset((zero,))}, 1: lines, n: {span}}
            for k, codes in spaces.items():
                for s in range(1, n + 1):
                    expected = Fraction(0) if k < s else prod(
                        (Fraction(q ** k - q ** i, q ** n - q ** i) for i in range(s)),
                        start=Fraction(1))
                    for witness in product(vectors, repeat=s):
                        if witness[0] == zero or (s == 2 and any(
                                field.scale(a, witness[0]) == witness[1] for a in field.elements)):
                            continue
                        count = sum(all(v in code for v in witness) for code in codes)
                        require(Fraction(count, len(codes)) == expected,
                                'linear containment', q, n, k, witness, count, expected)
                        require(expected <= Fraction(1, q ** ((n - k) * s)),
                                'linear bound', q, n, k, witness)
                        cases += 1
    print(f'Linear containment: {cases} independent-tuple probability tests passed.')


def main():
    fields = (Field(3), Field(4))
    check_noise(fields)
    check_subset_containment()
    check_linear_containment(fields)
    print('ALL CHECKS PASSED')


if __name__ == '__main__':
    main()

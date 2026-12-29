from collections import Counter
from fractions import Fraction
from itertools import combinations, product
from math import gcd


def require(condition, message):
    if not condition:
        print(message, flush=True)
        raise SystemExit(1)


def convolution(left, right):
    n = len(left)
    return tuple(sum(left[j] * right[(i - j) % n] for j in range(n)) for i in range(n))


def grid_witness(b):
    # Enumerate the support-two perturbations by increasing total input weight.
    for total in range(2, 63):
        for u in range(max(1, total - 31), min(31, total - 1) + 1):
            v = total - u
            for j in (1, 2):
                residues = tuple((2 + (u - 1) * b[i] + (v - 1) * b[(i - j) % 5]) % 32
                                 for i in range(5))
                if min(residues) > 0 and sum(residues) - total - 3 > 80:
                    return tuple(u if i == 0 else v if i == j else 1 for i in range(5))
    require(False, f"Missing grid witness for {b}")


def verify_grid():
    seen = {}
    witnesses = {}
    for tail in product(range(-10, 11), repeat=4):
        first = 2 - sum(tail)
        b = (first,) + tail
        if not -10 <= first <= 10 or min(b) >= 0:
            continue
        if b not in seen:
            orbit = {(tuple(b[(shift + direction * i) % 5] for i in range(5)), direction)
                     for shift in range(5) for direction in (-1, 1)}
            t = grid_witness(b)
            witnesses[b] = t
            for equivalent, direction in sorted(orbit):
                seen[equivalent] = tuple(t[(direction * i) % 5] for i in range(5))
    minimum = 160
    max_error_bound = 0
    signed_count = 0
    for tail in product(range(-10, 11), repeat=4):
        first = 2 - sum(tail)
        b = (first,) + tail
        if not -10 <= first <= 10 or min(b) >= 0:
            continue
        signed_count += 1
        require(b in seen, f"Missing orbit member {b}")
        t = seen[b]
        raw = convolution(b, t)
        carries = tuple(value // 32 for value in raw)
        residues = tuple(value % 32 for value in raw)
        gain = sum(residues) - sum(t)
        require(0 < min(t) <= max(t) < 32 and min(residues) > 0 and gain > 80,
                f"Invalid transported witness for {b}: {t}, {residues}")
        minimum = min(minimum, gain)
        variation = max(abs(carries[i - 1] - carries[i]) for i in range(5))
        max_error_bound = max(max_error_bound, sum(map(abs, b)) + 2 * variation)
    require((len(witnesses), len(seen), signed_count) == (11647, 115485, 115485),
            "Signed grid orbit accounting mismatch")
    require(Fraction(30000, 32) > Fraction(max_error_bound, 2)
            and Fraction(minimum, 32) - Fraction(5, 60000) > Fraction(5, 2),
            "Grid rounding bound does not transfer to the claimed range")
    print(f"signed grid: {len(witnesses)} orbits, {signed_count} verified vectors, "
          f"minimum gain={minimum}/32, maximum proved digit error={Fraction(max_error_bound, 2)}")


def polynomial_multiply(a, b):
    result = 0
    while b:
        if b & 1:
            result ^= a
        a <<= 1
        b >>= 1
    return result


def polynomial_divide(value, divisor):
    quotient = 0
    while value.bit_length() >= divisor.bit_length():
        shift = value.bit_length() - divisor.bit_length()
        value ^= divisor << shift
        quotient ^= 1 << shift
    return quotient, value


def verify_codes():
    modulus = (1 << 15) | 1
    even_ideals = 0
    survivors = {}
    for generator in range(2, modulus):
        if generator.bit_count() % 2 or polynomial_divide(modulus, generator)[1]:
            continue
        even_ideals += 1
        words = [polynomial_multiply(generator, coefficient)
                 for coefficient in range(1 << (16 - generator.bit_length()))]
        if max(word.bit_count() for word in words) <= 8:
            survivors[generator] = words
    expected_generators = {polynomial_divide(modulus, factor)[0] for factor in (0x13, 0x19)}
    require(even_ideals == 15 and set(survivors) == expected_generators,
            f"Unexpected even codes: {even_ideals}, {list(map(hex, survivors))}")

    triples_per_code = []
    for generator, words in survivors.items():
        require(len(words) == 16 and Counter(word.bit_count() for word in words) == {0: 1, 8: 15},
                f"Incorrect weight spectrum for {generator:#x}")
        all_positions = (1 << 15) - 1
        triples = set()
        admissible_offsets = 0
        for word in words[1:]:
            positions = all_positions ^ word
            projection = [h & positions for h in words]
            offset = positions
            while True:
                zero_sets = [positions ^ (offset ^ bits) for bits in projection]
                counts = [zero.bit_count() for zero in zero_sets]
                population = len(counts)
                require(Fraction(sum(counts), population) == Fraction(7, 2)
                        and Fraction(sum(count * count for count in counts), population) == 14,
                        f"Lift moment mismatch for generator {generator:#x}")
                if min(counts) >= 3:
                    admissible_offsets += 1
                    require(set(counts) == {3, 7} and offset in projection,
                            f"An admissible lift failed the zero-set conclusion for {generator:#x}")
                    triples.update(zero for zero in zero_sets if zero.bit_count() == 3)
                if offset == 0:
                    break
                offset = (offset - 1) & positions
        pair_counts = Counter(pair for triple in triples
                              for pair in combinations([i for i in range(15) if triple >> i & 1], 2))
        require(len(triples) == 35 and len(pair_counts) == 105 and set(pair_counts.values()) == {1}
                and admissible_offsets == 120,
                f"Zero-set pair coverage mismatch for {generator:#x}")
        triples_per_code.append(len(triples))
    print(f"binary ideals: {even_ideals} nonzero even cyclic codes, "
          f"survivors {', '.join(hex(g) for g in sorted(survivors))}, "
          f"triples per code={triples_per_code}, all 105 pairs covered in each")

    products = []
    for omitted, multiplier, expected in ((0x7, 0x3, 0x5B6D), (0x1F, 0xD, 0x5EF7),
                                          (polynomial_multiply(0x13, 0x19), 0xFF, 0x5D5D)):
        quotient, remainder = polynomial_divide(modulus, omitted)
        actual = polynomial_multiply(quotient, multiplier)
        require(remainder == 0 and actual == expected, f"Incorrect polynomial product for {omitted:#x}")
        products.append(actual.bit_count())
    require(products == [10, 12, 10], f"Incorrect product weights {products}")
    print(f"polynomial table: weights={products}")


def digit_sum(value, p):
    total = 0
    while value:
        value, digit = divmod(value, p)
        total += digit
    return total


def verify_examples():
    p, modulus = 5, 5**5 - 1
    results = {}
    for d in (42, 1042):
        scores = [digit_sum(1 + (e*d - 1) % modulus, p) - digit_sum(e, p)
                  for e in range(1, modulus + 1)]
        results[d] = max(scores)
    require(results == {42: 10, 1042: 10}, f"Characteristic-five gain mismatch: {results}")
    print(f"characteristic-five regression: 3124 multipliers per exponent, maximum gains={results}")

    b = (-2, 2, 0, -1, 2, -1, 0, 2, -2, 1, 1)
    w = (-1, -1, -1, -1, 1, 1, 1, -1, 1, 1, 1)
    v = (3, 3, 1, 1, 3, 1, 1, 1, 1, 1, 1)
    require(convolution(b, w) == (2,) + (0,) * 10, "Inverse example did not invert")
    x = tuple((-Fraction(value, 64)) % 1 for value in convolution(w, v))
    y = tuple(value % 1 for value in convolution(b, x))
    gain = sum(y, Fraction(0)) - sum(x, Fraction(0))
    require(min(x) > 0 and max(x) < 1 and min(y) > 0 and gain == Fraction(367, 64),
            f"Rational inverse example failed: {gain}")
    print(f"degree-eleven inverse example: gain={gain}")


if __name__ == "__main__":
    verify_grid()
    verify_codes()
    verify_examples()
    print("ALL CHECKS PASSED")

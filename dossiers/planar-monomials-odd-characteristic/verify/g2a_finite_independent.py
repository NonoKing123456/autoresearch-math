from fractions import Fraction
from itertools import product
from math import gcd, lcm
import sys


def require(condition, message):
    if not condition:
        print(f"FAILED: {message}", flush=True)
        raise SystemExit(1)


def check_signed_grid():
    probes = sorted(
        product(range(1, 32), repeat=2),
        key=lambda pair: (sum(pair), max(pair), pair),
    )
    total = 0
    worst_gain = 160
    largest_convolution = 0
    for head in product(range(-10, 11), repeat=4):
        tail = 2 - sum(head)
        if not -10 <= tail <= 10:
            continue
        b = (*head, tail)
        if min(b) >= 0:
            continue
        total += 1
        witness = None
        shifts = (b[-1:] + b[:-1], b[-2:] + b[:-2])
        for x, y in probes:
            for j, shift in enumerate(shifts, 1):
                residues = [
                    (2 + (x - 1) * coefficient + (y - 1) * shifted) % 32
                    for coefficient, shifted in zip(b, shift)
                ]
                score = sum(residues) - (3 + x + y)
                if score > 80 and 0 not in residues:
                    witness = [1] * 5
                    witness[0], witness[j] = x, y
                    break
            if witness is not None:
                break
        require(witness is not None, f"no grid witness for b={b}")
        # Re-evaluate by the raw cyclic convolution rather than the search formula.
        raw = [
            sum(b[(i - j) % 5] * witness[j] for j in range(5))
            for i in range(5)
        ]
        output = [value % 32 for value in raw]
        score = sum(output) - sum(witness)
        require(min(output) > 0 and score > 80, f"invalid witness for b={b}")
        worst_gain = min(worst_gain, score)
        largest_convolution = max(largest_convolution, max(map(abs, raw)))
    require(total == 115485, f"unexpected signed vector count {total}")
    # Uniform bound for these witnesses from |b_i| <= 10 and the two changed entries.
    # Raw values lie in [-598, 602], so adjacent floor difference is at most 37.
    require((2 + 60 * 10) // 32 - (2 - 60 * 10) // 32 == 37,
            "incorrect carry span")
    require(30000 > 32 * (25 + 37) and 30000 > 32 * 5,
            "rounding can consume a strict margin")
    print(f"degree 5 grid: vectors={total} missing=0 "
          f"minimum_gain={worst_gain}/32 max_abs_raw={largest_convolution}", flush=True)


def check_degree_five_bounds():
    minimum_P = 30000
    epsilon = Fraction(1, 1250)
    # All lower margins checked here increase with P, or have negative terms
    # proportional to 1/P and thus attain their minimum at the endpoint.
    require(Fraction(10, minimum_P) < epsilon
            and minimum_P * epsilon - 10 > 10
            and Fraction(50, minimum_P) < Fraction(1, 2)
            and 3 - Fraction(25, minimum_P) > Fraction(5, 2)
            and 5 * (2 + Fraction(2, minimum_P)) < 11,
            "separated digit multiplier bounds")
    require(10 * epsilon + Fraction(2, minimum_P) < Fraction(1, 60),
            "rational sum isolation")
    pairs = [(a, b) for a in range(2, 6) for b in range(a + 1, 6) if gcd(a, b) == 1]
    probabilities = [
        Fraction(((5 + a) // a) * ((5 + b) // b), 36)
        for a, b in pairs
    ]
    require(max(probabilities) <= Fraction(1, 6) and max(a * b for a, b in pairs) == 20
            and minimum_P * (Fraction(1, 20) - 50 * epsilon) > 10,
            "two-prime denominators")
    for r in range(2, 6):
        delta = Fraction(5, 6 * r)
        require(minimum_P * (Fraction(1, 6 * r) - 40 * epsilon) - 1 > 8
                and delta + Fraction(1, minimum_P) + 4 * (2 + Fraction(2, minimum_P)) < 9
                and minimum_P * delta / 2 - Fraction(1, 2) > 0
                and minimum_P * (1 - delta / 2) >= Fraction(1, 2) + r - 1
                and Fraction(1, 12 * r) - Fraction(5, 2 * minimum_P) > 0,
                f"floor and gain margins for denominator {r}")
    require(1 - 100 * epsilon > 0 and (1 - 100 * epsilon) * minimum_P >= 51
            and 5 * Fraction(2, 11) < 1,
            "signed reduction multiplier bounds")
    print(f"degree 5 bounds: P>={minimum_P}, coprime_pairs={len(pairs)}, "
          f"max_bad_probability={max(probabilities)}, checked_denominators=2,3,4,5")


def mul(a, b):
    out = 0
    while b:
        if b & 1:
            out ^= a
        a <<= 1
        b >>= 1
    return out


def divide(a, b):
    quotient = 0
    while a and a.bit_length() >= b.bit_length():
        shift = a.bit_length() - b.bit_length()
        quotient ^= 1 << shift
        a ^= b << shift
    return quotient, a


def factor_binary(polynomial):
    left = polynomial
    divisors = []
    degree = 1
    while 2 * degree <= left.bit_length() - 1:
        for middle in range(0, 1 << degree, 2):
            candidate = (1 << degree) | middle | 1
            while True:
                quotient, remainder = divide(left, candidate)
                if remainder:
                    break
                divisors.append(candidate)
                left = quotient
        degree += 1
    if left != 1:
        divisors.append(left)
    rebuilt = 1
    for divisor in divisors:
        rebuilt = mul(rebuilt, divisor)
    require(rebuilt == polynomial and len(divisors) == len(set(divisors)),
            f"unexpected factorization for {polynomial:#x}")
    return sorted(divisors)


def generators(factors):
    monics = [1]
    for factor in factors:
        monics += [mul(generator, factor) for generator in monics]
    return monics


def words(n, generator):
    return [mul(generator, i) for i in range(1 << (n + 1 - generator.bit_length()))]


def submasks(mask):
    submask = mask
    while True:
        yield submask
        if submask == 0:
            return
        submask = (submask - 1) & mask


def admissible_lift_zero_sets(code, parity_zeros):
    projected = {word & parity_zeros for word in code}
    remaining = set(submasks(parity_zeros))
    admissible = []
    while remaining:
        representative = next(iter(remaining))
        coset = {representative ^ word for word in projected}
        remaining.difference_update(coset)
        zero_sets = {parity_zeros ^ high_bits for high_bits in coset}
        if min(mask.bit_count() for mask in zero_sets) >= 3:
            admissible.append(zero_sets)
    return admissible


def pair_present(zero_sets, pair, maximum):
    return any(mask & pair == pair and mask.bit_count() <= maximum for mask in zero_sets)


def possible_denominators(n):
    return {
        lcm(order, 2)
        for order in range(1, n)
        if 3 * order < n
        and all(order % prime or gcd(n, prime - 1) != 1 for prime in (3, 5, 7))
    }


def check_composite():
    expected = {9: {2}, 15: {2, 4}, 21: {2, 4}, 25: {2, 4, 8}}
    for n, denominators in expected.items():
        require(possible_denominators(n) == denominators, f"degree {n} denominators")
    print("denominators before excluding 2: 9={2} 15={2,4} 21={2,4} 25={2,4,8}")

    n = 15
    modulus = (1 << n) | 1
    factors = factor_binary(modulus)
    valid = {}
    for generator in generators(factors):
        if generator == modulus or generator.bit_count() % 2:
            continue
        code = words(n, generator)
        if max(word.bit_count() for word in code) <= 8:
            valid[divide(modulus, generator)[0]] = code
    require(set(valid) == {0x13, 0x19}, f"degree 15 surviving factors {list(valid)}")
    pair_tests = 0
    for code in valid.values():
        require(len(code) == 16 and {word.bit_count() for word in code} == {0, 8},
                "degree 15 simplex weights")
        offsets = set(range(1, 8))
        for word in code[1:]:
            mask = ((1 << n) - 1) ^ word
            if not mask & 1:
                continue
            admissible = admissible_lift_zero_sets(code, mask)
            require(len(admissible) == 1 and mask in admissible[0],
                    "degree 15 lift restriction")
            for d in list(offsets):
                pair = 1 | (1 << d)
                if mask & pair == pair and pair_present(admissible[0], pair, 3):
                    offsets.remove(d)
                    pair_tests += 1
        require(not offsets, f"degree 15 unresolved offsets {offsets}")
    print(f"degree 15: simplex_codes={len(valid)} verified_pair_offsets={pair_tests}")

    n = 21
    modulus = (1 << n) | 1
    factors = factor_binary(modulus)
    folded = [g for g in generators(factors)
              if g != modulus and all(not divide(g, (1 << m) | 1)[1] for m in (3, 7))]
    codes = {divide(modulus, g)[0]: words(n, g) for g in folded}
    require(set(codes) == {0x57, 0x75, mul(0x57, 0x75)}, "degree 21 folded ideals")
    combined = codes[mul(0x57, 0x75)]
    parity_word = 0x198CFF
    parity_zeros = ((1 << n) - 1) ^ parity_word
    projected = {word & parity_zeros for word in combined}
    require(parity_word in combined and parity_zeros.bit_count() == 7
            and len(projected) == 128, "degree 21 combined projection")

    offsets = (1, 2, 4, 5, 7, 8, 10)
    prose_rows = {
        0x57: (12, 6, 10, 10, 12, 6, 6),
        0x75: (12, 10, 10, 6, 10, 6, 6),
    }
    lift_cosets = 0
    class_weights = {(0, 0, 0), (0, 4, 4), (4, 0, 4), (4, 4, 0), (4, 4, 4)}
    classes = [sum(1 << j for j in range(i, n, 3)) for i in range(3)]
    for factor, multipliers in prose_rows.items():
        code = codes[factor]
        require(len(code) == 64, f"degree 21 wrong code size for {factor:#x}")
        actual = {tuple((word & mask).bit_count() for mask in classes) for word in code}
        require(actual == class_weights, f"degree 21 class weights for {factor:#x}")
        for d, index in zip(offsets, multipliers):
            parity_word = code[index]
            mask = ((1 << n) - 1) ^ parity_word
            pair = 1 | (1 << d)
            require(mask.bit_count() == 9 and mask & pair == pair,
                    f"degree 21 parity word for {factor:#x}, offset {d}")
            admissible = admissible_lift_zero_sets(code, mask)
            require(len(admissible) == 2
                    and all(pair_present(zeros, pair, 4) for zeros in admissible),
                    f"degree 21 lift coset for {factor:#x}, offset {d}")
            lift_cosets += len(admissible)
    print(f"degree 21: combined_projection={len(projected)} verified_rows=14 "
          f"verified_lift_cosets={lift_cosets} class_weight_sets=2")

    n = 25
    modulus = (1 << n) | 1
    folded = (1 << 5) | 1
    factors = factor_binary(modulus)
    allowed = [g for g in generators(factors) if g != modulus and not divide(g, folded)[1]]
    require(allowed == [folded], f"degree 25 folded ideals: {allowed}")
    word = (1 << 20) - 1
    require(not divide(word, folded)[1] and all(word.bit_count() > n - 3 * d // 2
                                              for d in (4, 8)),
            "degree 25 weight obstruction")
    print(f"degree 25: factor_degrees={[f.bit_length() - 1 for f in factors]} "
          f"obstructing_weight={word.bit_count()} permissible_maxima=19,13")


def main():
    if sys.argv[1:] == ["grid"]:
        check_signed_grid()
    elif sys.argv[1:] == ["composite"]:
        check_composite()
    elif sys.argv[1:] == ["bounds"]:
        check_degree_five_bounds()
    else:
        print("usage: g2a_finite_independent.py grid|composite|bounds")
        raise SystemExit(2)
    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    main()

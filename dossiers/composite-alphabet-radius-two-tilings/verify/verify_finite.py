from bisect import bisect_left, bisect_right
from fractions import Fraction
from functools import cache
from itertools import combinations, permutations
from math import gcd, isqrt


def require(condition, message):
    if not condition:
        print("FAIL", message, flush=True)
        raise SystemExit(1)


def prime(n):
    return n >= 2 and all(n % k for k in range(2, isqrt(n) + 1))


@cache
def cycle(base, modulus):
    if gcd(base, modulus) != 1:
        raise ValueError((base, modulus))
    residues = [1]
    current = base % modulus
    while current != 1:
        residues.append(current)
        current = current * base % modulus
    return tuple(residues)


@cache
def discrete_logs(base, modulus):
    powers = cycle(base, modulus)
    return {value: (index, len(powers)) for index, value in enumerate(powers)}


def intersect(left, right):
    if left is None or right is None:
        return None
    i, m = left
    j, n = right
    g = gcd(m, n)
    if (j - i) % g:
        return None
    t = ((j - i) // g * pow(m // g, -1, n // g)) % (n // g)
    return i + m * t, m * (n // g)


def signed(base):
    return base if base % 4 == 1 else -base


def alphabet_classes(roles, moduli):
    p, t, u = roles
    orders = [(0, 1)] * 3
    for m in moduli:
        # Set q=0 in m. The root with base m or the gap with base m
        # is zero. Solve 4R=6-2E and 8B=6+2E for the other two.
        if m == p:
            e = 3
        elif m == t:
            e = -3
        else:
            e = 0
        targets = ((6 - 2 * e) * pow(4, -1, m), (6 + 2 * e) * pow(8, -1, m), e)
        for index, base in enumerate((p, t, signed(u))):
            if base % m:
                allowed = discrete_logs(base % m, m).get(targets[index] % m)
                orders[index] = intersect(orders[index], allowed)
    return tuple(orders)


@cache
def restricted_powers(base, exponent_class, modulus):
    start, stride = exponent_class
    group = cycle(base, modulus)
    step = gcd(stride, len(group))
    return frozenset(group[index] for index in range(start % step, len(group), step))


@cache
def alphabet_products(roles, m):
    values = {1}
    for base in sorted(roles, key=lambda p: -len(cycle(p % m, m))):
        group = cycle(base % m, m)
        if not set(group).issubset(values):
            values = {x * y % m for x in values for y in group}
    return frozenset(values)


def auxiliary_witness(roles, classes, m):
    p, t, u = roles
    a, b, c = classes
    odd_roots = restricted_powers(p % m, a, m)
    half_even_roots = restricted_powers(t % m, b, m)
    gaps = restricted_powers(signed(u) % m, c, m)
    alphabet_values = alphabet_products(tuple(sorted(roles)), m)
    for gap in gaps:
        delta = (gap * gap - 1) % m
        divisor = gcd(delta, m)
        reduced_mod = m // divisor
        inverse = pow(delta // divisor, -1, reduced_mod)
        for half_root in half_even_roots:
            root = (2 * half_root - gap) % m
            if root not in odd_roots:
                continue
            target = (8 * half_root - 6 - 2 * gap) % m
            if target % divisor:
                continue
            first_q = (target // divisor * inverse) % reduced_mod
            for q in range(first_q, m, reduced_mod):
                if q in alphabet_values and delta % gcd(4 * (q - 1), m) == 0:
                    return root, half_root, gap, q
    return None


def modular_exclusions():
    representative = 479
    moduli = (101, 227)
    progression_modulus = 4 * 101 * 227 * 31
    require(progression_modulus == 2842948 and gcd(representative, progression_modulus) == 1,
            "progression modulus and coprimality")
    remaining = []
    for roles in permutations((*moduli, representative)):
        classes = alphabet_classes(roles, moduli)
        if None not in classes:
            remaining.append((roles, classes))
    require(remaining == [((101, 227, 479), ((56, 113), (16, 25), (4707, 11300)))],
            ("progression role classes", remaining))
    roles, classes = remaining[0]
    r_set, b_set, e_set = [
        restricted_powers(base % 31, cls, 31)
        for base, cls in zip((roles[0], roles[1], signed(roles[2])), classes)
    ]
    triples = sorted((2 * b - e) % 31 for b in b_set for e in e_set if (2 * b - e) % 31 in r_set)
    require(r_set == {1, 2, 4, 8, 16} and b_set == {2, 10, 19}
            and e_set == {12, 21, 29} and triples == [8], "progression residues")
    require((2 * 10 - 12) % 31 == 8 and (8 * 10 - 6 - 2 * 12) % 31 == 19
            and (12 * 12 - 1) % 31 == 19 and auxiliary_witness(roles, classes, 31) is None,
            "progression contradiction modulo 31")
    fixed = (101, 193, 239)
    empty = [tuple(i for i, c in enumerate(alphabet_classes(roles, fixed)) if c is None)
             for roles in permutations(fixed)]
    require(all(index in actual for index, actual in zip((0, 0, 0, 1, 0, 1), empty)),
            ("fixed triple roles", empty))
    print("Progression modulus 2842948, gcd 1, sole residue triple (R,B,E)=(8,10,12); no witness modulo 31.", flush=True)
    print("Fixed triple (101,193,239): all six role assignments ruled out.", flush=True)


def sieve():
    primes = [p for p in range(5, 501) if prime(p)]
    aux = [16, 32, 64] + [p for p in range(3, 200) if prime(p)]
    total = alphabet_count = 0
    remaining = []
    for triple in combinations(primes, 3):
        total += 1
        alphabet_pass = False
        for roles in permutations(triple):
            classes = alphabet_classes(roles, triple)
            if None in classes:
                continue
            alphabet_pass = True
            if all(auxiliary_witness(roles, classes, m) is not None for m in aux if m not in triple):
                remaining.append(triple)
                break
        alphabet_count += alphabet_pass
    expected_by_first = {
        5: [(47,107)],
        23: [(59,479),(83,383),(83,479),(167,383),(179,479),(227,479),(347,383),(359,383),(383,479),(467,479)],
        29: [(83,479),(179,479),(227,479),(383,479),(467,479)],
        47: [(71,467),(107,479),(167,263),(167,479),(179,383),(227,263),(227,317),(227,383),(227,479),(263,383),(383,467),(383,479),(431,443),(467,479)],
        59: [(167,479),(263,383),(317,479),(383,479)],
        71: [(467,479)],
        83: [(263,383),(383,479)],
        167: [(227,479),(263,383),(347,479),(359,479),(383,479)],
        179: [(263,383),(383,479)],
        227: [(239,359),(317,479)],
        263: [(347,383),(359,383)],
        317: [(383,479)],
        347: [(383,479)],
        359: [(383,479)],
    }
    expected = [(u, v, w) for u, pairs in expected_by_first.items() for v, w in pairs]
    require((len(primes), total, alphabet_count, len(remaining)) == (93, 129766, 5753, 51),
            ("sieve counts", len(primes), total, alphabet_count, len(remaining)))
    require(remaining == expected, ("survivor table", remaining))
    pairs = sorted({triple[:2] for triple in remaining})
    require(len(pairs) == 45, ("pairs from survivor table", len(pairs)))
    print("Triples through 500: 129766 total, 5753 after alphabet tests, 51 after auxiliaries; table matches; 45 retained pairs.", flush=True)
    return pairs


@cache
def log_series(t, terms):
    power = t
    square = t * t
    lower = Fraction(0)
    for j in range(terms):
        lower += 2 * power / (2 * j + 1)
        power *= square
    return lower, lower + 2 * power / ((2 * terms + 1) * (1 - square))


@cache
def scaled_log(p, precision):
    m = p.bit_length() - 1
    shift = 1 << m
    terms = (precision + 2) // 3 + 8
    ln2_low, ln2_high = log_series(Fraction(1, 3), terms)
    low, high = log_series(Fraction(p - shift, p + shift), terms)
    scale = 1 << precision
    lower = scale * (m * ln2_low + low)
    upper = scale * (m * ln2_high + high)
    integer = lower.numerator // lower.denominator
    require(integer <= lower <= upper < integer + 2, ("log enclosure", p, precision))
    return integer


def dot(v, w):
    return sum(x * y for x, y in zip(v, w))


def cross(v, w):
    return (v[1] * w[2] - v[2] * w[1], v[2] * w[0] - v[0] * w[2], v[0] * w[1] - v[1] * w[0])


def gs_norms(rows):
    first, second, third = rows
    area = cross(first, second)
    length = dot(first, first)
    area_sq = dot(area, area)
    return (Fraction(length), Fraction(area_sq, length), Fraction(dot(area, third) ** 2, area_sq))


def gs_weight(rows, i, j):
    first = rows[0]
    length = dot(first, first)
    if j == 0:
        return Fraction(dot(rows[i], first), length)
    second = rows[1]
    area = cross(first, second)
    return Fraction(length * dot(rows[i], second) - dot(rows[i], first) * dot(first, second), dot(area, area))


def lower_norm_bound(logs):
    rows = [(1, 0, logs[0]), (0, 1, logs[1]), (0, 0, logs[2])]
    i = 1
    for _ in range(10000):
        for j in reversed(range(i)):
            shift = gs_weight(rows, i, j) + Fraction(1, 2)
            shift = shift.numerator // shift.denominator
            rows[i] = tuple(x - shift * y for x, y in zip(rows[i], rows[j]))
        norms = gs_norms(rows)
        adjacent = gs_weight(rows, i, i - 1)
        if norms[i] < (Fraction(3, 4) - adjacent ** 2) * norms[i - 1]:
            rows[i], rows[i - 1] = rows[i - 1], rows[i]
            i = max(i - 1, 1)
        else:
            i += 1
            if i == 3:
                require(abs(dot(cross(rows[0], rows[1]), rows[2])) == logs[2], "lattice determinant")
                return min(norms)
    require(False, ("lattice pass cap", logs))


@cache
def gap_bound(pair):
    u, v = pair
    k = (1 << 38) * u.bit_length() * v.bit_length()
    bound = 32 * k * k.bit_length()
    for _ in range(3):
        height = 16 * bound ** 2
        precision = 4 * height.bit_length() + 32
        logs = [scaled_log(p, precision) for p in (2, u, v)]
        require(logs[2] > 0 and lower_norm_bound(logs) >= 100 * height ** 2,
                ("squared lattice lower bound", pair, precision))
        bound = precision
    return bound


def powers(base, multiplier, cutoff):
    n = base * multiplier
    values = []
    while n < cutoff:
        values.append(n)
        n *= base
    return values


def quotient_count(pair, cutoff):
    u, v = pair
    count = 0

    def test(numerator, delta, roles):
        nonlocal count
        count += 1
        q, remainder = divmod(numerator, delta)
        if remainder == 0 and q >= 5 * u * v and q % (u * v) == 0 and delta % (4 * (q - 1)) == 0:
            require(False, ("passing quotient", pair, roles, q, delta))

    for w, z in (pair, pair[::-1]):
        odd_roots = powers(w, 1, cutoff ** 4)
        even_roots = powers(z, 2, cutoff ** 4)
        for odd in odd_roots:
            left = bisect_right(even_roots, 2 * odd // 3)
            right = bisect_left(even_roots, (3 * odd + 1) // 2)
            for even in even_roots[left:right]:
                gap = abs(even - odd)
                if 1 < gap < cutoff:
                    test(2 * (odd + even) - 6, gap * gap - 1, (w, z, "roots"))
        for multiplier in (1, 2):
            root_list = powers(w, multiplier, cutoff ** 4)
            for gap in powers(z, 1, cutoff):
                signed_gap = gap if gap % 4 == 1 else -gap
                left = bisect_right(root_list, 2 * gap)
                right = bisect_left(root_list, gap ** 4)
                delta = gap * gap - 1
                offset = 2 * signed_gap if multiplier == 1 else -2 * signed_gap
                for root in root_list[left:right]:
                    test(4 * root - 6 + offset, delta, (w, z, multiplier))
    return count


def pair_checks(pairs, tag):
    count = 0
    for pair in pairs:
        bound = gap_bound(pair)
        require(bound == 104, ("log cutoff", pair, bound))
        count += quotient_count(pair, 1 << ((3 * bound + 1) // 2))
    if tag == "Through 97":
        require(len(pairs) == 253 and count == 1622621, ("small pair totals", len(pairs), count))
    print(f"{tag}: {len(pairs)} pairs, three lattice passes each, log d < 104, {count} quotients, zero passing.", flush=True)


def main():
    from verify_symbolic import main as symbolic_checks

    modular_exclusions()
    small_pairs = list(combinations([p for p in range(5, 98) if prime(p)], 2))
    pair_checks(small_pairs, "Through 97")
    pairs = sieve()
    pair_checks(pairs, "Through 500 survivors")
    symbolic_checks()
    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    main()

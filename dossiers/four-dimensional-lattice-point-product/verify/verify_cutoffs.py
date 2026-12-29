from fractions import Fraction
from itertools import combinations_with_replacement, permutations, product
from math import ceil, gcd, lcm


def require(condition, message):
    if not condition:
        print(message)
        raise SystemExit(1)


def distance(value):
    remainder = value % 1
    return min(remainder, 1 - remainder)


def threshold(first, second, third, fourth):
    moduli = (second, third, fourth)
    upper = tuple(ceil(Fraction(2 * (first - 1) * q, 2 * (first - 1) - q))
                  for q in moduli)
    base = second * third * fourth
    excess = 0
    bounds = []
    for j in range(1, (second + 1) // 2 + 1):
        layer = 1
        for q, cap in zip(moduli, upper):
            layer *= q if 2 * (j - 1) >= q else cap
        excess += layer - base
        bounds.append(second + 1 - j + excess)
    return max(bounds)


def rounding(first, second, third, fourth, t1, t2):
    require(third % fourth != 0 and t2 % third == 0 and
            (t1 == t2 <= second or (t2 == second and t1 <= first and t1 % t2 == 0)),
            f"Invalid rounding witness moduli: {(first, second, third, fourth, t1, t2)}")
    denominators = [2 * fourth // gcd(2 * fourth, t) for t in (t1, t2, third)]
    weights = [Fraction(1, q - 1) for q in (first, second, third)]
    candidates = (
        sum((distance(Fraction(a, d)) * w for a, d, w in zip(nums, denominators, weights)),
            Fraction(0))
        for nums in product(*(range(d) for d in denominators))
        if any(2 * a % d for a, d in zip(nums, denominators))
    )
    return fourth * sum(weights, Fraction(0)), 2 * fourth * max(candidates)


def check_cutoffs():
    expected_thresholds = (107, 135, 152, 180, 197, 225, 242, 270)
    expected_caps = (106, 134, 151, 179, 23, 24, 18, 15)
    witnesses = {8: (24, 24, 8), 9: (25, 4, 4), 10: (19, 4, 4), 11: (16, 4, 4)}
    require(lcm(6, 4) == 12, "Incorrect divisibility cutoff")
    count = 0
    for second, expected, expected_cap in zip(range(4, 12), expected_thresholds, expected_caps):
        # All ceilings stabilize by this point. Its threshold gives a finite search limit.
        stability = 1 + second * (second + 1) // 2
        end = max(stability, threshold(stability, second, 4, 3))
        first = next(b for b in range(second, end + 1) if b >= threshold(b, second, 4, 3))
        require(first == expected, f"q2={second}: first threshold {first}, expected {expected}")
        cap = first - 1
        if second in witnesses:
            b, t1, t2 = witnesses[second]
            rw, twice_ru = rounding(b, second, 4, 3, t1, t2)
            require(rw <= Fraction(5, 3) and twice_ru <= 1,
                    f"Rounding failed for q2={second}: {(rw, twice_ru)}")
            print(f"q2={second}, q1={b}, witnesses={t1,t2}, rW={rw}, 2rU={twice_ru}")
            cap = min(cap, b - 1)
        require(cap == expected_cap, f"q2={second}: cap {cap}, expected {expected_cap}")
        count += cap - second + 1
    require(count == 598, f"Modulus pair count {count}")
    print(f"First thresholds={expected_thresholds}, caps={expected_caps}, pairs={count}")
    extra = [
        ((12, 12, 4, 3, 12, 12), (1 + Fraction(6, 11), Fraction(2, 3))),
        ((15, 15, 5, 3, 15, 15), (Fraction(3, 4) + Fraction(6, 14), Fraction(6, 14) + Fraction(2, 4))),
        ((24, 8, 4, 3, 24, 8), (1 + Fraction(3, 7) + Fraction(3, 23), Fraction(2, 3) + Fraction(2, 7))),
        ((30, 10, 5, 3, 30, 10), (Fraction(3, 4) + Fraction(3, 9) + Fraction(3, 29), Fraction(3, 4) + Fraction(2, 9))),
    ]
    for args, expected in extra:
        actual = rounding(*args)
        require(actual == expected and actual[0] <= Fraction(5, 3) and actual[1] <= 1,
                f"Supplementary rounding {args}: {actual} vs {expected}")
    print("All four supplementary residue-rounding maxima agree")


def centered(n, order):
    return min(n % order, -n % order)


def canonical(vector, order):
    # The absolute values quotient out signs, and sorting removes the first-three permutations.
    images = []
    for unit in range(1, order):
        if gcd(unit, order) == 1:
            coords = [centered(unit * x, order) for x in vector]
            images.append(tuple(sorted(coords[:3]) + coords[3:]))
    return min(images)


def check_normalization():
    found = {}
    candidates = 0
    for order in range(2, 25):
        for numerators in combinations_with_replacement(range(order // 2 + 1), 4):
            if gcd(order, *numerators) != 1:
                continue
            candidates += 1
            if all(sum(centered(k * x, order) for x in numerators) > order
                   for k in range(1, order)):
                found.setdefault(order, []).append(numerators)
    expected = {
        2: [(0, 1, 1, 1), (1, 1, 1, 1)],
        3: [(1, 1, 1, 1)],
        4: [(1, 1, 1, 2)],
        5: [(1, 1, 2, 2)],
    }
    require(found == expected, f"Order filter: {found}")
    expected_orbits = {
        2: {(1, 1, 1, 0), (0, 1, 1, 1), (1, 1, 1, 1)},
        3: {(1, 1, 1, 1)},
        4: {(1, 1, 2, 1), (1, 1, 1, 2)},
        5: {(1, 1, 2, 2)},
    }
    orbits = {
        order: {canonical(p, order) for vector in vectors for p in permutations(vector)}
        for order, vectors in found.items()
    }
    require(orbits == expected_orbits, f"First tuple orbits: {orbits}")
    print(f"Orders 2..24: {candidates} candidate vectors, survivors={found}")
    print(f"First tuple: orbit counts by indices 1..5 = {(1, *(len(orbits[n]) for n in range(2, 6)))}")
    for a, b in combinations_with_replacement(((0, 1, 1, 1), (1, 1, 1, 1)), 2):
        for x in set(permutations(a)):
            for y in set(permutations(b)):
                if x != y:
                    require(sum((i + j) % 2 for i, j in zip(x, y)) <= 2,
                            f"Incompatible order-two generators: {x}, {y}")


def check_examples():
    alpha = (Fraction(0), Fraction(1, 4), Fraction(1, 2))
    distances = []
    for j in range(1, 4):
        point = tuple(j * x for x in alpha)
        d = min(sum((distance(x - shift) for x in point), Fraction(0))
                for shift in (Fraction(0), Fraction(1, 2)))
        require(d > 1 - Fraction(j, 3), f"Width example point at height {j}: {d}")
        distances.append(d)
    require(distances == [Fraction(3, 4), Fraction(1, 2), Fraction(3, 4)],
            f"Width example distances: {distances}")
    cap = [Fraction(3, 8), Fraction(3, 4), Fraction(1)]
    other = [Fraction(3, 7), Fraction(3, 5), Fraction(1)]
    for weights in (cap, other):
        total = sum(weights, Fraction(0))
        require(total <= Fraction(8, 3), f"Index-two width condition: {total}")
        for included in product((False, True), repeat=3):
            first = sum((w / 3 for w, take in zip(weights, included) if take), Fraction(0))
            require(min(first, total / 2 - first) <= Fraction(1, 2),
                    f"Index-two residue {included}: {weights}")
    print("Index-two exact distances=3/4,1/2,3/4 and both eight-residue bounds hold")
    # The segment has a coordinate equal to 1 at its endpoint, forcing integer parameter.
    d = (0, 1, 1, 6)
    wall = (0, -1, -1, 0)
    midpoint = tuple(Fraction(x + y, 2) for x, y in zip(d, wall))
    avoids = not all(x % 4 == 0 for x in d) and not all(x % 3 == 0 for x in d)
    require(avoids and sum(map(abs, wall)) <= 3 and midpoint == (0, 0, 0, 3),
            f"Strengthened pruning example failed: midpoint={midpoint}")
    print("Strengthened pruning witness: forbidden midpoint (0,0,0,3)")


if __name__ == "__main__":
    check_cutoffs()
    check_normalization()
    check_examples()
    print("ALL CHECKS PASSED")

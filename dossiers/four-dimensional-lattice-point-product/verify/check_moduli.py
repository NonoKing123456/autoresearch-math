from fractions import Fraction
from itertools import combinations_with_replacement, product
from math import gcd, lcm, prod


def check(condition, detail):
    if not condition:
        print("FAIL", detail)
        raise SystemExit(1)


def first_fibre_threshold(a, s, r):
    # Bound each layer separately and account for the start of the deficit.
    baseline = a * s * r
    for b in range(a, 1 + a * (a + 1) // 2 + 10 * baseline):
        ceilings = {}
        for q in {a, s, r}:
            n, d = 2 * (b - 1) * q, 2 * (b - 1) - q
            ceilings[q] = -(-n // d)
        excess = 0
        layer_thresholds = []
        for j in range(1, (a + 1) // 2 + 1):
            excess += prod(
                ceilings[q] if 2 * (j - 1) < q else q
                for q in (a, s, r)
            ) - baseline
            layer_thresholds.append(a + 1 - j + excess)
        if b >= max(layer_thresholds):
            return b
    raise RuntimeError("No threshold found")


def distance(x):
    residue = x % 1
    return min(residue, 1 - residue)


def rounding(r, s, b, a, t1, t2):
    check(s < 2*r and r < s, (r, s))
    check(t2 % s == 0 and (
        t1 == t2 <= a or t2 == a and t1 % t2 == 0 and t1 <= b
    ), (r, s, b, a, t1, t2))
    weights = tuple(Fraction(r, q - 1) for q in (b, a, s))
    width_weight = sum(weights, Fraction(0))
    orbits = []
    for t in (t1, t2, s):
        orbit = sorted({Fraction(t * j, 2*r) % 1 for j in range(2*r)})
        orbits.append(orbit)
    rounding_weight = 2 * max(
        sum((w * distance(x) for w, x in zip(weights, xs)), Fraction(0))
        for xs in product(*orbits) if any((2*x) % 1 for x in xs)
    )
    check(width_weight <= Fraction(5, 3) and rounding_weight <= 1,
          (r, s, b, a, t1, t2, width_weight, rounding_weight))
    return str(width_weight), str(rounding_weight)


def verify_moduli():
    r, s = 3, 4
    expected_thresholds = [107, 135, 152, 180, 197, 225, 242, 270]
    expected_caps = [106, 134, 151, 179, 23, 24, 18, 15]
    overrides = {8: (24, 24, 8), 9: (25, 4, 4), 10: (19, 4, 4),
                 11: (16, 4, 4)}
    total = 0
    for a, threshold, cap in zip(range(s, lcm(2*r, s)),
                                 expected_thresholds, expected_caps):
        first = first_fibre_threshold(a, s, r)
        check(first == threshold, (a, first, threshold))
        actual_cap = first - 1
        if a in overrides:
            b, t1, t2 = overrides[a]
            rw, ru = rounding(r, s, b, a, t1, t2)
            actual_cap = min(actual_cap, b - 1)
            print(f"rounding witness q2={a} q1={b} rW={rw} 2rU={ru}")
        check(actual_cap == cap, (a, actual_cap, cap))
        total += cap - a + 1
    check(total == 598, total)
    print(f"cutoffs: first thresholds {expected_thresholds}; caps {expected_caps}; pairs {total}")
    for s, b, a, t1, t2 in [(4, 12, 12, 12, 12), (5, 15, 15, 15, 15),
                             (5, 30, 10, 30, 10)]:
        rw, ru = rounding(3, s, b, a, t1, t2)
        print(f"additional rounding witness s={s} q2={a} q1={b} rW={rw} 2rU={ru}")


def verify_quotients():
    wanted = {2: [(0, 1, 1, 1), (1, 1, 1, 1)], 3: [(1, 1, 1, 1)],
              4: [(1, 1, 1, 2)], 5: [(1, 1, 2, 2)]}
    actual = {}
    for n in range(2, 25):
        vectors = []
        for a in combinations_with_replacement(range(n // 2 + 1), 4):
            if gcd(n, *a) != 1:
                continue
            if all(sum(abs((j * x + n // 2) % n - n // 2) for x in a) > n
                   for j in range(1, n)):
                vectors.append(a)
        if vectors:
            actual[n] = vectors
    check(actual == wanted, actual)
    print(f"centred numerator vectors, orders 2..24: {actual}")

    # Enumerate all subgroup extensions in common denominator 60.
    scale = lcm(*actual)
    allowed = {(0,)*4}
    for den, rows in actual.items():
        for v in product(range(den), repeat=4):
            if tuple(sorted(min(x, den-x) for x in v)) in rows:
                allowed.add(tuple(x * (scale // den) for x in v))
    groups = {frozenset({(0,)*4})}
    todo = list(groups)
    while todo:
        group = todo.pop()
        for v in allowed - group:
            order = lcm(*(scale // gcd(scale, x) for x in v))
            extension = frozenset(tuple((x + k*y) % scale for x, y in zip(g, v))
                                  for g in group for k in range(order))
            if extension <= allowed and extension not in groups:
                groups.add(extension)
                todo.append(extension)
    counts = {n: sum(len(g) == n for g in groups) for n in range(1, 6)}
    check(sum(counts.values()) == len(groups), counts)
    for group in groups:
        check(any(lcm(*(scale // gcd(scale, x) for x in v)) == len(group)
                  for v in group), group)
    print(f"all allowed quotient subgroups are cyclic; counts by index {counts}")


def verify_example():
    alpha = (Fraction(0), Fraction(1, 4), Fraction(1, 2))
    errors = []
    for j in (1, 2, 3):
        errors.append(min(sum((distance(j*x - coset) for x in alpha), Fraction(0))
                          for coset in (Fraction(0), Fraction(1, 2))))
    check(errors == [Fraction(3, 4), Fraction(1, 2), Fraction(3, 4)]
          and all(e > 1-Fraction(j, 3) for j, e in enumerate(errors, 1)), errors)
    print("index-two example distances: 3/4, 1/2, 3/4")


if __name__ == "__main__":
    verify_moduli()
    verify_quotients()
    verify_example()
    print("ALL CHECKS PASSED")


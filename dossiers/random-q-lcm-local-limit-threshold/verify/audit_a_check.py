"""Independent finite audits of the q-LCM local limit proof (standard library)."""

from collections import Counter
from fractions import Fraction
from itertools import combinations
from math import gcd, prod


def conjugate_pair_law(n, a, b):
    # Positive root angles strictly below 1/2 represent conjugate pairs.
    # Omitting 1/2 implements the floor even when the root -1 is missing.
    roots = [{Fraction(j, k) for j in range(1, (k + 1) // 2)}
             for k in range(3, n + 1)]
    universe = set.union(*roots)
    bits = {angle: 1 << i for i, angle in enumerate(sorted(universe))}
    states = {0: 1}
    for angles in roots:
        new_roots = sum(bits[angle] for angle in angles)
        following = Counter()
        for covered, mass in states.items():
            following[covered] += a * mass
            following[covered | new_roots] += (b - a) * mass
        states = following
    law = Counter()
    for covered, mass in states.items():
        law[len(universe) - covered.bit_count()] += mass
    return law


def numerator_law(blocks):
    masses = {0: 1}
    for block in blocks:
        updated = Counter()
        for old, mass in masses.items():
            for value, count in block:
                updated[old + value] += mass * count
        masses = updated
    return masses


def parity_by_inclusion_exclusion(n, weights, delta):
    # E[(-1)^Y] by expanding products of (1-2 I_d) for odd weights.
    union_coeffs = {0: 1}
    for d, w in weights.items():
        if w % 2:
            multiples = sum(1 << k for k in range(d, n + 1, d))
            new_coeffs = Counter(union_coeffs)
            for needed, coeff in union_coeffs.items():
                new_coeffs[needed | multiples] -= 2 * coeff
            union_coeffs = new_coeffs
    return sum(c * delta**mask.bit_count() for mask, c in union_coeffs.items())


def check_laws():
    cases = 0
    for n in range(8, 21):
        weights = {d: sum(gcd(i, d) == 1 for i in range(1, d)) // 2
                   for d in range(3, n + 1)}
        upper = range(n // 2 + 1, n + 1)
        partners = {2 * d: d for d in range(n // 3 + 1, n // 2 + 1)}
        for a, b in [(0, 1), (1, 257), (2, 9), (49, 100), (1, 2), (6, 7), (1, 1)]:
            delta = Fraction(a, b)
            full = conjugate_pair_law(n, a, b)
            top = numerator_law([[(0, b - a), (weights[k], a)] for k in upper])
            blocks = []
            for k in upper:
                if k in partners:
                    blocks.append([(0, b * (b - a)), (weights[k], a * (b - a)),
                                   (weights[k] + weights[partners[k]], a * a)])
                else:
                    blocks.append([(0, b - a), (weights[k], a)])
            pair = numerator_law(blocks)
            full_total, pair_total, top_total = (b**(n - 2),
                                                 b**(len(upper) + len(partners)),
                                                 b**len(upper))
            assert (sum(full.values()), sum(pair.values()), sum(top.values())) == (
                full_total, pair_total, top_total)
            assert Fraction(full[0], full_total) == (1 - delta)**len(upper)
            assert Fraction(sum((-1)**j * v for j, v in full.items()), full_total
                            ) == parity_by_inclusion_exclusion(n, weights, delta)
            assert Fraction(sum((-1)**j * v for j, v in top.items()), top_total
                            ) == (1 - 2 * delta)**sum(weights[k] % 2 for k in upper)
            # Total variation controls the error at every atom simultaneously.
            support = full.keys() | pair.keys() | top.keys()
            full_pair = sum(abs(full[j] * pair_total - pair[j] * full_total)
                            for j in support)
            pair_top = sum(abs(pair[j] * top_total - top[j] * pair_total)
                           for j in support)
            assert Fraction(full_pair, 2 * full_total * pair_total) <= sum(
                delta**(n // d) for d in range(3, n // 3 + 1))
            assert Fraction(pair_top, 2 * pair_total * top_total) <= (
                1 - (1 - delta**2)**len(partners))
            cases += 1
    print(f"Exact local laws, zero atom, parity, and correction bounds: {cases} cases")


def prime(k):
    return k >= 2 and all(k % i for i in range(2, int(k**0.5) + 1))


def check_all_off_arc_frequencies(cutoff):
    # Work with integer endpoints after clearing n, so tiny arc radii stay exact.
    n = cutoff**20
    primes = [r for r in range(3, cutoff + 1, 4) if prime(r)]
    triples = list(combinations(primes, 3))
    orders = {rs: prod(r - 1 for r in rs) for rs in triples}
    radii = {rs: Fraction(prod(rs), 64 * n * order) for rs, order in orders.items()}
    max_order = max(orders.values())
    assert max(radii.values()) < Fraction(1, 16 * n)
    assert 2 * max(radii.values()) < Fraction(1, max_order**2)
    # These two inequalities cover the continuum: failure intervals with
    # distinct reduced centers are disjoint, and centers at eighths stay in U.
    denoms = {d for order in orders.values() for d in range(1, order + 1)
              if order % d == 0}
    lower = sum(1 / Fraction(prod(rs)) for rs in triples)
    total = lower
    for d in denoms:
        if 8 % d == 0:
            continue
        ell = next(p for p in range(3, d + 1, 2) if d % p == 0 and prime(p))
        avoiding = [rs for rs in triples if all(r % ell != 1 for r in rs)]
        assert all(orders[rs] % d != 0 for rs in avoiding)
        guaranteed = sum(1 / Fraction(prod(rs)) for rs in triples if orders[rs] % d)
        assert guaranteed >= sum(1 / Fraction(prod(rs)) for rs in avoiding) > 0
        lower = min(guaranteed, lower)
    assert lower > 0
    print(f"Every off-arc frequency at n={cutoff}^20: {len(denoms)} denominators, "
          f"admissible reciprocal weight at least {float(lower / total):.4f} of total")


if __name__ == "__main__":
    check_laws()
    for bound in (43, 67, 83):
        check_all_off_arc_frequencies(bound)

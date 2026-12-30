"""Independent exact checks. Run with python verify/audit_a_check.py."""

from collections import Counter
from fractions import Fraction
from itertools import combinations_with_replacement, permutations
from math import comb, factorial


def ladder(n):
    """Closed neighborhoods, with row-major vertex numbering."""
    cells = [(r, c) for r in range(2) for c in range(n)]
    return [sum(1 << j for j, (s, d) in enumerate(cells)
                if abs(r - s) + abs(c - d) <= 1) for r, c in cells]


def count_orders(chosen, closed):
    """Count linear extensions for each possible order of the accepted sites."""
    full_size = len(closed)
    all_orders = factorial(full_size)
    result = 0
    for spine in permutations(chosen):
        # The accepted vertices form a chain in this order. Each rejected
        # vertex is a leaf below its earliest neighbor on the chain. For a
        # uniform order to obey this rooted tree, its root must be earliest
        # in its subtree, independently within the child subtrees thereafter.
        covered = 0
        divisor = 1
        for root in spine:
            divisor *= full_size - covered.bit_count()
            covered |= closed[root]
        quotient, remainder = divmod(all_orders, divisor)
        assert remainder == 0
        result += quotient
    return result


def check_ladder(n):
    closed = ladder(n)
    full = (1 << (2 * n)) - 1
    law = {}
    for mask in range(1, full + 1):
        chosen = [v for v in range(2 * n) if mask & (1 << v)]
        if any((closed[v] & mask) != (1 << v) for v in chosen):
            continue
        covered = 0
        for v in chosen:
            covered |= closed[v]
        if covered == full:
            law[mask] = count_orders(chosen, closed)

    if n <= 4:
        direct = Counter()
        for order in permutations(range(2 * n)):
            accepted = 0
            for v in order:
                if not (closed[v] & accepted):
                    accepted |= 1 << v
            direct[accepted] += 1
        assert direct == law, n

    assert sum(law.values()) == factorial(2 * n), n
    sizes = Counter(mask.bit_count() for mask in law)
    support = range(n // 2 + 1, n + 1)
    assert sizes == {k: 2 * comb(k - 1, n - k) for k in support}, n
    totals = Counter()
    for mask, orders in law.items():
        totals[mask.bit_count()] += orders
    for k in range(support.start, n):
        assert 9 * totals[k + 1] * sizes[k] >= 16 * totals[k] * sizes[k + 1], (n, k)
    return len(law)


def integrate_cubic(func, knots):
    # Simpson's rule is exact on each polynomial piece, including cubics.
    knots = sorted({Fraction(0), Fraction(1), *knots})
    return sum((b - a) * (func(a) + 4 * func((a + b) / 2) + func(b)) / 6
               for a, b in zip(knots, knots[1:]))


def check_endpoints():
    grid = [Fraction(i, 6) for i in range(7)]
    checks = 0
    # A singleton has y=0 and r=1 or r=x. All longer runs use r=max(x,z).
    cases = [(grid[0], lambda x: 1, ()), (grid[0], lambda x: x, ())]
    for y, z in combinations_with_replacement(grid, 2):
        cases.append((y, lambda x, z=z: max(x, z), (z,)))
    for y, r, breaks in cases:
        denominator = integrate_cubic(lambda x: r(x) * x * max(x, y), (y, *breaks))
        assert denominator > 0
        for t, s in combinations_with_replacement(grid, 2):
            numerator = integrate_cubic(lambda x: r(x) * max(x, y, t) * max(x, s),
                                        (y, t, s, *breaks))
            bound = 4 * integrate_cubic(lambda x: x * max(x, t) * max(x, s), (t, s))
            assert bound == 1 + (s**4 + 2 * s * t**3) / 3
            assert numerator >= denominator * bound, (y, breaks, t, s)
            checks += 1
    return checks


if __name__ == "__main__":
    sets = sum(check_ladder(n) for n in range(1, 9))
    print(f"Counted processing orders for {sets} maximal sets on ladders n=1..8.")
    print("All size ratios and counts passed. Full permutation counts agree through n=4.")
    print(f"Passed {check_endpoints()} exact endpoint inequalities, including ties and extremes.")

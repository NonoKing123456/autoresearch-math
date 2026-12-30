"""Verify the marked exponential and ordered longest-factor selection exactly.

Run python verify/check_transfer.py. We use counts (probabilities times
2**length) and rational arithmetic, so multiplication still gives union
weights at the sum of the lengths.
"""
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations
from math import factorial


def bridge_tables(limit):
    """Direct step enumeration, keeping all signed excursion pairs."""
    balanced, constrained = Counter(), Counter()
    for n in range(4, limit + 1, 4):
        for up in combinations(range(n), n // 2):
            steps = [-1] * n
            for i in up:
                steps[i] = 1
            height = area = last_time = last_area = 0
            nonnegative = True
            excursions = []
            for time, step in enumerate(steps, 1):
                height += step
                area += height
                nonnegative &= area >= 0
                if height == 0:
                    excursions.append((time - last_time, area - last_area))
                    last_time, last_area = time, area
            if area == 0:
                key = tuple(sorted(excursions))
                balanced[key] += 1
                if nonnegative:
                    constrained[key] += 1
    return balanced, constrained


def length(key):
    return sum(t for t, _ in key)


def main():
    limit = 20
    balanced, constrained = bridge_tables(limit)
    factors = defaultdict(list)
    for key, count in balanced.items():
        factors[length(key)].append((key, Fraction(count, len(key))))
    expansion = Counter()
    tie_seen = False
    for p in range(1, limit // 4 + 1):
        direct, selected = Counter(), Counter()

        def lists(remaining, slots):
            if slots == 0:
                yield (), (), Fraction(1)
                return
            for m in range(4, remaining - 4 * (slots - 1) + 1, 4):
                for lengths, rest, weight in lists(remaining - m, slots - 1):
                    for key, w in factors[m]:
                        yield (m,) + lengths, key + rest, w * weight

        for lengths, union, weight in lists(limit, p):
            direct[tuple(sorted(union))] += weight
            tie_seen |= lengths.count(max(lengths)) > 1

        for others, rest, weight in lists(limit - 4, p - 1):
            s = sum(others)
            for n in range(s + 4, limit + 1, 4):
                m = n - s
                for pos in range(p):
                    if any(t >= m for t in others[:pos]) or any(t > m for t in others[pos:]):
                        continue
                    assert m * p >= n
                    for key, w in factors[m]:
                        selected[tuple(sorted(rest + key))] += weight * w
        assert direct == selected, p
        for key, weight in selected.items():
            expansion[key] += weight / factorial(p)
        print(f"p={p}: {len(direct)} multiset coefficients agree")
    assert tie_seen
    assert expansion == constrained
    print(f"Exponential agrees for {len(expansion)} nonempty multisets through {limit}.")


if __name__ == "__main__":
    main()

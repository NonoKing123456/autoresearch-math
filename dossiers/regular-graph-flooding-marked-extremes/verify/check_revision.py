"""Finite enumeration for Lemmas 3 and 5, using only the standard library."""

from collections import Counter
from fractions import Fraction
from itertools import combinations, combinations_with_replacement, permutations
from math import comb, prod


def depth_step(degree, depths, discovery):
    """Clear denominators and compare Laurent polynomial coefficients.

    An entry at depth h represents z**h. The variance uses conjugation
    z**h -> z**(-h) for |z|=1. Count all choices, retaining multiplicities.
    """
    size = len(depths)
    removed = 1 if discovery else 2
    children = degree - 1 if discovery else 0
    after = size - removed + children
    if after <= 0:
        return
    choices = comb(size, removed)
    mean = Counter()
    variance = Counter()

    def square(poly):
        coeff = Counter()
        for i, a in poly.items():
            for j, b in poly.items():
                coeff[i - j] += a * b
        return coeff

    # Numerator for g times the original average, denominator size * after.
    expected = Counter()
    for h in depths:
        expected[h] += size - removed
        expected[h + 1] += children
    for indices in combinations(range(size), removed):
        out = [h for i, h in enumerate(depths) if i not in indices]
        out.extend([depths[indices[0]] + 1] * children)
        assert len(out) == after
        realized = Counter()
        for h in out:
            realized[h] += size
        mean.update(realized)
        realized.subtract(expected)
        variance.update(square(realized))
    assert +mean == +Counter({i: a * choices for i, a in expected.items()})

    # Independent prediction from the variance of sampling without replacement.
    base = Counter({0: size**2})
    base.subtract(square(Counter(depths)))
    if discovery:
        factor = square({1: children, 0: -1})
        scale = choices
    else:
        factor = {0: 1}
        scale = Fraction(choices * 2 * (size - 2), size - 1)
    for i, a in base.items():
        for j, b in factor.items():
            variance[i + j] -= a * b * scale
    assert not any(variance.values())


def matchings(stubs):
    if not stubs:
        yield ()
        return
    for j in range(1, len(stubs)):
        for remainder in matchings(stubs[1:j] + stubs[j+1:]):
            yield ((stubs[0], stubs[j]),) + remainder


def check_patterns(n, d):
    """Compare exact factorial moments via matchings and prescribed pairs."""
    stubs = tuple(range(n*d))
    pairs = [list(combinations(range(i*d, (i+1)*d), 2)) for i in range(n)]
    patterns = [(edge,) for group in pairs for edge in group]
    for left, right in combinations(pairs, 2):
        for a in left:
            for b in right:
                patterns.extend(tuple(zip(a, order)) for order in permutations(b))
    assert len(patterns) == n*comb(d, 2) + 2*comb(n, 2)*comb(d, 2)**2
    histogram = Counter()
    for matching in matchings(stubs):
        counts = Counter((i//d, j//d) for i, j in matching)
        bad = sum(c if i == j else comb(c, 2) for (i, j), c in counts.items())
        histogram[bad] += 1
    total = sum(histogram.values())
    assert total == prod(range(n*d-1, 0, -2))
    overlaps = shared = 0
    for p in (1, 2, 3):
        predicted = 0
        for group in combinations(patterns, p):
            union = set().union(*group)
            ends = {x for edge in union for x in edge}
            e = len(union)
            if len(ends) != 2*e:
                continue
            v = len({x//d for x in ends})
            if v < sum(map(len, group)):
                assert e >= v + 1
                overlaps += 1
                shared += e < sum(map(len, group))
            else:
                assert e == v
            predicted += prod(range(n*d-2*e-1, 0, -2))
        # Both sides count unordered subsets, the factorial moment divided by p!.
        assert predicted == sum(c * comb(bad, p) for bad, c in histogram.items())
    assert 0 < shared <= overlaps
    print(f"n={n}, d={d}: {total} matchings, {overlaps} overlaps, {shared} sharing edges")


if __name__ == "__main__":
    checked = 0
    for d in (3, 4, 7):
        for size in range(1, 8):
            for depths in combinations_with_replacement(range(4), size):
                depth_step(d, depths, True)
                depth_step(d, depths, False)
                checked += 1
    print(f"Exact mean and variance identities passed for {checked} depth multisets.")
    for case in ((4, 3), (3, 4)):
        check_patterns(*case)

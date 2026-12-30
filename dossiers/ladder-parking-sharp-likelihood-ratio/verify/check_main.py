"""Exact sanity checks for PROOF_NOTE.md. Run with python verify/check_main.py."""

from collections import Counter
from fractions import Fraction as Q
from functools import cache
from itertools import product
from math import comb


@cache
def run(n, left, right):
    """Run integral. A flag -1 removes that endpoint's triple maximum."""
    if n == 0:
        return Q(1)
    degree = n + max(left, 0) + max(right, 0)
    # A singleton has just one maximum even if both flags remove it.
    degree -= min(n, (left == -1) + (right == -1))
    # Condition on the location of the largest variable u. Rescaling
    # the others to [0,1] contributes u**(n-1+degree). The maxima at
    # adjacent sites are now 1, so both new inner flags are -1.
    return sum(run(i, left, -1) * run(n - i - 1, -1, right)
               for i in range(n)) / (n + degree)


def ladder_law(n):
    """Independent check by branching on the first available graph vertex."""
    closed = []
    for v in range(2 * n):
        neighbors = (1 << v) | (1 << (v ^ 1))
        if v >= 2:
            neighbors |= 1 << (v - 2)
        if v + 2 < 2 * n:
            neighbors |= 1 << (v + 2)
        closed.append(neighbors)

    @cache
    def law(mask):
        if not mask:
            return {0: Q(1)}
        result = Counter()
        for v, deleted in enumerate(closed):
            if mask & (1 << v):
                for chosen, mass in law(mask & ~deleted).items():
                    result[chosen | (1 << v)] += mass / mask.bit_count()
        return result

    return law((1 << (2 * n)) - 1)


def check_sets(n):
    law = ladder_law(n)
    counts = Counter()
    for chosen, mass in law.items():
        vertices = [v for v in range(2 * n) if chosen & (1 << v)]
        counts[len(vertices)] += 1
        assert vertices[0] // 2 == 0 and vertices[-1] // 2 == n - 1
        lengths = [1]
        for u, v in zip(vertices, vertices[1:]):
            assert (u ^ v) & 1
            gap = v // 2 - u // 2
            assert gap in (1, 2)
            if gap == 2:
                lengths.append(1)
            else:
                lengths[-1] += 1
        weight = Q(1)
        for i, size in enumerate(lengths):
            weight *= run(size, int(i > 0), int(i + 1 < len(lengths)))
        assert mass == weight, (n, vertices, mass, weight)
    assert counts == {k: 2 * comb(k - 1, n - k)
                      for k in range(n // 2 + 1, n + 1)}
    return len(law)


@cache
def total(k, blocks, left):
    """Sum over compositions of k into blocks runs, with fixed initial row."""
    if blocks == 1:
        return run(k, left, 0)
    return sum(run(j, left, 1) * total(k - j, blocks - 1, 1)
               for j in range(1, k - blocks + 2))


def main():
    assert run(1, 1, 1) == Q(1, 4) and run(2, 1, 1) == Q(1, 6)
    sets = sum(check_sets(n) for n in range(1, 10))
    print(f"Matched {sets} individual set probabilities for n = 1..9.")
    limit = 100
    for a, b in product((0, 1), repeat=2):
        for i in range(1, limit):
            assert 3 * run(i + 1, a, b) >= 2 * run(i, a, b)
            for j in range(1, limit - i + 1):
                assert 3 * run(i + j, a, b) >= 8 * run(i, a, 1) * run(j, 1, b)
    print(f"All local bounds passed through resulting length {limit}.")
    ratios = []
    for n in range(1, limit + 1):
        mass = Q(0)
        prev = None
        for k in range(n // 2 + 1, n + 1):
            weight = total(k, n - k + 1, 0)
            mass += 2 * weight
            avg = weight / comb(k - 1, n - k)
            if prev is not None:
                assert 9 * avg >= 16 * prev, (n, k)
                ratios.append((avg / prev, n, k - 1))
            prev = avg
        assert mass == 1, (n, mass)
    ratio, n, k = min(ratios)
    print(f"{len(ratios)} comparisons and all normalizations passed through n = {limit}.")
    print(f"Smallest ratio {float(ratio):.10f} at n = {n}, k = {k}.")


if __name__ == "__main__":
    main()

"""Cold audit. Run with plain Python from any directory."""

from collections import Counter
from decimal import Decimal, localcontext
from fractions import Fraction
from itertools import combinations_with_replacement
from math import comb, isqrt


def gap_tree(max_genus):
    """Deleting a generator above F gives a child whose unique parent fills F."""
    counts = Counter()
    stack = [frozenset({1})]
    while stack:
        gaps = stack.pop()
        g, f = len(gaps), max(gaps)
        m = next(i for i in range(1, g + 2) if i not in gaps)
        # Above f+m every element splits off m.
        generators = [
            x for x in range(m, f + m + 1)
            if x not in gaps and all(i in gaps or x - i in gaps
                                     for i in range(m, x // 2 + 1))
        ]
        n, k = m - 1, g - m + 1
        if 0 < 5 * k < 2 * n:
            t = sum(all(h - z in gaps for h in gaps if h > z) for z in gaps)
            counts[n, k, len(generators) - m + k, t - k] += 1
        if g < max_genus:
            stack.extend(gaps | {x} for x in generators if x > f)
    return counts


def sumset(x, y):
    return {i + j for i in x for j in y}


def diffset(x, y):
    return {i - j for i in x for j in y}


def kunz_counts(max_genus):
    counts = Counter()
    for n in range(1, max_genus):
        indices = set(range(1, n + 1))
        m = {n + 1}
        for k in range(1, min((2 * n - 1) // 5, max_genus - n) + 1):
            for increments in combinations_with_replacement(range(1, n + 1), k):
                mult = Counter(increments)
                if max(mult.values()) > 2:
                    continue
                u = indices - mult.keys()
                d = {i for i in mult if mult[i] == 1}
                c = mult.keys() - d
                uu = sumset(u, u)
                if c & uu:
                    continue
                left, right = u | {0}, diffset(m, d)
                a = len(indices - sumset(left, left)) + len(c - sumset(u, d) - diffset(uu, m))
                excluded = diffset(m, c | diffset(c, d))
                b = len(indices - sumset(left, right) - diffset(left, c) - excluded)
                b -= len(c) + len(d & diffset(c, left))
                counts[n, k, a, b] += 1
    return counts


def prefix_bounds():
    # Check the exponential bases as rationals and stress the integer roundings.
    dense = Fraction(19, 20)
    assert Fraction(19, 15)**11 * Fraction(2, 3)**9 < dense**20
    assert Fraction(19, 15) * Fraction(16, 25) < dense < Fraction(99, 100)**4
    blocks = 0
    for length in range(800, 12001):
        u = length // 4
        pairs = (length - 1) // 2 - u
        assert 4 * pairs >= length - 4
        step = (length + 99) // 100
        for start in range(u + 1, length + 1, step):
            j = min(start + step - 1, length)
            w = j - start + 1
            assert 20 * (w + 1) <= j
            # Worst deficit for any one prescribed sum in the block.
            assert j - (start - 2) <= w + 1
            blocks += 1
    # Construct actual dense graphs near the width = ceil(sqrt(length)) threshold.
    for length in [10000, 10001, 10200, 15129]:
        s = 1 + isqrt(length - 1)
        first = length // 4 + 1
        j = first + (length + 99) // 100 - 1
        targets = range(first, first + s)
        assert targets[-1] <= j
        deficit = sum(s - sum(1 <= z - i <= j and z != 2 * i for z in targets)
                      for i in range(1, j + 1))
        assert 20 * deficit <= j * s
    return blocks


def witness_bounds():
    tested = 0
    for n in range(8, 58):
        for ell in range(n // 4 + 1):
            for y in range(max(4 * ell, 8), n + 1):
                pairs = [(i, y - i) for i in range(ell + 1, y) if i < y - i]
                assert 8 * len(pairs) >= y
                used, chosen = set(), 0
                # Greedy in reverse order, including y=n where the shift is 1.
                for i in reversed(range(ell + 1, y)):
                    partner = i + n + 1 - y
                    assert ell < i < partner <= n
                    if i not in used and partner not in used:
                        used.update((i, partner))
                        chosen += 1
                assert 8 * chosen >= y
                tested += 1
            for z in range(1, ell + 1):
                trials = sum(i < n + 1 + z - i <= n for i in range(ell + 1, n + 1))
                assert 8 * trials >= n
    return tested


def conditioning_bounds():
    # Use integer binomials and high precision logs directly as an independent
    # numerical oracle for the quantitative logarithmic remainder in (12).
    tested = negative = 0
    with localcontext() as ctx:
        ctx.prec = 64
        for n, k in [(600, 60), (601, 240), (1200, 360)]:
            p = Decimal(k) / n
            q = 1 - p
            den = comb(n, k)
            for r in range(1, k // 12 + 1):
                ell = r // 4
                length = 2 * r + ell
                for h in {0, 1, length // 2, length, length + ell}:
                    j = length - h
                    exact = Decimal(comb(n - length, k - h)) / den
                    base = p**h * q**j
                    v = (exact / base).ln()
                    d2 = h * (h - 1) / p**2 - 2 * h * j / (p * q) + j * (j - 1) / q**2
                    assert abs(v + p * q * d2 / (2 * n)) <= 162 * r**3 / (p * n)**2
                    negative += j < 0
                    tested += 1
    assert negative > 0
    return tested, negative


if __name__ == "__main__":
    max_genus = 19
    tree = gap_tree(max_genus)
    words = kunz_counts(max_genus)
    assert tree == words, (tree - words, words - tree)
    pairs = {(n, k) for n, k, a, b in tree}
    print(f"Genus <= {max_genus}: {sum(tree.values())} semigroups, "
          f"{len(pairs)} admissible (n,k), {len(tree)} joint histogram entries")
    print(f"Checked {prefix_bounds()} block endpoints and four actual dense graphs")
    print(f"Checked {witness_bounds()} finite localization witness configurations")
    tested, negative = conditioning_bounds()
    print(f"Checked {tested} logarithmic remainders including {negative} negative J")

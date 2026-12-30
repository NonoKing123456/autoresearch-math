"""Exhaustive checks for the finite identities and the cylinder expansion."""

from collections import Counter
from fractions import Fraction
from itertools import product
from math import comb


def direct(word):
    n = len(word)
    m = n + 1
    # All integers >= 3m belong. A decomposition uses positive summands.
    members = {v for v in range(1, 4 * m)
               if v % m == 0 or v // m >= word[v % m - 1]}
    gaps = set(range(1, 3 * m)) - members
    sums = {u + v for u in members for v in members if u + v < 4 * m}
    if sums & gaps:
        return None
    # Every integer >= 4m splits off m. A gap fails the PF test exactly
    # when another gap exceeds it by a positive member.
    e = len(members - sums)
    t = sum(all(g - f not in members for g in gaps) for f in gaps)
    k = len(gaps) - n
    assert k == sum(word) - n
    return e - m + k, t - k


def add(x, y):
    return {i + j for i in x for j in y}


def sub(x, y):
    return {i - j for i in x for j in y}


def check_words():
    total = localized = 0
    for n in range(1, 11):
        indices = set(range(1, n + 1))
        m = n + 1
        count = 0
        for word in product((1, 2, 3), repeat=n):
            u, d, c = ({i for i in indices if word[i - 1] == x}
                       for x in (1, 2, 3))
            result = direct(word)
            assert (result is None) == bool(c & add(u, u)), word
            if result is None:
                continue
            count += 1
            a = u | {0}
            b = sub({m}, d)
            uncovered = indices - add(a, a)
            missing = indices - add(a, b) - sub(a, c)
            wrap = sub(add(u, u), {m})
            extra = c - add(u, d) - wrap
            excluded = sub({m}, c | sub(c, d))
            shift = len(c) + len(d & sub(c, a))
            marks = len(uncovered) + len(extra), len(missing - excluded) - shift
            assert marks == result, (word, result, marks)
            ell = max(c, default=0)
            for r in range(max(1, 4 * ell), n + 1):
                if 2 * r + ell > n:
                    break
                window = set(range(1, r + 1))
                if (uncovered | missing) - window or c - wrap:
                    continue
                left = a & set(range(r + ell + 1))
                right = b & window
                small = (len(window - add(left, left)),
                         len(window - add(left, right) - sub(left, c)) - shift)
                assert result == small, (word, r, result, small)
                localized += 1
        print(f"n={n}: {count} valid words")
        total += count
    assert total == 34854 and localized
    print(f"Checked {total} words and {localized} localized cases")


def check_ratios():
    # Multiply exact factors while tracking the coefficient of 1/n
    # separately. Include cylinders whose exponent of (1-p) is negative.
    cases = negative = 0
    for n, k in [(90, 30), (100, 39), (120, 17)]:
        p = Fraction(k, n)
        q = 1 - p
        for length in range(1, 9):
            for h in range(2 * length + 1):
                j = length - h
                ratio, linear = Fraction(1), Fraction(0)
                for size, x, sign in ((h, p, 1), (j, q, 1), (length, Fraction(1), -1)):
                    for i in range(min(0, size), max(0, size)):
                        power = sign if size >= 0 else -sign
                        ratio *= (1 - i / (n * x)) ** power
                        linear -= power * i / x
                base = p**h * q**j
                exact = Fraction(comb(n - length, k - h), comb(n, k))
                second = h * (h - 1) / p**2 - 2*h*j / (p*q) + j * (j - 1) / q**2
                assert ratio * base == exact
                assert linear == -p * q * second / 2
                cases += 1
                negative += j < 0
    print(f"Checked {cases} ratios, including {negative} negative exponents")


def truncated(left, right):
    a = {0} | {i for i, x in enumerate(left, 1) if x == 1}
    d = {i for i, x in enumerate(left, 1) if x == 2}
    c = {i for i, x in enumerate(left, 1) if x == 3}
    b = {i for i, x in enumerate(right, 1) if x == 2}
    window = set(range(1, len(right) + 1))
    return (len(window - add(a, a)),
            len(window - add(a, b) - sub(a, c)) - len(c) - len(d & sub(c, a)))


def check_telescope(n, radius):
    # For radii below 12 these are exactly the possible prefixes.
    assert radius < 12 and 2 * radius + radius // 4 <= n
    prefixes = [(), (3,), (2, 3), (3, 3)]
    direct_counts, differences = Counter(), Counter()
    for prefix in prefixes:
        ell = len(prefix)
        if 4 * ell > radius:
            continue
        h = sum(prefix) - ell
        for suffix in product((1, 2), repeat=n - ell):
            # Use full words and count the misses by testing each index.
            word = prefix + suffix
            a = {0} | {i for i, x in enumerate(word, 1) if x == 1}
            d = {i for i, x in enumerate(word, 1) if x == 2}
            c = {i for i, x in enumerate(word, 1) if x == 3}
            x = y = 0
            for i in range(1, radius + 1):
                x += not any(i - j in a for j in a)
                y += (not any(n + 1 - i + j in d for j in a)
                      and not any(i + z in a for z in c))
            y -= len(c) + sum(any(z - j in a for z in c) for j in d)
            direct_counts[h + suffix.count(2), (x, y)] += 1
        first = max(1, 4 * ell)
        for r in range(first, radius + 1):
            free = n - ell - 2 * r
            for strings in product((1, 2), repeat=2*r):
                left, right = prefix + strings[:r], strings[r:]
                current = truncated(left, right)
                previous = truncated(left[:-1], right[:-1]) if r > first else None
                if current == previous:
                    continue
                for j in range(free + 1):
                    k = h + strings.count(2) + j
                    differences[k, current] += comb(free, j)
                    if previous is not None:
                        differences[k, previous] -= comb(free, j)
    assert all(v >= 0 for v in differences.values())
    assert +differences == direct_counts
    print(f"n={n}, R={radius}: telescoping agrees for {sum(direct_counts.values())} words")


if __name__ == "__main__":
    assert Fraction(19, 15)**11 * Fraction(2, 3)**9 < Fraction(95, 100)**20
    assert Fraction(19, 15)*Fraction(16, 25) < Fraction(95, 100) < Fraction(99, 100)**4
    check_words()
    check_ratios()
    for args in [(10, 4), (13, 6), (18, 8)]:
        check_telescope(*args)

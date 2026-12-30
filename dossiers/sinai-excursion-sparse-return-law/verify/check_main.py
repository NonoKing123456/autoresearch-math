"""Exact integer checks for the excursion identities in PROOF_NOTE.md.

Run with python verify/check_main.py. No third-party dependencies.
"""
from collections import Counter
from fractions import Fraction
from math import comb


def walk_counts(limit, constrained):
    states = Counter({(0, 0, 0): 1})
    balanced, divisible = Counter(), Counter()
    for m in range(1, limit + 1):
        nxt = Counter()
        for (s, a, k), w in states.items():
            for v in (s - 1, s + 1):
                if abs(v) <= limit - m and (not constrained or a + v >= 0):
                    nxt[v, a + v, k + (v == 0)] += w
        states = nxt
        for (s, a, k), w in states.items():
            if s == 0 and a % m == 0:
                divisible[m] += w
                if a == 0:
                    balanced[m, k] += w
    return balanced, divisible


def excursion_counts(limit):
    states = Counter({(0, 0): 1})
    catalog = Counter()
    for t in range(1, limit + 1):
        nxt = Counter()
        for (s, a), w in states.items():
            for v in (s - 1, s + 1):
                if v == 0:
                    assert t % 2 == 0 and a % 2 == (t // 2) % 2
                    catalog[t, a] += w
                    catalog[t, -a] += w
                elif v > 0:
                    nxt[v, a + v] += w
        states = nxt
        if t % 2 == 0:
            assert sum(w for (r, a), w in catalog.items() if r == t and a > 0) == (
                comb(t - 2, t // 2 - 1) // (t // 2)
            )
    return sorted(catalog.items())


def marked_counts(limit):
    catalog = excursion_counts(limit)
    balanced, positive = Counter(), Counter({(): 1})

    def visit(word, remaining, area, good, weight):
        if word and area == 0:
            marks = tuple(sorted(word))
            balanced[marks] += weight
            if good:
                positive[marks] += weight
        for (t, y), w in catalog:
            if t > remaining:
                break
            # Even putting all remaining time into one triangle cannot
            # cancel a larger absolute area.
            if abs(area + y) <= ((remaining - t) // 2) ** 2:
                visit(word + ((t, y),), remaining - t, area + y,
                      good and area + y >= 0, weight * w)

    visit((), limit, 0, True, 1)
    rhs = Counter()
    for left, w in balanced.items():
        for right, v in positive.items():
            if sum(t for t, _ in left + right) <= limit:
                rhs[tuple(sorted(left + right))] += w * v
    # u dF/du = B F, with a variable for every signed duration-area pair.
    assert rhs == Counter({key: len(key) * w for key, w in positive.items() if key})
    print(f"Checked {len(rhs)} nonempty balanced multisets through length {limit}.")
    return balanced, positive


def main():
    limit, small = 40, 24
    b, divisible = walk_counts(limit, False)
    f, _ = walk_counts(limit, True)
    f[0, 0] = 1
    for m in range(1, limit + 1):
        assert all(m % 4 == 0 or not b[m, k] for k in range(1, m // 2 + 1))
        assert divisible[m] == sum(Fraction(m * b[m, k], k)
                                   for k in range(1, m // 2 + 1))
        for k in range(1, m // 2 + 1):
            assert k * f[m, k] == sum(
                w * f[m - r, k - j] for (r, j), w in b.items() if r <= m and j <= k
            )
    for marks, table in zip(marked_counts(small), (b, f)):
        grouped = Counter()
        for key, w in marks.items():
            grouped[sum(t for t, _ in key), len(key)] += w
        assert grouped == Counter({key: w for key, w in table.items() if key[0] <= small})
    print(f"Checked walk counts, cyclic shifts and coefficient recursion through {limit}.")
    print("Counts for E_m:", [(m, sum(f[m, j] for j in range(m // 2 + 1)))
                              for m in range(4, limit + 1, 4)])


if __name__ == "__main__":
    main()

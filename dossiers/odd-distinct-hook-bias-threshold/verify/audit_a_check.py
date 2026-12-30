"""Cold audit using finite beta sets and exact fixed-size partition unranking.

Run with Python 3.10+ and the standard library. The small checks are exact.
The larger fixed-seed samples are diagnostics for the two individual densities.
"""

from math import exp, isqrt, log, log1p, pi, sqrt
from random import Random


def distinct_table(limit):
    """counts[r][n] counts partitions of n into exactly r distinct parts."""
    counts = [[1] + [0] * limit]
    r = 1
    while r * (r + 1) // 2 <= limit:
        row = [0] * (limit + 1)
        for n in range(r * (r + 1) // 2, limit + 1):
            # Subtract 1 from every part. A smallest part of 1 disappears.
            row[n] = row[n - r] + counts[r - 1][n - r]
        counts.append(row)
        r += 1
    return counts


def unrank(counts, n, rank):
    """Return the increasing parts at the given rank among partitions of n."""
    for r, row in enumerate(counts):
        if rank < row[n]:
            break
        rank -= row[n]
    else:
        raise ValueError("partition rank out of range")
    offset = 0
    parts = []
    while r:
        n -= r
        offset += 1
        with_smallest = counts[r - 1][n]
        if rank < with_smallest:
            parts.append(offset)
            r -= 1
        else:
            rank -= with_smallest
    assert n == rank == 0
    return parts


def to_odd(parts):
    """Euler-Glaisher bijection from distinct to odd, preserving size."""
    rows = []
    for part in parts:
        power = part & -part
        rows.extend([part // power] * power)
    return sorted(rows)


def beta_set(rows):
    return sum(1 << (part + i) for i, part in enumerate(rows))


def hook_count(beads, h):
    # A hook in row i corresponds to a vacant nonnegative site strictly
    # left of its bead, with the distance equal to the hook length.
    return ((beads >> h) & ~beads).bit_count()


def diagram_totals(limit, odd):
    """Independent literal cell counts, enumerating each class in its own right."""
    totals = [[0] * (limit + 3) for _ in range(limit + 1)]

    def visit(rows, n, cap):
        heights = [sum(width >= j for width in rows)
                   for j in range(1, (rows[0] if rows else 0) + 1)]
        for i, width in enumerate(rows):
            for j in range(1, width + 1):
                totals[n][width - j + heights[j - 1] - i] += 1
        for k in range(1, min(cap, limit - n) + 1, 2 if odd else 1):
            visit(rows + [k], n + k, k if odd else k - 1)

    visit([], 0, limit)
    return totals


def exhaustive(counts, limit=44):
    distinct = diagram_totals(limit, False)
    odd = diagram_totals(limit, True)
    for n in range(limit + 1):
        models = [[0] * (limit + 3) for _ in range(2)]
        number = sum(row[n] for row in counts)
        for rank in range(number):
            parts = unrank(counts, n, rank)
            for totals, rows in zip(models, (parts, to_odd(parts))):
                beads = beta_set(rows)
                for h in range(1, n + 2):
                    totals[h] += hook_count(beads, h)
        assert models == [distinct[n], odd[n]], n
        assert sum(models[0]) == sum(models[1]) == n * number
    print(f"Exact counts agree for both models at every n <= {limit}, including h > n.")


def check_constant():
    lo, hi = 0.0, 1.0
    for _ in range(60):
        z = (lo + hi) / 2
        if ((z + 2) * z + 2) * z < 1:
            lo = z
        else:
            hi = z
    s_star = -log((lo + hi) / 2)
    c = pi**2 / (12 * s_star**2)
    assert abs(c - 0.759405200461271) < 1e-14
    for ds, expected in ((-s_star, 1), (-1e-5, 1), (0, 0), (1e-5, -1), (3, -1)):
        a, b = densities(s_star + ds)
        if expected:
            assert expected * (a - b) > 0
        else:
            assert abs(a - b) < 1e-15
    print(f"Crossing gives C = {c:.15f}.")


def densities(s):
    z = exp(-s)
    return log1p(z), log((1 + 2*z + sqrt(1 + 8*z)) / 2) / 2


def check_sample(counts, n, seed, sample_size=2800):
    # Draw a uniform rank, hence sample the fixed-size measure directly.
    # Pairing by the bijection gives the required marginals in both models.
    rng = Random(seed)
    number = sum(row[n] for row in counts)
    t = pi / sqrt(12*n)
    hooks = (isqrt(isqrt(n)), isqrt(n)//2, round(1.15*sqrt(n)), 2*isqrt(n))
    totals = [[0, 0] for _ in hooks]
    for _ in range(sample_size):
        parts = unrank(counts, n, rng.randrange(number))
        odd, distinct = beta_set(to_odd(parts)), beta_set(parts)
        for h, row in zip(hooks, totals):
            row[0] += hook_count(odd, h)
            row[1] += hook_count(distinct, h)
    errors = []
    for h, row in zip(hooks, totals):
        measured = [t * total / sample_size for total in row]
        errors.extend(abs(x - y) for x, y in zip(measured, densities(t*h)))
        # Test signs away from the crossover. At the crossover we only
        # compare the individual densities since the limiting gap vanishes.
        if h == hooks[1]:
            assert measured[0] > measured[1]
        if h == hooks[-1]:
            assert measured[0] < measured[1]
    assert max(errors) < 0.03, (n, hooks, errors)
    print(f"n={n}, hooks={hooks}, {sample_size} uniform ranks, "
          f"max density discrepancy {max(errors):.5f}.")


if __name__ == "__main__":
    table = distinct_table(6400)
    exhaustive(table)
    check_constant()
    check_sample(table, 1600, 1009)
    check_sample(table, 6400, 2027)

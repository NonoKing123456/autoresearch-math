"""Finite exact checks for PROOF_NOTE.md. Run with python verify/check_main.py."""

from collections import defaultdict
from fractions import Fraction as F
from itertools import product
from math import comb


def step(a, j, x, direction):
    return (1 + direction * a * x / j) / 2


def marginal_checks(a, horizon):
    p = {1: F(1, 2), -1: F(1, 2)}
    rows = {1: p}
    for n in range(1, horizon):
        nxt = defaultdict(F)
        for x, mass in p.items():
            for d in (-1, 1):
                nxt[x + d] += mass * step(a, n, x, d)
        assert sum(nxt.values()) == 1
        assert all(mass > 0 and x % 2 == (n + 1) % 2 for x, mass in nxt.items())
        for x in range(-n - 3, n + 2, 2):
            left = step(a, n, x - 1, 1)
            right = step(a, n, x + 3, -1)
            assert left + right == 1 - 2 * a / n
            assert nxt.get(x + 2, 0) - nxt.get(x, 0) == (
                left * (p.get(x + 1, 0) - p.get(x - 1, 0))
                + right * (p.get(x + 3, 0) - p.get(x + 1, 0))
            )
            # Normalized squared predecessor used in the lower bound (3).
            other = step(a, n, x + 1, -1)
            assert left + other == 1 - a / n
            assert (left * (x - 1)**2 + other * (x + 1)**2) / (left + other) == (
                1 + (1 - 2 * a / (n - a)) * x**2
            )
        if a * (n + 4) <= n:
            assert max(nxt.values()) <= (1 - a / n) * max(p.values())
        p = dict(nxt)
        rows[n + 1] = p
    return rows


def quantile_checks(a, rows):
    """Intersect the uniform intervals of consecutive quantiles in Section 8."""
    previous = {0: (F(0), F(1))}
    for n, row in sorted(rows.items()):
        current = {}
        left = F(0)
        for x, mass in sorted(row.items()):
            current[x] = (left, left + mass)
            left += mass
        assert left == 1
        if n % 2 == 0:
            assert sum(current[0]) == 1  # Centered at 1/2.
        for z, (lo, hi) in previous.items():
            for d in (-1, 1):
                start, stop = current[z + d]
                overlap = max(0, min(hi, stop) - max(lo, start))
                prob = step(a, n - 1, z, d) if n > 1 else F(1, 2)
                assert overlap == (hi - lo) * prob
        previous = current


def visit_law(a, start, end):
    """Distribution of visits strictly after start through end, from zero."""
    law = {(0, 0): F(1)}
    for j in range(start, end):
        nxt = defaultdict(F)
        for (x, count), mass in law.items():
            for d in (-1, 1):
                prob = step(a, j, x, d) if j else F(1, 2)
                nxt[x + d, count + (x + d == 0)] += mass * prob
        law = nxt
    counts = defaultdict(F)
    for (_, count), mass in law.items():
        counts[count] += mass
    assert sum(counts.values()) == 1
    return counts


def last_visits(a, rows, end):
    laws = {k: visit_law(a, k, end) for k in range(0, end + 1, 2)}
    for m in range(1, end // 2 + 3):
        truncated = sum(min(m, c) * p for c, p in laws[0].items())
        via_restarts = sum(
            rows[k][0] * sum(p for c, p in laws[k].items() if c < m)
            for k in range(2, end + 1, 2)
        )
        assert truncated == via_restarts


def path_checks(end):
    # All drift numerators use the same positive multiplier a / end!.
    scale = 1
    for j in range(1, end + 1):
        scale *= j
    for increments in product((-1, 1), repeat=end):
        path = [0]
        for d in increments:
            path.append(path[-1] + d)
        for r in range(1, 4):
            s = r * r
            for u, v in ((1, s), (s, end)):
                drift = {}
                for x in range(-r, r + 1):
                    count = path[u:v].count(x)
                    signed_steps = 0
                    drift[x] = 0
                    for j in range(u, v):
                        sign = (path[j] > x) - (path[j] < x)
                        signed_steps += sign * increments[j]
                        drift[x] += sign * path[j] * (scale // j)
                    assert count == abs(path[v] - x) - abs(path[u] - x) - signed_steps
                if u == 1:
                    assert all(drift[x] >= drift[r] for x in range(r + 1))
                    assert all(drift[x] >= drift[-r] for x in range(-r, 1))
                bound = 2 * sum(
                    abs(path[j]) * (scale // j) for j in range(u, v) if abs(path[j]) <= r
                )
                assert max(abs(value - drift[0]) for value in drift.values()) <= bound


def ballot_checks():
    ways = {1: 1}
    for v in range(1, 65):
        nxt = defaultdict(int)
        for x, count in ways.items():
            nxt[x + 1] += count
            if x > 1:
                nxt[x - 1] += count
        ways = nxt
        assert sum(ways.values()) == comb(v, v // 2)


if __name__ == "__main__":
    for a in (F(51, 100), F(2, 3), F(3, 4), F(99, 100)):
        rows = marginal_checks(a, 40)
        quantile_checks(a, rows)
        for end in (1, 2, 3, 10, 15, 20):
            last_visits(a, rows, end)
        print(f"a={a}: marginal, quantile and truncated-visit identities passed")
    path_checks(12)
    ballot_checks()
    print("All 4096 paths passed Tanaka and drift checks. Ballot counts passed through 64.")

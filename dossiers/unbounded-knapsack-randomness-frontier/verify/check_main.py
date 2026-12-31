"""Run with python verify/check_main.py using only the standard library.

The hard-budget tests use rational arithmetic. The asymptotic tests use
high-precision decimals and include points on both sides of dyadic changes.
These are checks of the proof, not needed as hypotheses of the results.
"""

from decimal import Decimal as D, ROUND_CEILING, getcontext
from fractions import Fraction as R
from itertools import product
from math import ceil

getcontext().prec = 90
LN2 = D(2).ln()
C = 1 + LN2
ALPHA = 1 / C
Q = 1 - ALPHA
TOL = D("1e-70")


def hard_product(n, k, r):
    return k * r / (2 * n) * (1 + r / n) ** (n - k)


def hard_root(n):
    """Bracket the root using a maximum over all first-item counts."""
    lo, hi = R(3, 2), R(2)
    for _ in range(48):
        mid = (lo + hi) / 2
        values = [hard_product(n, k, mid) for k in range(1, n + 1)]
        assert values[ceil(n / mid) - 1] == max(values)
        if max(values) >= 1:
            hi = mid
        else:
            lo = mid
    return lo, hi


def grid_feasible(n, r, m=4096):
    """Independent prefix feasibility DP, using sizes in units of 1/(2m).

    dp[j] is the largest total packed over n branches using j branches
    through the preceding arrival, among schedules passing every prefix.
    Moving from h to j adds (j-h)*x. A running maximum handles all h <= j.
    """
    dp = [0] + [None] * n
    for x in range(m + 1, 2 * m + 1):
        best = None
        updated = [None] * (n + 1)
        for j, score in enumerate(dp):
            if score is not None:
                v = score - j * x
                best = v if best is None else max(best, v)
            if best is not None:
                new = best + j * x
                if new * r.numerator >= n * x * r.denominator:
                    updated[j] = new
        if all(v is None for v in updated):
            return False
        dp = updated
    return True


def check_selection(ts, k, r):
    """Compare the closed prices and repeated-buyer model to the branches."""
    n = len(ts)
    prices = [R(1, 2)] * k + [
        k * r / (2 * n) * (1 + r / n) ** (j - k - 1)
        for j in range(k + 1, n + 1)
    ]
    assert ts == prices
    # Include equality at a geometric threshold when one exists.
    values = {R(9, 16), R(3, 4), R(1)}
    if prices[-1] > R(1, 2):
        values.add(prices[-1])
    for sequence in product(values, repeat=3):
        sold, welfare = 0, R(0)
        loads = [R(0)] * n
        for x in sequence:
            for _ in range(n):
                if sold < n and x >= prices[sold]:
                    welfare += x
                    sold += 1
            for j, t in enumerate(ts):
                if not loads[j] and x >= t:
                    loads[j] = x
            assert welfare == sum(loads)
            assert sold == sum(bool(load) for load in loads)


def check_hard():
    for b in range(8):
        n = 2**b
        lo, r = hard_root(n)
        k = ceil(n / r)
        ts = [R(1, 2)] * k
        total = sum(ts)
        while len(ts) < n:
            t = min(R(1), r * total / n)
            assert ts[-1] <= t and r * total >= n * t
            ts.append(t)
            total += t
        assert r * total >= n
        check_selection(ts, k, r)
        # Check the moment immediately before every jump and at x=1.
        for x in set(ts) - {R(1, 2)}:
            assert r * sum(t for t in ts if t < x) >= n * x
        # The lower bound on load is piecewise linear on [1-1/r, 1/2].
        # All breakpoints arise from 1-s=t, 2s=t or 1-s=2s.
        left, right = 1 - 1 / r, R(1, 2)
        points = {left, right, R(1, 3)} | {1 - t for t in ts} | {t / 2 for t in ts}
        for s in points:
            if left <= s <= right:
                load = sum(max(1 - s, min(t, 2 * s)) for t in ts)
                assert r * load >= n
        if b <= 5:
            assert grid_feasible(n, r)
            assert not grid_feasible(n, lo - R(1, 500))
        print(f"b={b}  k={k:3d}  ratio={float(r):.12f}")


def digit_cost(u, limit):
    cost = D(0)
    for j in range(1, limit + 1):
        u *= 2
        bit = int(u)
        cost += D(j * bit) / (2**j)
        u -= bit
    return cost


def periodic_cost(v):
    d = int(v)
    return d + 2 * (1 - D(2) ** (d - v))


def check_tree(eps):
    r = C + eps
    cap = 2 * eps / C**2 * (1 - eps.sqrt())
    v = (Q / cap).ln() / LN2
    d = int(v)
    n = 2**d
    a_units = int((ALPHA * n).to_integral_value(rounding=ROUND_CEILING))
    a = D(a_units) / n
    m = n - a_units
    theta = 2 * (1 - D(2) ** (d - v))
    k = int((theta * m).to_integral_value(rounding=ROUND_CEILING))
    assert 0 <= k <= m and r * a >= 1
    # Verify Kraft mass, binary alignment, depth cost and collision bound.
    offset = 0
    first_cost = D(0)
    for depth in range(1, d + 1):
        width = 2 ** (d - depth)
        if a_units & width:
            assert offset % width == 0
            offset += width
            first_cost += D(width * depth) / n
    assert offset == a_units and offset + (m - k) + k == n
    assert first_cost == digit_cost(a, d)
    collision = D(4 * (m - k) + 2 * k) / (4 * n * n)
    assert collision <= cap + TOL
    other_cost = D((m - k) * d + k * (d + 1)) / n
    assert abs(other_cost - ((d + 2) * (1 - a) - 2 * n * collision)) < TOL
    product = r * a / 2 * (1 + r / n) ** (m - k) * (1 + r / (2 * n)) ** (2 * k)
    assert product > 1, (eps, d, product)
    if d <= 14:
        # Propagate the actual truncated recurrence. Check P(T>U) just
        # above the smallest relevant U, where it is largest.
        moment = a / 2
        cutoff = 2 * (1 - 1 / r)
        tail = D(0)
        for width, count in [(2 * n, 2 * k), (n, m - k)]:
            for _ in range(count):
                t = min(D(1), r * moment)
                if t > cutoff:
                    tail += D(1) / width
                moment += t / width
        assert r * moment >= 1 and tail <= a / 2
    z = (Q * C**2 / (2 * eps)).ln() / LN2
    target = digit_cost(ALPHA, 235) + Q * periodic_cost(z)
    return abs(first_cost + other_cost - target)


def check_asymptotic():
    for level in (6, 8, 11, 14, 20, 32, 48, 64):
        errors = []
        for shift in ("-1e-9", "0", "1e-9", "0.37", "0.82"):
            center = Q * C**2 / 2 * D(2) ** (-level - D(shift))
            # First place z at the requested phase. Then solve for eps
            # placing the slack-adjusted v there by fixed-point iteration.
            errors.append(check_tree(center))
            eps = center
            for _ in range(55):
                eps = center / (1 - eps.sqrt())
            errors.append(check_tree(eps))
        print(f"level={level:2d}  max absolute cost discrepancy={max(errors):.5E}")
        if level >= 32:
            assert max(errors) < D("0.0001")


if __name__ == "__main__":
    check_hard()
    check_asymptotic()
    print("All checks passed.")

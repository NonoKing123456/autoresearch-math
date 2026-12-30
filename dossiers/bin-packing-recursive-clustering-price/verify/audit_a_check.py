"""Cold audit. Run with python verify/audit_a_check.py (standard library)."""

from fractions import Fraction as Fr
from math import lcm


L = Fr(3, 2)


def tail_model(tail):
    # From the original F recurrence, [0,12/11] is invariant under every
    # step: (4/15)*(3+12/11) = 12/11. This bypasses the proposed H majorant.
    levels = [2]
    for _ in range(8):
        levels.append(levels[-1] * (levels[-1] + 1))
    f = tail
    h, q = {}, {}
    for m in reversed(levels[:-1]):
        f = Fr(m + 2, (m + 1) * (2*m + 1)) * (3 + f)
        h[m] = f - L/m
        q[m] = (L/m - (m-1)*h[m])/m

    def bonus(x):
        if x > Fr(1, 2):
            return q[2]
        for m, b in zip(levels, levels[1:]):
            if x <= Fr(1, b):
                continue
            a = m + 1
            if x <= Fr(1, a):
                fraction = (x - Fr(1, b)) / (Fr(1, a) - Fr(1, b))
                return (1-fraction)*q[b] + fraction*(h[m]-q[b])
            # The switch of the maximum in (8) is independent of the tail
            # since H_b is positive. Both formulas are affine in the tail.
            assert h[b] > 0
            return h[m] - min(1, (b+1)*(Fr(1, m)-x))*h[b]
        raise ValueError(f"Size outside test levels: {x}")

    return bonus, h, L + f/2


def obstruction_grid(capacity, models):
    # Visit every integer multiset with total at most two bins, including
    # nonminimal obstructions and exact-capacity subsets. A bit at p means
    # the partial multiset fits with first-bin load p and the rest in bin 2.
    weights = [Fr(0)]
    for ticks in range(1, capacity + 1):
        x = Fr(ticks, capacity)
        weights.append(L*x + min(bonus(x) for bonus, _, _ in models))
    scale = lcm(*(w.denominator for w in weights))
    cost = [int(w*scale) for w in weights]
    masks = [(1 << (capacity+1)) - (1 << max(0, total-capacity))
             for total in range(2*capacity+1)]
    visited = blocked = 0

    def visit(smallest, total, loads, weight):
        nonlocal visited, blocked
        visited += 1
        if not loads:
            blocked += 1
            assert weight >= 3*scale, (capacity, total, Fr(weight, scale))
        for ticks in range(smallest, min(capacity, 2*capacity-total)+1):
            new_total = total + ticks
            feasible = (loads | (loads << ticks)) & masks[new_total]
            visit(ticks, new_total, feasible, weight + cost[ticks])

    visit(1, 0, 1, 0)
    assert blocked > 0
    print(f"Grid 1/{capacity}: {visited} multisets, {blocked} two-bin obstructions")


def slot_grid(capacity, models):
    # Maximize the bonus for each exact aggregate load by unbounded knapsack.
    # Check every strict slot load, and the closed unit-bin boundary.
    for bonus, h, unit_bound in models:
        values = [Fr(0)] + [bonus(Fr(i, capacity)) for i in range(1, capacity+1)]
        scale = lcm(*(v.denominator for v in values))
        costs = [int(v*scale) for v in values]
        best = [0]
        for total in range(1, capacity+1):
            best.append(max(best[total-i]+costs[i] for i in range(1, total+1)))
        for m in (2, 6, 42, 1806):
            last_strict_load = (capacity-1)//m
            assert max(best[:last_strict_load+1]) <= h[m]*scale
        assert all(Fr(w, scale) + L*Fr(i, capacity) <= unit_bound
                   for i, w in enumerate(best))
    print(f"Grid 1/{capacity}: all unit-bin and strict slot loads pass")


def reciprocal_boundaries(models):
    # Move the smallest k-item sum by exactly one rational tick on each
    # side of 1 in an instance of 2k-1 items. At equality the two bins fit.
    tick = Fr(1, 10**30)
    for k in (2, 3, 6, 7, 42, 43, 1806, 1807):
        for offset in (-1, 0, 1):
            small = Fr(1, k) - 2*tick
            big = Fr(1, k) + (2*(k-1)+offset)*tick
            lightest_k = (k-1)*small + big
            assert (k-1)*big <= 1
            assert (lightest_k > 1) == (offset > 0)
            if lightest_k > 1:
                for bonus, _, _ in models:
                    weight = (k-1)*(L*small+bonus(small)) + k*(L*big+bonus(big))
                    assert weight >= 3, (k, weight)
    print("Reciprocal thresholds through 1/1807 pass")


if __name__ == "__main__":
    models = [tail_model(t) for t in (Fr(0), Fr(12, 11))]
    low, high = (model[2] for model in models)
    assert Fr("1.93558827736190688807") < low < high < Fr("1.93558827736190688808")
    reciprocal_boundaries(models)
    for capacity in (18, 26):
        obstruction_grid(capacity, models)
    for capacity in (252, 1806, 1807):
        slot_grid(capacity, models)
    print("Independent audit checks passed.")

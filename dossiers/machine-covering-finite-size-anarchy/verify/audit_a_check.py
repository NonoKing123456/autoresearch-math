"""Cold audit. Run with python verify/audit_a_check.py (standard library only)."""

from decimal import Decimal as D, getcontext
from itertools import combinations_with_replacement


getcontext().prec = 65
P = D(10).ln() / D(4).ln()
ONE = D(1)
HALF, FIFTH = D(".5"), D(".2")
ROUNDING = D("1e-55")


def tangent_power(a, slope):
    knee = (slope / (a * P)) ** (ONE / (P - 1))
    intercept = -slope * knee * (1 - 1 / P)

    def value(x):
        return a * x**P if x < knee else slope * x + intercept

    return value


def weights(k, e):
    half_power = tangent_power(k, D(".47"))
    fifth_left = tangent_power(2 * k, D(".94"))
    fifth_right = tangent_power(k, D(".72"))

    def weight(x):
        if x > 1:
            return ONE
        if abs(x - HALF) <= D(".01"):
            t = abs(x - HALF)
            drop = min(t / (D("1.5") * (D("1.5") - t)), half_power(t + 2 * e))
            return ONE / 3 + (2 * drop if x > HALF else -drop)
        if abs(x - FIFTH) <= D(".01"):
            t = abs(x - FIFTH)
            if x < FIFTH:
                drop = min(t / (D("1.2") * (D("1.2") - t)), fifth_left(t + e))
                return ONE / 6 - drop
            gain = min(t / (D("1.2") * (D("1.2") + t)), fifth_right(t + 3 * e))
            return ONE / 6 + gain
        base = x / (1 + x) if x <= HALF else min(HALF, x / (2 - x))
        return min(base, x * (1 - 1 / k))

    return weight


def whole_machine_grid(k, e, denominator=600):
    """Unbounded knapsacks optimize over all multiplicities, with no job-count cutoff."""
    weight = weights(k, e)
    w = [weight(D(i) / denominator) for i in range(denominator + 1)]
    error = 4000 * k * e**P
    best = [D(0)] * (denominator + 1)
    for smallest in range(denominator, 0, -1):
        # Set aside one smallest job. Its companions can use at most one unit
        # of load, and each must be at least as large as the job set aside.
        for capacity in range(smallest, denominator + 1):
            best[capacity] = max(best[capacity], w[smallest] + best[capacity - smallest])
        assert w[smallest] + best[-1] <= 1 + error + ROUNDING, (k, e, smallest)
    assert best[-1] <= 1 - 1 / k + ROUNDING, (k, e, "minimum machine")

    # A single job above 1 can meet the entire demand at cost 1. For the
    # remaining choices, a last job i reduces the outstanding demand by i.
    demand = int(((D("1.7") - e) * denominator).to_integral_value(rounding="ROUND_CEILING"))
    cheapest = [D(0)]
    for load in range(1, demand + 1):
        cheapest.append(min(ONE, min(w[i] + cheapest[max(0, load - i)]
                                     for i in range(1, denominator + 1))))
    assert cheapest[-1] >= 1 - error - ROUNDING, (k, e, cheapest[-1])


def local_configurations(k, e, step):
    """Enumerate all sorted triples/sextuples on the offset mesh, including ties."""
    weight = weights(k, e)
    offsets = range(-5, 6)
    error = 4000 * k * e**P
    count = 0
    for center, number in ((HALF, 3), (FIFTH, 6)):
        w = {i: weight(center + i * step) for i in offsets}
        for row in combinations_with_replacement(offsets, number):
            # The largest residual is attained by removing the smallest job.
            if sum(row[1:]) <= 0:
                total = sum(w[i] for i in row)
                bound = ONE if number == 3 else 1 + error
                assert total <= bound + ROUNDING, (k, e, step, center, row, total)
                count += 1

    # Pick the fifth job to make the demand tight. Allow the large job to
    # undershoot one, and spread the remaining load across up to 20,000 jobs.
    for i in offsets:
        half = HALF + i * step
        for miss in (D(0), step, 3 * step):
            for dust in (D(0), step, 4 * step):
                fifth = D("1.7") - e - (1 - miss) - half - dust
                for pieces in (1, 7, 20000):
                    total = weight(1 - miss) + weight(half) + weight(fifth)
                    total += pieces * weight(dust / pieces)
                    assert total >= 1 - error - ROUNDING, (k, e, step, i, miss, dust, pieces)
                    count += 1
    return count


def main():
    grids = local_cases = 0
    for k in map(D, (400, 2500, 100000)):
        for e in (D(0), D("1e-12"), 1 / k):
            whole_machine_grid(k, e)
            grids += 1
        knee = (D(".47") / (k * P)) ** (1 / (P - 1))
        for step in (D("1e-22"), knee / 4, knee, 4 * knee, D(".0005")):
            for e in (D(0), step / 8, min(2 * step, 1 / k)):
                if e <= 1 / k:
                    local_cases += local_configurations(k, e, step)
    print(f"Passed {grids} whole-machine grid optimizations and {local_cases} local cases.")


if __name__ == "__main__":
    main()

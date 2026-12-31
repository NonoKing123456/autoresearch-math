"""Deterministic sanity checks for PROOF_NOTE.md using the standard library.

The finite grid tests only the geometry of the local implications. It is
not used as an approximation to the continuum probability law.
"""

from collections import Counter
from itertools import combinations
from math import exp, expm1, isclose


def check_histories():
    # Units of 1/16. No intersite or site-wall distance equals 1 or 2 cars.
    unit, length = 16, 105
    walls = (-unit, length)
    sites = tuple(range(3, length - unit + 1, 3))
    stats = Counter()

    def check_edge(p, q, order, old_attempts, positive):
        # old_attempts[k] includes all possible rejected sites before
        # acceptance k and all earlier acceptances. The walls have index 0.
        m = max(order[p], order[q])
        assert m > 0
        lo, hi = (p + unit, q) if order[q] == m else (p, q - unit)
        assert 0 <= lo < hi <= length - unit
        assert hi - lo >= 3 * unit // 4
        assert all(not lo < s < hi for s in old_attempts[m])
        if positive:
            assert all(not p + unit < s < q - unit for s in old_attempts[-1])
        kind = "left wall" if p == walls[0] else "right wall" if q == walls[1] else "interior"
        stats[kind] += 1

    def visit(positions, order, attempts, cars):
        stats["prefixes"] += 1
        selected = list(cars)
        for p, q in zip(positions, positions[1:]):
            assert q - p not in (unit, 2 * unit)
            if 7 * unit // 4 <= q - p < 2 * unit:
                check_edge(p, q, order, attempts, False)
                selected.append((p + unit, (p, q), "-"))
        for (x, e, sign), (y, f, other) in combinations(selected, 2):
            assert abs(x - y) >= 3 * unit // 4
            if e and f:
                assert e != f
                if set(e).intersection(f):
                    stats["shared " + "".join(sorted((sign, other)))] += 1

        free = [x for x in sites if all(abs(x - p) >= unit for p in positions)]
        if not free:
            return
        # Blocked sites at this step contain all sites blocked earlier.
        before = attempts + [set(sites).difference(free)]
        for x in free:
            p = max(p for p in positions if p < x)
            q = min(q for q in positions if q > x)
            assert p + unit < x < q - unit
            if q - p <= 5 * unit // 2:
                check_edge(p, q, order, before, True)
                edge = (p, q)
            else:
                assert max(x - p - unit, q - unit - x) >= unit // 4
                assert all(not p + unit < s < q - unit for s in before[-1])
                edge = None
                stats["wide"] += 1
            visit(sorted([*positions, x]), {**order, x: len(before) - 1},
                  before, cars + [(x, edge, "+")])

    visit(walls, dict.fromkeys(walls, 0), [set()], [])
    for kind in ("left wall", "right wall", "interior", "wide",
                 "shared ++", "shared +-", "shared --"):
        assert stats[kind] > 0, kind
    print("Geometry checks passed", dict(stats))


def check_intensities():
    # Integrate the defining exponent first, then the gap density at 1.
    gamma = 0.5772156649015328606
    target = exp(-2 * gamma)
    n = 1 << 15
    step = 40 / n

    def kernel(t):
        return -expm1(-t) / t if t else 1.0

    integral = gap_sum = 0.0
    for i in range(1, n + 1):
        t = i * step
        integral += step / 6 * (kernel(t - step) + 4 * kernel(t - step / 2) + kernel(t))
        f = exp(-2 * integral)
        weight = 1 if i == n else 4 if i % 2 else 2
        gap_sum += weight * 2 * t * exp(-t) * f
    gap = step * gap_sum / 3
    car = 40**2 * f
    for result in (gap, car):
        assert isclose(result, target, rel_tol=0, abs_tol=1e-10)
    print(f"h(1)={gap:.12f}, F(40)={car:.12f}, exp(-2 gamma)={target:.12f}")


if __name__ == "__main__":
    check_histories()
    check_intensities()

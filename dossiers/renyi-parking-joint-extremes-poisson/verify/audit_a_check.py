"""Independent deterministic checks for the joint parking proof (standard library)."""

from array import array
from collections import Counter
from itertools import combinations
from math import exp
from random import Random


UNIT = 16
RATE = exp(-2 * 0.5772156649015328606)


def union_area(rectangles):
    """Exact integer area for open rectangles with lower time coordinate zero."""
    cuts = sorted({x for left, right, _ in rectangles for x in (left, right)})
    return sum((b - a) * max(
        (height for left, right, height in rectangles if left <= a and b <= right),
        default=0,
    ) for a, b in zip(cuts, cuts[1:]))


def check_void_cost():
    # Use the entire admissible distance range at L=10.5, A=L/4.
    # Include coincident vertices, nearly identical rectangles, crossed
    # edges, both walls, and configurations impossible after insertion.
    length = 10 * UNIT + UNIT // 2
    walls = {-UNIT, length}
    starts = {-UNIT, 0, 1, UNIT, 2 * UNIT, 2 * UNIT + 1, 5 * UNIT}
    edges = set()
    for d in range(7 * UNIT // 4, 5 * UNIT // 2 + 1):
        for p in starts | {length - d, length - UNIT - d}:
            edges.add((p, p + d))
    rng = Random(1559)
    patterns = Counter()
    smallest_ratio = float("inf")
    for first, second in combinations(sorted(edges), 2):
        vertices = set(first + second)
        real = sorted(vertices - walls)
        assert all(0 <= p <= length - UNIT for p in real)
        for horizon in (1, 17, 1009):
            times = dict.fromkeys(vertices & walls, 0)
            times.update(zip(real, rng.sample(range(1, 2049), len(real))))
            rectangles = []
            surplus = 0
            for p, q in (first, second):
                if times[p] < times[q]:
                    left, right = p + UNIT, q
                else:
                    left, right = p, q - UNIT
                rectangles.append((left, right, max(times[p], times[q])))
                if q - p > 2 * UNIT:
                    rectangles.append((p + UNIT, q - UNIT, horizon))
                    surplus += q - p - 2 * UNIT
            assert all(0 <= a < b <= length - UNIT for a, b, _ in rectangles)
            area = union_area(rectangles)
            cost = UNIT * sum(times.values()) + horizon * surplus
            assert 10 * area >= cost, (first, second, times, horizon)
            smallest_ratio = min(smallest_ratio, area / cost)
            patterns[len(vertices), len(vertices & walls)] += 1
    assert set(patterns) == {(3, 0), (3, 1), (4, 0), (4, 1), (4, 2)}
    print(f"Exact void-area inequalities: {sum(patterns.values())}; "
          f"minimum observed V/cost: {smallest_ratio:.6f} (required 0.1)")


def finite_gap_mean(length, mesh):
    """First-car split recursion for the expected number with g >= 1-1/L."""
    # Keep the threshold fixed at that of the ORIGINAL interval for all
    # descendants. For s<1 there is just one gap. Integrate that step
    # analytically so its discontinuities introduce no quadrature error.
    lower = 1 - 1 / length
    primitive = array("d", (max(0.0, i / mesh - lower) for i in range(mesh + 1)))
    previous_mean = 0.0  # right limit at s=1
    for i in range(mesh + 1, length * mesh + 1):
        # Uniform first car leaves lengths U and s-1-U.
        mean = 2 * primitive[i - mesh] / ((i - mesh) / mesh)
        primitive.append(primitive[-1] + (mean + previous_mean) / (2 * mesh))
        previous_mean = mean
    return previous_mean


def check_gap_normalization():
    for length in (8, 16, 32, 64, 128, 256):
        coarse = finite_gap_mean(length, 1024)
        fine = finite_gap_mean(length, 2048)
        assert abs(fine - coarse) < 2e-7
        # This finite list checks the magnitude and normalization, not an
        # asymptotic theorem. The wall gaps are included in the recursion.
        residual = length * (fine - RATE)
        assert abs(residual) < 2, (length, fine, residual)
        print(f"L={length:3d} finite mean={fine:.9f}, "
              f"L*(mean-exp(-2 gamma))={residual:.6f}")


if __name__ == "__main__":
    check_void_cost()
    check_gap_normalization()

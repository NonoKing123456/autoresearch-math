"""Check the first-hit rule and the isolation condition in Section 2.

Run with python verify/check_isolation.py (standard library).
"""

from collections import Counter
from itertools import permutations, product
from math import inf


def history(x, v, start, stop):
    """Map each original label to (twice death time, partner), or (inf, None)."""
    labels = range(start, stop)
    outcome = {i: (inf, None) for i in labels}
    meetings = sorted((2 * (x[j] - x[i]) // (v[i] - v[j]), i, j)
                      for j in labels for i in range(start, j) if v[i] > v[j])
    for time, i, j in meetings:
        if outcome[i][0] == outcome[j][0] == inf:
            outcome[i] = time, j
            outcome[j] = time, i
    return outcome


def check(x, v, counts):
    n = len(v)
    full = history(x, v, 0, n)
    for target, speed in enumerate(v):
        if speed != 0:
            continue
        left = history(x, v, 0, target)
        right = history(x, v, target + 1, n)
        arrivals = [(2 * abs(x[i] - x[target]), i)
                    for side, direction in ((left, 1), (right, -1))
                    for i in side if v[i] == direction and side[i][0] == inf]
        time, hitter = min(arrivals, default=(inf, None))
        assert full[target] == (time, hitter), (x, v, target)
        if hitter is None:
            continue
        from_left = hitter < target
        winning, other = (left, right) if from_left else (right, left)
        same = all(full[i] == other[i] for i in other)
        if hitter != (0 if from_left else n - 1):
            counts["outside particle changes history"] += int(not same)
            continue
        assert [i for i in winning if winning[i][0] == inf] == [hitter]
        assert all(full[i][0] < time for i in winning if i != hitter)
        assert same, (x, v, target, hitter)
        counts["endpoint hits from left" if from_left else "endpoint hits from right"] += 1


if __name__ == "__main__":
    v = (1, 1, 0, -1)
    for x, doubled_time in [((1, 3, 4, 9), 8), ((1, 2, 3, 6), 5)]:
        full = history(x, v, 0, 4)
        assert full[2] == (2, 1) and full[3] == (doubled_time, 0)
        assert history(x, v, 3, 4)[3] == (inf, None)

    counts = Counter()
    for n in range(1, 7):
        # Distinct powers of two prevent equality of disjoint gap sums.
        for gaps in permutations(2**i for i in range(n - 1)):
            positions = [0]
            for gap in gaps:
                positions.append(positions[-1] + gap)
            for velocities in product((-1, 0, 1), repeat=n):
                check(positions, velocities, counts)
    assert counts["endpoint hits from left"] == counts["endpoint hits from right"] > 0
    assert counts["outside particle changes history"] > 0
    print("All checks passed through n=6.", dict(counts))

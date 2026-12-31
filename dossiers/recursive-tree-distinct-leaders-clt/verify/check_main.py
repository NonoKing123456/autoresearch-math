"""Independent finite checks for PROOF_NOTE.md. Run with Python 3, no packages."""

from itertools import product
from math import exp, log
from random import Random
from statistics import mean, variance


H = log(2)


def check_tree(n):
    """Compare direct tie-breaking and level winners at every prefix."""
    total = 0
    for parents in product(*(range(i) for i in range(1, n))):
        counts = [0] * n
        reached = [0] * n
        seen = {0}
        records = [0]
        for i, p in enumerate(parents, 1):
            counts[p] += 1
            reached[p] = i
            if counts[p] == len(records):
                records.append(p)
            leader = max(range(i + 1), key=lambda j: (counts[j], -reached[j]))
            seen.add(leader)
            assert leader == records[-1] and seen == set(records)
        total += 1
    print(f"Checked {total} parent sequences through n={n}, including all prefixes")


def sample_window(rng, size):
    """Sample all winners exactly by revealing increasing Poisson regions.

    At mass m the region consists of paths with min position <= log(m).
    Partition each added layer by the first time at or below its new ceiling.
    Each piece comes from an independent PPP at that time, thinned by
    rejecting earlier hits and visits to the already generated region.
    Keep each full path's scores, even above the current ceiling. A level
    is certified only once its best score is at or below a completed ceiling.
    """
    best = [float("inf")] * size
    labels = [None] * size
    label = 0
    old = -float("inf")
    mass = 8
    while max(best) > old:
        high = log(mass)
        for t in range(size):
            z = rng.expovariate(1)
            while z <= mass:
                path = [0.0] * size
                path[t] = log(z)
                z += rng.expovariate(1)
                if path[t] <= old:
                    continue
                for j in range(t - 1, -1, -1):
                    path[j] = path[j + 1] + H - rng.expovariate(2)
                    if path[j] <= high:
                        break
                else:
                    for j in range(t + 1, size):
                        path[j] = path[j - 1] + rng.expovariate(1) - H
                    if min(path) <= old:
                        continue
                    label += 1
                    for j, value in enumerate(path):
                        if value < best[j]:
                            best[j] = value
                            labels[j] = label
        old = high
        mass *= 2
    return labels, best


def check_particles(reps=400, n=96):
    rng = Random(20261229)
    repeat, minima, ranges, rates, endpoints = [], [], [], [], []
    for _ in range(reps):
        w, low = sample_window(rng, 2 * n)
        minima.append(mean(map(exp, low)))
        repeat.append(mean(x == y for x, y in zip(w, w[1:])))
        r = len(set(w[:n]))
        last = sum(w[t] not in w[t + 1:] for t in range(n))
        overlap = len(set(w[:n]) & set(w[n:]))
        assert r - last == overlap
        ranges.append(r)
        rates.append(last / (n * H))
        endpoints.append(overlap)
    # Replicates are independent. Levels inside a replicate are dependent.
    for name, samples, target in [
        ("mean exp(min)", minima, 1),
        ("adjacent repeat", repeat, H),
    ]:
        se = (variance(samples) / reps) ** 0.5
        print(f"{name} = {mean(samples):.5f}, target {target:.5f}, SE {se:.5f}")
        assert abs(mean(samples) - target) < 6 * se
    print(f"Finite-window diagnostics over {reps} samples of length {2*n}")
    print(f"last visits / ({n} ln 2) = {mean(rates):.5f}")
    print(f"variance of range / ({n} ln 2) = {variance(ranges)/(n*H):.5f}")
    print(f"mean distinct winners in both halves = {mean(endpoints):.5f}")


if __name__ == "__main__":
    check_tree(9)
    check_particles()

"""Independent finite-torus and four-dimensional profile checks, standard library only."""
from collections import Counter
from functools import lru_cache
from itertools import combinations, product
from math import cos, exp, expm1, fsum, log, pi, sqrt
from random import Random


@lru_cache(maxsize=None)
def poisson_weights(duration):
    weights = [exp(-duration)]
    while True:
        j = len(weights)
        next_weight = weights[-1] * duration / j
        if j > duration and next_weight / (1 - duration / (j + 1)) < 1e-16:
            return weights
        weights.append(next_weight)


def visit_law(neighbors, targets, deadlines):
    """Propagate the joint law of position and the mask of deadlines met."""
    size = len(neighbors)
    masks = 1 << len(targets)
    state = [[0.0] * size for _ in range(masks)]
    start_mask = sum(1 << i for i, x in enumerate(targets) if x == 0)
    state[start_mask][0] = 1.0
    start = 0.0
    degree = len(neighbors[0])
    for end in sorted(set(deadlines)):
        duration = end - start
        start = end
        bits = [0] * size
        for i, (x, deadline) in enumerate(zip(targets, deadlines)):
            if deadline >= end:
                bits[x] |= 1 << i
        total = [[0.0] * size for _ in range(masks)]
        for jumps, weight in enumerate(poisson_weights(duration)):
            if jumps:
                advanced = [[0.0] * size for _ in range(masks)]
                for mask, layer in enumerate(state):
                    for x, row in enumerate(neighbors):
                        advanced[mask | bits[x]][x] += sum(layer[y] for y in row) / degree
                state = advanced
            for mask, layer in enumerate(state):
                for x, p in enumerate(layer):
                    total[mask][x] += weight * p
        state = total
    law = [fsum(layer) for layer in state]
    assert abs(fsum(law) - 1) < 3e-13
    return law


def finite_checks(n, d):
    sites = list(product(range(n), repeat=d))
    index = {x: j for j, x in enumerate(sites)}
    origin = (0,) * d
    antipode = (n // 2,) * d

    def move(x, i, step):
        return x[:i] + ((x[i] + step) % n,) + x[i + 1:]

    def difference(x, y):
        return tuple((a - b) % n for a, b in zip(x, y))

    neighbors = [[index[move(x, i, step)] for i in range(d) for step in (-1, 1)]
                 for x in sites]
    rates = [fsum(1 - cos(2 * pi * j / n) for j in freq) / d for freq in sites]

    @lru_cache(maxsize=None)
    def occupation(x, t):
        terms = []
        for freq, rate in zip(sites, rates):
            phase = sum(a * b for a, b in zip(x, freq)) % n
            integrated = -expm1(-rate * t) / rate if rate else t
            terms.append(cos(2 * pi * phase / n) * integrated)
        return fsum(terms) / len(sites)

    @lru_cache(maxsize=None)
    def hit(x, t):
        return visit_law(neighbors, [index[x]], [t])[1]

    rng = Random(n * 100 + d)
    triples = [(origin, antipode, move(antipode, 0, 1))]
    triples.extend(tuple(rng.sample(sites, 3)) for _ in range(3))
    tol = 2e-12
    cases = 0
    for targets in triples:
        for times in ((0, 0, 0), (0, n, n * n - n), (n, 0.5, n), (n * n - n,) * 3):
            law = visit_law(neighbors, list(map(index.get, targets)), times)
            marginals = [fsum(v for m, v in enumerate(law) if m & (1 << i)) for i in range(3)]
            for i, (x, t) in enumerate(zip(targets, times)):
                assert abs(marginals[i] - hit(x, t)) < tol
                assert occupation(x, t) <= marginals[i] * occupation(origin, t) + tol
                assert marginals[i] * occupation(origin, n) <= occupation(x, t + n) + tol
            for i, j in combinations(range(3), 2):
                x, y = targets[i], targets[j]
                both = fsum(v for m, v in enumerate(law) if m & (1 << i) and m & (1 << j))
                # After the first hit the second site's own deadline is available.
                offset = difference(x, y)
                assert both <= (marginals[i] * hit(offset, times[j])
                                + marginals[j] * hit(offset, times[i]) + tol)
                t = min(times[i], times[j])
                union = marginals[i] + marginals[j] - both
                assert occupation(x, t) + occupation(y, t) <= (
                    union * (occupation(origin, t) + occupation(offset, t)) + tol)
            # Directly aggregate hit masks of three independent walkers.
            multi = [1.0] + [0.0] * 7
            for _ in range(3):
                combined = [0.0] * 8
                for m, p in enumerate(multi):
                    for q, v in enumerate(law):
                        combined[m | q] += p * v
                multi = combined
            for subset in range(1, 8):
                avoided = fsum(p for m, p in enumerate(law) if not m & subset)
                actual = fsum(p for m, p in enumerate(multi) if not m & subset)
                assert abs(actual - avoided ** 3) < tol
            cases += 1
    print(f"d={d} n={n}: {cases} triples with deadline and occupation checks passed")


def image_costs(r):
    # d=4: each image integrates to (4/pi^2) exp(-cost/s)/cost.
    squared = [[(0.5 + offset + j) ** 2 for j in range(-3, 3)] for offset in r]
    return Counter(2 * fsum(coords) for coords in product(*squared))


def log_integrated(costs, beta_L, s):
    least = min(costs)
    residual = fsum(count * exp(-(cost - least) / s) / cost
                    for cost, count in costs.items())
    g4 = 1.2394671218484817
    return beta_L - least / s + log(4 * residual / (pi ** 2 * g4))


def check_profile(beta, L):
    h = 2 * beta ** 2 * L ** 3
    D = 4 * L - 2 * log(h / pi)
    center = image_costs((0.0,) * 4)
    lo, hi = 1 / (beta * L), 4 / (beta * L)
    assert log_integrated(center, beta * L, lo) < log(D) < log_integrated(center, beta * L, hi)
    for _ in range(65):
        mid = (lo + hi) / 2
        if log_integrated(center, beta * L, mid) < log(D):
            lo = mid
        else:
            hi = mid
    errors = []
    for y, z in [((0, 0, 0, 0), -1.0), ((1.5, 0, 0, 0), 0.0),
                 ((1.0, -0.75, 0.5, -0.25), 1.25)]:
        costs = image_costs(tuple(v / sqrt(h) for v in y))
        s = (lo + hi) / 2 + z / h
        # The omitted 1D Gaussian tails start beyond distance 3 and
        # decrease geometrically for these parameters.
        assert s < 0.025 and max(abs(v / sqrt(h)) for v in y) < 0.01
        excess = D * expm1(log_integrated(costs, beta * L, s) - log(D))
        errors.append(abs(excess - z - fsum(v * v for v in y)))
    return max(errors)


if __name__ == "__main__":
    for side, dimension in [(2, 3), (3, 3), (4, 3), (3, 4), (2, 5)]:
        finite_checks(side, dimension)
    for exponent in (0.25, 1.0, 7.0):
        errors = [check_profile(exponent, L) for L in (1000, 10000, 50000)]
        assert errors[0] > errors[1] > errors[2] and errors[-1] < 0.01, errors
        print(f"d=4 beta={exponent}: maximum integrated-profile errors {errors}")

"""Finite checks for Lemmas 5 and 8. Run with python -B verify/check_transfer.py."""

from fractions import Fraction
from heapq import heappop, heappush
from itertools import product
from math import log, prod
from random import Random


def check_conditional_variance():
    # Fix the even data. Different odd levels can share either of two new
    # labels or pick one of the even winners. Vary probabilities by level.
    for m in range(1, 7):
        evens = [j % 2 for j in range(m + 1)]
        laws = []
        for j in range(m):
            weights = [j + 1, m - j, 2, 1 + j % 3]
            laws.append([Fraction(w, sum(weights)) for w in weights])
        p = [row[evens[j]] for j, row in enumerate(laws)]
        er = er2 = ez = ez2 = erz = witness = Fraction(0)
        for odds in product(range(4), repeat=m):
            weight = prod(row[w] for row, w in zip(laws, odds))
            r = len(set(evens).union(odds))
            z = sum(p[j] - (w == evens[j]) for j, w in enumerate(odds))
            er += weight * r
            er2 += weight * r * r
            ez += weight * z
            ez2 += weight * z * z
            erz += weight * r * z
            witness += weight * sum(p[j] for j, w in enumerate(odds)
                                    if w not in evens and odds.count(w) == 1)
        assert ez == 0 and ez2 == sum(x * (1 - x) for x in p)
        assert erz == witness > 0
        assert witness**2 <= (er2 - er**2) * ez2
    print("Conditional covariance and variance bound passed for 1 to 6 odd levels")


def check_endpoints(rng, n):
    # Reveal a common array of clocks lazily. Continue past size n until
    # all needed minima are certified by monotonicity of the starting times.
    h = log(2)
    starts, positions, rows, degrees, race, leaders = [], [], [], [], [], []
    birth = mass = 0.0
    top = 0
    seen = {0}
    levels = None

    def arrival(i, k):
        row = rows[i]
        while len(row) <= k:
            row.append(row[-1] + rng.expovariate(1))
        return row[k]

    while True:
        mass += rng.expovariate(1)
        x = log(mass)
        if levels is not None and birth > tree_limit and x > particle_limit:
            break
        i = len(rows)
        starts.append(birth)
        positions.append(x)
        rows.append([0.0])
        degrees.append(0)
        heappush(race, (birth + arrival(i, 1), i))
        if i < n:
            leaders.append((top, len(seen)))
        if i + 1 == n:
            levels = max(top, n.bit_length() - 1)
            tree_limit = min(b + arrival(j, levels) for j, b in enumerate(starts))
            particle_limit = min(y + arrival(j, levels) for j, y in enumerate(positions))
        birth, parent = heappop(race)
        degrees[parent] += 1
        if degrees[parent] > top:
            top = degrees[parent]
            seen.add(parent)
        heappush(race, (starts[parent] + arrival(parent, degrees[parent] + 1), parent))

    def winners(offsets):
        return [min((b + arrival(i, k), i) for i, b in enumerate(offsets))
                for k in range(levels + 1)]

    tree = winners(starts)
    particles = winners(positions)
    # The finite suprema suffice because all tested minimizers were revealed.
    K = sum(max(abs(b - log(i + 1)) for i, b in enumerate(offsets))
            for offsets in (starts, positions))
    for size, (degree, count) in enumerate(leaders, 1):
        cutoff = size.bit_length() - 1
        errors = 0
        for k, ((tau, _), (score, _)) in enumerate(zip(tree, particles)):
            assert (tau <= starts[size - 1]) == (k <= degree)
            if (k <= degree) != (k <= cutoff):
                errors += 1
                assert abs(k * h - log(size)) <= 2 * K + abs(score - k * h) + 1e-12
        assert errors == abs(degree - cutoff)
        mismatches = sum(i != j for (_, i), (_, j) in zip(tree, particles))
        particle_count = len({j for _, j in particles[:cutoff + 1]})
        assert abs(count - particle_count) <= errors + mismatches


if __name__ == "__main__":
    check_conditional_variance()
    rng = Random(20261231)
    for _ in range(64):
        check_endpoints(rng, 257)
    print("Endpoint and distinct-count inequalities passed at all 16,448 prefixes")

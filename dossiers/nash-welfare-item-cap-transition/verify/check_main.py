"""Exact sanity checks for PROOF_NOTE.md. Run with Python 3, no dependencies."""

from fractions import Fraction as Q
from itertools import product
from math import prod
from random import Random


def check_partitions():
    # Work in units of c, so even the exact transition points use rationals.
    cases = 0
    for b in range(1, 13):
        for multiplier in [Q(99, 100), Q(1), Q(101, 100)]:
            c2 = multiplier / (b * (b + 1))
            values = {j: j / (1 + j * (j - 1) * c2) for j in range(1, 50)}
            optimum = max(values.values())  # F/c
            indices = {j for j in values if values[j] == optimum}
            expected = {b, b + 1} if multiplier == 1 else {b if multiplier > 1 else b + 1}
            assert indices == expected
            a = c2 * optimum  # Fc
            for size in (67, b * (b + 1)):
                # Directly evaluate the objective at its possible maximizers
                # y=x/c, then optimize over all partitions of the grid.
                weights = [Q(0)]
                for t in range(1, size):
                    odds = Q(t, size - t)
                    weights.append(max(max(0, 1 - a * y) * min(1, y * odds)
                                       for y in (Q(0), 1 / (2 * a), 1 / odds)))
                weights.append(Q(1))
                dp = [Q(0)]
                for total in range(1, size + 1):
                    dp.append(max(dp[total - t] + weights[t] for t in range(1, total + 1)))
                assert dp[size] <= optimum
                if any(size % j == 0 for j in indices):
                    assert dp[size] == optimum
                cases += 1
    print(f"Scalar partition optima checked on {cases} grids, including 12 transitions.")


def check_constructions():
    rng = Random(197)
    count = 0
    for b, k, n in [(1, 4, 29), (2, 5, 36), (3, 7, 48), (4, 9, 60), (5, 11, 84)]:
        # Choose c=sqrt(n)/k. Use integer values scaled by k^2 n^2.
        m = (b * n + k - b - 1) // (k - b)
        p = n - k - m
        scale = k * k * n * n
        d, eta = scale // k, k * k
        e = (b - 1) * d if b > 1 else eta
        assert 0 < eta <= d and k * d == scale and p > 0
        groups = [g // (k - b) for g in range(b * p)]
        rng.shuffle(groups)
        assert max(groups) < m
        for value in [b * eta] + [e + groups.count(i) * d for i in range(m)]:
            common, remainder = divmod(scale - value, k)
            assert remainder == 0 and 0 <= common <= d
        # The common goods are forced. Exclusive goods always go to
        # their only valuer at a positive optimum. For every other good
        # enumerate both positive valuers, keeping product ties.
        initial = (b * eta) ** p * e ** m
        ties = 0
        for mask in range(1 << (b * p)):
            owners = [b * eta] * p
            specialists = [e] * m
            for g, group in enumerate(groups):
                if mask >> g & 1:
                    owners[g // b] -= eta
                    specialists[group] += d
            result = prod(owners) * prod(specialists)
            assert result <= initial
            if result == initial:
                ties += 1
                assert sum(owners) + sum(specialists) >= p * b * eta + m * e
            count += 1
        assert ties == 1 if b == 1 else ties > 1
    print(f"Checked {count} personal-good assignments for b=1,...,5.")


def check_exchanges():
    # Lemma 2 alone works for every 0<tau<1/16. Choose it independently
    # of n so four-agent examples can exercise a nonempty discounted set.
    tau, root = Q(1, 32), 2
    rng = Random(291)
    agents = range(4)
    tested = discounted = 0
    for _ in range(100):
        # A forced common good, followed by six goods with varied values.
        raw = [[1, 0, 0, 0, 0, 0, 0]]
        for i in range(1, 4):
            raw.append([10**6 if i == 1 else rng.randrange(10)]
                       + [rng.choice([0, 1, 2, 5, 10, 20]) for _ in range(6)])
        if any(sum(row[1:]) == 0 for row in raw[1:]):
            continue
        v = [[Q(x, sum(row)) for x in row] for row in raw]
        goods = range(7)
        best = [max(agents, key=lambda i: v[i][g]) for g in goods]
        optimum, winners = 0, []
        # Row normalization multiplies every product by the same constant.
        for assignment in product(agents, repeat=6):
            owner = (0,) + assignment
            pay = [0] * 4
            for g, j in enumerate(owner):
                pay[j] += raw[j][g]
            score = prod(pay)
            if score > optimum:
                optimum, winners = score, []
            if score == optimum and score:
                winners.append(owner)
        for owner in winners:
            bundles = [[sum((v[i][g] for g in goods if owner[g] == j), Q(0))
                        for j in agents] for i in agents]
            u = [bundles[i][i] for i in agents]
            small = {j for j in agents if u[j] <= tau**2 / root}
            w = [Q(0)] * 4
            for g, j in enumerate(owner):
                i = best[g]
                if j in small and v[i][g] >= tau * v[j][g] / (root * u[j]):
                    w[i] += v[i][g]
            target = {i for i in agents if i not in small and w[i] >= tau}
            d = [16 * tau if i in target else Q(1) for i in agents]
            q = [d[i] * u[i] for i in agents]
            edges = [{j for j in agents if d[i] * bundles[i][j] > q[j]} for i in agents]
            reached = set(small)
            for _ in agents:
                reached = reached.union(*(edges[i] for i in reached))
            sinks = {i for i in agents if not edges[i]}
            assert sinks - target and not (sinks & reached & target)
            assert sum(q) >= 1
            tested += 1
            discounted += bool(target)
    assert discounted > 0
    print(f"Checked {tested} Nash maximizers, {discounted} with nonempty T.")


if __name__ == "__main__":
    check_partitions()
    check_constructions()
    check_exchanges()

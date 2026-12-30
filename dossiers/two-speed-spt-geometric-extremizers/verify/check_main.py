"""Exact sanity checks for PROOF_NOTE.md. Run with Python 3, no dependencies."""

from fractions import Fraction as Q
from itertools import combinations_with_replacement
from math import gcd


def slots(a, b, count):
    # Speed a/b. Merge by sorting enough entries from each list, keeping ties.
    return sorted([Q(i) for i in range(1, count + 1)]
                  + [Q(i * b, a) for i in range(1, count + 1)])[:count]


def check_speed(a, b):
    s = Q(a, b)
    t, q = 1 + s, 1 - 1 / s
    length = a + b
    values = slots(a, b, length + 2)
    # a_{k+length} = a_k + b. Sum the geometric blocks exactly.
    block, power = 0, 1
    for v in values[:length]:
        block += power * v
        power *= q
    series = (block + b * s * power) / (1 - power)
    ratio = s / series
    assert ratio > 1

    # The same shift gives u_length = u_0 + s*(ratio-1)*length.
    drift = s * (ratio - 1)
    u = [None] * (length + 1)
    u[length] = drift * length
    for k in range(length, 0, -1):
        u[k - 1] = q * u[k] - (k + 1 - t * ratio * values[k - 1])
    assert u[0] == 0
    u.extend([u[1] + drift * length, u[2] + drift * length])
    errors = [0] + [t * v - k for k, v in enumerate(values, 1)]
    for k, error in enumerate(errors):
        x = k % t
        assert error == min(x / s, t - x)
        assert u[k] >= drift * (k + error) - error, (s, k)
        if k:
            assert u[k] - u[k - 1] <= 1
            assert s * errors[k - 1] + error <= s
    for i in range(length):
        x, y, z = u[i:i + 3]
        assert s + y + s * x >= 0
        assert 2 * s - 1 + z + y + (s - 1) * x >= 0
    return ratio


def check_instances(a, b, ratio):
    # Jobs appear in increasing size and ties are broken by index.
    # Multiply all times by a, giving integer costs for integer jobs.
    nmax = 7
    weights = [a * v for v in slots(a, b, nmax)]
    instances = equilibria = 0
    for n in range(1, nmax + 1):
        for jobs in combinations_with_replacement(range(1, 5), n):
            instances += 1
            costs = []
            for mask in range(1 << n):
                loads = [0, 0]
                times = []
                for j, p in enumerate(jobs):
                    slow = (mask >> j) & 1
                    loads[slow] += (a if slow else b) * p
                    times.append(loads[slow])
                costs.append(times)
            opt = min(map(sum, costs))
            assert opt == sum(p * v for p, v in zip(reversed(jobs), weights))
            found = False
            for mask, times in enumerate(costs):
                if all(c <= costs[mask ^ (1 << j)][j] for j, c in enumerate(times)):
                    found = True
                    equilibria += 1
                    assert sum(times) <= ratio * opt, (a, b, jobs, mask)
            assert found
    return instances, equilibria


def main():
    speeds = {(a, b) for a in range(2, 49) for b in range(1, a) if gcd(a, b) == 1}
    speeds.update([(101, 100), (100, 1), (99, 50), (101, 50), (157, 99)])
    sample = {(101, 100), (5, 4), (3, 2), (157, 99), (5, 3),
              (2, 1), (5, 2), (3, 1), (7, 1), (100, 1)}
    instances = equilibria = 0
    for a, b in sorted(speeds):
        ratio = check_speed(a, b)
        if (a, b) in sample:
            n, m = check_instances(a, b, ratio)
            instances += n
            equilibria += m
    print(f"Passed exact slot and potential checks for {len(speeds)} speeds.")
    print(f"Checked {instances} instances and {equilibria} equilibria at {len(sample)} speeds.")


if __name__ == "__main__":
    main()

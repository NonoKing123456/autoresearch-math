"""Independent audit of PROOF_NOTE.md. Run with python verify/audit_a_check.py."""

from collections import defaultdict
from fractions import Fraction as Q
from math import prod
from random import Random


def positive_sites(k):
    return range(1 if k % 2 else 2, k + 1, 2)


def mark(k, x, marked):
    # Reflection-invariant observations at different times on both path segments.
    return 1 + int(marked and (abs(x) + 2 * k) % 7 in (1, 4))


def reflected_oracle(n, a, marked):
    """Integer path counts on the unrestricted line. Antisymmetry kills at zero."""
    p, q = a.as_integer_ratio()
    prefix = {1: {1: mark(1, 1, marked), -1: -mark(1, -1, marked)}}
    for k in range(1, n - 1):
        row = defaultdict(int)
        for x, mass in prefix[k].items():
            for delta in (-1, 1):
                y = x + delta
                row[y] += mass * (q * k + delta * p * x) * mark(k + 1, y, marked)
        assert row[0] == 0
        prefix[k + 1] = {x: mass for x, mass in row.items() if mass}

    # Includes the last down step, but excludes the mark at the current vertex.
    suffix = {n - 1: {1: q * (n - 1) - p, -1: p - q * (n - 1)}}
    for k in range(n - 2, 0, -1):
        row = {}
        for x in range(-k, k + 1, 2):
            row[x] = sum((q * k + delta * p * x) * mark(k + 1, x + delta, marked)
                         * suffix[k + 1].get(x + delta, 0) for delta in (-1, 1))
        assert all(mass == -row[-x] for x, mass in row.items())
        suffix[k] = row
    denominator = prod(2 * q * k for k in range(1, n))
    return prefix, suffix, denominator


def split_test(n, a, marked):
    prefix, suffix, denominator = reflected_oracle(n, a, marked)
    forward = {1: {1: Q(mark(1, 1, marked))}}
    for k in range(1, n - 1):
        row = defaultdict(Q)
        for x, mass in forward[k].items():
            for delta in (-1, 1):
                y = x + delta
                if y:
                    weight = (x + delta) * (k + delta * a * x) / (2 * x * (k + a))
                    row[y] += mass * weight * mark(k + 1, y, marked)
        forward[k + 1] = row

    backward = {1: Q(1)}
    rho = (1 - a / (n - 1)) / 2
    normalizer = rho * prod(1 + a / k for k in range(1, n - 1))
    lost = Q(0)
    for m in range(n - 1, 2, -1):
        for x in positive_sites(m):
            direct = Q(prefix[m].get(x, 0) * suffix[m].get(x, 0), denominator)
            joined = normalizer * forward[m].get(x, 0) * backward.get(x, 0) / x**2
            assert joined == direct, (n, a, marked, m, x)
        if m == 3:
            break
        k = m - 1
        row = defaultdict(Q)
        for y, mass in backward.items():
            weights = [(1 + Q(delta, y)) * (k - a - delta * a * y) / (2 * (k - 2 * a))
                       for delta in (-1, 1)]
            assert sum(weights) == 1 and min(weights) >= 0
            for x, weight in zip((y - 1, y + 1), weights):
                if x == 0:
                    assert weight == 0
                elif x > k:
                    assert y == m and x == k + 2
                    lost += weight * mass
                else:
                    row[x] += weight * mass * mark(m, y, marked)
        backward = row
        if not marked:
            assert sum(backward.values()) + lost == 1
        normalizer *= (1 - 2 * a / k) / (1 + a / k)
    return lost


def critical_generator_test():
    # At a=1/2, L times the square is exactly x^2/j. Check the drift after
    # multiplying its increment by the next index, including small j and x near j.
    for j in (*range(1, 90), 10**4 + 1, 10**12):
        sites = set(positive_sites(j)) if j < 90 else {1 + (j % 2 == 0), j // 2, j - 2, j}
        for x in sites:
            if x % 2 != j % 2:
                continue
            for direction in (1, -1):
                if direction == -1 and (j < 4 or x == j):
                    continue
                drift = Q(0)
                second = Q(0)
                for delta in (-1, 1):
                    y = x + delta
                    if direction == 1:
                        probability = Q(y * (2 * j + delta * x), x * (4 * j + 2))
                    else:
                        probability = Q(y * (2 * (j - 1) - delta * y), 4 * x * (j - 2))
                    jump = y**2 - Q((j + direction) * x**2, j)
                    drift += probability * jump
                    second += probability * jump**2
                if direction == 1:
                    expected = 3 - Q(2 * j + x**2, j * (2 * j + 1))
                else:
                    expected = 3 + Q(j - 2 * x**2, j * (j - 2))
                assert drift == expected, (j, x, direction)
                # The squared signed height increment is 1, so the centered
                # second moment of the scaled square follows from the drift.
                shift = 1 - Q(direction * x**2, j)
                assert second == 4 * x**2 + 2 * shift * drift - shift**2


def log_concavity_test(rng):
    # Include zeros from truncating the input, both signs of affine slope,
    # zero coefficients at the edges, and supports consisting of a single site.
    for _ in range(800):
        n = rng.randrange(3, 25)
        left = rng.randrange(n)
        right = rng.randrange(left, n)
        values = [Q(0)] * n
        values[left] = Q(1)
        ratios = sorted((Q(rng.randrange(1, 10), rng.randrange(1, 10))
                         for _ in range(right - left)), reverse=True)
        for i, ratio in enumerate(ratios, left):
            values[i + 1] = values[i] * ratio
        endpoints = [rng.randrange(6) for _ in range(4)]
        padded = [Q(0), *values, Q(0)]
        result = []
        for i in range(n + 1):
            alpha = (n - i) * endpoints[0] + i * endpoints[1]
            beta = (n - i) * endpoints[2] + i * endpoints[3]
            result.append(alpha * padded[i] + beta * padded[i + 1])
        assert all(v**2 >= u * w for u, v, w in zip(result, result[1:], result[2:]))


if __name__ == "__main__":
    rng = Random(923781)
    parameters = {Q(2, 5), Q(1, 2), Q(3, 5)}
    parameters.update(Q(rng.randrange(400, 601), 1000) for _ in range(6))
    for a in sorted(parameters):
        for n in (4, 6, 8, 12, 20, 32):
            for marked in (False, True):
                loss = split_test(n, a, marked)
                if n == 32:
                    assert loss > 0
    print(f"Signed reflection agrees at every split height for {len(parameters)} parameters and six horizons.")
    critical_generator_test()
    print("Both square-increment moments agree exactly, including active sites near the reverse boundary.")
    log_concavity_test(rng)
    print("All 800 randomized affine log-concavity checks passed.")

"""Independent audit of the plane-tree proof. Run with ordinary Python 3."""

import cmath
from collections import Counter
from fractions import Fraction
from math import comb


def shapes(k):
    return comb(2 * k - 2, k - 1) // k


def tree_words(n):
    # A matched root pair encloses any Dyck word with n-1 pairs.
    def dyck(prefix, openings, depth):
        if openings == depth == 0:
            yield "(" + prefix + ")"
        if openings:
            yield from dyck(prefix + "(", openings - 1, depth + 1)
        if depth:
            yield from dyck(prefix + ")", openings, depth - 1)

    yield from dyck("", n - 1, 0)


def enumerate_small(n):
    total = shapes(n)
    samples = [Counter() for _ in range(n + 1)]
    cutoff_moments = [[0, 0] for _ in range(n + 1)]
    for word in tree_words(n):
        starts = []
        groups = [[] for _ in range(n + 1)]
        for i, char in enumerate(word):
            if char == "(":
                starts.append(i)
            else:
                start = starts.pop()
                length = i + 1 - start
                groups[length // 2].append(word[start:i + 1])
        x = n
        for k, group in enumerate(groups):
            samples[k][tuple(group)] += 1
            x -= len(group)
            cutoff_moments[k][0] += x
            cutoff_moments[k][1] += x * x

    for k in range(1, n + 1):
        a = shapes(k)
        counts = Counter()
        distinct_sum = distinct_sq = excess_sum = excess_sq = 0
        for group, freq in samples[k].items():
            r, d = len(group), len(set(group))
            counts[r] += freq
            distinct_sum += d * freq
            distinct_sq += d * d * freq
            excess_sum += (r - d) * freq
            excess_sq += (r - d) ** 2 * freq
            assert r <= n // k
        assert sum(counts.values()) == total
        for group, freq in samples[k].items():
            assert freq * a ** len(group) == counts[len(group)], (n, k, group)
        if 2 * k > n:
            assert excess_sq == 0
            continue
        mu = Fraction(sum(r * f for r, f in counts.items()), total)
        factorial = Fraction(sum(r * (r - 1) * f for r, f in counts.items()), total)
        assert factorial <= mu * mu
        var_distinct = Fraction(distinct_sq, total) - Fraction(distinct_sum, total) ** 2
        var_excess = Fraction(excess_sq, total) - Fraction(excess_sum, total) ** 2
        if mu >= a:
            assert var_distinct <= a + a * a / mu
        assert var_excess <= 3 * (n // k) * mu / (2 * a)
    return cutoff_moments


def forest_moments(limit, m):
    # Each entry holds total count, sum of X, and sum of X^2.
    forest = [(1, 0, 0)]
    tree = [(0, 0, 0)]
    for n in range(1, limit + 1):
        count, first, second = forest[n - 1]
        if n > m:
            second += 2 * first + count
            first += count
        tree.append((count, first, second))
        count = first = second = 0
        for j in range(1, n + 1):
            a, b, c = tree[j]
            d, e, f = forest[n - j]
            count += a * d
            first += b * d + a * e
            second += c * d + 2 * b * e + a * f
        forest.append((count, first, second))
    return tree


def scaled_transforms(limit, m, s):
    # Direct weights at complex s, with 4^-n for both trees and forests.
    u = cmath.exp(s)
    tree = [0j]
    forest = [1]
    for n in range(1, limit + 1):
        tree.append(forest[-1] * (u if n > m else 1) / 4)
        forest.append(sum(tree[j] * forest[n - j] for j in range(1, n + 1)))
    return tree


def root_and_amplitude(m, s):
    u = cmath.exp(s)
    q = [0] + [shapes(j) / 4**j for j in range(1, m + 1)]

    def evaluate(w):
        h = 1 + (u - 1) * sum(v * w**j for j, v in enumerate(q))
        dq = sum(j * q[j] * w ** (j - 1) for j in range(1, m + 1))
        return h * h - u * w, 2 * h * (u - 1) * dq - u

    rho = 1
    for _ in range(12):
        value, derivative = evaluate(rho)
        rho -= value / derivative
    residual, derivative = evaluate(rho)
    assert abs(residual) < 1e-14 and abs(rho - 1) < 1 / m
    return rho, cmath.sqrt(-rho * derivative)


def main():
    small = {n: enumerate_small(n) for n in range(1, 12)}
    for m in range(12):
        for n, (count, first, second) in enumerate(forest_moments(11, m)[1:], 1):
            assert count == shapes(n)
            assert [first, second] == small[n][min(n, m)]
    print("Exact occupancy and all cutoff moments passed for n=1..11.")

    # Straddle each jump in floor(log_4 n), including its two adjacent sizes.
    boundaries = [power + shift for power in (16, 64, 256, 1024) for shift in (-1, 0, 1)]
    max_var_error = max_amplitude_error = 0
    for m in sorted({(n.bit_length() - 1) // 2 for n in boundaries}):
        sizes = [n for n in boundaries if (n.bit_length() - 1) // 2 == m]
        moments = forest_moments(max(sizes), m)
        c = Fraction(comb(2 * m, m), 4**m)
        v = ((4 * m + 1) * c * c - 1) / 2
        for n in sizes:
            count, first, second = moments[n]
            assert count == shapes(n)
            variance = Fraction(second * count - first * first, count * count)
            error = abs(variance / n - v)
            assert error < Fraction(m, n), (m, n, error)
            max_var_error = max(max_var_error, float(error))
        # Numerical spot checks on the boundary of the complex parameter disk.
        for direction in (1, -1, 1j, -1j, (3 + 4j) / 5):
            s = direction / m**2
            rho, amplitude = root_and_amplitude(m, s)
            transforms = scaled_transforms(max(sizes), m, s)
            for n in sizes:
                mgf = transforms[n] / float(Fraction(shapes(n), 4**n))
                normalized = rho**n * mgf
                error = abs(normalized - amplitude)
                assert error < m * m / n, (m, n, s, error)
                max_amplitude_error = max(max_amplitude_error, error)
    print(f"Checked {len(boundaries)} threshold cases. Maximum |Var(X)/n-v_m| "
          f"{max_var_error:.6g}, maximum complex amplitude error {max_amplitude_error:.6g}.")


if __name__ == "__main__":
    main()

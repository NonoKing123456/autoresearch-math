"""Exact small-tree checks and a large-n moment check. Uses only Python's stdlib."""

from collections import Counter
from decimal import Decimal, localcontext
from fractions import Fraction
from functools import cache
from math import comb


def b(j):
    return comb(2 * j, j)


def a(j):
    return b(j - 1) // j


@cache
def forests(n):
    # A tree is the tuple of its children. Each nonempty forest splits
    # uniquely into a first tree and the forest of its remaining siblings.
    if n == 0:
        return ((),)
    return tuple(
        (children,) + rest
        for size in range(1, n + 1)
        for children in forests(size - 1)
        for rest in forests(n - size)
    )


def collect(tree, by_size):
    size = 1 + sum(collect(child, by_size) for child in tree)
    by_size[size].append(tree)
    return size


def x_moments(n, m, number):
    """Differentiate the quadratic solution in u twice at 1, for n > m.

    With w=4z and Q=P_m(w/4), the first derivative above degree m is
    (w-2Q)/(4 sqrt(1-w)). The second is w(w-4Q+4Q^2)/(8(1-w)^(3/2)).
    Use ratios of central binomial coefficients to avoid enormous integers.
    """
    assert 1 <= m < n
    q = [number(0)] + [number(a(k)) / 4**k for k in range(1, m + 1)]
    ratios = [number(1)]
    for j in range(1, min(n, 2 * m + 1) + 1):
        i = n - j + 1
        ratios.append(ratios[-1] * (2 * i) / (2 * i - 1))

    def kernel(j):
        return (2 * (n - j) + 1) * ratios[j] if j <= n else number(0)

    first = ratios[1] - 2 * sum(q[i] * ratios[i] for i in range(1, m + 1))
    second = kernel(2)
    for i in range(1, m + 1):
        second -= 4 * q[i] * kernel(i + 1)
        for j in range(1, m + 1):
            second += 4 * q[i] * q[j] * kernel(i + j + 1)
    mean = first * (2 * n - 1) / 2
    factorial = second * (2 * n - 1) / 4
    return mean, factorial + mean - mean**2


def check(n):
    total = a(n)
    trees = forests(n - 1)
    assert len(trees) == len(set(trees)) == total
    samples = [Counter() for _ in range(n + 1)]
    statistics = [Counter() for _ in range(n + 1)]
    for tree in trees:
        by_size = [[] for _ in range(n + 1)]
        assert collect(tree, by_size) == n
        x = n
        distinct = sum(len(set(group)) for group in by_size)
        for k in range(1, n + 1):
            group = tuple(by_size[k])
            samples[k][group] += 1
            x -= len(group)
            statistics[k][x, distinct - x] += 1

    for k in range(1, n + 1):
        counts = Counter()
        for group, freq in samples[k].items():
            counts[len(group)] += freq
        # A given ordered tuple must have exactly the conditional uniform mass.
        for group, freq in samples[k].items():
            assert freq * a(k) ** len(group) == counts[len(group)]
        first = sum(r * f for r, f in counts.items())
        second = sum(r * (r - 1) * f for r, f in counts.items())
        assert 2 * first == a(k) * (b(n - k) + int(n == k))
        ell = max(n - 2 * k, 0)
        assert second == a(k) ** 2 * ell * b(ell)
        assert total * second <= first**2
        if k < n:
            mean, var = x_moments(n, k, Fraction)
            assert sum(x * f for (x, _), f in statistics[k].items()) == total * mean
            assert sum(x**2 * f for (x, _), f in statistics[k].items()) == total * (var + mean**2)

    m = (n.bit_length() - 1) // 2
    if m:
        def variance_per_vertex(variable):
            first = sum(variable(x, e) * f for (x, e), f in statistics[m].items())
            second = sum(variable(x, e)**2 * f for (x, e), f in statistics[m].items())
            return (second * total - first**2) / (total**2 * n)

        print(f"{n:2} {total:6}  {variance_per_vertex(lambda x, e: x+e):.7f}"
              f"  {variance_per_vertex(lambda x, e: x):.7f}"
              f"  {variance_per_vertex(lambda x, e: e):.7f}")


if __name__ == "__main__":
    print(" n  trees  Var(D)/n   Var(X)/n   Var(D-X)/n")
    for n in range(1, 13):
        check(n)
    print("Exact enumeration checks passed through n=12.")
    print("n=4^m     Var(X)/n       predicted v_m      difference")
    with localcontext() as ctx:
        ctx.prec = 130
        for m in (1, 2, 4, 8, 16, 32, 64):
            n = 4**m
            _, variance = x_moments(n, m, Decimal)
            predicted = (Decimal(2 * m) + Decimal("0.5")) * (Decimal(b(m)) / n)**2 - Decimal("0.5")
            print(f"{m:5}   {variance/n:.12f}   {predicted:.12f}   {variance/n-predicted:.4E}")

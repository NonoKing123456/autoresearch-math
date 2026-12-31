"""Finite exact checks for the tagged-depth construction. Standard library only."""

from fractions import Fraction as Q
from math import comb, factorial


def harmonic(n):
    return sum((Q(1, i) for i in range(1, n + 1)), Q(0))


def beta(i, j):
    return Q(factorial(i - 1) * factorial(j - 1), factorial(i + j - 1))


def check_depths(limit=32):
    # q[1] is the point mass at zero. Entries have indices 0 through m-1.
    q = {1: [Q(1)]}
    means = [Q(0)]
    for m in range(2, limit + 1):
        tree = [Q(0)] * m
        tagged = [Q(0)] * m
        rate = harmonic(m - 1)
        for i in range(1, m):
            # Ordered split, then choose a uniform leaf across both children.
            split_rate = comb(m, i) * beta(i, m - i) / 2
            assert split_rate == Q(m, 2 * i * (m - i))
            for child in (i, m - i):
                for k, prob in enumerate(q[child]):
                    tree[k + 1] += split_rate / rate * Q(child, m) * prob
            # At a tagged jump integrate the chance of losing i of the
            # m-1 companions against dv/v, independently of the tree recursion.
            loss_rate = comb(m - 1, i) * beta(i, m - i)
            assert loss_rate == Q(1, i)
            for k, prob in enumerate(q[m - i]):
                tagged[k + 1] += loss_rate / rate * prob
        assert tree == tagged and sum(tree) == 1
        q[m] = tree
        means.append(sum(k * prob for k, prob in enumerate(tree)))
        # For j >= 1, E sum W^j = integral exp(-H_j t) dt / j.
        # Apply inclusion-exclusion to the occupied gaps of m-1 draws.
        occupied = sum(
            (-1) ** (j + 1) * comb(m - 1, j) / (j * harmonic(j))
            for j in range(1, m)
        )
        assert means[-1] == occupied
    increments = [y - x for x, y in zip(means, means[1:])]
    assert all(x >= y >= 0 for x, y in zip(increments, increments[1:]))
    print(f"Exact split, tagged-depth, and occupancy checks passed through n={limit}.")


def check_cut(limit=32):
    for n in range(1, limit + 1):
        for p in (Q(1, 1000), Q(1, 5), Q(1, 2), Q(99, 100), Q(1)):
            weights = [
                comb(n - 1, j) * p**j * (1 - p) ** (n - 1 - j)
                for j in range(n)
            ]
            reciprocal = sum(Q(n, j + 1) * w for j, w in enumerate(weights))
            assert reciprocal == (1 - (1 - p) ** n) / p
            relative_mse = sum(
                ((j + 1) / (n * p) - 1) ** 2 * w for j, w in enumerate(weights)
            )
            assert relative_mse <= (n * p + 1) / (n * p) ** 2
            tagged_mass = sum(Q(j + 1, n) * w for j, w in enumerate(weights))
            assert tagged_mass == Q(1, n) + Q(n - 1, n) * p
    print(f"Exact tagged block checks passed through n={limit}.")


if __name__ == "__main__":
    check_depths()
    check_cut()

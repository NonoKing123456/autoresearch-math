"""Independent finite checks for PROOF_NOTE.md. Run with Python 3.10+.

All tree counts and changes of mean use integers and fractions. Only the
asymptotic predictions and comparisons with exponentials use floating point.
"""

from fractions import Fraction
from itertools import combinations, combinations_with_replacement
from math import comb, e, exp, factorial, prod
from random import Random


def direct_counts(adj):
    """Count by order via a Laplacian cofactor on every nonempty subset."""
    n = len(adj)
    counts = [0] * (n + 1)
    for k in range(1, n + 1):
        for vertices in combinations(range(n), k):
            rows = vertices[:-1]
            mat = [[len(adj[i].intersection(vertices)) if i == j
                    else -int(j in adj[i]) for j in rows] for i in rows]
            # Fraction-free elimination. A zero leading pivot in this
            # positive semidefinite matrix implies a zero determinant.
            previous = 1
            for h in range(k - 2):
                pivot = mat[h][h]
                if not pivot:
                    break
                for i in range(h + 1, k - 1):
                    for j in range(h + 1, k - 1):
                        value = mat[i][j] * pivot - mat[i][h] * mat[h][j]
                        mat[i][j], rem = divmod(value, previous)
                        assert rem == 0
                previous = pivot
            else:
                counts[k] += mat[-1][-1] if mat else 1
    return counts


def mean(counts):
    return Fraction(sum(k * c for k, c in enumerate(counts)), sum(counts))


def coefficient(adj, u, v):
    n = len(adj)
    assert v not in adj[u] and u != v
    b = [n / len(row) for row in adj]
    B = max(b)
    assert B <= 10 / 7
    h = [sum(b[j] for j in row) / n for row in adj]
    a = [bi * exp(-hi) for bi, hi in zip(b, h)]
    assert abs(sum(h) - n) < 1e-9
    assert sum(a) / n <= B / e + 1e-12
    for bi, hi, ai in zip(b, h, a):
        assert ai >= bi**2 * exp(-B) - 1e-12
        assert ai * e / B <= 1 - 7 * (hi - 1) / 6 + 1e-12
    f = (b[u] + b[v]) * (a[u] + a[v]) - sum(
        b[x]**2 * sum(a[j] for j in adj[x]) / n for x in (u, v))
    assert f >= (b[u]**2 + b[v]**2) * (2 * exp(-B) - B / e) - 1e-12
    return f


def block_graph(blocks, added=False):
    """Join two unions of cliques and the pair {0,1}."""
    labels = [(-1, 0), (-1, 0 if added else 1)]
    for group, (copies, size) in enumerate(blocks):
        for clique in range(copies):
            labels.extend([(group, clique)] * size)
    return [{j for j, y in enumerate(labels)
             if j != i and (x[0] != y[0] or x[1] == y[1])}
            for i, x in enumerate(labels)]


def patterns(copies, size):
    """Multiplicity and nonzero retained clique sizes, grouped by subtotal."""
    table = [[] for _ in range(copies * size + 1)]
    for sizes in combinations_with_replacement(range(size + 1), copies):
        ways = factorial(copies) // prod(factorial(sizes.count(s)) for s in set(sizes))
        ways *= prod(comb(size, s) for s in sizes)
        if sum(sizes):
            table[sum(sizes)].append((ways, tuple(s for s in sizes if s)))
    return table


def block_weights(table, m):
    """Sum spectral factors for an induced subgraph of total order m.

    For a nonempty group of i vertices in c cliques, constants on the
    cliques of total sum zero have eigenvalue m-i with multiplicity c-1.
    Inside a clique of size s the zero-sum subspace has eigenvalue m-i+s.
    Allow one extra factor m per nonempty group for the group constants.
    The final product will be divided by m^2, once for the global constant
    and once for the matrix-tree denominator.
    """
    weights = [1]
    for i, entries in enumerate(table[1:m+1], 1):
        out = m - i
        weights.append(m * sum(
            ways * out**(len(sizes) - 1) * prod((out+s)**(s-1) for s in sizes)
            for ways, sizes in entries))
    return weights


def joined_counts(blocks):
    n = 2 + sum(c * s for c, s in blocks)
    tables = [patterns(*block) for block in blocks]
    before, after = [0], [0]
    for m in range(1, n + 1):
        left, right = [block_weights(table, m) for table in tables]
        old = new = 0
        for k in range(min(m, 2) + 1):
            subtotal = sum(x * right[m-k-i] for i, x in enumerate(left)
                           if 0 <= m-k-i < len(right))
            # Retaining zero, one (two choices), or both endpoints.
            old += subtotal * (1, 2*m, m*(m-2))[k]
            new += subtotal * (1, 2*m, m*m)[k]
        assert old % (m*m) == new % (m*m) == 0
        before.append(old // (m*m))
        after.append(new // (m*m))
    return before, after


def check_irregular():
    rng = Random(2026)
    for n in (10, 11, 12, 13, 30, 70, 120):
        for trial in range(12):
            adj = [set(range(n)) - {i} for i in range(n)]
            edges = list(combinations(range(n), 2))
            rng.shuffle(edges)
            # Force unequal endpoint degrees and vary density elsewhere.
            adj[0].remove(1)
            adj[1].remove(0)
            adj[1].remove(2)
            adj[2].remove(1)
            for i, j in edges:
                if (i > 0 and j in adj[i] and rng.random() < (trial+1)/24
                        and 10*(min(len(adj[i]), len(adj[j])) - 1) >= 7*n):
                    adj[i].remove(j)
                    adj[j].remove(i)
            f = coefficient(adj, 0, 1)
            if n <= 13 and trial == 7:
                before = direct_counts(adj)
                adj[0].add(1)
                adj[1].add(0)
                after = direct_counts(adj)
                assert after[1] == before[1] == n and after[2] == before[2] + 1
                gain = n*n * (mean(after) - mean(before))
                print(f"irregular n={n:3}  n^2 gain={float(gain): .7f}  F={f: .7f}")


def check_joins():
    for blocks in [((2, 2), (3, 1)), ((2, 2), (2, 2)), ((2, 2), (2, 3))]:
        before, after = joined_counts(blocks)
        assert before == direct_counts(block_graph(blocks))
        assert after == direct_counts(block_graph(blocks, True))
    print("All six small count vectors match direct subset enumeration.")
    print("  n      d/n       n^2 gain        F        2g(B)     n*(n^2 gain-F)")
    for copies in (3, 2):
        for t in (4, 8, 16, 24, 32):
            # Each old vertex misses 2t other old vertices. The limiting
            # degree ratios are 5/7 for three cliques and 3/4 for two.
            blocks = ((2, 2*t), (copies, 2*t // (copies-1)))
            adj = block_graph(blocks)
            n = len(adj)
            d = n - 1 - 2*t
            assert {len(row) for row in adj[2:]} == {d}
            f = coefficient(adj, 0, 1)
            leading = 4*exp(-n/d) - 2*n/(d*e)
            before, after = joined_counts(blocks)
            gain = n*n * (mean(after) - mean(before))
            print(f"{n:3}  {d/n: .7f}  {float(gain): .7f}  {f: .7f}"
                  f"  {leading: .7f}  {n*(float(gain)-f): .7f}")
            if t == 32:
                assert (gain < 0 if copies == 3 else gain > 0)


if __name__ == "__main__":
    check_irregular()
    check_joins()

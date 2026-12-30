"""Cold audit using inclusion-exclusion on missing edges. Standard library only."""

from fractions import Fraction
from itertools import combinations
from math import comb, e, exp, prod
from random import Random


def tree_profile(n, missing):
    """Count by order via signed counts of trees containing a specified forest."""
    counts = [0] * (n + 1)
    for size in range(len(missing) + 1):
        for required in combinations(missing, size):
            vertices = {v for edge in required for v in edge}
            groups = [{v} for v in vertices]
            for u, v in required:
                first = next(group for group in groups if u in group)
                second = next(group for group in groups if v in group)
                if first is second:
                    break  # A tree cannot contain this cycle.
                groups.remove(second)
                first.update(second)
            else:
                # Contract each tree component. Weighted Cayley on the
                # contracted vertices gives k^(k-size-2) times the size product.
                weight = prod(map(len, groups))
                for k in range(max(1, len(vertices)), n + 1):
                    exponent = k - size - 2
                    if exponent == -1:
                        assert weight == k
                        completions = 1
                    else:
                        completions = weight * k**exponent
                    choices = comb(n - len(vertices), k - len(vertices))
                    counts[k] += (-1)**size * choices * completions
    assert counts[1:3] == [n, comb(n, 2) - len(missing)]
    return counts


def principal_minor(laplacian, indices):
    """Exact fraction-free elimination of a positive semidefinite minor."""
    rows = [[laplacian[i][j] for j in indices] for i in indices]
    previous = 1
    for p in range(len(rows) - 1):
        pivot = rows[p][p]
        if not pivot:
            return 0
        for i in range(p + 1, len(rows)):
            for j in range(p + 1, len(rows)):
                rows[i][j] = (pivot * rows[i][j] - rows[i][p] * rows[p][j]) // previous
        previous = pivot
    return rows[-1][-1] if rows else 1


def exact_case(n, missing, edge):
    old = tree_profile(n, missing)
    new = tree_profile(n, [pair for pair in missing if pair != edge])
    cutoff = n // 10
    tested_orders = range(1 if n <= 10 else n - cutoff, n + 1)
    adjacency = [set(range(n)) - {i} for i in range(n)]
    for u, v in missing:
        adjacency[u].remove(v)
        adjacency[v].remove(u)
    assert min(map(len, adjacency)) * 10 >= 7 * n

    weight = weighted_k = increment = weighted_increment = 0
    for k in tested_orders:
        count = added = 0
        for kept in combinations(range(n), k):
            present = set(kept)
            lap = [[len(adjacency[i] & present) if i == j else -int(j in adjacency[i])
                    for j in kept] for i in kept]
            trees = principal_minor(lap, range(k - 1))
            count += trees
            if set(edge) <= present:
                # The two-root forest minor counts trees using the new edge
                # after it is added, even for a disconnected retained graph.
                free = [j for j, v in enumerate(kept) if v not in edge]
                added += principal_minor(lap, free)
        assert (count, count + added) == (old[k], new[k]), (n, edge, k)
        if n - k <= cutoff:
            weight += count
            weighted_k += (n - k) * count
            increment += added
            weighted_increment += (n - k) * added

    def mean(profile, floor):
        total = sum(profile[floor:])
        return Fraction(sum(k * profile[k] for k in range(floor, n + 1)), total)

    erho = Fraction(increment, weight)
    cov = Fraction(weighted_increment, weight) - Fraction(weighted_k, weight) * erho
    assert -cov / (1 + erho) == mean(new, n - cutoff) - mean(old, n - cutoff)
    gain = mean(new, 1) - mean(old, 1)
    f = coefficient(adjacency, edge)
    return n * (float(n*n * gain) - f)


def coefficient(adj, edge):
    n = len(adj)
    b = [n / len(row) for row in adj]
    bound = max(b)
    h = [sum(1 / len(adj[j]) for j in row) for row in adj]
    a = [bi * exp(-hi) for bi, hi in zip(b, h)]
    eps = 2e-12
    assert abs(sum(h) / n - 1) < eps
    assert all(ai + eps >= bi**2 * exp(-bound) for ai, bi in zip(a, b))
    assert all(ai * e / bound <= 1 - 7 * (hi - 1) / 6 + eps for ai, hi in zip(a, h))
    assert sum(a) / n <= bound / e + eps
    u, v = edge
    f = (b[u] + b[v]) * (a[u] + a[v])
    f -= sum(b[x]**2 * sum(a[i] for i in adj[x]) / n for x in edge)
    assert f + eps >= (b[u]**2 + b[v]**2) * (2 * exp(-bound) - bound / e)
    return f


def random_missing(n, rng):
    edges = list(combinations(range(n), 2))
    rng.shuffle(edges)
    losses = [0] * n
    chosen = []
    for u, v in edges:
        if (n - 2 - max(losses[u], losses[v])) * 10 >= 7 * n:
            chosen.append((u, v))
            losses[u] += 1
            losses[v] += 1
            if len(chosen) == 10:
                break
    return chosen


def deletion_checks(rng):
    """Use exact forest minors at the last allowed deletion as well as the first."""
    worst = 0
    for n in (20, 41, 62):
        forbidden = {(0, 1), (0, 2), (1, 2), (0, 3), (1, 4)}
        adj = [set(range(n)) - {i} for i in range(n)]
        for u, v in forbidden:
            adj[u].remove(v)
            adj[v].remove(u)
        pairs = list(combinations(range(n), 2))
        rng.shuffle(pairs)
        for u, v in pairs:
            if u < 2 and v < 6:
                continue  # Retain all four endpoint-adjacency patterns.
            if 10 * (min(len(adj[u]), len(adj[v])) - 1) >= 7 * n:
                adj[u].remove(v)
                adj[v].remove(u)

        def spanning_and_resistance(kept):
            present = set(kept)
            lap = [[len(adj[i] & present) if i == j else -int(j in adj[i])
                    for j in kept] for i in kept]
            trees = principal_minor(lap, range(len(kept) - 1))
            forests = principal_minor(lap, range(2, len(kept)))  # roots 0,1
            return trees, Fraction(forests, trees)

        for t in (0, n // 10 - 1):
            kept = list(range(n - t))
            count, resistance = spanning_and_resistance(kept)
            for i in (2, 3, 4, 5):
                fewer, new_resistance = spanning_and_resistance([v for v in kept if v != i])
                assert 0 < n * fewer <= 2 * count
                change = new_resistance - resistance
                assert change >= 0
                leading = sum(Fraction(1, len(adj[x])**2) for x in (0, 1) if i in adj[x])
                worst = max(worst, abs(change - leading) * n**3 / (t + 1))
    return float(worst)


def critical_window():
    # Bracket the zero independently and realize the even degree on both
    # sides at each order. Check (16) and sharpness of its coefficient.
    low, high = 0.7, 0.8
    for _ in range(60):
        mid = (low + high) / 2
        if 2 * exp(-1 / mid) > 1 / (mid * e):
            high = mid
        else:
            low = mid
    assert round(high, 9) == 0.727366609
    worst = 0
    for n in range(300, 316):
        m = n - 2
        for offset in (-4, 4):
            d = 2 * (int(high * n + offset) // 2)
            half_degree = (d - 2) // 2
            core = []
            for i in range(m):
                row = {(i + shift) % m for shift in range(-half_degree, half_degree + 1)}
                row.remove(i)
                core.append(row | {m, m + 1})
            adj = core + [set(range(m)), set(range(m))]
            assert {len(row) for row in core} == {d}
            f = coefficient(adj, (m, m + 1))
            target = 4 * exp(-n / d) - 2 * n / (d * e)
            assert (f > 0) == (offset > 0)
            worst = max(worst, n * abs(f - target))
    return worst


def main():
    rng = Random(48913)
    residuals = []
    # Coverage includes empty, one-vertex and two-vertex truncations.
    # The 10-cycle complement has minimum degree exactly 7n/10.
    cases = [(10, sorted((min(i, (i+1) % 10), max(i, (i+1) % 10)) for i in range(10)))]
    for n in (7, 10, 11, 19, 20, 21):
        cases.append((n, random_missing(n, rng)))
    for n, missing in cases:
        for edge in dict.fromkeys((missing[0], missing[-1])):
            residuals.append(exact_case(n, missing, edge))
    print(f"Exact order counts and truncated covariance agree in {len(residuals)} cases.")
    print(f"Largest sampled n*abs(n^2*gain-F): {max(map(abs, residuals)):.6f}")
    residual = deletion_checks(rng)
    print(f"24 exact deletion checks, largest scaled resistance remainder: {residual:.6f}")
    gap = critical_window()
    print(f"32 critical-window constructions, largest n*abs(F-2g): {gap:.6f}")


if __name__ == "__main__":
    main()

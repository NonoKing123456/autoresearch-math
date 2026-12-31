"""Cold audit. All comparisons use exact arithmetic and the Python standard library."""

from fractions import Fraction
from itertools import combinations, combinations_with_replacement
from math import comb, factorial, isqrt, perm, prod


def join_graph(h, sizes):
    graph = [set() for _ in range(sum(sizes))]
    offset = 0
    for size in sizes:
        for i in range(h):
            for j in range(i + 1, size):
                graph[offset + i].add(offset + j)
                graph[offset + j].add(offset + i)
        offset += size
    return graph


def count_packings(graph, d, stars):
    """Assign each noncenter to at most one adjacent center, or leave it unused."""
    candidates = [i for i, adj in enumerate(graph) if len(adj) >= d]
    total = 0
    for centers in combinations(candidates, stars):
        slots = {(0,) * stars: 1}
        for v, neighbors in enumerate(graph):
            if v in centers:
                continue
            eligible = [i for i, c in enumerate(centers) if c in neighbors]
            following = slots.copy()
            for counts, ways in slots.items():
                for i in eligible:
                    if counts[i] < d:
                        key = counts[:i] + (counts[i] + 1,) + counts[i + 1:]
                        following[key] = following.get(key, 0) + ways
            slots = following
        total += slots.get((d,) * stars, 0)
    return total


def power_coefficient(factors, j):
    row = [1] + [0] * j
    for factor in factors:
        row = [sum(row[t - i] * c for i, c in enumerate(factor[:t + 1]))
               for t in range(j + 1)]
    return row[j]


def join_count(h, d, sizes, j):
    factors = [[comb(h, i) * perm(s - i, d * i) // factorial(d)**i
                for i in range(h + 1)] for s in sizes]
    return power_coefficient(factors, j)


def graph_checks():
    cases = 0
    for h, d, sizes in [(2, 3, (2, 2)), (2, 3, (4, 7)), (2, 3, (4, 8)),
                         (2, 3, (8, 8)), (2, 3, (4, 4, 4)),
                         (2, 4, (5, 10)), (3, 4, (10, 10)), (3, 4, (5, 15))]:
        graph = join_graph(h, sizes)
        for j in range(h + 2):
            assert count_packings(graph, d, j) == join_count(h, d, sizes, j)
            cases += 1
        if sizes == (8, 8):
            full = join_count(h, d, sizes, h + 1)
            for u, adj in enumerate(graph):
                for v in sorted(w for w in adj if w > u):
                    graph[u].remove(v)
                    graph[v].remove(u)
                    assert 0 < count_packings(graph, d, h + 1) < full
                    graph[u].add(v)
                    graph[v].add(u)
                    cases += 1
    print("Graph counts and individual edge deletions:", cases)


def forced_cycles():
    # Allow repeated coordinates and equality at the edge threshold.
    triggered = 0
    for k in range(5, 12):
        h = k - 1
        order = []
        for i in range((h+1)//2):
            order.append(i)
            if i != h-1-i:
                order.append(h-1-i)
        for ascending in combinations_with_replacement(range(7), k):
            x = ascending[::-1]
            if any(x[i-1] + x[k-i] <= 6 for i in range(2, k//2 + 1)):
                continue
            assert all(x[a] + x[b] > 6 for a, b in zip(order, order[1:] + order[:1]))
            triggered += 1
    print("Ordered grid cases forcing an auxiliary cycle:", triggered)


def weight(h, d, masses):
    factors = [[comb(h, i) * a**(d*i) for i in range(h+1)] for a in masses]
    return power_coefficient(factors, h+1)


def merge_checks():
    cases = 0
    for h in range(2, 10):
        for d in (h+1, h+2, 2*h+3):
            for u, v, w in combinations_with_replacement((0, 1, 2, 7, 37), 3):
                for others in ((), (1, 13)):
                    gain = weight(h, d, (u+v, w, *others)) - weight(h, d, (u, v, w, *others))
                    if u == 0:
                        assert gain == 0
                    else:
                        assert gain >= (h**3 - 2*h) * u**d * v**(d*h) > 0
                    cases += 1
    print("Exact merge comparisons, including zero and equal masses:", cases)


def interpolate(xs, ys):
    """Lagrange interpolation in ascending powers."""
    result = [Fraction(0)] * len(xs)
    for i, (x, y) in enumerate(zip(xs, ys)):
        basis = [Fraction(y, prod(x - t for t in xs if t != x))]
        for j, t in enumerate(xs):
            if j != i:
                basis = [a - t*b for a, b in zip([0] + basis, basis + [0])]
        result = [a+b for a, b in zip(result, basis)]
    return result


def claw_count(n, r):
    # Successive unordered leaf-set choices after fixing the centers.
    a, b = (n-r)//2, (n+r)//2

    def one(s):
        return 2 * comb(s-1, 3)

    def two(s):
        return comb(s-2, 3) * comb(s-5, 3) if s >= 8 else 0

    return one(a)*two(b) + one(b)*two(a)


def imbalance_checks():
    # Symmetry and total degree nine give degree <= 4 in z and <= 9 in n.
    # Recover all 50 coefficients using only graph counts on feasible splits.
    orders = list(range(32, 52, 2))
    gaps = list(range(0, 10, 2))
    rows = [interpolate([r*r for r in gaps],
                        [128*6**3*claw_count(n, r) for r in gaps]) for n in orders]
    columns = [interpolate(orders, ys) for ys in zip(*rows)]
    for j, head in enumerate(((60, -2496, 41520), (-6, 120, 80),
                              (8, -156), (-3, 42)), 1):
        degree = [6, 5, 3, 1][j-1]
        assert all(c == 0 for c in columns[j][degree+1:])
        assert tuple(reversed(columns[j][degree+1-len(head):degree+1])) == head
    for n in (33, 161, 1203):
        for r in (1, 5, n-4):
            value = sum(c*n**i*r**(2*j) for j, col in enumerate(columns)
                        for i, c in enumerate(col))
            assert value == 128*6**3*claw_count(n, r)

    anomalous = []
    for n in range(12, 1501):
        root = isqrt(5*n-59)
        predicted = root + ((n-root) % 2)
        gaps = range(n % 2, n-3, 2)
        counts = [claw_count(n, r) for r in gaps]
        best = max(counts)
        if [r for r, v in zip(gaps, counts) if v == best] != [predicted]:
            anomalous.append(n)
    assert anomalous == [12, 13, 14, 16, 17, 20, 31]
    # Compare both sides of exact midpoints at orders far above the scan.
    for m in (409, 2016, 10**35-1, 10**60+4):
        n, remainder = divmod(m*m+59, 5)
        assert remainder == 0 and (m+n) % 2 == 1
        for offset in (-2, 0, 2):
            left = claw_count(n, m+offset-1)
            right = claw_count(n, m+offset+1)
            assert right > left if offset <= 0 else right < left
    print("Quartic interpolation, four exact midpoint cases and all splits for 12..1500 passed.")
    print("Small exceptional orders:", anomalous)


if __name__ == "__main__":
    graph_checks()
    forced_cycles()
    merge_checks()
    imbalance_checks()

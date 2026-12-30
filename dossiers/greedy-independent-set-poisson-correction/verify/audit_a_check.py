"""Independent finite-graph audit of the first cycle term and local assignment.

Run directly with Python 3.10+. All expectation comparisons use exact rationals.
"""

from collections import Counter
from fractions import Fraction
from functools import cache
from itertools import combinations
from math import comb, factorial


def graph(n, edges):
    adj = [set() for _ in range(n)]
    for u, v in edges:
        assert u != v and v not in adj[u]
        adj[u].add(v)
        adj[v].add(u)
    assert len({len(a) for a in adj}) == 1
    return adj


def cycles(adj, limit):
    """Canonical start and orientation for each simple cycle, including chorded ones."""
    def extend(path):
        for w in adj[path[-1]]:
            if w == path[0] and len(path) >= 3 and path[1] < path[-1]:
                yield tuple(path)
            if len(path) < limit and w > path[0] and w not in path:
                yield from extend(path + [w])

    for v in range(len(adj)):
        yield from extend([v])


def check_first_cycle_term(adj, girth, expected_count):
    n = len(adj)
    degree = len(adj[0])
    lengths = Counter(map(len, cycles(adj, girth)))
    assert lengths == {girth: expected_count}, lengths
    closed = [sum(1 << u for u in (adj[v] | {v})) for v in range(n)]

    @cache
    def mean_size(active):
        # Conditional on the set arriving by t, the first vertex is uniform.
        if not active:
            return Fraction(0)
        total = Fraction(0)
        for v in range(n):
            if active & (1 << v):
                total += 1 + mean_size(active & ~closed[v])
        return total / active.bit_count()

    # Each active set of size j has probability t^j (1-t)^(n-j).
    coefficients = [Fraction(0) for _ in range(girth + 1)]
    for j in range(1, girth + 1):
        mass = sum(mean_size(sum(1 << v for v in group))
                   for group in combinations(range(n), j))
        for power in range(j, girth + 1):
            coefficients[power] += (-1)**(power-j) * comb(n-j, power-j) * mass

    # Compare to n p_d. A first cycle of length g contributes at order g,
    # at its g roots. Equations (18)-(20) give g*(-2)^(g-2)/g! per cycle.
    tree = Fraction(n)
    for power in range(1, girth + 1):
        excess = coefficients[power] - tree
        expected = (Fraction(expected_count * girth * (-2)**(girth-2), factorial(girth))
                    if power == girth else 0)
        assert excess == expected, (degree, girth, power, excess, expected)
        tree *= Fraction(-2-power*(degree-2), power+1)
    mean_size.cache_clear()


def capped_branches(k, d, depth):
    # Complete a finite piece of U_{d,k} to a simple regular graph by adding
    # a circulant on its outermost level. This creates genuine multi-cycle balls.
    edges = [(v, (v+1) % k) for v in range(k)]
    level = list(range(k))
    n = k
    for i in range(depth):
        new = []
        for v in level:
            children = list(range(n, n + (d-2 if i == 0 else d-1)))
            edges.extend((v, w) for w in children)
            new.extend(children)
            n += len(children)
        level = new
    size = len(level)
    for step in range(1, (d-1)//2 + 1):
        edges.extend((v, level[(i+step) % size]) for i, v in enumerate(level))
    if (d-1) % 2:
        assert size % 2 == 0
        edges.extend(zip(level[:size//2], level[size//2:]))
    return graph(n, edges)


def check_assignment(adj, radius, coverage):
    endpoint = [Counter() for _ in adj]
    for cycle in cycles(adj, 2*radius+1):
        k = len(cycle)
        for j, v in enumerate(cycle):
            endpoint[v][k, 0] += 1
            cycle_neighbors = {cycle[j-1], cycle[(j+1) % k]}
            paths = [(v, u) for u in adj[v] - cycle_neighbors]
            for i in range(1, radius-k//2+1):
                for _, w in paths:
                    endpoint[w][k, i] += 1
                if i < radius-k//2:
                    paths = [(w, u) for prev, w in paths for u in adj[w] if u != prev]

    for root, assigned in enumerate(endpoint):
        distances = {root: 0}
        layer = {root}
        for i in range(1, radius+1):
            layer = {v for w in layer for v in adj[w]} - distances.keys()
            distances.update(dict.fromkeys(layer, i))
        ball = {v: adj[v] & distances.keys() for v in distances}
        rank = sum(map(len, ball.values())) // 2 - len(ball) + 1
        if rank == 0:
            assert not assigned
            coverage['tree'] += 1
        elif rank == 1:
            # Leaf peeling recovers the actual cycle without using the walk list.
            leaves = [v for v in ball if len(ball[v]) == 1]
            while leaves:
                leaf = leaves.pop()
                parent, = ball.pop(leaf)
                ball[parent].remove(leaf)
                if len(ball[parent]) == 1:
                    leaves.append(parent)
            k, i = len(ball), min(distances[v] for v in ball)
            assert assigned == {(k, i): 1}, (radius, root, assigned, k, i)
            coverage['unicyclic'] += 1
            if i and i+k//2 == radius:
                coverage['off-cycle boundary', k % 2] += 1
        else:
            coverage['multicyclic'] += 1
            if sum(assigned.values()) > len(assigned):
                coverage['repeated assignment'] += 1


def main():
    small = []
    for n in (4, 5, 6):
        small.append((graph(n, combinations(range(n), 2)), 3, comb(n, 3)))
    for d in (3, 4):
        small.append((graph(2*d, ((u, v) for u in range(d) for v in range(d, 2*d))),
                      4, comb(d, 2)**2))
    petersen = ([(v, (v+1) % 5) for v in range(5)]
                + [(5+v, 5+(v+2) % 5) for v in range(5)] + [(v, v+5) for v in range(5)])
    small.append((graph(10, petersen), 5, 12))
    heawood = [(v, 7+(v+j) % 7) for v in range(7) for j in (0, 1, 3)]
    small.append((graph(14, heawood), 6, 28))
    for adj, girth, count in small:
        check_first_cycle_term(adj, girth, count)
    print(f"Exact greedy coefficients through the girth passed on {len(small)} graphs (g=3..6).")

    coverage = Counter()
    large = [capped_branches(k, d, depth)
             for k, d, depth in ((3, 3, 4), (4, 3, 5), (5, 4, 4), (6, 4, 4))]
    for adj in [g for g, _, _ in small] + large:
        for radius in (2, 3, 4):
            check_assignment(adj, radius, coverage)
    for case in ('tree', 'unicyclic', 'multicyclic', 'repeated assignment',
                 ('off-cycle boundary', 0), ('off-cycle boundary', 1)):
        assert coverage[case] > 0, case
    total = sum(coverage[key] for key in ('tree', 'unicyclic', 'multicyclic'))
    print(f"Cycle assignment checked on {total} rooted balls, including "
          f"{coverage['unicyclic']} unicyclic balls and both boundary parities.")


if __name__ == '__main__':
    main()

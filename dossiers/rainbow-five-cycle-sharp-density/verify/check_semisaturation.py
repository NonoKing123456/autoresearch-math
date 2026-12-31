"""Compare the edge and color tests on all labeled graphs of orders 5 and 6.

The color test literally adds the missing edge. It tests cycles enumerated
as vertex permutations independently of the path generator in check_main.
"""
from itertools import combinations, permutations
from check_main import paths


def edge(u, v):
    return tuple(sorted((u, v)))


def cycle_index(n, edges):
    index = {e: [] for e in edges}
    for vertices in combinations(range(n), 5):
        for perm in permutations(vertices[1:]):
            if perm[0] > perm[-1]:
                continue
            order = (vertices[0],) + perm
            cycle = frozenset(edge(order[i-1], order[i]) for i in range(5))
            for e in cycle:
                index[e].append(cycle)
    return index


def edge_test(graph, missing):
    for u, v in missing:
        options = [{edge(i, j) for i, j in zip(p, p[1:])}
                   for p in paths(graph, u, v, 4)]
        if not options or set.intersection(*options):
            return False
    return True


def color_test(colors, missing, index):
    # All unused colors are interchangeable, represented here by 1.
    for e in missing:
        augmented = dict(colors)
        augmented[e] = 1
        available = [cycle for cycle in index[e] if cycle <= augmented.keys()]
        if not available:
            return False
        for c in set(colors.values()) | {1}:
            augmented[e] = c
            if not any(len({augmented[f] for f in cycle}) == 5 for cycle in available):
                return False
    return True


def check(n):
    edges = list(combinations(range(n), 2))
    index = cycle_index(n, edges)
    accepted = 0
    for mask in range(1 << len(edges)):
        graph = {i: set() for i in range(n)}
        colors = {}
        missing = []
        for i, (u, v) in enumerate(edges):
            if mask >> i & 1:
                graph[u].add(v)
                graph[v].add(u)
                colors[u, v] = i+2
            else:
                missing.append((u, v))
        valid = edge_test(graph, missing)
        assert valid == color_test(colors, missing, index), (n, mask)
        accepted += valid
        # Coarsen the palette to five colors to check the forward implication.
        merged = {e: 2+c%5 for e, c in colors.items()}
        assert not color_test(merged, missing, index) or valid, (n, mask)
    assert 0 < accepted < 1 << len(edges)
    print(n, "vertices:", 1 << len(edges), "graphs,", accepted, "satisfy (E)")


if __name__ == "__main__":
    for n in (5, 6):
        check(n)

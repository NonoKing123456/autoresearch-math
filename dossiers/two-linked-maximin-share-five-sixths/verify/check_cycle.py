"""Compare the cycle criterion with the partition on all 3-connected graphs to 7."""
from collections import Counter
from itertools import combinations, permutations

from audit_a_check import Graph, bits
from test_paths import representatives


def cycle_test(graph, a, b, c):
    """Enumerate pairs of simple b-c paths avoiding a, test their open arcs."""
    def interiors(v, used):
        if graph.adj[v] & c:
            yield used
        for u in bits(graph.adj[v] & ~(used | a | b | c)):
            yield from interiors(u, used | u)

    for p, q in combinations(set(interiors(b, 0)), 2):
        if p & q:
            continue
        r = graph.reach(a, graph.full ^ (p | q | b | c))
        if graph.neighbors[r] & p and graph.neighbors[r] & q:
            return True
    return False


def main():
    stats = Counter()
    for n in range(4, 8):
        for rows in representatives(n, 3):
            edges = [(i, j) for i, j in combinations(range(n), 2)
                     if rows[i] & (1 << j)]
            graph = Graph(n, edges)
            if not graph.k_connected(3):
                continue
            stats["3-connected"] += 1
            linked = graph.linked()
            adj = graph.adj
            two_common = all((adj[x] & adj[y]).bit_count() >= 2
                             for x, y in combinations(graph.vertices, 2)
                             if not adj[x] & y)
            if linked and two_common and max(row.bit_count() for row in rows) < n - 1:
                stats["two common, linked, no universal"] += 1
            for a, b, c in permutations(graph.vertices, 3):
                if adj[b] & c:
                    continue
                stats["ordered triples"] += 1
                cycle = cycle_test(graph, a, b, c)
                witness = (rows, a, b, c)
                assert cycle == graph.configuration(a, b, c), witness
                if cycle:
                    continue
                stats["neither condition"] += 1
                h = graph.full ^ (b | c)
                if linked:
                    assert not two_common, witness
                    for x in bits(adj[b] & adj[c] & ~a):
                        assert not graph.connected[h ^ x], witness
                for x in bits(h):
                    rest = h ^ x
                    count = 0
                    while rest:
                        count += 1
                        rest ^= graph.reach(rest & -rest, rest)
                    assert count <= 2, witness
    assert stats["neither condition"] and stats["two common, linked, no universal"]
    print(dict(stats))


if __name__ == "__main__":
    main()

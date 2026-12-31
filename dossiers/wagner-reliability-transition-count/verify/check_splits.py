"""Check all allowed split choices from the corank-five bouquet.

Use the first high-degree vertex at each stage. Endpoint order and the
order of parallel edges are immaterial for checking cuts.
"""
from itertools import combinations


def cut(edges, shore):
    return sum((u in shore) != (v in shore) for u, v in edges)


def next_graphs(edges, size):
    v = next(i for i in range(size) if sum(e.count(i) for e in edges) >= 4)
    rest = [i for i in range(size) if i != v]
    shores = [frozenset(s) for k in range(size) for s in combinations(rest, k)]
    old = {s: cut(edges, s) for s in shores}
    assert all(value >= 3 for s, value in old.items() if s)
    tight = [s for s, value in old.items() if value == 3]
    incident = [i for i, e in enumerate(edges) if v in e]
    loops = {i for i in incident if edges[i] == (v, v)}
    for pair in combinations(incident, 2):
        if loops and loops.isdisjoint(pair):
            continue
        # A moved loop has its other end at v, outside all old shores.
        ends = [sum(edges[i]) - v for i in pair]
        if any(set(ends) <= s for s in tight):
            continue
        new = [e for i, e in enumerate(edges) if i not in pair]
        new.extend([(ends[0], size), (ends[1], size), (v, size)])
        for s in shores:
            actual = cut(new, s | {size})
            assert actual == old[s] + 3 - 2*sum(u in s for u in ends)
            assert actual >= 3
            assert cut(new, s) == old[s]
        yield tuple(sorted(new))


if __name__ == "__main__":
    graphs = {((0, 0),)*5}
    for size in range(1, 8):
        following = set()
        for graph in graphs:
            children = set(next_graphs(graph, size))
            assert children, graph
            following.update(children)
        graphs = following
        print(size+1, "vertices:", len(graphs), "distinct labeled graphs")
    for graph in graphs:
        assert len(set(graph)) == len(graph) == 12
        assert all(u < v for u, v in graph)
        assert all(sum(i in e for e in graph) == 3 for i in range(8))
    print("All cut identities and terminal cubicity checks passed.")

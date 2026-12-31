"""Finite construction checks and a local color consistency check. Standard library only."""
from itertools import combinations, product


def make_graph(*blocks):
    """Use 0 for the shared hub. A block is 'ring' or a positive independent set size or a negative clique increment."""
    graph = {0: set()}

    def add(i, j):
        graph.setdefault(i, set()).add(j)
        graph.setdefault(j, set()).add(i)

    for block in blocks:
        start = len(graph)
        if block == "ring":
            for j in range(12):
                add(start + j, start + (j + 1) % 12)
                if j % 4 != 3:
                    add(0, start + j)
        elif block < 0:
            for i, j in combinations([0, *range(start, start - block)], 2):
                add(i, j)
        else:
            assert block >= 4
            add(start, start + 1)
            for i in [0, *range(start + 2, start + block + 1)]:
                add(i, start)
                add(i, start + 1)
    return graph


def paths(graph, a, b, steps):
    def extend(path):
        u = path[-1]
        if len(path) == steps:
            if b in graph[u]:
                yield path + (b,)
            return
        for v in graph[u] - set(path) - {b}:
            yield from extend(path + (v,))
    yield from extend((a,))


def check(blocks):
    graph = make_graph(*blocks)
    edges = sum(map(len, graph.values())) // 2
    assert edges == sum(21 if b == "ring" else (2*b + 1 if b > 0 else b*(b-1)//2) for b in blocks)
    nonedges = 0
    for a, b in combinations(graph, 2):
        paths4 = list(paths(graph, a, b, 4))
        if a in graph[b]:
            if "ring" not in blocks:
                assert not paths4, (a, b, paths4)
            continue
        nonedges += 1
        sets = [{frozenset(e) for e in zip(path, path[1:])} for path in paths4]
        assert sets and not set.intersection(*sets), (a, b, paths4)
    for a in set(graph) - {0}:
        two = len(graph[0] & graph[a])
        three = next(paths(graph, a, 0, 3), None)
        assert two >= 1
        if two == 1:
            assert 0 in graph[a] and three
        if 0 not in graph[a]:
            assert three
    return len(graph), edges, nonedges


def check_exclusion():
    # In Section 5 the forced rainbow path gives four distinct colors.
    # Label them X=0, Z=1, Z'=2, X'=3. A possible coloring of the remaining
    # five edges needs at most five additional colors.
    def distinct(*xs):
        return len(set(xs)) == len(xs)

    X, Z, Zp, Xp = range(4)
    checked = 0
    for V, W, S, R, T in product(range(9), repeat=5):
        if not (distinct(V, X, Z, T) and distinct(W, Xp, Zp, T)):
            continue
        if not (distinct(W, S, R, Z) and distinct(V, S, R, Zp)):
            continue
        if distinct(S, R, Z, X, V) or distinct(S, R, Zp, Xp, W):
            continue
        # Both five-cycles have a repetition, forcing the color set in Section 5.
        checked += 1
        assert {S, R} == {X, Xp}
    assert checked
    print("Local assignments with both cycles nonrainbow:", checked)


if __name__ == "__main__":
    for blocks in [("ring",), ("ring", "ring"), (4,), (4, 4), (4, 5, 6, 7, 8)]:
        print(blocks, "(n,m,nonedges) =", check(blocks))
    for k in range(-15, -3):
        check(("ring", k))
    check_exclusion()

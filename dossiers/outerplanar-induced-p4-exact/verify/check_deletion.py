"""Exhaust all noncrossing edge sets in a fixed circular order through n=7."""
from itertools import combinations


def noncrossing_graphs(n):
    pairs = list(combinations(range(n), 2))
    neighbors = [set() for _ in range(n)]

    def generate(edges):
        if not edges:
            yield neighbors
            return
        a, b = edges[0]
        rest = edges[1:]
        yield from generate(rest)
        neighbors[a].add(b)
        neighbors[b].add(a)
        yield from generate([(c, d) for c, d in rest
                             if not (a < c < b < d or c < a < d < b)])
        neighbors[a].remove(b)
        neighbors[b].remove(a)

    yield from generate(pairs)


def induced_paths(adj):
    for vertices in combinations(range(len(adj)), 4):
        group = set(vertices)
        degrees = {u: len(adj[u] & group) for u in group}
        if sorted(degrees.values()) == [1, 1, 2, 2]:
            yield group, {u for u in group if degrees[u] == 2}


def check_center(adj, h, paths):
    n = len(adj)
    a = adj[h]
    m = len(a)
    order = [(h+i) % n for i in range(1, n)]
    neighbors = [u for u in order if u in a]
    outside = set(order) - a
    good = {u for u in outside if len(adj[u] & a) == 2}
    bad = outside - good
    q = len(bad)
    assert all(len(adj[u] & a) <= 1 for u in bad)
    assert all(len(adj[u] & good) <= 1 and len(adj[u] - bad) <= 3 for u in bad)
    assert all(not adj[u] & good for u in good)
    assert all(len(adj[u] - bad - {h}) <= 4 for u in set(order) - bad)
    used = set()
    for u in good:
        j = order.index(u)
        left = [v for v in order[:j] if v in a]
        right = [v for v in order[j+1:] if v in a]
        assert left and right and adj[u] & a == {left[-1], right[0]}
        assert left[-1] not in used
        used.add(left[-1])
    for j, u in enumerate(neighbors):
        assert not adj[u].intersection(neighbors[j+2:])

    internal = endpoint = avoiding = 0
    ball = set(bad)
    for _ in range(3):
        ball.update({v for u in ball for v in adj[u] if v != h})
    assert len(ball) <= 64*q
    for group, middle in paths:
        if group.isdisjoint(bad):
            continue
        if h in middle:
            internal += 1
            assert len(group & bad) == 1
        elif h in group:
            endpoint += 1
            assert len(group & outside) == 2
        else:
            avoiding += 1
            assert group <= ball
    assert internal <= m*q and endpoint <= 12*q and avoiding <= 8*len(ball)**2


if __name__ == '__main__':
    for n in range(1, 8):
        count = centers = 0
        for adj in noncrossing_graphs(n):
            count += 1
            paths = list(induced_paths(adj))
            for h in range(n):
                if len(adj[h]) >= 2:
                    check_center(adj, h, paths)
                    centers += 1
        print(f'n={n}: checked {count} graphs and {centers} choices of center.')

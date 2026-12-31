"""Check the drawings and induced counts in Section 5 with integer arithmetic."""

from itertools import combinations
from math import prod


def turn(a, b, c):
    return (b[0]-a[0])*(c[1]-a[1]) - (c[0]-a[0])*(b[1]-a[1])


def on_segment(a, b, c):
    return turn(a, b, c) == 0 and all(
        min(x, y) <= z <= max(x, y) for x, y, z in zip(a, b, c)
    )


def check_embedding(points, edges):
    assert len(set(points)) == len(points)
    assert len({tuple(sorted(e)) for e in edges}) == len(edges)
    for i, j in edges:
        a, b = points[i], points[j]
        assert i != j
        # Also excludes overlapping segments with a common endpoint.
        for t, c in enumerate(points):
            if t not in (i, j):
                assert not on_segment(a, b, c)
    for (i, j), (u, v) in combinations(edges, 2):
        a, b, c, d = (points[t] for t in (i, j, u, v))
        assert not (turn(a, b, c)*turn(a, b, d) < 0 and
                    turn(c, d, a)*turn(c, d, b) < 0)


def count_cycles(order, edges, length):
    neighbors = [set() for _ in range(order)]
    for i, j in edges:
        neighbors[i].add(j)
        neighbors[j].add(i)

    def extend(path):
        # Close only at the target length. Each new vertex may see just the
        # preceding vertex and, at closure, the first vertex of the path.
        start, end = path[0], path[-1]
        closing = len(path) == length - 1
        required = {end, start} if closing else {end}
        total = 0
        for v in neighbors[end].difference(path):
            if v <= start or neighbors[v].intersection(path) != required:
                continue
            if closing:
                total += path[1] < v
            else:
                total += extend(path + (v,))
        return total

    return sum(extend((i,)) for i in range(order))


def check(sizes, forest, chord):
    k = len(sizes)
    # A strictly convex counterclockwise polygon with integral midpoints.
    # The proof's projection argument works for any convex polygon of this kind.
    points = [(2*i, 2*i*i) for i in range(k)]
    edges, midpoints = [], []
    for i, size in enumerate(sizes):
        j = (i + 1) % k
        x, y = points[i]
        u, v = points[j]
        midpoints.append(len(points))
        for t in range(size):
            p = len(points)
            points.append(((x+u)//2 + t*(v-y), (y+v)//2 - t*(u-x)))
            edges.extend([(i, p), (p, j)])
            if t and (forest == "path" or (forest == "pairs" and t % 2)):
                edges.append((p-1, p))
    if chord:
        edges.append((midpoints[-2], midpoints[-1]))
    check_embedding(points, edges)
    expected = prod(sizes) - (prod(sizes[:-2]) if chord else 0)
    actual = count_cycles(len(points), edges, 2*k)
    assert actual == expected, (sizes, forest, chord, actual, expected)


if __name__ == "__main__":
    cases = 0
    for k in range(4, 9):
        for r in range(k):
            q = 3 if k <= 5 else 2
            sizes = [q]*(k-r) + [q+1]*r
            for forest in ("empty", "path", "pairs"):
                for chord in (False, True):
                    check(sizes, forest, chord)
                    cases += 1
    print(f"{cases} drawings and induced counts passed for k = 4 through 8")

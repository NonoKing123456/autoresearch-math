"""Exhaustive small triangulation tests for Appendix B. No external packages."""

from itertools import combinations, product


def triangulations(n):
    """Row-major numbering, starting at bottom left. Choose each diagonal."""
    for bits in product(range(2), repeat=(n - 1) ** 2):
        triangles = []
        for i, bit in enumerate(bits):
            y, x = divmod(i, n - 1)
            a = y * n + x
            b, c, d = a + 1, a + n, a + n + 1
            if bit:
                triangles.extend(((a, b, d), (a, c, d)))
            else:
                triangles.extend(((a, b, c), (b, c, d)))
        yield triangles


def crosses(graph, vertices, start, end):
    seen = vertices & start
    stack = list(seen)
    while stack:
        new = (graph[stack.pop()] & vertices) - seen
        stack.extend(new)
        seen.update(new)
    return bool(seen & end)


def check(n):
    vertices = set(range(n * n))
    left = set(range(0, n * n, n))
    right = set(range(n - 1, n * n, n))
    bottom = set(range(n))
    top = set(range(n * n - n, n * n))
    # B.3. On the left only 1 is allowed. On the right 1 is forbidden.
    # On the bottom 3 is forbidden. On the top 2 is forbidden.
    options = []
    for v in range(n * n):
        allowed = {1, 2, 3}
        if v in left:
            allowed &= {1}
        if v in right:
            allowed.discard(1)
        if v in bottom:
            allowed.discard(3)
        if v in top:
            allowed.discard(2)
        assert allowed
        options.append(sorted(allowed))
    binary = ternary = 0
    for triangles in triangulations(n):
        graph = [set() for _ in vertices]
        for triangle in triangles:
            for u, v in combinations(triangle, 2):
                graph[u].add(v)
                graph[v].add(u)
        for mask in range(1 << (n * n)):
            minus = {v for v in vertices if mask & (1 << v)}
            lr = crosses(graph, minus, left, right)
            tb = crosses(graph, vertices - minus, top, bottom)
            assert lr or tb, (triangles, mask)
            binary += 1
        for labels in product(*options):
            count = sum(len({labels[v] for v in t}) == 3 for t in triangles)
            assert count % 2 == 1, (triangles, labels)
            ternary += 1
    print(f"{n} x {n} vertices, {binary} sign cases, {ternary} intersection cases")


if __name__ == "__main__":
    for size in (2, 3):
        check(size)

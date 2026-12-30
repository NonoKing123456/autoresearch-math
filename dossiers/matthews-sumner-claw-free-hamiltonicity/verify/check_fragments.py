"""Verify the omission sets and cycle counts of section F by direct cycle search."""
from collections import Counter
from itertools import combinations, product
from pathlib import Path
import re


def build(edges, local):
    vertices = sorted(set().union(*map(set, local)))
    assert vertices == [1, 2, 3, 4, 6, 7, 8, 9]
    ids = {(i, x): 8*i + j for i in range(len(edges)) for j, x in enumerate(vertices)}
    links = {}
    graph = []
    for i, (a, b) in enumerate(edges):
        graph.extend((ids[i, x], ids[i, y]) for x, y in local)
        links.setdefault(a, []).append((ids[i, 1], ids[i, 4]))
        links.setdefault(b, []).append((ids[i, 7], ids[i, 8]))
    for circuit in links.values():
        graph.extend((p[1], q[0]) for p, q in zip(circuit, circuit[1:]+circuit[:1]))
    return graph, ids


def components(n, edges):
    labels = list(range(n))
    for x, y in edges:
        old, new = labels[x], labels[y]
        if old != new:
            labels = [new if t == old else t for t in labels]
    return sorted(Counter(labels).values())


def direct(n, edges):
    # A cycle starts at its least label. Only one of its two orientations counts.
    adj = [[] for _ in range(n)]
    for x, y in edges:
        adj[x].append(y)
        adj[y].append(x)
    assert all(len(set(row)) == len(row) == 3 for row in adj)
    result = Counter()
    best = 0
    full = (1 << n)-1

    def extend(x, used):
        nonlocal best
        for y in adj[x]:
            if y == start and x > second:
                size = used.bit_count()
                if size > best:
                    best = size
                    result.clear()
                if size == best:
                    result[full ^ used] += 1
            elif y > start and not used & (1 << y):
                extend(y, used | (1 << y))
    for start in range(n):
        for second in adj[start]:
            if second > start:
                extend(second, (1 << start) | (1 << second))
    return result


def predicted(n, edges, ids):
    # Enumerate vertex covers, then test each candidate spanning tree on its own.
    result = Counter()
    for k in range(2, n+1):
        for cover in combinations(range(n), k):
            if any(u not in cover and v not in cover for u, v in edges):
                continue
            inside = [i for i, (u, v) in enumerate(edges) if u in cover and v in cover]
            for tree in combinations(inside, k-1):
                if max(components(n, (edges[i] for i in tree))) < k:
                    continue
                for omitted in product((2, 3, 6, 9), repeat=k-1):
                    mask = sum(1 << ids[i, v] for i, v in zip(tree, omitted))
                    result[mask] += 2**(len(edges)-k+1)
        if result:
            return result
    raise AssertionError("no connected cover")


def check(name, n, edges, local):
    graph, ids = build(edges, local)
    size = len(ids)
    assert components(size, graph) == [size]
    for cut in combinations(graph, 3):
        assert components(size, (e for e in graph if e not in cut)) in ([size], [1, size-1])
    found = direct(size, graph)
    expected = predicted(n, edges, ids)
    assert found == expected, (name, found-expected, expected-found)
    assert all(not ((mask >> x) & (mask >> y) & 1) for mask in found for x, y in graph)
    print(name, size, size-next(iter(found)).bit_count(), len(found), sum(found.values()),
          flush=True)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run with Python assertions enabled")
    doc = (Path(__file__).resolve().parents[1] / "MASTER_PROOF.md").read_text("utf-8")
    section = doc.split("## F.1.", 1)[1].split("## F.2.", 1)[0]
    raw = re.search(r"~~~text\n([0-9 ]+)\n~~~", section).group(1).split()
    local = [tuple(map(int, e)) for e in raw if not set(e) & set("05")]
    assert len(local) == 10
    for n in (3, 4, 5):
        ring = [(i, i+1) for i in range(n-1)]+[(0, n-1)]
        check(f"C{n}", n, sorted(ring), local)
    check("K4-03", 4, [e for e in combinations(range(4), 2) if e != (0, 3)], local)

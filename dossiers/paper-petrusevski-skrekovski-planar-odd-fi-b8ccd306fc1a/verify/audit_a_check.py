"""Cold audit. Run with python3 verify/audit_a_check.py (assertions enabled).

Use the NetworkX atlas when installed. The same nine spherical face tables
are included for offline runs with the Python standard library alone.
"""

from collections import Counter, defaultdict
from itertools import combinations, permutations, product


ATLAS_FACES = (
    "012 013 023 123",
    "013 014 034 123 124 234",
    "014 015 024 025 145 234 235 345",
    "012 015 024 045 123 135 234 345",
    "012 015 024 034 035 126 135 136 234 236",
    "013 014 023 024 135 145 236 246 345 346",
    "013 016 034 046 136 245 246 256 345 356",
    "045 046 056 123 126 135 156 234 246 345",
    "015 016 045 046 125 126 235 236 345 346",
)
PALETTE = set(range(1, 6))


def small_triangulations():
    try:
        import networkx as nx
    except ModuleNotFoundError as exc:
        if exc.name != "networkx":
            raise
        for line in ATLAS_FACES:
            yield [tuple(map(int, word)) for word in line.split()]
        return
    for graph in nx.graph_atlas_g():
        n = len(graph)
        if 4 <= n <= 7 and graph.number_of_edges() == 3 * n - 6:
            planar, embedding = nx.check_planarity(graph)
            if planar:
                used = set()
                yield [tuple(embedding.traverse_face(u, v, used))
                       for u, v in embedding.edges if (u, v) not in used]


def face_data(faces):
    """Verify the spherical triangulation via links, edge sides and Euler."""
    n = 1 + max(max(f) for f in faces)
    graph = [set() for _ in range(n)]
    opposites = defaultdict(list)
    assert len({tuple(sorted(f)) for f in faces}) == len(faces) == 2 * n - 4
    for f in faces:
        assert len(set(f)) == len(f) == 3
        for a, b, c in ((f[0], f[1], f[2]), (f[1], f[2], f[0]), (f[2], f[0], f[1])):
            graph[a].add(b)
            graph[b].add(a)
            opposites[tuple(sorted((a, b)))].append(c)
    assert all(len(s) == len(set(s)) == 2 for s in opposites.values())
    reached = {0}
    for _ in graph:
        reached.update(set().union(*(graph[v] for v in reached)))
    assert len(reached) == n
    for x, neighbours in enumerate(graph):
        y = next(iter(neighbours))
        visited = set()
        prev = None
        while y not in visited:
            visited.add(y)
            pair = opposites[tuple(sorted((x, y)))]
            prev, y = y, next(z for z in pair if z != prev)
        assert visited == neighbours
    return graph, opposites


def partitions(graph, prefix=()):
    v = len(prefix)
    if v == len(graph):
        yield prefix
        return
    for colour in range(1, min(5, max(prefix, default=0) + 1) + 1):
        if all(prefix[u] != colour for u in graph[v] if u < v):
            yield from partitions(graph, prefix + (colour,))


def span(columns):
    """Explicit image of every binary coefficient vector, without elimination."""
    image = {0}
    for column in columns:
        image |= {value ^ column for value in image}
    return image


def audit_choice(faces, graph, colours, special, serial):
    n = len(graph)
    lists = [tuple(sorted(PALETTE.difference(colours[v] for v in f))) for f in faces]
    assert all(len(pair) == 2 for pair in lists)
    masked = [sum(1 << v for v in f if v not in special or 1 in pair)
              for f, pair in zip(faces, lists)]
    for v in special:
        column_sum = 0
        for j, f in enumerate(faces):
            if v in f:
                column_sum ^= masked[j]
        assert column_sum == sum(1 << w for w in special if w != v)

    # Test full rank by subset enumeration. Choose a basis independently by
    # trying square submatrices in cyclic order.
    assert len(span(masked)) == 2**n
    order = [(serial + j) % len(faces) for j in range(len(faces))]
    basis = next(J for J in combinations(order, n)
                 if len(span(masked[j] for j in J)) == 2**n)
    grouped = Counter()
    for matching in permutations(basis):
        if all(masked[j] & (1 << v) for v, j in enumerate(matching)):
            grouped[tuple(lists[j][0] for j in matching)] += 1
    assert sum(grouped.values()) % 2 == 1
    for witnesses, multiplicity in grouped.items():
        assert all(witnesses[v] == 1 for v in special)
        columns = [sum(1 << v for v in faces[j] if witnesses[v] in lists[j])
                   for j in basis]
        assert (len(span(columns)) == 2**n) == bool(multiplicity % 2)

    witnesses = next(w for w, count in grouped.items() if count % 2)
    # Build the actual enlarged graph. Independently enumerate physical
    # switches and test that *every* target parity vector occurs once.
    large = [set(neighbours) for neighbours in graph] + [set(f) for f in faces]
    for j, f in enumerate(faces):
        for v in f:
            large[v].add(n + j)
    assignment = list(colours) + [pair[0] for pair in lists]
    targets = set()
    for switches in product((0, 1), repeat=n):
        for j, switch in zip(basis, switches):
            assignment[n + j] = lists[j][switch]
        target = tuple(sum(assignment[u] == w for u in large[v]) % 2
                       for v, w in enumerate(witnesses))
        assert target not in targets
        targets.add(target)
        if all(target):
            for v, neighbours in enumerate(large):
                counts = Counter(assignment[u] for u in neighbours)
                assert assignment[v] not in counts and any(k % 2 for k in counts.values())
    assert (1,) * n in targets and len(targets) == 2**n


def audit_graph(faces):
    graph, opposites = face_data(faces)
    n = len(graph)
    dependencies = [s for s in product((0, 1), repeat=n)
                    if any(s) and all(sum(s[v] for v in f) % 2 == 0 for f in faces)]
    nullity = {0: 0, 1: 1, 3: 2}[len(dependencies)]
    colourings = list(partitions(graph))
    serial = 0
    if not dependencies:
        for colours in colourings:
            audit_choice(faces, graph, colours, (), serial)
            serial += 1
    for s in dependencies:
        assert all(sum(s[v] for v in f) == 2 for f in faces)
        for edge, pair in opposites.items():
            if not all(s[v] for v in edge):
                continue
            assert all(len(graph[v]) % 2 == 0 for v in edge)
            admissible = [c for c in colourings if c[pair[0]] != c[pair[1]]]
            assert admissible
            for q in pair:
                for c in admissible:
                    swap = {1: c[q], c[q]: 1}
                    audit_choice(faces, graph, [swap.get(k, k) for k in c], edge, serial)
                    serial += 1
    assert serial > 0
    return n, nullity, serial


def prescribed_example():
    boundaries = [(0, 3, 1, 4), (1, 5, 2, 6), (2, 7, 0, 8),
                  (0, 3, 1, 5, 2, 7), (0, 4, 1, 6, 2, 8)]
    faces = [(a, boundary[i - 1], centre) for centre, boundary in enumerate(boundaries, 9)
             for i, a in enumerate(boundary)]
    graph, _ = face_data(faces)
    colours = [1] * 3 + [2] * 6 + [3] * 5
    assert len(graph) == len(colours) == 14
    assert all({colours[v] for v in f} == {1, 2, 3} for f in faces)
    for v in range(9):
        assert all(k % 2 == 0 for k in Counter(colours[u] for u in graph[v]).values())
        assert sum(v in f for f in faces) % 2 == 0
    # At these nine vertices the old counts are even, and the two new
    # colours have equal parity. Enumerate all reachable parities of colour 4.
    image = span(sum(1 << v for v in f if v < 9) for f in faces)
    assert (1 << 9) - 1 not in image
    return len(image)


def main():
    if not __debug__:
        raise RuntimeError("Enable assertions to run the audit")
    orders, nullities = Counter(), Counter()
    choices = 0
    for faces in small_triangulations():
        n, nullity, count = audit_graph(faces)
        orders[n] += 1
        nullities[nullity] += 1
        choices += count
    assert orders == {4: 1, 5: 1, 6: 2, 7: 5}
    assert nullities == {0: 5, 1: 3, 2: 1}
    assert choices == 204
    print("Triangulations by order:", dict(sorted(orders.items())))
    print("Triangulations by incidence nullity:", dict(sorted(nullities.items())))
    print("Repair/colouring choices with all target vectors verified:", choices)
    print("Prescribed 14-vertex example: all-odd absent from", prescribed_example(),
          "reachable colour-4 parity vectors")


if __name__ == "__main__":
    main()

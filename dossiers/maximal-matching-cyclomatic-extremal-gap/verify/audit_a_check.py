"""Independent finite audit. Run with Python 3.10+ using only the standard library.

After suppressing degree-two vertices, every connected leafless tricyclic
graph has a connected multigraph kernel of minimum degree three. Its degree
excess is four, so it has at most four vertices. Enumerate all such kernels
and every simple subdivision at order 14. Symmetries can repeat graphs.
"""

from collections import Counter
from functools import cache
from itertools import combinations, combinations_with_replacement, permutations


def adjacency(order, edges):
    """Ignore multiplicities for reachability, retaining the original edge list."""
    graph = [set() for _ in range(order)]
    for u, v in edges:
        assert 0 <= u < order and 0 <= v < order
        graph[u].add(v)
        graph[v].add(u)
    return graph


def connected(graph):
    seen = {0}
    stack = [0]
    while stack:
        for v in graph[stack.pop()]:
            if v not in seen:
                seen.add(v)
                stack.append(v)
    return len(seen) == len(graph)


def isomorphic(left, right):
    """Test all feasible bijections, checking both adjacency and nonadjacency."""
    if len(left) != len(right):
        return False

    def profiles(graph):
        return [tuple(sorted(len(graph[v]) for v in neighbors)) for neighbors in graph]

    # Neighbor degrees restrict the search. Only a full bijection can certify a match.
    profiles_right = profiles(right)
    candidates = [[v for v, q in enumerate(profiles_right) if q == p]
                  for p in profiles(left)]
    order = sorted(range(len(left)), key=lambda u: (len(candidates[u]), -len(left[u])))
    mapping = {}
    used = set()

    def extend(i):
        if i == len(order):
            return True
        u = order[i]
        for v in candidates[u]:
            if v in used:
                continue
            if any((a in left[u]) != (b in right[v]) for a, b in mapping.items()):
                continue
            mapping[u] = v
            used.add(v)
            if extend(i + 1):
                return True
            used.remove(v)
            del mapping[u]
        return False

    return extend(0)


def kernels():
    for order in range(1, 5):
        possible = list(combinations_with_replacement(range(order), 2))
        seen = set()
        for edges in combinations_with_replacement(possible, order + 2):
            degree = Counter(v for edge in edges for v in edge)
            if any(degree[v] < 3 for v in range(order)):
                continue
            if not connected(adjacency(order, edges)):
                continue
            label = min(
                tuple(sorted(tuple(sorted((perm[a], perm[b]))) for a, b in edges))
                for perm in permutations(range(order))
            )
            if label not in seen:
                seen.add(label)
                yield order, label


def subdivisions(order, edges, target):
    def extend(i, next_vertex, lengths, expanded):
        if i == len(edges):
            if next_vertex == target:
                yield expanded
            return
        a, b = edges[i]
        # A loop requires at least two internal vertices. Parallel paths
        # can be sorted by length, and at most one can be a single edge.
        minimum = 2 if a == b else 0
        if i and edges[i - 1] == edges[i]:
            minimum = max(1, lengths[-1], minimum)
        remaining = target - next_vertex
        start = remaining if i + 1 == len(edges) else minimum
        for extra in range(max(minimum, start), remaining + 1):
            path = [a, *range(next_vertex, next_vertex + extra), b]
            yield from extend(i + 1, next_vertex + extra, lengths + [extra],
                              expanded + list(zip(path, path[1:])))
    yield from extend(0, order, [], [])


def maximal_histogram(edges):
    """Bron-Kerbosch on edge compatibility. Maximal cliques are maximal matchings."""
    endpoints = [(1 << a) | (1 << b) for a, b in edges]
    compatible = [sum(1 << j for j, other in enumerate(endpoints) if not pair & other)
                  for pair in endpoints]
    hist = Counter()

    def visit(size, possible, excluded):
        if not possible:
            if not excluded:
                hist[size] += 1
            return
        # Any pivot in the union is valid, including the lowest-numbered one.
        union = possible | excluded
        pivot = (union & -union).bit_length() - 1
        branches = possible & ~compatible[pivot]
        while branches:
            bit = branches & -branches
            neighbors = compatible[bit.bit_length() - 1]
            visit(size + 1, possible & neighbors, excluded & neighbors)
            possible ^= bit
            excluded |= bit
            branches ^= bit

    visit(0, (1 << len(edges)) - 1, 0)
    return hist


PAIR = ((0, 1),)
SQUARE = ((0, 1), (1, 2), (2, 3), (3, 0))
THETA = ((0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 0), (0, 3))


def joined_parts(parts, hub):
    """Return order and edge list. Each part uses consecutive labels from zero."""
    offset = 0
    edges = []
    for part in parts:
        if offset:
            edges.append((hub, offset))
        edges.extend((a + offset, b + offset) for a, b in part)
        offset += 1 + max(max(edge) for edge in part)
    return offset, edges


@cache
def templates(c, m):
    k = m - 2 * c
    return [
        ("first", joined_parts([PAIR] + [SQUARE] * c + [PAIR] * (k - 1), 0)),
        ("first", joined_parts([SQUARE] * c + [PAIR] * k, 0)),
        ("second", joined_parts([THETA] + [SQUARE] * (c - 2) + [PAIR] * (k + 1), 0)),
    ]


def degree_signature(graph):
    return tuple(sorted(map(len, graph)))


@cache
def indexed_templates(c, m):
    result = []
    for kind, (order, edges) in templates(c, m):
        graph = adjacency(order, edges)
        result.append((kind, graph, degree_signature(graph)))
    return result


def check(edges, c, m, histogram=None):
    graph = adjacency(2 * m, edges)
    assert len(edges) == 2 * m - 1 + c
    # A loop or repeated undirected edge would reduce the sum of set sizes.
    assert sum(map(len, graph)) == 2 * len(edges) and connected(graph)
    signature = degree_signature(graph)
    expected = next((kind for kind, template, degrees in indexed_templates(c, m)
                     if degrees == signature and isomorphic(template, graph)), "lower")
    hist = maximal_histogram(edges) if histogram is None else histogram
    p = hist[m]
    total = sum(hist.values())
    excess = sum((size - (m - 1)) * count for size, count in hist.items())
    b = m - c
    if expected == "lower":
        correct = (3 * total > (3 * b + 2) * p and (3 * b + 2) * excess < 3 * total)
    else:
        expected_p = 2 ** c if expected == "first" else 3 * 2 ** (c - 2)
        denominator = 3 * b if expected == "first" else 3 * b + 2
        correct = p == expected_p and set(hist) == {m - 1, m} and 3 * total == denominator * p
    assert correct, (c, m, expected, hist, edges)
    return expected


def leafless_boundary():
    counts = Counter()
    kernel_count = 0
    for order, kernel in kernels():
        kernel_count += 1
        for edges in subdivisions(order, kernel, 14):
            counts[check(edges, 3, 7)] += 1
    assert counts == {"lower": 6101}, counts
    print("Leafless boundary:", kernel_count, "kernels,", dict(counts), flush=True)


def pendant_extensions():
    counts = Counter()
    # Start with a minimum-degree-two core. Split the new branches among
    # arbitrary attachment vertices, including off-center and adjacent pairs.
    for c, m in [(3, 7), (3, 8), (4, 9), (4, 10), (5, 11)]:
        for parts in [[SQUARE] * c, [THETA] + [SQUARE] * (c - 2)]:
            order, core = joined_parts(parts, 0)
            pairs = (2 * m - order) // 2
            # All multisets at the boundary, and multisets on at most five
            # distinct candidate vertices in the larger, nonboundary cases.
            ports = range(order) if m == 2 * c + 1 else [0, 1, 2, 3, order - 1]
            for roots in combinations_with_replacement(ports, pairs):
                edges = core.copy()
                for i, root in enumerate(roots):
                    start = order + 2 * i
                    edges.extend([(root, start), (start, start + 1)])
                counts[check(edges, c, m)] += 1
        for expected, (_, edges) in templates(c, m):
            assert check(edges, c, m) == expected
            counts[expected] += 1
    assert counts == {"lower": 469, "first": 15, "second": 10}, counts
    print("Pendant extensions and controls:", dict(counts))


def uncovered_set_histogram(graph):
    """For each independent uncovered set, count perfect matchings on its complement."""
    full = (1 << len(graph)) - 1
    neighbors = [sum(1 << v for v in row) for row in graph]
    histogram = Counter()

    @cache
    def perfect(covered):
        if not covered:
            return 1
        first = covered & -covered
        rest = covered ^ first
        partners = neighbors[first.bit_length() - 1] & rest
        count = 0
        while partners:
            partner = partners & -partners
            count += perfect(rest ^ partner)
            partners ^= partner
        return count

    def visit(uncovered, available):
        covered = full ^ uncovered
        if covered.bit_count() % 2 == 0:
            count = perfect(covered)
            if count:
                histogram[covered.bit_count() // 2] += count
        # Add vertices in increasing order and exclude neighbors of each addition.
        while available:
            vertex = available & -available
            available ^= vertex
            visit(uncovered | vertex, available & ~neighbors[vertex.bit_length() - 1])

    visit(0, full)
    perfect.cache_clear()
    return histogram


def single_edge_replacements():
    """Exhaust every connected one-edge replacement of the three boundary templates."""
    c, m = 3, 7
    all_edges = set(combinations(range(2 * m), 2))
    counts = Counter()
    no_perfect = 0
    for kind, (order, edges) in templates(c, m):
        original = {tuple(sorted(edge)) for edge in edges}
        missing = all_edges - original
        cases = [original]
        cases.extend((original - {old}) | {new} for old in original for new in missing)
        for case in cases:
            graph = adjacency(order, case)
            if not connected(graph):
                continue
            hist = uncovered_set_histogram(graph)
            assert hist == maximal_histogram(case), (case, hist)
            result = check(case, c, m, histogram=hist)
            assert case != original or result == kind
            counts[result] += 1
            no_perfect += hist[m] == 0
    assert set(counts) == {"first", "second", "lower"} and no_perfect
    print("Connected edge replacements and controls:", dict(counts),
          "including", no_perfect, "without a perfect matching")


if __name__ == "__main__":
    leafless_boundary()
    pendant_extensions()
    single_edge_replacements()

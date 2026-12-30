"""Independent finite audit for consecutive-cycle saturation. Standard library only."""
from collections import Counter
from itertools import combinations
from random import Random


def graph(order, edges=()):
    adj = [set() for _ in range(order)]
    for u, v in edges:
        adj[u].add(v)
        adj[v].add(u)
    return adj


def edges_of(adj):
    return {(u, v) for u, row in enumerate(adj) for v in row if u < v}


def free_trees(limit):
    """Enumerate rooted unordered trees by multisets of previously built branches."""
    sizes, children = [], []
    by_order = {}
    for n in range(1, limit + 1):
        previous = len(sizes)

        def forests(remaining, first):
            if remaining == 0:
                yield ()
                return
            for i in range(first, previous):
                if sizes[i] > remaining:
                    break
                for tail in forests(remaining - sizes[i], i):
                    yield (i, *tail)

        representatives = []
        for branches in forests(n - 1, 0):
            sizes.append(n)
            children.append(branches)
            # Root at a centroid. In the bicentroid case, orient the middle
            # edge by the ordered pair of rooted halves (equal halves coincide).
            if branches and 2 * sizes[branches[-1]] > n:
                continue
            if branches and 2 * sizes[branches[-1]] == n:
                if branches[:-1] > children[branches[-1]]:
                    continue
            representatives.append(len(children) - 1)
        by_order[n] = representatives

    def decode(root):
        adj = []

        def append(vertex):
            u = len(adj)
            adj.append(set())
            for branch in children[vertex]:
                v = append(branch)
                adj[u].add(v)
                adj[v].add(u)
            return u

        append(root)
        return adj

    return {n: [decode(root) for root in roots] for n, roots in by_order.items()}


def arms(adj, start, blocked=None, cutoff=5):
    """A simple path prefix as (far endpoint, vertex mask, length)."""
    mask = 1 << start
    if blocked is not None:
        mask |= 1 << blocked
    stack = [(start, mask, 0)]
    while stack:
        u, used, length = stack.pop()
        yield u, used & ~(1 << blocked) if blocked is not None else used, length
        if length < cutoff:
            for v in adj[u]:
                if not used & (1 << v):
                    stack.append((v, used | (1 << v), length + 1))


def available_in_tree(adj):
    # A tree has a unique simple path between each two vertices.
    pairs = set(combinations(range(len(adj)), 2))
    for root in range(len(adj)):
        for end, _, length in arms(adj, root, cutoff=6):
            if root < end and length != 2:
                pairs.discard((root, end))
    return pairs


def after_insertion(adj, available, edge):
    # In a free graph, an available edge can be inserted safely. Every newly
    # forbidden insertion now has a witnessing path through that edge. Split
    # that path into two disjoint arms in the old graph.
    u, v = edge
    left = list(arms(adj, u, v))
    right = list(arms(adj, v, u))
    remaining = available - {edge}
    for a, first_mask, i in left:
        for b, second_mask, j in right:
            if 2 <= i + j <= 5 and not first_mask & second_mask:
                remaining.discard((min(a, b), max(a, b)))
    return remaining


def midpoint_oracle(adj):
    # Independent of the update rule. Every simple path of length 3..6
    # splits into disjoint arms of lengths (1,2), (2,2), (2,3), or (3,3).
    witnessed = set()
    for mid in range(len(adj)):
        halves = [[], [], [], []]
        for end, mask, length in arms(adj, mid, cutoff=3):
            halves[length].append((end, mask ^ (1 << mid)))
        for i, j in ((1, 2), (2, 2), (2, 3), (3, 3)):
            for a, first_mask in halves[i]:
                for b, second_mask in halves[j]:
                    if not first_mask & second_mask:
                        witnessed.add((min(a, b), max(a, b)))
    present = edges_of(adj)
    assert not present & witnessed, ("forbidden cycle", present & witnessed)
    return set(combinations(range(len(adj)), 2)) - present - witnessed


def search_below(adj, available, budget, last=(-1, -1)):
    """Find a maximal graph with at most budget further insertions."""
    if not available:
        assert not midpoint_oracle(adj)
        return edges_of(adj)
    if not budget:
        return None
    for edge in sorted(available):
        if edge <= last:
            continue
        remaining = after_insertion(adj, available, edge)
        u, v = edge
        adj[u].add(v)
        adj[v].add(u)
        witness = search_below(adj, remaining, budget - 1, edge)
        adj[u].remove(v)
        adj[v].remove(u)
        if witness is not None:
            return witness
    return None


def example(paths, triangles=0, leaves=0):
    edges = []
    n = 2
    for _ in range(paths):
        path = (0, n, n + 1, n + 2, 1)
        edges.extend(zip(path, path[1:]))
        n += 3
    sites = list(range(n, n + 2 * triangles))
    for a, b in zip(sites[::2], sites[1::2]):
        edges.extend(((0, a), (a, b), (b, 0)))
    n += 2 * triangles
    for a in sites[:leaves]:
        edges.append((a, n))
        n += 1
    return graph(n, edges)


def exact_orders():
    trees = free_trees(13)
    for n, count in zip(range(8, 14), (23, 47, 106, 235, 551, 1301)):
        assert len(trees[n]) == count
        bound = (5 * n - 5) // 4
        if n == 9:
            adj = graph(9, [(i, (i + 1) % 8) for i in range(8)] + [(0, 8), (1, 8)])
        else:
            t = (n - 5) // 4
            adj = example(2, t, n - 8 - 2 * t)
        assert len(adj) == n and len(edges_of(adj)) == bound and not midpoint_oracle(adj)
        for tree in trees[n]:
            available = available_in_tree(tree)
            assert available == midpoint_oracle(tree)
            # Every smaller saturated graph has a spanning tree and can be
            # built by inserting its other edges in increasing order.
            witness = search_below(tree, available, bound - n)
            assert witness is None, (n, witness)
        print(f"n={n}: exact minimum {bound} ({count} free trees)", flush=True)


def blocks(adj):
    # DFS edge stack. A child subtree closes a block when it cannot reach
    # a strict ancestor of its parent by a back edge.
    seen, pending, result = {}, [], []

    def visit(u, parent):
        seen[u] = low = len(seen)
        for v in adj[u]:
            edge = (min(u, v), max(u, v))
            if v not in seen:
                pending.append(edge)
                child_low = visit(v, u)
                low = min(low, child_low)
                if child_low >= seen[u]:
                    part = set()
                    while edge not in part:
                        part.add(pending.pop())
                    result.append(part)
            elif v != parent and seen[v] < seen[u]:
                pending.append(edge)
                low = min(low, seen[v])
        return low

    visit(0, None)
    assert len(seen) == len(adj) and not pending
    return result


def check_bounds(adj):
    assert not midpoint_oracle(adj)
    n, m = len(adj), len(edges_of(adj))
    assert 4 * m >= 5 * n - 8
    parts = blocks(adj)
    long = [part for part in parts if len(part) > 3]
    assert len(long) <= 1
    if not long:
        return "triangles and bridges"
    core = long[0]
    nodes = set().union(*core)
    plain = {edge for edge in core if not adj[edge[0]] & adj[edge[1]]}
    triangle_edges = core - plain
    plain_ends = {v for edge in plain for v in edge}
    tri_ends = {v for edge in triangle_edges for v in edge}
    k = len(core) - len(nodes) + 1
    t, rem = divmod(len(triangle_edges), 3)
    assert not rem
    assert len(nodes) + len(nodes - plain_ends) <= 4 * k + 4
    assert 2 * len(plain) <= 10 * (k - t) + 6 + len(plain_ends & tri_ends)
    if t:
        return "mixed long block"
    total_triangles = sum(len(part) == 3 for part in parts)
    assert 3 * m >= 4 * n - 8 - total_triangles
    return "triangle-free long block"


def stress():
    # Test every placement of a new triangle vertex on a subset of C8's
    # eight edges. This includes all-triangle, mixed and bare long cycles.
    ring = [(i, (i + 1) % 8) for i in range(8)]
    for mask in range(256):
        edges = ring.copy()
        n = 8
        for i, (a, b) in enumerate(ring):
            if mask & (1 << i):
                edges.extend(((a, n), (b, n)))
                n += 1
        check_bounds(graph(n, edges))
    for p in range(2, 8):
        for t in range(5):
            adj = example(p, t, 2 * t)
            assert check_bounds(adj) == "triangle-free long block"
            assert 3 * len(edges_of(adj)) == 4 * len(adj) - 8 - t
    print("256 triangle placements and 30 equality instances passed.", flush=True)

    rng = Random(78311)
    kinds = Counter()
    for trial in range(400):
        n = rng.randrange(13, 33)
        if trial % 5 == 0:
            # Keep a sample with a triangle-free core by planting a saturated
            # theta graph and completing the order with triangle blocks.
            p = rng.choice([p for p in range(2, (n - 2) // 3 + 1)
                            if n - (3 * p + 2) != 1])
            gap = n - (3 * p + 2)
            t = (gap + 3) // 4
            adj = example(p, t, gap - 2 * t)
        else:
            adj = graph(n, [(v, rng.randrange(v)) for v in range(1, n)])
            available = available_in_tree(adj)
            while available:
                edge = rng.choice(sorted(available))
                available = after_insertion(adj, available, edge)
                u, v = edge
                adj[u].add(v)
                adj[v].add(u)
        assert len(adj) == n
        kinds[check_bounds(adj)] += 1
    assert len(kinds) == 3
    print(f"400 saturated samples on 13..32 vertices: {dict(kinds)}", flush=True)


if __name__ == "__main__":
    exact_orders()
    stress()

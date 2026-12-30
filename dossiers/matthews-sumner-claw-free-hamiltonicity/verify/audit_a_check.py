"""Independent finite checks for the proof note. Uses only Python's standard library."""

from collections import Counter
from itertools import combinations
from functools import lru_cache


def demand(condition, evidence):
    if not condition:
        raise AssertionError(evidence)


def vertices(mask):
    while mask:
        bit = mask & -mask
        yield bit.bit_length() - 1
        mask ^= bit


def graph(n, edges):
    adj = [0] * n
    for u, v in edges:
        adj[u] |= 1 << v
        adj[v] |= 1 << u
    return tuple(adj)


def all_graphs(n):
    pairs = list(combinations(range(n), 2))
    for mask in range(1 << len(pairs)):
        yield graph(n, (pairs[i] for i in vertices(mask)))


def components(adj, active):
    while active:
        frontier = active & -active
        part = frontier
        while frontier:
            neighbors = 0
            for v in vertices(frontier):
                neighbors |= adj[v]
            frontier = neighbors & active & ~part
            part |= frontier
        yield part
        active ^= part


def induced(adj, active):
    labels = list(vertices(active))
    return graph(len(labels), ((a, b) for a, b in combinations(range(len(labels)), 2)
                               if adj[labels[a]] & (1 << labels[b])))


@lru_cache(maxsize=None)
def collapsible(adj):
    # Enumerate actual connected spanning subgraphs, without using tree packing.
    n = len(adj)
    full = (1 << n) - 1
    edges = [(u, v) for u, v in combinations(range(n), 2) if adj[u] & (1 << v)]
    attained = set()
    for size in range(n - 1, len(edges) + 1):
        for selected in combinations(edges, size):
            sub = graph(n, selected)
            if next(components(sub, full)) == full:
                attained.add(sum(1 << v for v, row in enumerate(sub) if row.bit_count() % 2))
    return len(attained) == 1 << (n - 1)


def check_shortfalls():
    tested = reduced = 0
    for n in range(2, 7):
        full = (1 << n) - 1
        for adj in all_graphs(n):
            if next(components(adj, full)) != full:
                continue
            if any(adj[u] & adj[v] for u in range(n) for v in vertices(adj[u])):
                continue  # Every triangle is itself collapsible.
            tested += 1
            if any(collapsible(induced(adj, sub)) for sub in range(1, full + 1)
                   if sub.bit_count() >= 2):
                continue
            reduced += 1
            m = sum(row.bit_count() for row in adj) // 2
            shortfall = 2 * n - 2 - m
            demand(shortfall >= min(n - 1, 2), ("density", adj))
            if n > 2 and shortfall <= 2:
                # Match K_{2,n-2} by all adjacencies, including absent edges.
                demand(any(all(row == (full ^ side if side & (1 << v) else side)
                               for v, row in enumerate(adj))
                           for i, j in combinations(range(n), 2)
                           for side in [(1 << i) | (1 << j)]), ("classification", adj))
    print("Connected labeled triangle-free graphs through six vertices:", tested,
          "reduced:", reduced)


@lru_cache(maxsize=None)
def orders(adj):
    # A vertex order splits into paths wherever consecutive vertices miss an edge.
    # Retain both the first and last vertex to test the closing edge separately.
    n = len(adj)
    full = (1 << n) - 1
    states = {(1 << v, v, v): 0 for v in range(n)}
    for _ in range(1, n):
        after = {}
        for (used, first, last), cost in states.items():
            for v in vertices(full ^ used):
                key = (used | (1 << v), first, v)
                breaks = cost + int(not adj[last] & (1 << v))
                if breaks < after.get(key, n):
                    after[key] = breaks
        states = after
    return (1 + min(states.values()),
            any(cost == 0 and bool(adj[last] & (1 << first))
                for (_, first, last), cost in states.items()))


def check_closure():
    trials = 0
    for n in range(3, 7):
        full = (1 << n) - 1
        for adj in all_graphs(n):
            if next(components(adj, full)) != full:
                continue
            if any(not (adj[a] & ((1 << b) | (1 << c)) or adj[b] & (1 << c))
                   for row in adj for a, b, c in combinations(vertices(row), 3)):
                continue
            for row in adj:
                if row.bit_count() < 3 or next(components(adj, row)) != row:
                    continue
                new = tuple(a | (row ^ (1 << v)) if row & (1 << v) else a
                            for v, a in enumerate(adj))
                if new != adj:
                    demand(orders(new) == orders(adj), ("closure", adj, row))
                    trials += 1
    print("Eligible single completions on labeled connected graphs through order six:", trials)


def trail_count(parts, odd):
    # Includes the zero-length trail needed for each isolated retained vertex.
    return sum(max(1, (part & odd).bit_count() // 2) for part in parts)


def check_deficit_ten():
    # In the girth-five branch a degree d requires 1+d+2d vertices.
    # Through order 14 this forces maximum degree <=4, exactly ten cubics,
    # and thus fixes the entire degree multiset. Generate breadth-first,
    # ordering each batch of fresh neighbors by degree to break symmetry.
    for n in range(10, 15):
        types = [4 if n > 10 else 3]
        adj = [0] * n
        full = (1 << n) - 1
        counts = Counter()

        def grow(v, cubics_left, highs_left):
            if v == len(types):
                if v < n:
                    return
                counts["histories"] += 1
                for shore in range(1, full, 2):
                    if 2 <= shore.bit_count() <= n - 2:
                        if sum((adj[i] & ~shore).bit_count() for i in vertices(shore)) < 4:
                            return
                counts["eligible"] += 1
                # First try an actual cycle using all vertices or omitting
                # one or two independent cubics. This is stronger than needed.
                @lru_cache(maxsize=None)
                def traverse(start, end, remaining):
                    if not remaining:
                        return bool(adj[end] & (1 << start))
                    return any(traverse(start, x, remaining ^ (1 << x))
                               for x in vertices(adj[end] & remaining))

                cubic = [i for i in range(n) if types[i] == 3]
                for size in range(3):
                    for omit in combinations(cubic, size):
                        if size == 2 and adj[omit[0]] & (1 << omit[1]):
                            continue
                        keep = full ^ sum(1 << i for i in omit)
                        start = next(vertices(keep))
                        if traverse(start, start, keep ^ (1 << start)):
                            counts["cycle misses " + str(size)] += 1
                            return
                # A noncubic can use degree four. Enumerate the cycle space
                # before calling a graph a failure. The first lower-numbered
                # neighbor of each nonroot is a spanning-tree parent.
                parents = [None] + [min(vertices(adj[i])) for i in range(1, n)]
                chords = [(i, j) for i in range(n) for j in vertices(adj[i])
                          if i < j and parents[j] != i]
                for mask in range(1 << len(chords)):
                    edges = [chords[i] for i in vertices(mask)]
                    odd = 0
                    for i, j in edges:
                        odd ^= (1 << i) | (1 << j)
                    for j in range(n - 1, 0, -1):
                        if odd & (1 << j):
                            i = parents[j]
                            edges.append((i, j))
                            odd ^= (1 << i) | (1 << j)
                    sub = graph(n, edges)
                    omit = [i for i, row in enumerate(sub) if not row]
                    if len(omit) > 2 or any(types[i] != 3 for i in omit):
                        continue
                    if any(adj[i] & (1 << j) for i, j in combinations(omit, 2)):
                        continue
                    keep = full ^ sum(1 << i for i in omit)
                    if next(components(sub, keep)) == keep:
                        counts["branching even subgraph"] += 1
                        return
                raise AssertionError(("deficit ten", tuple(adj)))

            need = types[v] - adj[v].bit_count()
            old_order = len(types)
            # Adding an edge to a vertex within distance three creates a
            # cycle of length at most four, even across a previous BFS batch.
            blocked = 1 << v
            for _ in range(3):
                for i in vertices(blocked):
                    blocked |= adj[i]
            old = [i for i in range(v + 1, old_order) if not blocked & (1 << i)
                   and adj[i].bit_count() < types[i]]
            for take in range(max(0, need - cubics_left - highs_left), min(need, len(old)) + 1):
                for chosen in combinations(old, take):
                    if any((adj[i] & ((1 << j) | adj[j])) for i, j in combinations(chosen, 2)):
                        continue
                    fresh = need - take
                    for high in range(max(0, fresh - cubics_left), min(fresh, highs_left) + 1):
                        types.extend([4] * high + [3] * (fresh - high))
                        neighbors = chosen + tuple(range(old_order, len(types)))
                        for i in neighbors:
                            adj[v] |= 1 << i
                            adj[i] |= 1 << v
                        grow(v + 1, cubics_left - fresh + high, highs_left - high)
                        for i in neighbors:
                            adj[v] ^= 1 << i
                            adj[i] ^= 1 << v
                        del types[old_order:]

        grow(0, 10 - int(types[0] == 3), n - 10 - int(types[0] == 4))
        if n == 10:
            demand(counts["cycle misses 1"] > 0, "missing Petersen case")
        print("Deficit ten, girth at least five, order", n, dict(counts))


def check_star_deletion():
    counts = Counter()
    for n in range(2, 7):
        full = (1 << n) - 1
        for adj in all_graphs(n):
            # Consider the graph AFTER deletion. Its parity determines exactly
            # which leaves of the star were used. Vertex 0 is the center.
            odd = sum(1 << v for v, row in enumerate(adj) if row.bit_count() % 2)
            leaves = odd & ~1
            if not leaves:
                continue
            parts = list(components(adj, full))
            if any(not part & (1 | leaves) for part in parts):
                continue  # Restoring the used star edges would leave this disconnected.
            a = leaves.bit_count()
            raw = trail_count(parts, odd)
            # If a<t the strongest required bound occurs at t=a+1.
            if a < n - 1:
                demand(raw <= (a + 2) // 2, ("partially used star", adj))
                counts["partial"] += 1
            for v1 in vertices(leaves):
                # If a=t every leaf, including the prescribed original neighbor,
                # was used. If necessary the original copy is still available.
                counts["all"] += 1
                if raw <= (a + 1) // 2:
                    continue
                demand(not adj[0] & (1 << v1), ("original already in use", adj, v1))
                repaired = list(adj)
                repaired[0] |= 1 << v1
                repaired[v1] |= 1
                fixed = trail_count(components(repaired, full), odd ^ 1 ^ (1 << v1))
                demand(fixed <= (a + 1) // 2, ("parallel-edge repair", adj, v1))
                counts["repair"] += 1
    demand(counts["repair"] > 0, "missing even-star boundary case")
    print("Star-deletion cases through order six:", dict(sorted(counts.items())))


if __name__ == "__main__":
    check_shortfalls()
    check_closure()
    check_deficit_ten()
    check_star_deletion()

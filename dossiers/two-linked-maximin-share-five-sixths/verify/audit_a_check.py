"""Exact audits of discrete instances and continuous valuation families."""
from collections import Counter
from functools import lru_cache
from itertools import combinations, permutations
from random import Random


def bits(mask):
    while mask:
        bit = mask & -mask
        yield bit
        mask ^= bit


class Graph:
    def __init__(self, n, edges):
        self.full = (1 << n) - 1
        self.vertices = tuple(bits(self.full))
        adj = {v: 0 for v in self.vertices}
        for i, j in edges:
            adj[1 << i] |= 1 << j
            adj[1 << j] |= 1 << i
        self.adj = adj
        self.neighbors = [0] * (1 << n)
        self.connected = [False] * (1 << n)
        for mask in range(1, 1 << n):
            v = mask & -mask
            self.neighbors[mask] = self.neighbors[mask ^ v] | adj[v]
        for mask in range(1, 1 << n):
            self.connected[mask] = self.reach(mask & -mask, mask) == mask
        self.cuts = [s for s in range(1, self.full, 2)
                     if self.connected[s] and self.connected[self.full ^ s]]

    def reach(self, start, allowed):
        seen = start
        while True:
            expanded = seen | (allowed & self.neighbors[seen])
            if expanded == seen:
                return seen
            seen = expanded

    def k_connected(self, k):
        return len(self.vertices) > k and all(
            self.connected[self.full ^ sum(deleted)] for d in range(k)
            for deleted in combinations(self.vertices, d))

    def linked(self):
        # Enumerate a first simple path, then search for the second in its complement.
        def route(v, target, used, x, y):
            if v == target:
                return bool(self.reach(x, self.full ^ used) & y)
            return any(route(u, target, used | u, x, y)
                       for u in bits(self.adj[v] & ~(used | x | y)))

        for a, b, c, d in combinations(self.vertices, 4):
            for t, x, y in ((b, c, d), (c, b, d), (d, b, c)):
                if not route(a, t, a, x, y):
                    return False
        return True

    @lru_cache(maxsize=256)
    def configuration(self, a, b, c):
        allowed = self.full ^ (b | c)
        candidates = [p for p in range(1, allowed + 1)
                      if p & (a | ~allowed) == 0 and self.connected[p]
                      and self.neighbors[p] & (b | c) == b | c]
        for p, q in combinations(candidates, 2):
            if p & q:
                continue
            r = allowed ^ (p | q)
            if self.connected[r] and all(self.neighbors[r] & x for x in (p, q, c)):
                return True
        return False

    def shares(self, weights):
        values = [0]
        for w in weights:
            values += [v + w for v in values]
        total = values[-1]
        m = max(v for v in values if 2*v <= total)
        c = max(min(values[s], total - values[s]) for s in self.cuts)
        return m, c


def small_graphs(n):
    """One representative of each 3-connected isomorphism class."""
    pairs = list(combinations(range(n), 2))
    edge_bit = {e: 1 << i for i, e in enumerate(pairs)}
    seen = set()
    for mask in range(1 << len(pairs)):
        if mask in seen or mask.bit_count() * 2 < 3*n:
            continue
        edges = [e for e in pairs if mask & edge_bit[e]]
        g = Graph(n, edges)
        if not g.k_connected(3):
            continue
        for perm in permutations(range(n)):
            seen.add(sum(edge_bit[tuple(sorted((perm[i], perm[j])))] for i, j in edges))
        yield g


def compositions(total, n):
    if n == 1:
        yield (total,)
    else:
        for first in range(total + 1):
            for tail in compositions(total-first, n-1):
                yield (first,) + tail


def normalized_inputs(weights, m):
    """All integral trims, before the final common scaling, for every optimum."""
    excess = sum(weights) - 2*m
    if not excess:
        yield weights
        return
    for mask in range(1, (1 << len(weights)) - 1):
        if sum(w for i, w in enumerate(weights) if mask & (1 << i)) != m:
            continue
        larger = [i for i in range(len(weights)) if not mask & (1 << i)]
        for trim in compositions(excess, len(larger)):
            if all(d <= weights[i] for i, d in zip(larger, trim)):
                adjusted = list(weights)
                for i, d in zip(larger, trim):
                    adjusted[i] -= d
                yield tuple(adjusted)


def audit(g, cases, stats):
    universal = {v for v in g.vertices if g.adj[v] == g.full ^ v}
    two_common = all((g.adj[u] & g.adj[v]).bit_count() >= 2
                     for u, v in combinations(g.vertices, 2) if not g.adj[u] & v)
    covered = bool((universal or two_common) and g.linked()) or (
        g.k_connected(4) and all(g.adj[a] & g.adj[b] & g.adj[c]
                                 for a, b, c in combinations(g.vertices, 3)))
    for w in cases:
        m, cval = g.shares(w)
        stats["weight vectors"] += 1
        if 6*cval >= 5*m:
            stats["positive equalities"] += int(m > 0 and 6*cval == 5*m)
            continue
        witness = (g.adj, w, m, cval)
        assert not covered, witness
        stats["failures outside Theorem 1"] += 1
        for p in set(normalized_inputs(w, m)):
            stats["failure normalizations checked"] += 1
            heavy = [(v, x) for v, x in zip(g.vertices, p) if 3*x > m]
            assert len(heavy) == 3, (witness, p)
            assert 2*(sum(p) - sum(x for _, x in heavy)) < m, (witness, p)
            for (a, x), (b, y), (c, z) in permutations(heavy):
                if x < y or y < z:
                    continue
                assert 6*x < 5*m and y+z <= m, (witness, p)
                assert not (g.adj[b] & c or universal.intersection((a, b, c))), (witness, p)
                for h in bits(g.adj[a] & g.adj[b] & g.adj[c]):
                    assert not g.connected[g.full ^ (h | b | c)], (witness, p)
                assert not g.configuration(a, b, c), (witness, p)


def main():
    stats = Counter()
    counts = {}
    for n in range(4, 7):
        # Total 12 includes integral weights at every half-unit boundary
        # after balanced normalization. The second grid has total 8.
        cases = list(compositions(12, n))
        obstruction_weights = sorted(set(permutations((3, 2, 2, 1) + (0,)*(n-4))))
        cases.extend(obstruction_weights)
        # Preserve strict failures while introducing an excess unit to trim.
        cases.extend(tuple(6*x + (i == 0) for i, x in enumerate(w))
                     for w in obstruction_weights)
        cases.append((0,)*n)
        graphs = list(small_graphs(n))
        counts[n] = len(graphs)
        for g in graphs:
            audit(g, cases, stats)

    sharp = Graph(5, [e for e in combinations(range(5), 2) if e != (0, 1)])
    assert sharp.linked() and sharp.shares((3, 3, 4, 1, 1)) == (6, 5)
    assert stats["failure normalizations checked"] > stats["failures outside Theorem 1"] > 0

    # K8 minus a perfect matching exercises the common-neighbor class
    # without a universal vertex, including very unequal and zero weights.
    cocktail = Graph(8, [(i, j) for i, j in combinations(range(8), 2)
                         if i//2 != j//2])
    assert cocktail.k_connected(4) and all(x.bit_count() == 6 for x in cocktail.adj.values())
    assert all(cocktail.adj[a] & cocktail.adj[b] & cocktail.adj[c]
               for a, b, c in combinations(cocktail.vertices, 3))
    rng = Random(5489)
    cases = (tuple(rng.choice((0, 1, 2, 3, 4, 5, 6, 10**20))
                   for _ in range(8)) for _ in range(1000))
    audit(cocktail, cases, stats)
    print("3-connected graphs by order", counts)
    print(dict(stats))


def audit_sweep_chains():
    """Direct cut-poset test, independent of Graph and the proof's ordering routine.

    For each pair X,Y compute the forced extremes by component deletion.
    Search for a chain of connected cuts between them that moves one free
    vertex at a time. Such a chain certifies the sweep for all real weights
    in its hypotheses, including endpoints with exactly 5/2 or 7/2.
    """
    stats = Counter()
    for n in range(3, 6):
        vertices = frozenset(range(n))
        subsets = [frozenset(s) for k in range(n + 1)
                   for s in combinations(range(n), k)]
        possible_edges = list(combinations(range(n), 2))
        for size in range(n, len(possible_edges) + 1):
            for edges in combinations(possible_edges, size):
                adj = [set() for _ in vertices]
                for u, v in edges:
                    adj[u].add(v)
                    adj[v].add(u)

                def component(seed, allowed):
                    seen = {seed}
                    frontier = [seed]
                    while frontier:
                        new = (adj[frontier.pop()] & allowed) - seen
                        seen.update(new)
                        frontier.extend(new)
                    return frozenset(seen)

                connected = {s for s in subsets if s and component(min(s), s) == s}
                if vertices not in connected or any(vertices - {v} not in connected
                                                    for v in vertices):
                    continue
                stats["labeled biconnected graphs"] += 1
                cuts = {s for s in connected if vertices - s in connected}
                for x in connected:
                    for y in connected:
                        if x & y:
                            continue
                        lower = vertices - component(min(y), vertices - x)
                        upper = component(min(x), vertices - y)
                        admissible = {s for s in cuts if x <= s and s.isdisjoint(y)}
                        witness = (edges, x, y)
                        assert lower in admissible and upper in admissible, witness
                        assert all(lower <= s <= upper for s in admissible), witness
                        reachable = {lower}
                        for s in sorted(admissible, key=len):
                            if any(s - {v} in reachable for v in s - lower):
                                reachable.add(s)
                        assert upper in reachable, witness
                        stats["ordered terminal pairs"] += 1
                        if lower != x or vertices - upper != y:
                            stats["pairs with forced extra vertices"] += 1
    assert stats["pairs with forced extra vertices"] > 0
    print("Independent sweep audit", dict(stats))


def audit_cited_instance():
    """Recompute the linkedness and exact shares of the eight-vertex AFTD graph."""
    g = Graph(8, [(0, 4), (0, 5), (0, 6), (0, 7), (1, 3), (1, 5),
                  (1, 6), (1, 7), (2, 3), (2, 4), (2, 6), (2, 7),
                  (3, 6), (3, 7), (4, 5), (4, 7), (5, 7), (6, 7)])
    def separates(k):
        for pair in combinations(g.vertices, 2):
            p = sum(pair)
            sides = [s for cut in g.cuts for s in (cut, g.full ^ cut) if s & p == p]
            for group in combinations(bits(g.full ^ p), k):
                if not any(s & sum(group) == 0 for s in sides):
                    return False
        return True

    assert separates(3) and not separates(4)
    m, c = g.shares((5, 5, 5, 1, 1, 1, 12, 0))
    assert (m, c) == (15, 13)
    print("AFTD counterexample", {"M": m, "C": c, "(2,3)-linked": True,
                                   "(2,4)-linked": False})


def audit_scope():
    """The Petersen graph is a 2-linked graph outside all three subclasses."""
    pairs = list(combinations(range(5), 2))
    edges = [(i, j) for i, j in combinations(range(len(pairs)), 2)
             if set(pairs[i]).isdisjoint(pairs[j])]
    g = Graph(len(pairs), edges)
    assert g.linked() and {row.bit_count() for row in g.adj.values()} == {3}
    assert all((g.adj[u] & g.adj[v]).bit_count() == 1
               for u, v in combinations(g.vertices, 2) if not g.adj[u] & v)
    print("Petersen graph is 2-linked and outside all three classes")


def audit_continuous_weights():
    """Certify whole affine segments of real valuations by exact cut intervals.

    Both endpoints give a fixed unrestricted cut weight 60 on each side.
    For each connected cut, solve the two linear inequalities for its good
    parameter interval. Their union is exactly where the target is feasible.
    This test uses no Graph methods, forced sets, or heavy-vertex reductions.
    """
    from fractions import Fraction

    def cut_data(n, edges):
        neighbors = [0] * n
        for u, v in edges:
            neighbors[u] |= 1 << v
            neighbors[v] |= 1 << u
        # Grow all connected subsets from singletons by one edge at a time.
        queue = [1 << i for i in range(n)]
        connected = set(queue)
        for subset in queue:
            boundary = 0
            for i, row in enumerate(neighbors):
                if subset & (1 << i):
                    boundary |= row
            for i in range(n):
                grown = subset | (1 << i)
                if boundary & (1 << i) and grown not in connected:
                    connected.add(grown)
                    queue.append(grown)
        full = (1 << n) - 1
        cuts = [s for s in connected if s & 1 and full ^ s in connected]
        return connected, cuts

    def intervals(cuts, start, end, target=50):
        def sums(weights):
            values = [0]
            for w in weights:
                values += [v + w for v in values]
            return values

        assert sum(start) == sum(end) == 120
        left, right = sums(start), sums(end)
        assert any(p == q == 60 for p, q in zip(left, right))
        spans = []
        for p, q in {(left[s], right[s]) for s in cuts}:
            if p == q:
                if target <= p <= 120 - target:
                    return [(0, 1)]
                continue
            lo, hi = sorted((Fraction(target - p, q - p),
                             Fraction(120 - target - p, q - p)))
            lo, hi = max(lo, 0), min(hi, 1)
            if lo <= hi:
                spans.append((lo, hi))
        merged = []
        for lo, hi in sorted(spans):
            if merged and lo <= merged[-1][1]:
                merged[-1] = (merged[-1][0], max(merged[-1][1], hi))
            else:
                merged.append((lo, hi))
        return merged

    # The four-terminal order convention matters in the original definition.
    _, path_three = cut_data(3, [(0, 1), (1, 2)])
    w = (1, 2, 1)
    side_values = [sum(t for i, t in enumerate(w) if mask & (1 << i))
                   for mask in range(8)]
    assert max(min(s, 4 - s) for s in side_values) == 2
    assert max(min(side_values[s], 4 - side_values[s]) for s in path_three) == 1

    pairs = list(combinations(range(5), 2))
    _, sharp = cut_data(5, [e for e in pairs if e != (0, 1)])
    start, end = (0, 60, 40, 10, 10), (60, 0, 40, 10, 10)
    assert intervals(sharp, start, end) == [(0, 1)]
    assert all(not lo <= Fraction(1, 2) <= hi
               for lo, hi in intervals(sharp, start, end, 51))

    _, wheel = cut_data(5, [e for e in pairs if e not in ((0, 2), (1, 3))])
    start, end = (0, 45, 60, 15, 0), (60, 45, 0, 15, 0)
    assert intervals(wheel, start, end) == [(0, Fraction(5, 12)),
                                             (Fraction(7, 12), 1)]

    # This circulant has order above the k=5 equality threshold. The
    # nonedge 0,4 has just one common neighbor. No vertex is universal.
    n = 14
    jumps = {1, 2, 7, 12, 13}
    neighbors = [{(v + j) % n for j in jumps} for v in range(n)]
    assert neighbors[0] & neighbors[4] == {2}
    assert all(v in neighbors[u] or neighbors[u] & neighbors[v]
               for u, v in combinations(range(n), 2))
    assert any(not (neighbors[a] & neighbors[b] & neighbors[c])
               for a, b, c in combinations(range(n), 3))
    edges = [(u, v) for u, v in combinations(range(n), 2) if v in neighbors[u]]
    connected, cuts = cut_data(n, edges)
    full = (1 << n) - 1
    assert all(full ^ sum(1 << v for v in remove) in connected
               for k in range(5) for remove in combinations(range(n), k))
    assert full ^ sum(1 << v for v in neighbors[0]) not in connected

    rng = Random(231005)
    def valuation(sides):
        weights = [0] * n
        for side in sides:
            active = rng.sample(side, rng.randint(1, len(side)))
            marks = [0, *sorted(rng.randint(0, 60) for _ in active[1:]), 60]
            for v, lo, hi in zip(active, marks, marks[1:]):
                weights[v] = hi - lo
        return weights

    for trial in range(72):
        vertices = rng.sample(range(n), n)
        split = 2 + trial % 6
        sides = (vertices[:split], vertices[split:])
        start, end = valuation(sides), valuation(sides)
        assert intervals(cuts, start, end) == [(0, 1)], (trial, start, end)
    print("Exact interval audit: 72 segments on a 5-connected diameter-two "
          "graph of order 14, one sharp family, one negative control")


def audit_spanning_forests():
    """Compare path linkages with partitions obtained by successive edge contractions.

    Start from singleton blocks and merge along original edges. Every connected
    partition occurs, since we can contract a spanning tree in each of its blocks.
    No forced-set, extremal-path, or connected-cut routine is used here.
    """
    rng = Random(952613)
    stats = Counter()

    def forest_partitions(vertices, edges, blocks_needed):
        states = {tuple(1 << v for v in vertices)}
        for _ in range(len(vertices) - blocks_needed):
            grown = set()
            for blocks in states:
                owners = {v: block for block in blocks for v in vertices
                          if block & (1 << v)}
                for u, v in edges:
                    left, right = owners[u], owners[v]
                    if left != right:
                        joined = (set(blocks) - {left, right}) | {left | right}
                        grown.add(tuple(sorted(joined)))
            states = grown
        return states if len(vertices) >= blocks_needed else set()

    def check(n, edges, valuations):
        vertices = tuple(range(n))
        neighbors = [set() for _ in vertices]
        for u, v in edges:
            neighbors[u].add(v)
            neighbors[v].add(u)

        def reached(start, forbidden):
            seen = {start}
            stack = [start]
            while stack:
                new = neighbors[stack.pop()] - seen - forbidden
                stack.extend(new)
                seen.update(new)
            return seen

        # Every deletion of two vertices must leave a connected graph.
        for pair in combinations(vertices, 2):
            banned = set(pair)
            if len(reached(min(set(vertices) - banned), banned)) != n - 2:
                return

        def local_witnesses(a, b, c):
            # All possible y connected to a off some simple b-c path.
            found = set()
            pending = [(b, {b})]
            while pending:
                v, used = pending.pop()
                if v == c:
                    found.update(reached(a, used))
                else:
                    for w in neighbors[v] - used - {a}:
                        pending.append((w, used | {w}))
            return found - {a}

        def sees(left, right):
            return any((left & (1 << u) and right & (1 << v)) or
                       (left & (1 << v) and right & (1 << u)) for u, v in edges)

        linked = True
        for b, c in combinations(vertices, 2):
            if c in neighbors[b]:
                continue  # Delete both endpoints and use the surviving connected graph.
            rest = tuple(v for v in vertices if v not in (b, c))
            inner_edges = [(u, v) for u, v in edges if u in rest and v in rest]
            partitions = forest_partitions(rest, inner_edges, 3)
            roots = {b: 0, c: 0}
            for blocks in partitions:
                for r in blocks:
                    p, q = (block for block in blocks if block != r)
                    if all(sees(x, t) for x in (p, q) for t in (1 << b, 1 << c, r)):
                        for end in (b, c):
                            if sees(r, 1 << end):
                                roots[end] |= r
            for a in rest:
                possible = local_witnesses(a, b, c) == set(rest) - {a}
                for end in (b, c):
                    assert possible == bool(roots[end] & (1 << a)), (edges, a, b, c, end)
                    stats["true local tests" if possible else "false local tests"] += 1
                linked = linked and possible

        stats["linked graphs" if linked else "unlinked graphs"] += 1
        cuts = forest_partitions(vertices, edges, 2)
        for weights in valuations:
            values = [0]
            for w in weights:
                values += [x + w for x in values]
            total = sum(weights)
            unrestricted = max(min(s, total - s) for s in values)
            connected = max(min(values[s], values[t]) for s, t in cuts)
            stats["valuations"] += 1
            if 6 * connected < 5 * unrestricted:
                assert not linked, (edges, weights, unrestricted, connected)
                stats["negative controls"] += 1
            if linked and unrestricted and 6 * connected == 5 * unrestricted:
                stats["positive equalities"] += 1

    # All labeled 3-connected graphs of orders four and five, including the
    # critical weight assignment for every labeling of the sharp graph.
    for n in (4, 5):
        pairs = tuple(combinations(range(n), 2))
        weights = {(0,) * n}
        if n == 5:
            weights.update(permutations((3, 3, 4, 1, 1)))
            weights.update(permutations((2, 2, 3, 1, 0)))
        for count in range((3*n + 1)//2, len(pairs) + 1):
            for edges in combinations(pairs, count):
                check(n, edges, weights)

    # Wheels guarantee 3-connectivity. Add random chords, testing both
    # outcomes of the local criterion, with and without a universal vertex.
    for n in range(6, 10):
        rim = n - 1
        wheel = {tuple(sorted((v, (v + 1) % rim))) for v in range(rim)}
        wheel.update((v, rim) for v in range(rim))
        for trial in range(12):
            edges = wheel.copy()
            if trial % 2:
                edges.remove((0, rim))
                edges.add((0, 2))
            extras = sorted(set(combinations(range(n), 2)) - edges)
            edges.update(rng.sample(extras, min(len(extras), trial // 2)))
            weights = [(2, 3, 2, 1) + (0,) * (n - 4)]
            for _ in range(12):
                weights.append(tuple(rng.choice((0, 1, 2, 3, 4, 10**30 + 1))
                                     for _ in range(n)))
            check(n, sorted(edges), weights)
    assert all(stats[key] for key in ("true local tests", "false local tests",
               "linked graphs", "unlinked graphs", "positive equalities", "negative controls"))
    print("Independent spanning-forest audit", dict(stats))


def audit_real_weight_optima():
    """Find the exact infimum of C/M for each 3-connected graph of order 4 or 5.

    Trim and scale any positive-M instance so both optimal sides weigh one.
    Trimming cannot increase C, and the trimmed instance still has M=1.
    A singleton optimal side gives C=1 by 3-connectivity. In all remaining
    cases some optimal side has two vertices. Relabel these as 0 and 1.

    For each connected cut choose one of its two sides. The least t with
    every chosen side weighing at most t, minimized over these choices, is
    exactly C. For a fixed choice, minimizing t over the product of the
    two weight simplices is a linear program attaining its minimum at a
    vertex (its minimum face is compact). The active equations there are
    zero vertex weights and side weights equal to t. Enumerate a superset
    of the bases using ALL sides, then evaluate the actual C at the resulting
    feasible weights. Superfluous candidates are legitimate valuations.
    """
    from fractions import Fraction

    def intersection(equations):
        # Rows contain integer coefficients followed by the right-hand side.
        rows = [list(row) for row in equations]
        dim = len(rows)
        for col in range(dim):
            pivot = next((i for i in range(col, dim) if rows[i][col]), None)
            if pivot is None:
                return None
            rows[col], rows[pivot] = rows[pivot], rows[col]
            head = rows[col]
            for i in range(col + 1, dim):
                row = rows[i]
                if row[col]:
                    rows[i] = [head[col] * y - row[col] * x for x, y in zip(head, row)]
        result = [0] * dim
        for i in reversed(range(dim)):
            remainder = sum(rows[i][j] * result[j] for j in range(i + 1, dim))
            result[i] = Fraction(rows[i][-1] - remainder, rows[i][i])
        return result

    def candidates(n):
        # Free weights are w0, w2, ..., w_(n-2). Recover w1 and w_(n-1)
        # from their respective unit sums. Each form is (coefficients, offset).
        free = (0, *range(2, n - 1))
        forms = []
        for i in range(n):
            block = (0, 1) if i < 2 else tuple(range(2, n))
            dependent = i == block[-1]
            coeff = tuple(-int(j in block) if dependent else int(i == j) for j in free)
            forms.append((coeff, int(dependent)))
        equations = {(*coeff, 0, -offset) for coeff, offset in forms}
        for size in range(1, n):
            for side in combinations(forms, size):
                coeff = tuple(map(sum, zip(*(a for a, _ in side))))
                equations.add((*coeff, -1, -sum(b for _, b in side)))
        multisets = set()
        for basis in combinations(sorted(equations), len(free) + 1):
            point = intersection(basis)
            if point is None or not 0 <= point[-1] <= 1:
                continue
            weights = tuple(b + sum(x * y for x, y in zip(a, point)) for a, b in forms)
            if min(weights) >= 0:
                assert sum(weights[:2]) == sum(weights[2:]) == 1
                multisets.add(tuple(sorted(weights)))
        return {p for weights in multisets for p in permutations(weights)}

    def connected(vertices, edges):
        reached = {next(iter(vertices))}
        while True:
            new = {v for u, v in edges if u in reached} & vertices
            if new <= reached:
                return reached == vertices
            reached.update(new)

    expected = {(4, 6): Fraction(1), (5, 10): Fraction(1),
                (5, 9): Fraction(5, 6), (5, 8): Fraction(3, 4)}
    histogram = Counter()
    for n in (4, 5):
        vertices = frozenset(range(n))
        possible = tuple(combinations(range(n), 2))
        sides = [frozenset(s) for k in (1, 2) for s in combinations(range(n), k)]
        # Each entry is an actual connected-cut objective candidate. Cache
        # the values before looking at which cuts a particular graph permits.
        scores = []
        for weights in candidates(n):
            side_sums = [sum(weights[i] for i in side) for side in sides]
            scores.append(tuple(min(w, 2 - w) for w in side_sums))
        for m in range((3 * n + 1) // 2, len(possible) + 1):
            for edges in combinations(possible, m):
                arcs = set(edges) | {(v, u) for u, v in edges}
                if not all(connected(vertices - side, arcs) for side in sides):
                    continue
                cuts = [i for i, side in enumerate(sides) if connected(side, arcs)]
                ratio = min(max(row[i] for i in cuts) for row in scores)
                assert ratio == expected[n, m], (edges, ratio)
                histogram[n, str(ratio)] += 1
    assert histogram == {(4, '1'): 1, (5, '1'): 1, (5, '5/6'): 10, (5, '3/4'): 15}
    print("Exact worst C/M over all real weights by order and ratio", dict(histogram))


if __name__ == "__main__":
    audit_real_weight_optima()
    audit_spanning_forests()
    main()
    audit_sweep_chains()
    audit_cited_instance()
    audit_scope()
    audit_continuous_weights()

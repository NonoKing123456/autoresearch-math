"""Exhaustive checks of Theorem 4 and the nonseparating path argument."""
from collections import Counter, deque
from itertools import combinations, permutations, product


def bits(mask):
    while mask:
        single = mask & -mask
        yield single
        mask ^= single


def canonical(rows):
    """Only permute vertices with equal degree and equal neighbor degrees."""
    groups = {}
    degrees = {1 << i: r.bit_count() for i, r in enumerate(rows)}
    for i, r in enumerate(rows):
        key = (r.bit_count(), tuple(sorted(degrees[x] for x in bits(r))))
        groups.setdefault(key, []).append(i)
    codes = []
    for blocks in product(*(permutations(groups[k]) for k in sorted(groups))):
        order = sum(blocks, ())
        code = 0
        for i, j in combinations(order, 2):
            code = 2*code + ((rows[i] >> j) & 1)
        codes.append(code)
    return min(codes)


def representatives(n, degree):
    """Deleting one vertex drops the minimum degree by at most one."""
    if n == 0:
        yield ()
        return
    seen = set()
    v = 1 << (n-1)
    for prev in representatives(n-1, max(degree-1, 0)):
        for row in range(v):
            if row.bit_count() < degree:
                continue
            new = tuple(r | (v if row & (1 << i) else 0)
                        for i, r in enumerate(prev)) + (row,)
            if min(map(int.bit_count, new)) < degree:
                continue
            key = canonical(new)
            if key not in seen:
                seen.add(key)
                yield new


class Graph:
    def __init__(self, n, edges):
        self.full = (1 << n) - 1
        self.vertices = tuple(bits(self.full))
        self.adj = dict.fromkeys(self.vertices, 0)
        for i, j in edges:
            self.adj[1 << i] |= 1 << j
            self.adj[1 << j] |= 1 << i
        self.neighbors = [0] * (1 << n)
        self.connected = [False] * (1 << n)
        for s in range(1, 1 << n):
            v = s & -s
            self.neighbors[s] = self.neighbors[s ^ v] | self.adj[v]
            self.connected[s] = self.reach(v, s) == s

    def reach(self, start, allowed):
        reached = start
        while True:
            new = self.neighbors[reached] & allowed & ~reached
            if not new:
                return reached
            reached |= new

    def k_connected(self, k):
        return len(self.vertices) > k and all(
            self.connected[self.full ^ sum(deleted)] for d in range(k)
            for deleted in combinations(self.vertices, d))

    def configuration(self, a, b, c):
        # Assign every other vertex directly to R, P or Q.
        free = tuple(bits(self.full ^ (a | b | c)))
        for labels in product(range(3), repeat=len(free)):
            parts = [a, 0, 0]
            for v, label in zip(free, labels):
                parts[label] |= v
            r, p, q = parts
            if (all(self.connected[x] for x in parts)
                    and all(self.neighbors[r] & x for x in (p, q, c))
                    and all(self.neighbors[x] & y for x in (p, q) for y in (b, c))):
                return True
        return False

    def shares(self, weights):
        unrestricted = connected = 0
        for s in range(1, self.full):
            value = sum(w for v, w in zip(self.vertices, weights) if s & v)
            score = min(value, sum(weights)-value)
            unrestricted = max(unrestricted, score)
            if self.connected[s] and self.connected[self.full ^ s]:
                connected = max(connected, score)
        return unrestricted, connected


def simple_paths(g, b, c, avoid=0):
    """All simple b-c paths missing a prescribed set of vertices."""
    def extend(path, used):
        if path[-1] == c:
            yield path
            return
        for u in bits(g.adj[path[-1]] & ~(used | avoid)):
            yield from extend(path + (u,), used | u)

    yield from extend((b,), b)


def shortest(g, start, target, allowed):
    """Return a shortest connecting path as a vertex mask and its last vertex."""
    assert (start | target) & ~allowed == 0
    queue = deque((x, x) for x in bits(start))
    seen = start
    while queue:
        x, path = queue.popleft()
        if x & target:
            return path, x
        for y in bits(g.adj[x] & allowed & ~seen):
            seen |= y
            queue.append((y, path | y))
    raise AssertionError("Missing connection")


def build_partition(g, a, b, c, triple, stats):
    h = g.full ^ (b | c)
    path, end = shortest(g, a, sum(triple), h)
    r = path | next(x for x in triple if x & end)
    p, q = (x for x in triple if not x & end)
    stats["constructions"] += 1
    stats["start outside"] += a != end
    for target, avoid in ((p, q), (q, p)):
        path, end = shortest(g, r, target, h ^ avoid)
        stats["extensions with new vertices"] += path.bit_count() > 2
        r |= path ^ end
        assert g.connected[r] and not r & (p | q) and g.neighbors[r] & target
    parts = [r, p, q]
    left = h ^ (r | p | q)
    while left:
        i = next(i for i, x in enumerate(parts) if g.neighbors[x] & left)
        v = next(bits(g.neighbors[parts[i]] & left))
        parts[i] |= v
        left ^= v
    r, p, q = parts
    assert r & a and (r | p | q) == h and not (r & p or r & q or p & q)
    assert all(g.connected[x] for x in parts)
    assert all(g.neighbors[r] & x for x in (p, q, c))
    assert all(g.neighbors[x] & y for x in (p, q) for y in (b, c))


def check_pair(g, b, c, stats):
    """Compare all opposing pairs with disjoint triples of nonseparating paths."""
    h = g.full ^ (b | c)
    interiors = {sum(path[1:-1]) for path in simple_paths(g, b, c)}
    assert 0 not in interiors
    # A linkage exists iff some b-c path leaves u and v connected.
    missing = [(u, v) for u, v in combinations(bits(h), 2)
               if not any(not x & (u | v) and g.reach(u, h ^ x) & v
                          for x in interiors)]
    good = [x for x in interiors if g.connected[h ^ x]]
    triples = [(x, y, z) for x, y, z in combinations(good, 3)
               if not (x & y or y & z or x & z)]
    assert bool(triples) == (not missing), (g.adj, b, c)
    stats["nonedges"] += 1
    stats["nonedges with triple"] += bool(triples)
    stats["triples of interiors"] += len(triples)
    for a in bits(h):
        if missing and all(a not in pair for pair in missing):
            assert g.configuration(a, b, c)
            stats["local only"] += 1
        for triple in triples:
            build_partition(g, a, b, c, triple, stats)


def check_contraction(g, root, path, stats):
    """Represent each quotient vertex by the mask of its original vertices."""
    b, c = path[0], path[-1]
    assert g.connected[root] and g.neighbors[root] & sum(path[1:-1])
    assert not root & sum(path)
    remaining = g.full ^ (root | sum(path))
    nodes = list(path)
    while remaining:
        block = g.reach(remaining & -remaining, remaining)
        remaining ^= block
        assert g.neighbors[block] & root
        nodes.append(block)
    edges = {x: [y for y in nodes if x != y and g.neighbors[x] & y]
             for x in nodes}
    assert c not in edges[b]

    def interiors(x, used):
        if x == c:
            yield used ^ (b | c)
            return
        for y in edges[x]:
            if not used & y:
                yield from interiors(y, used | y)

    # Enumerate quotient paths and test their expansions in the original graph.
    parts = set(interiors(b, b))
    for node in nodes:
        if node not in (b, c):
            assert any(not p & node for p in parts)
    for p in parts:
        assert g.connected[p] and not p & (root | b | c)
        assert all(g.neighbors[p] & x for x in (b, c, root))
    assert any(not p & q for p, q in combinations(parts, 2))
    stats["quotients"] += 1
    stats["nontrivial contractions"] += any(x.bit_count() > 1 for x in nodes)


def check_triple(g, a, b, c, stats):
    candidates = [(path, g.reach(a, g.full ^ sum(path)))
                  for path in simple_paths(g, b, c, avoid=a)]
    others = g.full ^ (a | b | c)
    family = set()
    feasible = True
    for y in bits(others):
        eligible = [(p, d) for p, d in candidates if d & y]
        if not eligible:
            feasible = False
            continue
        best = max((d.bit_count(), -len(p)) for p, d in eligible)
        for p, d in eligible:
            if (d.bit_count(), -len(p)) != best:
                continue
            assert d == g.full ^ sum(p)
            assert all(not g.adj[v] & sum(p[i+2:]) for i, v in enumerate(p))
            family.add(p)
    # Independent exhaustive enumeration of the three connected parts.
    assert feasible == g.configuration(a, b, c), (g.adj, a, b, c)
    stats["local linkage" if feasible else "missing linkage"] += 1
    if not feasible:
        return
    union = 0
    for p in family:
        union |= sum(p[1:-1])
    root = g.reach(a, g.full ^ (b | c | union))
    assert g.neighbors[root] & union
    for p in family:
        if g.neighbors[root] & sum(p[1:-1]):
            check_contraction(g, root, p, stats)


def chain(s):
    """Test a long induced path with s separate bypasses."""
    m = s + 1
    n = 2*s + 3
    edges = [(i, i+1) for i in range(m)]
    for i in range(s):
        edges.extend([(i, m+1+i), (i+2, m+1+i)])
    edges.extend((v, n-1) for v in range(n-1))
    g = Graph(n, edges)
    assert g.k_connected(3)
    path = tuple(1 << i for i in range(m+1))
    check_contraction(g, 1 << (n-1), path, Counter())


if __name__ == "__main__":
    stats = Counter()
    pair_stats = Counter()
    for n in range(4, 8):
        for rows in representatives(n, 3):
            g = Graph(n, [(i, j) for i, j in combinations(range(n), 2)
                          if rows[i] & (1 << j)])
            if g.k_connected(3):
                stats["graphs"] += 1
                for b, c in combinations(g.vertices, 2):
                    if not g.adj[b] & c:
                        check_pair(g, b, c, pair_stats)
                for a, b, c in permutations(g.vertices, 3):
                    if not g.adj[b] & c:
                        check_triple(g, a, b, c, stats)
    assert stats["graphs"] == 157
    assert stats["local linkage"] == 8514 and stats["missing linkage"] == 804
    assert pair_stats["nonedges"] == 945 and pair_stats["nonedges with triple"] == 768
    assert pair_stats["triples of interiors"] == 5535 and pair_stats["local only"] == 460
    assert pair_stats["constructions"] == 27565 and pair_stats["start outside"] == 4198
    print(dict(stats))
    print(dict(pair_stats))
    wheel = Graph(5, [(i, (i+1) % 4) for i in range(4)] +
                  [(4, i) for i in range(4)])
    example = Counter()
    check_pair(wheel, 1, 4, example)
    assert wheel.k_connected(3) and wheel.configuration(16, 1, 4)
    assert example["local only"] == 1 and not example["nonedges with triple"]
    print("Wheel separates the local and fixed-pair hypotheses")
    for s in range(1, 7):
        chain(s)
    print("Chains with 1 through 6 detours passed")
    for n, weights in ((3, (1, 2, 1)), (4, (1, 2, 1, 0))):
        g = Graph(n, [(v, v+1) for v in range(n-1)])
        assert g.shares(weights) == (2, 1)
    print("Both path counterexamples to weakened hypotheses passed")

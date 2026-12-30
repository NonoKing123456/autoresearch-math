"""Finite tests for Appendix B §3 and Appendix D §§7-8. Python 3.10+, no dependencies."""
from collections import Counter
from functools import cache
from itertools import combinations


def require(condition, state):
    if not condition:
        raise AssertionError(state)


def merge(parts, vertices):
    """Partition parts and vertex subsets are integer masks."""
    untouched = []
    for part in parts:
        if part & vertices:
            vertices |= part
        else:
            untouched.append(part)
    return tuple(sorted(untouched + [vertices]))


def partitions(n):
    if not n:
        yield ()
        return
    bit = 1 << (n - 1)
    for p in partitions(n - 1):
        yield p + (bit,)
        for a in p:
            yield merge(p + (bit,), a | bit)


def vertices(mask):
    return [i for i in range(mask.bit_length()) if mask >> i & 1]


def six_terminals():
    rim = [(1 << i) | (1 << ((i + 1) % 5)) for i in range(5)]
    completions = {i: [] for i in range(32)}
    for mask in range(32):
        odd = 0
        edges = [rim[i] for i in vertices(mask)]
        for e in edges:
            odd ^= e
        completions[odd].append(edges)
    covers = [a for a in range(32) if all(a & e for e in rim)]
    total = 0
    connected = Counter()
    for p in partitions(6):
        for odd in range(64):
            if any((part & odd).bit_count() % 2 for part in p):
                continue
            bad = []
            for z in range(32):
                if (z.bit_count() + (odd >> 5)) % 2:
                    continue
                q = merge(p, z | 32)
                for edges in completions[(odd ^ z) & 31]:
                    result = q
                    for e in edges:
                        result = merge(result, e)
                    if len(result) == 1:
                        break
                else:
                    bad.append(z)
            for a in covers:
                total += 1
                comp = tuple(1 << i for i in vertices(a))
                for x, y in combinations((z for z in bad if not z & ~a), 2):
                    if (x ^ y).bit_count() == 2:
                        comp = merge(comp, x ^ y)
                if len(comp) == 1:
                    connected[a.bit_count()] += 1
                    singles = 63 if a == 31 else 63 ^ a
                    require(all(1 << i in p for i in vertices(singles)), (p, odd, a, bad))
    require(len(covers) == 11 and connected == {3: 35, 4: 15, 5: 1}, connected)
    print("Six-terminal states", total, "connected by color count", dict(connected))


def adjacency(n, edges):
    adj = [0] * n
    for u, v in edges:
        require(u != v and not adj[u] >> v & 1, (u, v))
        adj[u] |= 1 << v
        adj[v] |= 1 << u
    return adj


def attach(roots, x, y):
    a, b = roots[x], roots[y]
    if a == b:
        return None
    return tuple(a if r == b else r for r in roots)


def check_cuts(n, edges):
    """Return whether every cut has size >=3 and every three-cut isolates a vertex."""
    for k in range(4):
        for deleted in combinations(range(len(edges)), k):
            parts = tuple(range(n))
            for i, (x, y) in enumerate(edges):
                if i not in deleted and parts[x] != parts[y]:
                    parts = attach(parts, x, y)
            if len(set(parts)) > 1:
                if k < 3 or sorted(Counter(parts).values()) != [1, n - 1]:
                    return False
    return True


def triples(name, n, edges, base_order=None):
    """Test existence by actual tree enumeration, independently of the rank test."""
    adj = adjacency(n, edges)
    d = 2 * n - 2 - len(edges)
    require(d >= 3 and min(x.bit_count() for x in adj) >= 3, name)
    parts = tuple(range(n))
    for x, y in edges:
        if parts[x] != parts[y]:
            parts = attach(parts, x, y)
    require(len(set(parts)) == 1, (name, "disconnected"))
    for u, v in combinations(range(n), 2):
        require((adj[u] & adj[v]).bit_count() + (adj[u] >> v & 1) <= 1, (name, u, v))
    if base_order is None:
        base_order = n
    values = [-2] * (1 << base_order)
    for m in range(1, len(values)):
        rest = m & (m - 1)
        i = (m ^ rest).bit_length() - 1
        values[m] = values[rest] + 2 - (adj[i] & rest).bit_count()
        require(m.bit_count() < 4 or values[m] >= 3, (name, m))
    if base_order < n:
        # In this example each group added to the base contributes at
        # most twice its selected size in new edges, for all subsets.
        new = [m << base_order for m in range(1, 1 << (n - base_order))]
        internal = {z: sum((adj[v] & z).bit_count() for v in vertices(z)) // 2 for z in new}
        old = (1 << base_order) - 1
        for z in new:
            require(internal[z] + sum((adj[v] & old).bit_count() for v in vertices(z))
                    <= 2 * z.bit_count(), z)
        for x in range(old + 1):
            if x.bit_count() >= 4:
                continue
            for z in new:
                if x.bit_count() + z.bit_count() >= 4:
                    value = values[x] + 2 * z.bit_count() - internal[z]
                    require(value - sum((adj[v] & z).bit_count() for v in vertices(x)) >= 3,
                            (name, x, z))
    cubic = [i for i in range(n) if adj[i].bit_count() == 3]
    wins = []
    losses = 0

    @cache
    def partition(s):
        forced = [e for e in edges if not s.isdisjoint(e)]
        free = [e for e in edges if s.isdisjoint(e)]
        initial = tuple(range(n))
        tree = initial
        for x, y in forced:
            tree = attach(tree, x, y)
            if tree is None:
                return False
        # Necessary capacity bounds on edge prefixes. A negative decision
        # here is already certified by the two ranks on that prefix.
        b, t = tree, initial
        capacity = len(forced)
        for i, (x, y) in enumerate(free, start=len(forced) + 1):
            if b[x] != b[y]:
                b = attach(b, x, y)
                capacity += 1
            if t[x] != t[y]:
                t = attach(t, x, y)
                capacity += 1
            if capacity < i:
                return False
        # An edge within either forest component is forced into the other.
        # Stop on the first explicit partition of the required sizes.
        def extend(b, t, remaining, need, uncovered):
            if need < 0 or need > len(remaining):
                return False
            if not remaining:
                return d != 4 or not uncovered
            available = 0
            chosen = 0
            for index, (x, y) in enumerate(remaining):
                must_t = b[x] == b[y] or not need
                must_b = t[x] == t[y] or need == len(remaining)
                if must_t and must_b:
                    return False
                if must_t or must_b:
                    chosen = index
                if not must_b:
                    available |= (1 << x) | (1 << y)
            if d == 4 and uncovered & ~available:
                return False
            x, y = remaining[chosen]
            rest = remaining[:chosen] + remaining[chosen + 1:]
            if need < len(remaining):
                t2 = attach(t, x, y)
                if t2 and extend(b, t2, rest, need, uncovered & ~((1 << x) | (1 << y))):
                    return True
            if need:
                b2 = attach(b, x, y)
                if b2 and extend(b2, t, rest, need - 1, uncovered):
                    return True
            return False

        return extend(tree, initial, free, n - 1 - len(forced),
                      sum(1 << x for x in range(n) if x not in s))

    if d == 3:
        # Check the whole family of allowed reserves, including an
        # arbitrary singleton, on the given non-Petersen examples.
        checked = Counter()
        cubic_mask = sum(1 << x for x in cubic)
        for u, v in combinations(cubic, 2):
            if not adj[u] >> v & 1:
                continue
            available = vertices(cubic_mask & ~(adj[u] | adj[v]))
            good = {t for t in available if partition(frozenset((u, v, t)))}
            for size in range(3):
                for reserve in combinations(available, size):
                    require(good.difference(reserve), (name, u, v, reserve))
                    checked[size] += 1
        require(checked[2] > 0, name)
        print(name, "d", d, "base and reserve cases", dict(checked))
        return
    a1 = check_cuts(n, edges)
    allowance = 2 * d - (6 if d == 4 or a1 else 7)
    for u, v in combinations(cubic, 2):
        if adj[u] >> v & 1 or adj[u] & adj[v]:
            continue
        excluded = adj[u] | adj[v] | (1 << u) | (1 << v)
        choices = [t for t in cubic if not excluded >> t & 1]
        successes = sum(partition(frozenset((u, v, t))) for t in choices)
        losses += len(choices) - successes
        wins.append(successes)
        require(successes > allowance, (name, u, v, successes, allowance))
    require(wins, (name, "no distant base"))
    print(name, "d", d, "A1", a1, "allowance", allowance,
          "pairs", len(wins), "minimum choices", min(wins),
          "failed trials", losses, flush=True)
    if base_order < n:
        require(not partition(frozenset((16, 17, 18))) and losses > 0, name)


if __name__ == "__main__":
    six_terminals()
    p = [(int(e[0]), int(e[1])) for e in
         "01 04 05 12 16 23 27 34 38 49 57 58 68 69 79".split()]
    # Avoid squares by pairing adjacent ports only to nonadjacent ones.
    for ports in [(0, 2, 4, 1, 3), (3, 5, 4, 6, 7)]:
        links = [(i, 10 + j) for i, j in zip(sorted(ports), ports)]
        triples("Petersen pair with five links", 20,
                p + [(i + 10, j + 10) for i, j in p] + links)
    for k in (4, 3, 2):
        links = [(i, 10 + (2 * i) % 5) for i in range(k)]
        triples("Petersen pair", 20, p + [(i + 10, j + 10) for i, j in p] + links)
    for k in (2, 1, 0):
        ring = [(i, (i + 1) % 16) for i in range(16)]
        ring += [(i, (i + 5) % 16) for i in range(0, 16, 2)]
        triples("16-cycle with chords", 16, ring + [(2*i, 2*i+8) for i in range(k)])
    base = ring + [(i, i + 8) for i in (0, 2, 4)]
    extra = [(16, 1), (16, 6), (17, 3), (17, 11), (18, 5),
             (16, 19), (17, 20), (18, 19), (18, 20)]
    extra += [(21+i, 21+(i+1) % 5) for i in range(5)]
    extra += [(21+i, v) for i, v in enumerate((19, 20, 7, 9, 13))]
    triples("Tight 16-vertex set", 26, base + extra, 16)

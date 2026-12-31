"""Run with python verify/check_main.py. Uses only the standard library."""

from collections import Counter
from fractions import Fraction
from functools import lru_cache
from itertools import combinations, product


def graph(n, edges):
    adj = [0] * n
    for a, b in edges:
        assert a != b and not adj[a] & (1 << b)
        adj[a] |= 1 << b
        adj[b] |= 1 << a
    return adj


def counts(adj):
    """Return total maximal count, sum of sizes and perfect count."""
    @lru_cache(None)
    def rec(left, required):
        if not left:
            return 1, 0, 1
        v = (required or left) & -(required or left)
        rest = left ^ v
        nbrs = adj[v.bit_length() - 1] & rest
        total = sizes = perfect = 0
        if not required:
            # Leaving v uncovered forces all remaining neighbors to be covered.
            total, sizes, _ = rec(rest, nbrs)
        while nbrs:
            w = nbrs & -nbrs
            nbrs ^= w
            new = rest ^ w
            t, s, p = rec(new, required & new)
            total += t
            sizes += s + t
            perfect += p
        return total, sizes, perfect

    ans = rec((1 << len(adj)) - 1, 0)
    rec.cache_clear()
    return ans


def check_switches():
    # All graphs with the prescribed matching on eight vertices and <=6
    # other edges. Compute representations directly from each switched output.
    pairs = [(2*i, 2*i+1) for i in range(4)]
    cross = [e for e in combinations(range(8), 2) if e not in pairs]
    low = Counter()
    num = 0
    for k in range(3, 7):
        for extra in combinations(cross, k):
            adj = graph(8, pairs + list(extra))
            seen = 1
            for a in range(8):
                old = seen
                for i in range(8):
                    if seen >> i & 1:
                        seen |= adj[i]
                if seen == old:
                    break
            if seen != 255:
                continue
            num += 1
            delta = Fraction(k - 6)
            for u, v in extra:
                x, y = u ^ 1, v ^ 1
                if adj[x] >> y & 1:
                    continue
                out = [(u, v)] + [e for e in pairs if u not in e and v not in e]
                reps = sum((adj[x] >> a & 1) * (adj[y] >> b & 1)
                           for e in out for a, b in (e, e[::-1]))
                delta += Fraction(1, reps)
            if delta < 1:
                assert delta in (0, Fraction(1, 2)), (extra, delta)
                low[delta] += 1
                squares = 0
                for a, b in combinations(range(8), 2):
                    common = adj[a] & adj[b]
                    for x, y in combinations([i for i in range(8) if common >> i & 1], 2):
                        assert {a ^ 1, b ^ 1} == {x, y}, (extra, delta)
                        squares += 1  # two diagonals per square
                assert squares == 2 * (k - 3 - int(delta > 0))
    print("Fixed matching:", num, "connected graphs. Low surplus counts:", low)


def trees(n):
    # Decode all Pruefer sequences.
    for code in product(range(n), repeat=n - 2):
        alive = set(range(n))
        tree = []
        for i, v in enumerate(code):
            u = min(alive.difference(code[i:]))
            tree.append((u, v))
            alive.remove(u)
        yield tree + [tuple(sorted(alive))]


def cycle(n):
    return [(i, (i+1) % n) for i in range(n)]


def check_trees():
    edge = [(0, 1)]
    square = cycle(4)
    theta = cycle(6) + [(0, 3)]
    hexagon = cycle(6)
    book = theta + [(0, 6), (6, 7), (7, 3)]
    chain = theta + [(1, 6), (6, 7), (7, 2)]
    attached = hexagon + [(0, 6), (6, 7), (7, 1)]
    twice = attached + [(2, 8), (8, 9), (9, 3)]
    families = {
        "squares": [square]*3 + [edge],
        "theta": [theta, square, edge, edge],
        "hexagon": [hexagon, square, square],
        "book": [book] + [edge]*3,
        "chain": [chain] + [edge]*3,
        "one attachment": [attached, square, edge],
        "two attachments": [twice, edge, edge],
    }
    for name, parts in families.items():
        base, vertices = [], []
        start = 0
        for part in parts:
            base.extend((u + start, v + start) for u, v in part)
            stop = start + 1 + max(max(e) for e in part)
            vertices.append(range(start, stop))
            start = stop
        assert start == 14 and len(base) + len(parts) - 1 == 16
        hist = Counter()
        for tree in trees(len(parts)):
            for links in product(*(product(vertices[i], vertices[j]) for i, j in tree)):
                common = set.intersection(*map(set, links))
                first = name == "squares" and bool(common)
                second = name == "theta" and bool(common & {0, 3})
                total, size, p = counts(graph(14, base + list(links)))
                if first:
                    assert (total, size, p) == (32, 200, 8)
                elif second:
                    assert (total, size, p) == (28, 174, 6)
                else:
                    assert 3 * total > 14 * p and 14 * size < 87 * total, (name, links)
                hist["first" if first else "second" if second else "lower"] += 1
        print(name, sum(hist.values()), hist, flush=True)


if __name__ == "__main__":
    check_switches()
    check_trees()

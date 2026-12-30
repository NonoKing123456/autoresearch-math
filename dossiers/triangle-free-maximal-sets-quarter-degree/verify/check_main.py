"""Finite checks for PROOF_NOTE.md. Run with python verify/check_main.py."""

from collections import Counter
from functools import lru_cache
from itertools import combinations, combinations_with_replacement


def bits(mask):
    while mask:
        bit = mask & -mask
        yield bit.bit_length() - 1
        mask -= bit


def add(g, a, b):
    g[a] |= 1 << b
    g[b] |= 1 << a


def maximal_sets(g):
    """Bron-Kerbosch on the complement, yielding independent sets as masks."""
    full = (1 << len(g)) - 1
    adj = [full ^ ((1 << v) | row) for v, row in enumerate(g)]

    def visit(chosen, possible, excluded):
        if not possible:
            if not excluded:
                yield chosen
            return
        pivot = max(bits(possible | excluded),
                    key=lambda u: (possible & adj[u]).bit_count())
        for u in bits(possible & ~adj[pivot]):
            yield from visit(chosen | (1 << u), possible & adj[u], excluded & adj[u])
            possible ^= 1 << u
            excluded |= 1 << u

    yield from visit(0, full, 0)


def construction(s):
    g = [0] * (4 * s)
    for i in range(s):
        for j in range(s):
            if i != j:
                for start in (0, 2 * s):
                    add(g, start + i, start + s + j)
        for a in (i, i + s):
            for b in (i + 2 * s, i + 3 * s):
                add(g, a, b)
    return g


def check_construction(s):
    g = construction(s)
    assert all(row.bit_count() == s + 1 for row in g)
    assert all(not (row & g[w]) for row in g for w in bits(row))
    sides = [((1 << s) - 1) << (j * s) for j in range(4)]
    counts = Counter()
    for independent in maximal_sets(g):
        a, b, c, d = [bool(independent & side) for side in sides]
        counts[tuple(sorted((a + b, c + d)))] += 1
    assert counts == Counter({(0, 1): 4, (1, 1): 4 * (2**s - 2*s - 2),
                              (1, 2): 4*s, (2, 2): s*(s-1)})
    assert sum(counts.values()) == 4 * 2**s + s*s - 5*s - 4
    print(f"s={s}  mis={sum(counts.values())}")


def triangle_free_graphs(n):
    if not n:
        yield []
        return
    for g in triangle_free_graphs(n - 1):
        for nb in range(1 << (n - 1)):
            if all(not (nb & g[u]) for u in bits(nb)):
                yield [row | (((nb >> i) & 1) << (n - 1))
                       for i, row in enumerate(g)] + [nb]


def check_penalty():
    total = 0
    for n in range(7):
        for g in triangle_free_graphs(n):
            @lru_cache(None)
            def matching(mask):
                if not mask:
                    return 0
                v = next(bits(mask))
                rest = mask ^ (1 << v)
                best = matching(rest)
                for u in bits(g[v] & rest):
                    best = max(best, 1 + matching(rest & ~(g[v] | g[u])))
                return best

            m = matching((1 << n) - 1)
            count = sum(1 for _ in maximal_sets(g))
            assert count * 5**(n - 2*m) <= 2**m * 7**(n - 2*m)
            total += 1
    print(f"Matching penalty passed on {total} labelled triangle-free graphs")


def exact_graphs(s):
    """Fix X = (0,1), (2,3), ... . Sort the outside by its choices on X.

    Each outside vertex picks one endpoint per pair. Endpoint swaps let us
    assume the all-zero word occurs. Outside edges can only join complementary
    words. Enumerate every such edge subset with no outside isolate.
    """
    k = 2*s
    for tail in combinations_with_replacement(range(1 << s), k-1):
        words = (0,) + tail
        if any(((1 << s)-1) ^ w not in words for w in words):
            continue
        if any(sum(w >> j & 1 for w in words) != s for j in range(s)):
            continue
        base = [0] * (4*s)
        for j in range(s):
            add(base, 2*j, 2*j+1)
            for i, w in enumerate(words):
                add(base, 2*j + (w >> j & 1), k+i)
        edges = [(i, j) for i, j in combinations(range(k), 2)
                 if words[i] ^ words[j] == (1 << s) - 1]
        for mask in range(1 << len(edges)):
            g = base.copy()
            for e in bits(mask):
                i, j = edges[e]
                add(g, k+i, k+j)
            if all(row.bit_count() > s for row in g[k:]):
                yield g


def check_rigidity(s):
    k = 2*s
    x = (1 << k) - 1
    total = overlaps = 0
    expected = construction(s)
    for g in exact_graphs(s):
        total += 1
        # Enumerate every other support by its excluded vertices in X and
        # included vertices outside X, without assuming the overlap size.
        for r in range(1, k):
            for inside in combinations(range(k), r):
                a = sum(1 << v for v in inside)
                for outside in combinations(range(k, 2*k), k-r):
                    y = a | sum(1 << v for v in outside)
                    if not all((g[v] & y).bit_count() == 1 for v in inside + outside):
                        continue
                    overlaps += 1
                    assert r == s
                    b = x ^ a
                    c = y ^ a
                    d = ((1 << (2*k)) - 1) ^ (x | y)
                    order = list(inside)
                    for part in (d, b, c):
                        for v in inside:
                            targets = part & (~g[v] if part == d else g[v])
                            assert targets.bit_count() == 1
                            order.append(next(bits(targets)))
                    assert sorted(order) == list(range(2*k))
                    for i, v in enumerate(order):
                        assert g[v] == sum(1 << order[j] for j in bits(expected[i]))
    assert overlaps
    print(f"s={s}  exact graphs checked={total}  overlapping pairs={overlaps}")


if __name__ == "__main__":
    check_penalty()
    check_rigidity(3)
    for size in range(3, 14):
        check_construction(size)

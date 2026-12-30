"""Exhaustive small checks for PROOF_NOTE.md. Run with Python 3.10+."""

from itertools import combinations, product
from math import comb


def target(n):
    return n * n // 2 - 2 * n


def paths(adj):
    # Independent four-set test. The degree sequence forces exactly P4.
    for vertices in combinations(range(len(adj)), 4):
        mask = sum(1 << v for v in vertices)
        if sorted((adj[v] & mask).bit_count() for v in vertices) == [1, 1, 2, 2]:
            yield mask, [v for v in vertices if (adj[v] & mask).bit_count() == 2]


def join(adj, v, w):
    adj[v] |= 1 << w
    adj[w] |= 1 << v


def check_gaps():
    tested = 0
    for length in range(1, 8):
        for word in product(range(4), repeat=length):
            d = length + 1
            p = [0] + [v & 1 for v in word] + [0]
            c = [0] + [v >> 1 for v in word] + [0]
            s = [a + b for a, b in zip(p, c)]
            b = sum(p)
            r = length - b
            adj = [0] * (1 + d)
            for i in range(1, d + 1):
                join(adj, 0, i)
            for i in range(1, d):
                if c[i]:
                    join(adj, i, i + 1)
                if p[i]:
                    w = len(adj)
                    adj.append(0)
                    join(adj, i, w)
                    join(adj, i + 1, w)
            through = away = 0
            for mask, middle in paths(adj):
                if mask & 1:
                    assert 0 in middle
                    through += 1
                else:
                    away += 1
            loss = sum(p[i] * (c[i - 1] + c[i + 1]) for i in range(1, d))
            assert through == 2 * b * (d - 2) - loss, word
            correction = 2 * sum(p[i] * p[i - 1] for i in range(1, d))
            correction += sum(c[i] * (s[i - 1] * s[i + 1]
                              - p[i] * (s[i - 1] + s[i + 1])) for i in range(1, d))
            assert away - loss == correction, word
            if b or r >= 2:
                assert correction <= 2 * b - 2 + r * r // 2, word
                assert through + away <= target(len(adj)), word
            if word == (1,) * length or (length >= 2 and word == (1,) * (length - 1) + (0,)):
                assert through + away == target(len(adj)), word
            tested += 1
    print(f"Checked {tested:,} gap patterns.", flush=True)


def noncrossing_graphs(n):
    # Decide independently on each edge unless a previously selected edge crosses it.
    edges = list(combinations(range(n), 2))
    conflicts = [sum(1 << j for j, (c, d) in enumerate(edges)
                     if a < c < b < d or c < a < d < b) for a, b in edges]
    adj = [0] * n

    def visit(remaining):
        if not remaining:
            yield tuple(adj)
            return
        bit = remaining & -remaining
        i = bit.bit_length() - 1
        remaining ^= bit
        yield from visit(remaining)
        v, w = edges[i]
        join(adj, v, w)
        yield from visit(remaining & ~conflicts[i])
        adj[v] ^= 1 << w
        adj[w] ^= 1 << v

    yield from visit((1 << len(edges)) - 1)


def check_partitions(adj, copies):
    n = len(adj)
    deg = [a.bit_count() for a in adj]
    order = sorted(range(n), key=lambda v: -deg[v])
    for k in range(1, n):
        high = order[:k]
        low = order[k:]
        high_mask = sum(1 << v for v in high)
        owner = {v: next((h for h in high if adj[v] >> h & 1), None) for v in low}
        residual = [w for w in low if owner[w] is None]
        assigned_union = sum(1 << v for v in low if owner[v] is not None)
        total = sum(deg[h] for h in high)
        assert total <= len(owner) - len(residual) + 8 * k
        extra_weight = sum(deg[h] for v in low for h in high
                           if h != owner[v] and adj[v] >> h & 1)
        assert extra_weight <= 6 * total
        for h in high:
            assigned = sum(1 << v for v in low if owner[v] == h)
            bad = [w for w in residual if adj[w] & assigned
                   and adj[w] & ~assigned & assigned_union]
            assert len(bad) <= 2 * (k - 1)
            assert sum((adj[w] & assigned).bit_count() for w in low
                       if owner[w] not in (h, None)) <= 4 * (k - 1)
        mixed = sum(bool(high_mask >> v & 1) != bool(high_mask >> w & 1)
                    for _, (v, w) in copies)
        assert mixed <= 2 * max(deg) * len(residual) + (6 * deg[low[0]] + 10 * k) * total


def check_deletion(adj, copies, u):
    a = adj[u]
    n = len(adj)
    defects = sum(1 << v for v in range(n) if v != u and not (a >> v & 1)
                  and (adj[v] & a).bit_count() < 2)
    t = defects.bit_count()
    d = a.bit_count()
    retained = ((1 << n) - 1) ^ defects ^ (1 << u)
    for v in range(n):
        if v != u:
            assert (adj[v] & retained).bit_count() <= (2 if defects >> v & 1 else 4)
    internal = endpoint = both = second = first = 0
    for mask, (v, w) in copies:
        if not (mask & defects):
            continue
        if u in (v, w):
            internal += 1
        elif mask >> u & 1:
            endpoint += 1
        else:
            edge_v = (1 << v) | (adj[v] & mask & ~(1 << w))
            edge_w = mask ^ edge_v
            if defects & edge_v and defects & edge_w:
                both += 1
            elif defects & ((1 << v) | (1 << w)):
                second += 1
            else:
                first += 1
    assert internal <= d * t and endpoint <= 16 * t
    assert both <= comb(4 * t, 2) and second <= 48 * t and first <= 32 * t
    incident = internal + endpoint + both + second + first
    assert incident <= d * t + 8 * t * t + 96 * t
    if d >= 3:
        assert len(copies) - incident <= target(n - t)


def check_small():
    for n in range(4, 8):
        count = best = 0
        for adj in noncrossing_graphs(n):
            count += 1
            copies = list(paths(adj))
            best = max(best, len(copies))
            check_partitions(adj, copies)
            for u in range(n):
                check_deletion(adj, copies, u)
        print(f"n={n}: checked {count:,} circular graphs, maximum {best}, F(n)={target(n)}",
              flush=True)


if __name__ == "__main__":
    check_small()
    check_gaps()

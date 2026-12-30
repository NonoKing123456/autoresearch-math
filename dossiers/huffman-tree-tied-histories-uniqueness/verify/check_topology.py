"""Compare breadth-first trees, uniform Huffman merges and recursive splits.

Run with Python 3.10+ and the standard library. A leaf is the empty tuple.
"""

from collections import Counter
from functools import cache
from heapq import heappop, heappush


def breadth_first(r, m):
    def build(i):
        if i >= m:
            return ()
        return tuple(sorted(build(r * i + j) for j in range(1, r + 1)))

    return build(0)


def huffman(r, n):
    # Track all shapes at each active weight to test independence of ties.
    heap = [1] * n
    active = {1: Counter({(): n})}
    while len(heap) > 1:
        children = []
        total = 0
        for _ in range(r):
            weight = heappop(heap)
            pool = active[weight]
            assert len(pool) == 1
            child = next(iter(pool))
            children.append(child)
            pool[child] -= 1
            if not pool[child]:
                del pool[child]
            total += weight
        heappush(heap, total)
        active.setdefault(total, Counter())[tuple(sorted(children))] += 1
    assert heap == [n]
    return next(iter(active[n]))


@cache
def recursive_split(r, n):
    if n == 1:
        return ()
    power = r
    while power * r <= n:
        power *= r
    small = power // r
    delta = power - small
    s = (r * power - n + delta - 1) // delta
    b = n - (s * small + (r - s) * power)
    assert 1 <= s <= r and 0 <= b < delta and b % (r - 1) == 0
    sizes = [small] * (s - 1) + [small + b] + [power] * (r - s)
    if r == 2 and n >= 3:
        # The binary split in Dickey and Rosenberg, Theorem 7.
        t = 1 << ((n - 1) // 3).bit_length()
        assert sorted([t, n - t]) == sizes
    return tuple(sorted(recursive_split(r, size) for size in sizes))


if __name__ == "__main__":
    tested = 0
    for arity in range(2, 13):
        for internal in range(1, 161):
            leaves = (arity - 1) * internal + 1
            tree = breadth_first(arity, internal)
            assert tree == recursive_split(arity, leaves) == huffman(arity, leaves)
            tested += 1
    print(f"{tested} topology comparisons passed for r=2..12 and m=1..160")

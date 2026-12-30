"""Exhaust unordered tree shapes. Count strict maps, then invert by image size.

Run with Python 3.10+ and no third-party packages.
"""

from functools import cache
from itertools import combinations_with_replacement, groupby, product
from math import comb, prod


def partitions(total, slots, minimum=1):
    """Nondecreasing positive parts with at most slots entries."""
    if not total:
        yield ()
    elif slots and total >= minimum:
        yield (total,)
        if slots == 1:
            return
        for i in range(minimum, total // 2 + 1):
            for tail in partitions(total - i, slots - 1, i):
                yield (i,) + tail


@cache
def shapes(r, m):
    # Omit leaf children. A vertex with no internal children is ().
    result = []
    for parts in partitions(m - 1, r):
        groups = [combinations_with_replacement(shapes(r, size), len(list(group)))
                  for size, group in groupby(parts)]
        for blocks in product(*groups):
            result.append(tuple(child for block in blocks for child in block))
    return result


def huffman(r, m):
    # Heap positions in breadth-first order.
    def build(i):
        return tuple(build(j) for j in range(r*i + 1, min(r*i + r + 1, m)))

    # Use a canonical representation independent of the enumeration order.
    return canonical(build(0))


def canonical(tree):
    return tuple(sorted(canonical(child) for child in tree))


def check(r, limit):
    @cache
    def strict_maps(tree):
        # F_T(j) - F_T(j-1) counts maps with root label j.
        vals = [0]
        sub = [strict_maps(child) for child in tree]
        for j in range(1, limit + 1):
            vals.append(vals[-1] + prod(f[j-1] for f in sub))
        return vals

    def onto(tree, m):
        vals = strict_maps(tree)
        # F_T(j) = sum_z binom(j,z) E(T,z).
        return [sum((-1)**(z-j) * comb(z, j) * vals[j] for j in range(z+1))
                for z in range(m+1)]

    total = comparisons = 0
    for m in range(1, limit + 1):
        n = (r - 1) * m + 1
        h = 0
        while r**h < n:
            h += 1
        target = huffman(r, m)
        best = onto(target, m)
        assert best[:h] == [0] * h and min(best[h:]) > 0
        seen = set()
        winners = 0
        for tree in shapes(r, m):
            key = canonical(tree)
            assert key not in seen
            seen.add(key)
            values = onto(tree, m)
            assert values[:h] == [0] * h
            for z in range(h, m+1):
                comparisons += 1
                assert 0 <= values[z] <= best[z], (r, m, tree, z, values, best)
                if z > h and key != target:
                    assert values[z] < best[z], (r, m, tree, z, values, best)
            winners += values[h] == best[h]
        assert target in seen
        total += len(seen)
        if (r, m) == (2, 12):
            assert h == 4 and best[h] == 2 and winners >= 2
            print(f"n=13, r=2, z=4: {winners} shapes attain {best[h]}")
    print(f"r={r}, m=1..{limit}: {total} shapes, {comparisons} comparisons passed")
    strict_maps.cache_clear()
    shapes.cache_clear()


if __name__ == "__main__":
    for arity, maximum in [(2, 15), (3, 13), (4, 12), (5, 12)]:
        check(arity, maximum)

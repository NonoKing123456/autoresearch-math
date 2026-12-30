"""Cold audit. Run with Python 3.10+ and the standard library.

Enumerate linear extensions of the *distinguished* internal vertices.
Number vertices in preorder, so every ancestor has a smaller number.
Sorting by (event, vertex number) gives each history one linear extension
in children-first order. Conversely, cutting an extension at all descents
and optionally elsewhere gives precisely the histories sorting to it.
Each uncut run increases in vertex number, so it cannot contain a
comparable pair. The cuts also specify the ordered event multiplicities.
"""

from collections import Counter
from functools import cache
from itertools import product
from math import comb, factorial, prod


def grow(shape, r):
    """Add an internal child at one vertex of an unordered internal tree."""
    if len(shape) < r:
        yield tuple(sorted((*shape, ())))
    for i, child in enumerate(shape):
        for enlarged in grow(child, r):
            yield tuple(sorted(shape[:i] + (enlarged,) + shape[i + 1:]))


def breadth_first(r, m):
    def subtree(i):
        children = range(r * i + 1, min(m, r * i + r + 1))
        return tuple(sorted(subtree(j) for j in children))

    return subtree(0)


def descent_sets(shape):
    parents = []
    sizes = []

    def number(node, parent):
        idx = len(parents)
        parents.append(parent)
        sizes.append(0)
        for child in node:
            number(child, idx)
        sizes[idx] = len(parents) - idx

    number(shape, -1)
    m = len(parents)
    pending = [0] * m
    for parent in parents[1:]:
        pending[parent] += 1
    initial = sum(1 << i for i in range(m) if pending[i] == 0)
    hist = Counter()

    def extend(ready, last, length, descents):
        if not ready:
            assert length == m
            hist[descents] += 1
            return
        choices = ready
        while choices:
            bit = choices & -choices
            choices ^= bit
            v = bit.bit_length() - 1
            parent = parents[v]
            following = ready ^ bit
            if parent >= 0:
                pending[parent] -= 1
                if pending[parent] == 0:
                    following |= 1 << parent
            gaps = descents
            if v < last:
                gaps |= 1 << (length - 1)
            extend(following, v, length + 1, gaps)
            if parent >= 0:
                pending[parent] += 1

    extend(initial, -1, 0, 0)
    assert sum(hist.values()) * prod(sizes) == factorial(m), shape
    return hist


@cache
def totals(shape, m):
    by_descents = Counter()
    for mask, ways in descent_sets(shape).items():
        by_descents[mask.bit_count()] += ways
    return tuple(sum(ways * comb(m - 1 - d, z - 1 - d)
                     for d, ways in by_descents.items() if d < z)
                 for z in range(m + 1))


def check_extrema(r, limit):
    family = {()}
    comparisons = 0
    for m in range(1, limit + 1):
        target = breadth_first(r, m)
        assert target in family
        best = totals(target, m)
        h = 1
        while r**h < (r - 1) * m + 1:
            h += 1
        assert min(best[h:]) > 0
        winners = set()
        for shape in family:
            counts = totals(shape, m)
            assert all(v == 0 for v in counts[:h])
            for z in range(h, m + 1):
                assert counts[z] <= best[z], (r, shape, z)
                assert z == h or (counts[z] == best[z]) == (shape == target)
                comparisons += 1
            if counts[h] == best[h]:
                winners.add(shape)
        if (r, m) == (2, 12):
            other = from_words({w for d in range(3) for w in product(range(2), repeat=d)}
                               | {tuple(map(int, w)) for w in
                                  ('000', '001', '010', '100', '101')}, 2)
            assert best[4] == 2 and target != other and winners == {target, other}
        if m < limit:
            family = {new for shape in family for new in grow(shape, r)}
    print(f'r={r}, m=1..{limit}: {comparisons} extremal comparisons passed')


def from_words(words, r):
    def build(w):
        return tuple(sorted(build(w + (i,)) for i in range(r) if w + (i,) in words))

    return build(())


@cache
def profile_counts(shape, m):
    # Subset sums count the extensions whose mandatory cuts are all allowed
    # by the given event boundaries. This tests each ordered multiplicity.
    hist = descent_sets(shape)
    counts = [hist[mask] for mask in range(1 << (m - 1))]
    for i in range(m - 1):
        bit = 1 << i
        for mask in range(len(counts)):
            if mask & bit:
                counts[mask] += counts[mask ^ bit]
    return counts


def check_moves(r, limit):
    family = {frozenset({()})}
    count = strict = 0
    for m in range(1, limit + 1):
        following = set()
        for tree in family:
            before = profile_counts(from_words(tree, r), m)
            for p in tree:
                children = [p + (i,) for i in range(r)]
                if m < limit:
                    following.update(tree | {a} for a in children if a not in tree)
                for a, q in product(children, repeat=2):
                    if a == q:
                        continue
                    targets = [q]
                    if q in tree:
                        targets.extend(q + (i,) for i in range(r))
                    for b in targets:
                        left = {w[len(a):] for w in tree if w[:len(a)] == a}
                        right = {w[len(b):] for w in tree if w[:len(b)] == b}
                        moved = right - left
                        if not moved:
                            continue
                        output = (tree - {b + w for w in moved}) | {a + w for w in moved}
                        after = profile_counts(from_words(output, r), m)
                        assert all(x <= y for x, y in zip(before, after)), (tree, a, b)
                        count += 1
                        if b != q or left - right:
                            height = 1 + max(map(len, output))
                            gains = {1 + mask.bit_count() for mask in range(len(after))
                                     if after[mask] > before[mask]}
                            for z in range(height + (b == q), m + 1):
                                assert z in gains, (r, tree, a, b, z)
                                strict += 1
        family = following
    print(f'r={r}, m<= {limit}: {count} embedded moves, {strict} strict comparisons passed')


if __name__ == '__main__':
    for arity, maximum in ((2, 12), (3, 10), (4, 9), (12, 8)):
        check_extrema(arity, maximum)
    for arity, maximum in ((2, 7), (3, 6)):
        check_moves(arity, maximum)

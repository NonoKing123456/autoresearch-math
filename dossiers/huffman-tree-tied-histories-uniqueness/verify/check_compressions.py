"""Check Lemmas 1 and 2 directly on pairs of small ordered branches.

The only internal vertices outside the branches are their parent(s).
Enumerate actual labelings, independently of the sign graph.
"""

from collections import Counter
from functools import cache
from itertools import product


@cache
def branches(r, count):
    """All prefix-closed address sets of the given size."""
    if not count:
        return (frozenset(),)
    if count == 1:
        return (frozenset({()}),)
    return tuple({tree | {word + (i,)}
                  for tree in branches(r, count - 1)
                  for word in tree for i in range(r)
                  if word + (i,) not in tree})


@cache
def labelings(tree, upper):
    """Labels strictly below upper at the root and decreasing downward."""
    words = sorted(tree)
    labels = {}

    def generate(i):
        if i == len(words):
            yield labels.copy()
            return
        w = words[i]
        for value in range(1, labels[w[:-1]] if w else upper):
            labels[w] = value
            yield from generate(i + 1)

    return tuple(generate(0))


def data_counts(a, b, alpha, beta):
    words = sorted(a | b)
    return Counter(tuple(tuple(sorted((x.get(w, 0), y.get(w, 0)))) for w in words)
                   for x, y in product(labelings(a, alpha), labelings(b, beta)))


def check(r, limit):
    tests = strict = 0
    for size in range(limit + 1):
        for i in range(size + 1):
            for a, b in product(branches(r, i), branches(r, size - i)):
                u, j = a | b, a & b
                if a == u:
                    continue
                for deeper in (False, True):
                    m = size + 1 + int(deeper)
                    # Deepest internal vertex depth plus one in the output.
                    k = max([1 + int(deeper)] + [2 + len(w) for w in u]
                            + [2 + int(deeper) + len(w) for w in j])
                    for z in range(1, m + 1):
                        extra_onto = False
                        for beta in (range(1, z) if deeper else (z,)):
                            before = data_counts(a, b, z, beta)
                            after = data_counts(u, j, z, beta)
                            tests += 1
                            assert all(after[key] == count for key, count in before.items())
                            for key in after.keys() - before.keys():
                                used = {z, beta} | {t for pair in key for t in pair if t}
                                if len(used) == z:
                                    extra_onto = True
                                    break
                        if (deeper or a - b) and z >= k + int(not deeper):
                            strict += 1
                            assert extra_onto, (r, a, b, deeper, z)
    print(f"r={r}, combined branch size <= {limit}: "
          f"{tests} data comparisons, {strict} strict inequalities passed")
    labelings.cache_clear()


if __name__ == "__main__":
    check(2, 6)
    check(3, 5)

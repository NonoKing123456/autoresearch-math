"""Check the reflection identity in Lemma 9 with exact integer walk counts."""

from collections import Counter
from functools import lru_cache
from itertools import product


ORIGIN = (0, 0, 0)
STEPS = tuple(tuple(sign if axis == i else 0 for i in range(3))
              for axis in range(3) for sign in (-1, 1))


def add(x, d):
    return (x[0] + d[0], x[1] + d[1], x[2] + d[2])


@lru_cache(maxsize=None)
def ranges(n):
    result = []
    for word in product(STEPS, repeat=n):
        x = ORIGIN
        visited = {x}
        for step in word:
            x = add(x, step)
            visited.add(x)
        result.append(frozenset(visited))
    return result


@lru_cache(maxsize=None)
def hits(n):
    return Counter(x for sites in ranges(n) for x in sites)


def check(s, l, d):
    # All quantities have the common probability denominator 6**(s+l).
    f, g = hits(s), hits(l)
    reflected = tuple(-a for a in d)
    support = set(f) | {add(x, d) for x in f}
    difference = sum((f[add(x, reflected)] - f[x]) *
                     (g[add(x, reflected)] - g[x]) for x in support)
    unshifted = sum(f[x] * g[x] for x in f)
    shifted = sum(f[x] * g[add(x, reflected)] for x in f)
    assert shifted == sum(f[x] * g[add(x, d)] for x in f)
    assert difference == 2 * (unshifted - shifted), (s, l, d)

    # Compare against pairs of actual ranges, independent of the hit formula.
    if s + l <= 4:
        translated = [{add(x, d) for x in sites} for sites in ranges(l)]
        assert shifted == sum(len(a & b) for a in ranges(s) for b in translated)


if __name__ == "__main__":
    displacements = {ORIGIN}
    for _ in range(3):
        displacements |= {add(x, step) for x in displacements for step in STEPS}
    for s, l, d in product(range(6), range(6), displacements):
        check(s, l, d)
    print(f"Passed {36 * len(displacements)} cases including zero, odd and even shifts.")

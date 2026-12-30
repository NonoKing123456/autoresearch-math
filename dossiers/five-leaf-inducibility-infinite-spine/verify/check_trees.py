"""Independently test Section 1 on all unordered binary shapes with 5-11 leaves."""

from fractions import Fraction
from functools import cache
from itertools import combinations
from math import comb


leaf = ()
pair = (leaf, leaf)
target = (leaf, (pair, pair))


@cache
def shapes(n):
    if n == 1:
        return {leaf}
    return {tuple(sorted((left, right))) for k in range(1, n//2+1)
            for left in shapes(k) for right in shapes(n-k)}


@cache
def size(tree):
    return 1 if tree == leaf else sum(map(size, tree))


def induced(tree, selected, offset=0):
    if tree == leaf:
        return leaf if offset in selected else None
    left, right = tree
    a = induced(left, selected, offset)
    b = induced(right, selected, offset+size(left))
    if a is None:
        return b
    if b is None:
        return a
    return tuple(sorted((a, b)))


def splits(tree):
    if tree != leaf:
        left, right = tree
        yield size(left), size(right)
        yield from splits(left)
        yield from splits(right)


def P(w):
    return 15*w**4/7 - 2*w**5


def chain_bound(tree, n):
    score = Fraction(0)
    while True:
        small, large = sorted(tree, key=size)
        if 7*size(large) <= 6*n:
            s = Fraction(size(tree), n)
            return score + s**4*(Fraction(13, 56) + 11*(1-s)/8)
        x, y = Fraction(size(small), n), Fraction(size(large), n)
        score += P(x) + 30*(1-x-y)*x**2*y**2
        tree = large


for n in range(5, 12):
    best = 0
    for tree in shapes(n):
        counts = list(splits(tree))
        direct = sum(induced(tree, subset) == target
                     for subset in combinations(range(n), 5))
        formula = sum((n-i-j)*comb(i, 2)*comb(j, 2) for i, j in counts)
        assert direct == formula
        score = sum(Fraction(30*(n-i-j)*i**2*j**2, n**5) for i, j in counts)
        assert Fraction(120*direct, n**5) <= score <= chain_bound(tree, n)
        best = max(best, direct)
    print(n, "leaves,", len(shapes(n)), "shapes, maximum count", best)

"""Independent subset enumeration for the rooted counts and the extremal branches."""
from functools import lru_cache
from math import prod


@lru_cache(None)
def rooted(n):
    if n == 1:
        return [()]
    shapes = [(s, t) for s in range(1, n) for t in rooted(s)]

    def forests(left, start):
        if not left:
            yield ()
        for i in range(start, len(shapes)):
            size, tree = shapes[i]
            if size > left:
                break
            for rest in forests(left-size, i):
                yield (tree,) + rest

    return list(forests(n-1, 0))


def brute(tree):
    closed = []

    def visit(t):
        v = len(closed)
        closed.append(1 << v)
        for child in t:
            w = visit(child)
            closed[w] |= 1 << v
            closed[v] |= 1 << w
        return v

    visit(tree)
    all_bits = (1 << len(closed)) - 1
    counts = [[0]*(len(closed)+1) for _ in range(3)]
    for mask in range(all_bits+1):
        cover = 0
        bits = mask
        while bits:
            cover |= closed[(bits & -bits).bit_length()-1]
            bits &= bits-1
        size = mask.bit_count()
        if (cover | 1) == all_bits:
            counts[0][size] += 1
        if cover == all_bits:
            counts[1][size] += 1
            if mask & 1:
                counts[2][size] += 1
    costs = [next(i for i, count in enumerate(row) if count) for row in counts]
    return (*costs, *(row[i] for i, row in zip(costs, counts)))


@lru_cache(None)
def recurrence(tree):
    children = [recurrence(t) for t in tree]
    a = 1 + sum(t[0] for t in children)
    A = prod(t[3] for t in children)
    off = sum(t[1] for t in children)
    M = prod(t[4] for t in children)
    missed = prod(m0 - (a0 if m == b else 0)
                  for _, m, b, _, m0, a0 in children)
    if off > a:
        return a, a, a, A, A, A
    if off == a:
        return a, a, a, A+M, A+M-missed, A
    if missed < M:
        return off, off, a, M, M-missed, A
    extra = sum(t[5]*(M//t[4]) for t in children)
    return off, a, a, M, A+extra, A


if __name__ == '__main__':
    total = 0
    for n in range(1, 11):
        for tree in rooted(n):
            if brute(tree) != recurrence(tree):
                raise ArithmeticError(tree)
            total += 1
    print('Rooted trees checked:', total)
    arm = ((),)
    path = (((arm,),),)
    fork = (((arm, arm),),)
    for branch, expected in [(path, (2, 2, 2, 5, 3, 1)),
                             (fork, (3, 3, 3, 11, 7, 3))]:
        if brute(branch) != expected:
            raise ArithmeticError(branch)
    for k in range(8, 101):
        for hub, cost, count in [
            (((),) + (path,)*k, 2*k+1, 5**k + 3**k),
            (((), fork) + (path,)*(k-1), 2*k+2, 11*5**(k-1) + 7*3**(k-1))
        ]:
            if recurrence(hub)[1::3] != (cost, count):
                raise ArithmeticError(k)
    print('Both branches and both constructions checked for 8 <= k <= 100.')

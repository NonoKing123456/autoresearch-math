"""Exact finite-chain checks for PROOF_NOTE.md. Uses only the standard library."""

from fractions import Fraction as Q
from itertools import product
from math import prod


def states(k):
    return range(1 if k % 2 else 2, k + 1, 2)


def step(a, k, x, delta):
    return (1 + delta * a * x / k) / 2


def check_shape(row, k):
    values = [row[x] for x in states(k)]
    assert all(v >= 0 for v in values)
    positive = [i for i, v in enumerate(values) if v]
    assert positive == list(range(positive[0], positive[-1] + 1))
    for left, mid, right in zip(values, values[1:], values[2:]):
        assert mid**2 >= left * right


def enumerate_returns(a, n):
    total = Q(0)
    for increments in product((-1, 1), repeat=n - 1):
        x, prob = 1, Q(1)
        for k, delta in enumerate(increments, 1):
            prob *= step(a, k, x, delta)
            x += delta
            if x == 0:
                if k + 1 == n:
                    total += prob
                break
    return total


def check(a, n):
    p = {1: {1: Q(1)}}
    f = {1: {1: Q(1)}}
    A = Q(1)
    for k in range(1, n - 1):
        p[k + 1] = {y: Q(0) for y in states(k + 1)}
        f[k + 1] = p[k + 1].copy()
        for x in states(k):
            mean, mass = Q(0), Q(0)
            for delta in (-1, 1):
                y = x + delta
                w = step(a, k, x, delta)
                u = w * y / (x * (1 + a / k))
                mean += delta * u
                mass += u
                if y:
                    p[k + 1][y] += p[k][x] * w
                    f[k + 1][y] += f[k][x] * u
            assert mass == 1
            assert mean == (Q(1, x) + a * x / k) / (1 + a / k)
        A *= 1 + a / k
        check_shape(p[k + 1], k + 1)
        assert sum(f[k + 1].values()) == 1
        assert all(A * f[k + 1][x] == x * v for x, v in p[k + 1].items())

    last = step(a, n - 1, 1, -1)
    answer = last * p[n - 1][1]
    if n <= 12:
        assert answer == enumerate_returns(a, n)
    b = {x: Q(int(x == 1)) for x in states(n - 1)}
    g = b.copy()
    D = Q(1)
    for k in range(n - 2, 1, -1):
        d = 1 - 2 * a / k
        new_g = {x: Q(0) for x in states(k)}
        for y in states(k + 1):
            mass, mean = Q(0), Q(0)
            for delta in (-1, 1):
                x = y + delta
                v = x * step(a, k, x, -delta) / (y * d)
                mass += v
                mean += delta * v
                if x in new_g:
                    assert 0 <= v
                    if k >= 3:
                        assert v <= 1
                    if k == 2 and y == 3 and a == Q(3, 5):
                        assert v > 1  # The backward probability argument needs k >= 3.
                    new_g[x] += g[y] * v
            assert mass == 1
            assert mean == ((1 - a / k) / y - a * y / k) / d
        if k >= 3:
            assert sum(new_g.values()) <= sum(g.values())
        g = new_g
        b = {x: sum(step(a, k, x, s) * b.get(x + s, 0) for s in (-1, 1))
             for x in states(k)}
        check_shape(b, k)
        D *= d
        A /= 1 + a / k
        assert all(D * g[x] == x * v for x, v in b.items())
        assert last * A * D * sum(f[k][x] * g[x] / x**2 for x in states(k)) == answer
        # Exact identity for the rescaled product, with arbitrary rational scale.
        scale = Q(7, 3)
        mesh = 2 / scale
        integral = sum(mesh * prod(row[x] / (mesh * (x / scale))
                                   for row in (f[k], g)) for x in states(k))
        assert last * A * D * 2 * integral / scale**3 == answer


if __name__ == "__main__":
    for a in (Q(2, 5), Q(1, 2), Q(3, 5)):
        for n in (4, 6, 8, 10, 12, 24, 64):
            check(a, n)
        print(f"a={a}: all exact checks passed")

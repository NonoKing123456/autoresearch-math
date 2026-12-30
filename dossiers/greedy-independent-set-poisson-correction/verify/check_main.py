"""Exact finite checks for PROOF_NOTE.md. Run with Python 3.10+."""
from fractions import Fraction
from functools import cache
from itertools import permutations, product
from math import comb, factorial


@cache
def count(hist, special, residual):
    """Count labelled completions. The special vertices form a forbidden clique."""
    d = len(hist) - 1
    if special:
        degree = residual
        special -= 1
    else:
        degree = next((j for j in range(d, 0, -1) if hist[j]), 0)
        if not degree:
            return 1
        hist = list(hist)
        hist[degree] -= 1
        hist = tuple(hist)
    total = 0
    choices = (range(min(h, degree) + 1) for h in hist[1:])
    for take in product(*choices):
        if sum(take) != degree:
            continue
        new = list(hist)
        ways = 1
        for j, number in enumerate(take, 1):
            ways *= comb(hist[j], number)
            new[j] -= number
            new[j-1] += number
        total += ways * count(tuple(new), special, residual)
    return total


def triangle_mean(n, d):
    all_graphs = count((0,)*d + (n,), 0, 0)
    fixed = count((0,)*d + (n-3,), 3, d-2)
    return Fraction(comb(n, 3)*fixed, all_graphs)


def check_mean():
    assert triangle_mean(4, 3) == 4
    assert triangle_mean(6, 3) == Fraction(120, 70)
    for d, sizes in [(3, [10, 20, 40, 80, 120]), (4, [10, 20, 30, 40])]:
        target = Fraction((d-1)**4, 2*d)
        errors = []
        print(f'd={d}, predicted limit of n(E C3 - lambda3) = {float(target):.8f}')
        for n in sizes:
            scaled = n*(triangle_mean(n, d) - Fraction((d-1)**3, 6))
            errors.append(abs(scaled - target))
            print(f'  n={n:3}   {float(scaled):.8f}')
        assert errors[-1] < errors[0]
        count.cache_clear()


def check_cubic(n, edges):
    adj = [set() for _ in range(n)]
    for a, b in edges:
        adj[a].add(b)
        adj[b].add(a)
    d = len(adj[0])
    assert all(len(s) == d for s in adj)
    # Condition on exactly j arrivals by t. Expand the resulting Bernstein
    # polynomial through degree three for each root.
    coeffs = [[Fraction(0) for _ in range(4)] for _ in range(n)]
    for j in range(1, 4):
        for order in permutations(range(n), j):
            accepted = set()
            for v in order:
                if not (adj[v] & accepted):
                    accepted.add(v)
            for k in range(j, 4):
                weight = Fraction((-1)**(k-j)*comb(n-j, k-j), factorial(j))
                for v in accepted:
                    coeffs[v][k] += weight
    for v in range(n):
        tri = sum(len(adj[v] & adj[u]) for u in adj[v]) // 2
        expected = [0, 1, Fraction(-d, 2), Fraction(d*(d-1)-tri, 3)]
        assert coeffs[v] == expected, (v, coeffs[v], expected)


if __name__ == '__main__':
    check_cubic(4, [(i, j) for i in range(4) for j in range(i)])
    check_cubic(6, [(i, j) for i in range(3) for j in range(3, 6)])
    check_cubic(6, [(i, i+3) for i in range(3)] +
                [(i+a, (i+1)%3+a) for i in range(3) for a in (0, 3)])
    check_cubic(6, [(i, j) for i in range(6) for j in range(i) if i+j != 5])
    print('Exact cubic coefficients passed.')
    check_mean()

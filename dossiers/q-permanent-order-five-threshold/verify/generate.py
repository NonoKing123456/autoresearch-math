"""Generate all ten seed matrices from scratch and verify them exactly (stdlib)."""
from argparse import ArgumentParser
from pathlib import Path

from check_main import K, R, T, bernstein, check, columns, edges, high, low, poly, scale


def number(x):
    return sum(float(c)*1.700445059668498**i for i, c in enumerate(K(x).c))


def inverse(matrix):
    """Gauss-Jordan with partial pivoting for the small Newton blocks."""
    n = len(matrix)
    a = [row + [float(i == j) for j in range(n)] for i, row in enumerate(matrix)]
    for i in range(n):
        k = max(range(i, n), key=lambda k: abs(a[k][i]))
        a[i], a[k] = a[k], a[i]
        pivot = a[i][i]
        a[i] = [x / pivot for x in a[i]]
        for j in range(n):
            factor = a[j][i]
            if j != i and factor:
                a[j] = [x - factor*y for x, y in zip(a[j], a[i])]
    return [row[n:] for row in a]


def newton_step(H, g):
    """Solve H step = g by symmetric elimination using the upper triangle."""
    n = len(g)
    for i in range(n):
        row = H[i]
        for j in range(i+1, n):
            factor = row[j] / row[i]
            if factor:
                g[j] -= factor*g[i]
                H[j][j:] = [x - factor*y for x, y in zip(H[j][j:], row[j:])]
    for i in reversed(range(n)):
        g[i] = (g[i] - sum(H[i][j]*g[j] for j in range(i+1, n))) / H[i][i]
    return g


def block_inverse(n, terms, y):
    W = [[0.0]*n for _ in range(n)]
    for i in range(n):
        W[i][i] = 0.01
    for m, i, j, c in terms:
        W[i][j] += y[m]*c/(1 + (i != j))
        W[j][i] = W[i][j]
    return inverse(W)


def row_index(l, cols):
    """Tie reversal-related variables before the endpoint basis change."""
    rows = sorted({m for col in cols for m in col})
    if l == 9:
        drop = [m for m in rows if set(m) <= set(T)][-3:]
        assert drop == [(3, 3, 8, 8), (8, 8), (8, 8, 8, 8)]
        rows = [m for m in rows if m not in drop]
        return {m: r for r, m in enumerate(rows)}
    reverse = [edges.index((4-j, 4-i)) for i, j in edges]
    index, orbits = {}, {}
    for m in rows:
        reflected = tuple(sorted(reverse[e] for e in m))
        index[m] = orbits.setdefault(min(m, reflected), len(orbits))
    return index


def generate(l, sizes, cols):
    target = bernstein(l)
    index = row_index(l, cols)
    d = 1 + max(index.values())
    b = [0.0]*d
    for m, r in index.items():
        b[r] += number(target[m])
    blocks = []
    it = iter(cols)
    for n in sizes:
        terms = []
        for i in range(n):
            for j in range(i+1):
                for m, coeff in next(it).items():
                    if m in index:
                        r, c = index[m], number(coeff)
                        terms.append((r, i, j, c))
                        if i == j:
                            b[r] -= 0.06*c
        blocks.append((n, sorted(terms)))

    y = [0.0]*d
    for _ in range(20):
        g = b.copy()
        H = [[0.0]*d for _ in range(d)]
        for n, terms in blocks:
            P = block_inverse(n, terms, y)
            # Each flat term c represents c*(E_ij + E_ji)/2 in A_r.
            # Sum all ordered pairs with r <= s, including ties.
            start = 0
            for r, i, j, c in terms:
                while terms[start][0] < r:
                    start += 1
                u, v, row = P[i], P[j], H[r]
                g[r] -= c*u[j]
                half = c/2
                for s, a, k, coeff in terms[start:]:
                    row[s] += half*coeff*(u[a]*v[k] + u[k]*v[a])
        step = newton_step(H, g)
        y = [a - h for a, h in zip(y, step)]

    seed = []
    for n, terms in blocks:
        P = block_inverse(n, terms, y)
        for i in range(n):
            P[i][i] += 0.06
            seed.extend(round(x*scale) for x in P[i][:i+1])
    return seed


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--save', action='store_true', help='write verified seed files')
    args = parser.parse_args()
    assert poly(low) < 0 < poly(high) and not poly(R)
    for l in range(10):
        sizes, cols = columns(l == 9)
        seed = generate(l, sizes, cols)
        check(l, sizes, cols, seed)
        if args.save:
            Path(__file__).with_name('seed%d.txt' % l).write_text(
                ''.join(str(v)+'\n' for v in seed), encoding='ascii')

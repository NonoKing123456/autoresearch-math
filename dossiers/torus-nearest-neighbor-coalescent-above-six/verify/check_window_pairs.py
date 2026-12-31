"""Exact finite checks for the displacement counts in sections 18 and 19.

Work in counts, clearing the real mass units by S**3 = V.
Exhaustive enumeration here tests finite identities and diagram bounds only.
"""
from fractions import Fraction
from itertools import product


def convolution(a, b):
    n = len(a)
    return [sum(a[i] * b[(w - i) % n] for i in range(n)) for w in range(n)]


def require(condition, context):
    if not condition:
        raise AssertionError(context)


def check(n, steps):
    sites = range(n)
    edges = sorted({tuple(sorted((i, (i + s) % n))) for i in sites for s in steps})
    m = len(edges)
    configs = range(1 << m)
    labels = []
    sizes = []
    counts = []
    cubes = []
    for mask in configs:
        label = list(sites)
        for k, (u, v) in enumerate(edges):
            if mask & (1 << k):
                a, b = label[u], label[v]
                label = [a if i == b else i for i in label]
        labels.append(label)
        size = [label.count(i) for i in sites]
        sizes.append(size)
        # Table entry [w][i,j] counts ordered pairs at displacement w.
        table = [[0] * (n * n) for _ in sites]
        for u, w in product(sites, repeat=2):
            table[w][n * label[u] + label[(u + w) % n]] += 1
        counts.append([sum(row[n * i + i] for i in sites) for row in table])
        cubes.append([sum(size[i] * size[j] * row[n * i + j] ** 3
                          for i, j in product(sites, repeat=2) if i != j)
                      for row in table])
    jumps = 0
    for mask in configs:
        size, label = sizes[mask], labels[mask]
        for k, (u, v) in enumerate(edges):
            if mask & (1 << k):
                continue
            plus = mask | (1 << k)
            a, b = label[u], label[v]
            for w in sites:
                # V*S*(D_n - Q_n) = V*count - sum of squared sizes.
                actual = n * (counts[plus][w] - counts[mask][w])
                actual -= sum(x*x for x in sizes[plus]) - sum(x*x for x in size)
                ab = sum(label[i] == a and label[(i+w) % n] == b for i in sites)
                ba = sum(label[i] == b and label[(i+w) % n] == a for i in sites)
                d1, d2 = (n*ab - size[a]*size[b], n*ba - size[b]*size[a]) if a != b else (0, 0)
                require(actual == d1+d2 and abs(actual) <= abs(d1)+abs(d2),
                        ("jump", n, mask, k, w))
                jumps += 1
    for p in (Fraction(1, 5), Fraction(1, 2), Fraction(4, 5)):
        prob = [p**mask.bit_count() * (1-p)**(m-mask.bit_count()) for mask in configs]

        def mean(f):
            return sum(prob[mask]*f(mask) for mask in configs)

        tau = [mean(lambda k: int(labels[k][w] == labels[k][0])) for w in sites]
        chi = sum(tau)
        b = convolution(tau, tau)
        h2 = 0
        ell2 = 0
        for z, y in product(sites, repeat=2):
            h = mean(lambda k: sizes[k][labels[k][0]] *
                     (labels[k][0] == labels[k][z] == labels[k][y]))
            ell = sum(tau[i]*tau[(z-i) % n]*tau[(y-i) % n] for i in sites)
            h2 += h*h
            ell2 += ell*ell
        require(ell2 == sum(x**3 for x in b), ("three-arm norm", n, p))
        require(h2 <= 9*chi**4*ell2, ("four-label tree", n, p))
        for w in sites:
            mu = mean(lambda k: counts[k][w])
            require(mu == n*tau[w], ("translation", n, p, w))
            variance = mean(lambda k: counts[k][w]**2) - mu*mu
            tree = chi*b[w]**2 + 2*sum(tau[a]*b[(a+w) % n]**2 for a in sites)
            require(variance <= n*tree, ("entrance variance", n, p, w))
            require(mean(lambda k: cubes[k][w]) <= n*h2, ("contact cubes", n, p, w))
    print(f"n={n} steps={steps} configurations={1<<m} jump checks={jumps} "
          f"displacement laws={3*n} OK")


if __name__ == "__main__":
    for order, generators in [(6, (1,)), (5, (1, 2)), (7, (1,))]:
        check(order, generators)

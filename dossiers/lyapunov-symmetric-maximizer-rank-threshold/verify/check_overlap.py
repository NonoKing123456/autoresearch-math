"""Exact tests of the weighted Gram comparisons in Theorems 1c and 1d."""
from fractions import Fraction as F
from itertools import permutations, product
from math import prod


def check_psd(matrix):
    # Rational completion of squares, allowing zero rows.
    a = [row[:] for row in matrix]
    for k in range(len(a)):
        pivot = a[k][k]
        assert pivot >= 0
        if not pivot:
            assert not any(a[k][k:])
            continue
        for i in range(k + 1, len(a)):
            for j in range(k + 1, len(a)):
                a[i][j] -= a[i][k] * a[k][j] / pivot


def test_gram(alpha, directions, signs):
    # Compute the two Grams from unnormalized elementary matrix images.
    r, m = len(alpha), len(directions)
    n = m*r
    result = [[F(0)]*n for _ in range(n)]
    for eps in (1, -1):
        for i in range(r):
            for j in range(i + (eps == -1), r):
                cost = alpha[i] if i == j else alpha[i] + alpha[j]
                col = {}
                for a, w in enumerate(directions):
                    col[a*r+i] = w[j]
                    if i != j:
                        col[a*r+j] = eps*w[i]
                if eps == -1:
                    for k in col:
                        col[k] *= signs[k]
                for k, x in col.items():
                    for l, y in col.items():
                        result[k][l] += F(eps*x*y)/cost
    for k in range(n):
        a, i = divmod(k, r)
        for l in range(n):
            b, j = divmod(l, r)
            expected = (1 + signs[k]*signs[l])*directions[a][j]*directions[b][i]/(alpha[i]+alpha[j])
            if i == j and signs[k] != signs[l]:
                expected += 2*sum(directions[a][h]*directions[b][h]/(alpha[i]+alpha[h]) for h in range(r))
            assert result[k][l] == expected
    check_psd(result)


def test_blocks():
    for sizes in ([1, 1, 1, 1], [2, 1, 1], [2, 2, 1, 1]):
        m = len(sizes)
        r = sum(sizes)
        blocks = [a for a, size in enumerate(sizes) for _ in range(size)]
        alpha = [F(2*i+1, 17) for i in range(r)]
        for perm in permutations(range(m)):
            edges = [set() for _ in range(m*m)]
            for p in (range(m), perm):
                for a in range(m):
                    for b in range(m):
                        if a != b:
                            edges[a*m+p[b]].add(b*m+p[a])
            color = {}
            for start in range(m*m):
                if start in color:
                    continue
                color[start] = 1
                stack = [start]
                while stack:
                    k = stack.pop()
                    for l in edges[k]:
                        if l not in color:
                            color[l] = -color[k]
                            stack.append(l)
                        assert color[k] == -color[l]
            signs = [color[a*m+i] for a in range(m) for i in blocks]
            # Independent column scalings are harmless congruences of the Grams.
            for p, shift in ((range(m), 1), (perm, 3)):
                directions = [[(i+shift)*int(b == p[a]) for i, b in enumerate(blocks)] for a in range(m)]
                test_gram(alpha, directions, signs)
    print("Both families passed for all 54 block permutations.")


def test_three_directions():
    # Test the original graph without using the case distinction in the proof.
    assignments = [p for p in product(range(3), repeat=4) if len(set(p)) == 3]
    assert len(assignments) == 36
    for p, q in product(assignments, repeat=2):
        edges = [set() for _ in range(12)]
        for labels in (p, q):
            for i, j in product(range(4), repeat=2):
                if labels[i] != labels[j]:
                    edges[4*labels[j]+i].add(4*labels[i]+j)
        signs = [0]*12
        for root in range(12):
            if signs[root]:
                continue
            signs[root] = 1
            stack = [root]
            while stack:
                i = stack.pop()
                for j in edges[i]:
                    if not signs[j]:
                        signs[j] = -signs[i]
                        stack.append(j)
                    assert signs[i] == -signs[j]
        if p == assignments[0]:
            for labels in (p, q):
                directions = [[(i+1)*int(b == a) for i, b in enumerate(labels)] for a in range(3)]
                test_gram([F(i+1, 13) for i in range(4)], directions, signs)
    print("All 1296 ordered pairs of surjective support assignments passed.")


def test_dense():
    b = [1, 2, 3, 4]
    r = len(b)
    for p in (lambda x: (x-9)*(x-10), lambda x: (x-8)**2+4, lambda x: 1):
        z = [F(p(x), prod(x-y for y in b if y != x)) for x in b]
        assert sum(z) == 0
        for t in (F(17, 4), F(6), F(799, 100)):
            alpha = [t-x for x in b]
            test_gram(alpha, [[1]*r, z], [1]*r+[-1]*r)
            k = [[1/(x+y) for y in alpha] for x in alpha]
            c = [prod(x+y for y in alpha)/prod(y-x for y in alpha if y != x) for x in alpha]
            g = [p(t+x)/p(t-x) for x in alpha]
            for i in range(r):
                assert g[i] == c[i]*sum(k[i][j]*z[j] for j in range(r))/z[i]
                for j in range(r):
                    assert sum(k[i][h]*c[h]*k[h][j]*c[j] for h in range(r)) == (i == j)
            check_psd([[(1-g[i]*g[j])*k[i][j] for j in range(r)] for i in range(r)])
    # At t=6 the roots 11/2 and 13/2 cancel. A lone root 11/2 gives
    # a strictly negative first diagonal entry in the Schur complement.
    t = F(6)
    alpha = [t-x for x in b]
    p = lambda x: (2*x-11)*(2*x-13)
    z = [F(p(x), prod(x-y for y in b if y != x)) for x in b]
    test_gram(alpha, [[1]*r, z], [1]*r+[-1]*r)
    p = lambda x: 2*x-11
    x = alpha[0]
    assert (1-(p(t+x)/p(t-x))**2)/(2*x) < 0
    print("Dense Gram, Cauchy inverse and polynomial identities passed.")


if __name__ == "__main__":
    test_blocks()
    test_three_directions()
    test_dense()

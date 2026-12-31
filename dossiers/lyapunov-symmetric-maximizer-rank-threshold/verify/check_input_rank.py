"""Verify Theorem 3 and the ordinary rank-five certificate using exact arithmetic."""
from fractions import Fraction
from itertools import product


def transpose(a):
    return list(map(list, zip(*a)))


def mul(a, b):
    columns = transpose(b)
    return [[sum(x*y for x, y in zip(row, col)) for col in columns] for row in a]


def dot(a, b):
    return sum(x*y for s, t in zip(a, b) for x, y in zip(s, t))


def lyapunov(a, x):
    left = mul(a, x)
    right = mul(x, transpose(a))
    return [[u+v for u, v in zip(s, t)] for s, t in zip(left, right)]


def rank(a):
    rows = [list(map(Fraction, row)) for row in a]
    r = 0
    for j in range(len(rows[0])):
        pivot = next((i for i in range(r, len(rows)) if rows[i][j]), None)
        if pivot is None:
            continue
        rows[r], rows[pivot] = rows[pivot], rows[r]
        for i in range(r+1, len(rows)):
            q = rows[i][j]/rows[r][j]
            rows[i] = [x-q*y for x, y in zip(rows[i], rows[r])]
        r += 1
    return r


def certificate():
    a = [[0]*7, [0]*7, [6,-5,-13,0,0,0,0], [-14,-18,0,0,0,0,0],
         [12,-12,11,0,0,0,0], [0,0,0,-6,0,-14,0], [0,0,0,6,-18,0,0]]
    x = [[0]*7 for _ in range(7)]
    entries = iter([-4,10,-44,-76,-4,-6,12,63,-112,13,-3,
                    -63,11,-38,9,-10,0,-2,16,0,-4])
    basis = []
    for i in range(7):
        for j in range(i, 7):
            e = [[0]*7 for _ in range(7)]
            e[i][j] = e[j][i] = 1
            basis.append(e)
            if i < j:
                x[i][j] = next(entries)
                x[j][i] = -x[i][j]
    assert next(entries, None) is None
    assert rank(a) == 5 and rank(x) == 6
    y = lyapunov(a, x)
    assert dot(x, x) == 61412
    assert dot(y, y) == 73448960 == 1196*dot(x, x)+208
    images = [lyapunov(a, e) for e in basis]
    h = [[Fraction(1196*dot(e, f)-dot(g, k)) for f, k in zip(basis, images)]
         for e, g in zip(basis, images)]
    floors = []
    while h:
        p = h[0][0]
        assert p > 0
        floors.append(p.numerator//p.denominator)
        h = [[v-row[0]*w/p for v, w in zip(row[1:], h[0][1:])] for row in h[1:]]
    assert floors == [444,599,946,1074,371,1199,1640,168,629,204,211,828,1391,200,
                      321,112,371,111,848,852,586,2167,103,506,1005,188,979,1196]
    print("Ordinary certificate passed. Rank(A) = 5, rank(X) = 6, margin 208.")


def plane_tests():
    # Work in the bases after the SVD of the 12 block. Include the kernel
    # and test zero, repeated and distinct singular values on both sides.
    cases = 0
    for u, v, d, e, shift in product((0, -3, 3), (0, 3, 7), (0, 2), (0, 2, 5), (-9, 0, 6)):
        a = [[1,2,d,0,9], [4,5,0,e,-1], [6,-8,3,-4,2],
             [5,3,-7,1,7], [8,2,6,9,3]]
        for i in range(5):
            a[i][i] += shift
        x = [[0]*5 for _ in range(5)]
        for i, t in ((0, u), (2, v)):
            x[i][i+1], x[i+1][i] = t, -t
        s = [[z*(-1)**j for j, z in enumerate(row)] for row in x]
        assert s == transpose(s)
        assert mul(s, transpose(s)) == mul(x, transpose(x))
        y, z = lyapunov(a, x), lyapunov(a, s)
        assert dot(z, z)-dot(y, y) == 4*(u*u*(2**2+4**2)+v*v*(4**2+7**2))
        cases += 1
    print(f"Identity (8) passed on {cases} plane and shift tests.")


def block_rank_tests():
    # B = T F, N = T^T T F, with T possibly singular. Use coordinate
    # kernels and then change the four-dimensional basis by a reflection.
    cases = 0
    v = [1, 2, -3, 5]
    q = [[int(i == j)-Fraction(2*x*y, 39) for j, y in enumerate(v)]
         for i, x in enumerate(v)]
    for m in (3, 4):
        for b in range(m+1):
            t = [[(i+2)*int(i == j) for j in range(4)] for i in range(m)]
            f = [row if i < b or i >= m else [0]*4 for i, row in enumerate(q)]
            block = mul(t, f)
            n = mul(transpose(t), block)
            assert rank(block) == rank(n) == b
            if b < 4:
                kernel = transpose(q[b:])
                assert mul(n, kernel) == [[0]*(4-b) for _ in range(4)]
            for h1, h2 in product((0, 3), (0, -2)):
                a = [[0,h1,0,0], [-h1,0,1,0], [0,-1,0,h2], [0,0,-h2,0]]
                h = mul(mul(q, a), q)
                total = [row+[-x for x in col] for row, col in zip(h, transpose(block))]
                total += [row+[0]*m for row in block]
                restricted = rank(mul(mul(transpose(kernel), h), kernel)) if b < 4 else 0
                assert rank(total) == 2*b+restricted
                assert (rank(total) >= 6) == (b >= 3 or (b == 2 and h2 != 0))
                cases += 1
    print(f"Block rank formula and (10) passed on {cases} exact tests.")


if __name__ == "__main__":
    certificate()
    plane_tests()
    block_rank_tests()

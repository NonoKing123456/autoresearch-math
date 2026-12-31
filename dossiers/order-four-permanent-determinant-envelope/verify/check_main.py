"""Independent finite checks for PROOF_NOTE.md. Run with Python 3, no dependencies."""
from cmath import exp
from fractions import Fraction as F
from itertools import permutations, combinations, product
from math import sqrt, prod, isclose
from random import Random

rng = Random(423661)
indices = range(4)
edges = list(combinations(indices, 2))
terms = [(pi, (-1)**sum(pi[i] > pi[j] for i, j in edges))
         for pi in permutations(indices)]


def per_det(matrix):
    p = d = 0
    for pi, sign in terms:
        term = prod(matrix[i][pi[i]] for i in indices)
        p += term
        d += sign * term
    return p, d


def constants():
    # Check all nontrivial numerical comparisons via rational bounds.
    assert F(9, 8)**2 < F(4, 3)
    assert F(4, 7)**2 < F(1, 3)
    assert F(45, 56)**2 < 4 * F(49, 16) * F(3, 56)
    assert F(8, 3) - F(27, 32) > F(45, 56)
    lo, hi = F(1414, 1000), F(1225, 1000)
    assert lo**2 < 2 and hi**2 > F(3, 2)
    assert 2 * (1 - lo/2)**2 < F(1, 4)
    assert (2-lo)*hi/(1+lo) < F(3, 10)
    assert F(15, 32) < F(7, 10)**2
    assert max(F(21, 100), (3-2*lo)*F(5, 4)) < F(15, 32)**2


def normalize(values):
    scale = sqrt(len(values)/sum(x*x for x in values))
    return [x*scale for x in values]


def symmetric(d, weights, t):
    matrix = [[0.0]*4 for _ in indices]
    for i in indices:
        matrix[i][i] = d[i]
    for (i, j), w in zip(edges, weights):
        matrix[i][j] = matrix[j][i] = w*t
    return matrix


def check_symmetric(diag, weights, t):
    d, w = normalize(diag), normalize(weights)
    p2 = max(0., 1-prod(d))
    p = sqrt(p2)
    for i in indices:
        assert sum(max(d[i]*d[j]-1, 0)**2 for j in indices if j != i) <= p2 + 1e-12
    e = symmetric([0]*4, w, 1)
    triangles = [prod(e[i][j] for i, j in edges if k not in (i, j)) for k in indices]
    r = [(w[5-i]**2-w[i]**2)/2 for i in range(3)]
    m = [(w[5-i]**2+w[i]**2)/2 for i in range(3)]
    R = prod(r)
    U = sum(x*y for x, y in zip(triangles, d))
    assert abs(sum(v*v for v in triangles)/4 - prod(m) - R) < 1e-12
    assert 2*(U-4) <= 15/4*sqrt(p*max(0., R)) + 1e-12
    T = sum(e[i][j]**2*prod(d[k] for k in indices if k not in (i, j))
            for i, j in edges)
    Q = sum(w[5-i]*w[i] for i in range(3))
    L = sum(map(abs, r))
    N = sqrt(sum(x*x for x in r))
    assert Q*Q + L*L <= 9+1e-12
    if R > 0:
        assert L-N+1e-12 >= 2*sqrt(R/L)
        assert T <= 6+2*p*N+1e-12
        assert p2-2*p*N*t*t+L*L*t**4+1e-12*(1+t**4) >= 15/4*sqrt(p*R)*t**3
    else:
        assert T <= 6+2*p*L+1e-12
    direct = per_det(symmetric(d, w, t))[0]
    expansion = prod(d)+T*t*t+2*U*t**3+Q*Q*t**4
    bound = (1+3*t*t)**2 + 8*t**3
    assert abs(direct-expansion) < 1e-12*bound
    assert direct <= bound*(1+1e-12)
    return U > 4+1e-9


def check_complex(matrix, extremal=False):
    p, det = per_det(matrix)
    assert abs(sum(abs(v)**2 for row in matrix for v in row)-4) < 1e-12
    assert abs(det) < 1+1e-12
    # Invert the determinant using the ratio t=b/a.
    lo, hi = 0., 1.
    for _ in range(65):
        t = (lo+hi)/2
        if (1-t)**3*(1+3*t)/(1+3*t*t)**2 > abs(det):
            lo = t
        else:
            hi = t
    envelope = 1+8*t**3/(1+3*t*t)**2
    assert abs(p) <= envelope+1e-10
    if extremal:
        assert isclose(abs(p), envelope, abs_tol=1e-10, rel_tol=0.)


def main():
    constants()
    count = excess = 0
    for d in product(range(3), repeat=4):
        if not any(d):
            continue
        for w in product(range(2), repeat=6):
            if any(w):
                excess += check_symmetric(d, w, 1)
                count += 1
    for n in range(12000):
        if n % 3 == 0:
            eps = 10**rng.uniform(-6, -0.1)
            values = [1+eps*rng.uniform(-1, 1) for _ in range(10)]
        elif n % 3 == 1:
            values = [rng.random()**3 for _ in range(10)]
        else:
            # Concentrate on a triangle, with a large complementary diagonal.
            values = [rng.uniform(1, 4)] + [rng.random() for _ in range(6)]
            values += [rng.uniform(1, 2) for _ in range(3)]
        excess += check_symmetric(values[:4], values[4:], 10**rng.uniform(-4, 4))
        count += 1
    assert excess > 0
    print(f"Constants and {count} symmetric cases passed, including {excess} with U > 4.")
    for t in (0., 1e-6, .001, .1, .4, .75, .99, .9999, 1.):
        a = 1/sqrt(1+3*t*t)
        b = a*t
        matrix = symmetric([a]*4, [b]*6, 1)
        p, det = per_det(matrix)
        assert abs(p - (1+8*a*b**3)) < 1e-12
        assert abs(det - (a-b)**3*(a+3*b)) < 1e-12
        left, right = [[exp(6j*rng.random()) for _ in indices] for _ in range(2)]
        check_complex([[left[i]*matrix[3-i][(j+1)%4]*right[j] for j in indices]
                       for i in indices], True)
    for n in range(3000):
        matrix = [[complex(rng.gauss(0, 1), rng.gauss(0, 1)) for _ in indices]
                  for _ in indices]
        norm2 = [sum(abs(x)**2 for x in row) for row in matrix]
        scale = norm2 if n % 2 else [sum(norm2)/4]*4
        check_complex([[v/sqrt(s) for v in row] for row, s in zip(matrix, scale)])
    print("9 phased, permuted extremizers and 3000 complex cases passed.")


if __name__ == "__main__":
    main()

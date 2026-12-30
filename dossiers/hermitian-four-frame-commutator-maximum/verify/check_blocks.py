"""Numerical checks of the block proof using only the Python standard library."""
from itertools import combinations
from math import cos, sin, sqrt, tau
from random import Random


rng = Random(62527)
TOL = 2e-12
ZERO = [[0, 0], [0, 0]]


def check(x, y):
    if not abs(x-y) <= TOL * (1 + abs(y)):
        raise AssertionError((x, y))


def scale(a, x):
    return [[a*v for v in row] for row in x]


def add(x, y, factor=1):
    return [[a + factor*b for a, b in zip(u, v)] for u, v in zip(x, y)]


def mul(x, y):
    columns = list(zip(*y))
    return [[sum(a*b for a, b in zip(u, v)) for v in columns] for u in x]


def inner(x, y):
    return sum((a.conjugate()*b).real for u, v in zip(x, y) for a, b in zip(u, v))


def sq(x):
    return inner(x, x)


def dot(u, v):
    return sum(a*b for a, b in zip(u, v))


def bracket_sq(x, y):
    return sq(add(mul(x, y), mul(y, x), -1))


def energy(frame):
    return sum(bracket_sq(x, y) for x, y in combinations(frame, 2))


def pauli(x, y, z):
    return scale(1/sqrt(2), [[z, x+1j*y], [x-1j*y, -z]])


H = [pauli(1, 0, 0), pauli(0, 1, 0), pauli(0, 0, 1)]


def blocks(top, z, bottom):
    w = scale(1/sqrt(2), z)
    adjoint = [[a.conjugate() for a in col] for col in zip(*w)]
    return [u+v for u, v in zip(top + adjoint, w + bottom)]


def check_frame(d, z, coords):
    a = [1-v for v in d] + [0]
    p = [scale(sqrt(v), h) for v, h in zip(a, H)] + [ZERO]
    P, B, A = [], [], []
    stationarity = ZERO
    interaction = 0
    for pi, zi, (t, x, y, h) in zip(p, z, coords):
        q = pauli(x, y, h)
        half = [[t/2, 0], [0, t/2]]
        P.append(blocks(pi, ZERO, ZERO))
        B.append(blocks(half, zi, add(q, half, -1)))
        A.append(add(P[-1], B[-1]))
        stationarity = add(stationarity, mul(pi, zi))
        for w in z:
            interaction += 2*inner(mul(pi, w), add(scale(t, w), mul(w, q), -1))

    check(sqrt(sq(stationarity)), 0)
    for i, x in enumerate(A):
        check(sum(x[j][j] for j in range(4)), 0)
        for j, y in enumerate(A):
            product = mul(x, y)
            check(sum(product[k][k] for k in range(4)), int(i == j))
    for w in z:
        coeff = sum(inner(mul(h, w), w)**2 +
                    sum(inner(mul(h, w), mul(w, k))**2 for k in H) for h in H)
        check(coeff, .75*sq(w)**2)

    b0 = sum(v*sq(w) for v, w in zip(a, z))
    y = sum(v*dot(u, u) for v, u in zip(a, coords))
    r, e, f = sq(coords[:3]), sum(map(sq, z[:3])), dot(coords[3], coords[3])
    c = sum(map(sq, z))
    total = energy(A)
    check(energy(P), 6-4*sum(d)+sum(d)**2-dot(d, d))
    check(total, energy(P)+energy(B)+sum(a)*c/2-2*b0+interaction)
    assert interaction <= sqrt(3*y)*c + TOL
    F4 = sum(bracket_sq(w, B[3]) for w in B[:3])
    assert F4 <= r/2+max(d)+2*e+2*sum(d)*f+7*sqrt(r*e*f) + TOL
    assert total <= 6+sqrt(3) + TOL
    return A, total


def random_frame():
    weights = [rng.expovariate(1) for _ in H]
    size = rng.uniform(.001, .88)
    d = [size*w/sum(weights) for w in weights]
    p = [scale(sqrt(1-v), h) for v, h in zip(d, H)]
    z = [[[complex(rng.gauss(0, 1), rng.gauss(0, 1)) for _ in range(2)]
          for _ in range(2)] for _ in range(4)]
    # Solve (3) using p_3^2 = (1-d_3)I/2. Keep the normalized Gram
    # trace below one so diag(d) - Gram(Z_1,Z_2,Z_3) is positive definite.
    rhs = add(mul(p[0], z[0]), mul(p[1], z[1]))
    z[2] = scale(-2/(1-d[2]), mul(p[2], rhs))
    trace = sum(sq(w)/v for w, v in zip(z, d))
    factor = rng.uniform(.03, .999)/sqrt(trace)
    z[:3] = [scale(factor, w) for w in z[:3]]

    # Cholesky completion of the residual Gram matrix. For the last row,
    # scale Z_4 and the three solved coordinates together to leave room
    # for the final coordinate and preserve the three inner products.
    coords = [[0.0]*4 for _ in range(4)]
    for i, norm_sq in enumerate(d + [1.0]):
        row = coords[i]
        for j in range(i):
            row[j] = (-inner(z[i], z[j])-dot(row, coords[j]))/coords[j][j]
        if i == 3:
            factor = rng.uniform(.01, .9999)/sqrt(sq(z[i])+dot(row, row))
            z[i] = scale(factor, z[i])
            row[:i] = [factor*v for v in row[:i]]
        row[i] = sqrt(norm_sq-sq(z[i])-dot(row, row))

    # Mix the t and q coordinates by a common random orthogonal matrix.
    for j, k in combinations(range(4), 2):
        angle = rng.random()*tau
        c, s = cos(angle), sin(angle)
        for row in coords:
            x, y = row[j], row[k]
            row[j], row[k] = c*x-s*y, s*x+c*y
    check_frame(d, z, coords)


if __name__ == "__main__":
    for _ in range(500):
        random_frame()
    optimum = (2-sqrt(3))/4
    for d in [0., .01, optimum, .09, .42, .88]:
        z = [ZERO, ZERO, ZERO, [[1, 0], [0, 0]]]
        coords = [[0.]*4 for _ in range(4)]
        coords[2] = [sqrt(2*d/3), 0, 0, -sqrt(d/3)]
        A, total = check_frame([0., 0., d], z, coords)
        check(total, 7.5-3*d+sqrt(3*d*(1-d)))
        if d == optimum:
            for i, entry in enumerate([1+sqrt(3), -2, 1-sqrt(3), 0]):
                for j in range(4):
                    check(A[2][i][j], entry/sqrt(12) if i == j else 0)
            check(total, 6+sqrt(3))
    print("500 frames satisfying (3) and 6 boundary or equality examples passed.")

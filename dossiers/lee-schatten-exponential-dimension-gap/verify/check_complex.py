"""Check (1), (2), (7)-(9), (15) and (18) using only the standard library."""

import cmath
import math
from random import Random


rng = Random(9127)
indices = range(3)


def dot(a, b):
    return sum(x.conjugate() * y for x, y in zip(a, b))


def norm(v):
    return math.sqrt(dot(v, v).real)


def unit(v):
    scale = norm(v)
    return [x / scale for x in v]


def random_unit():
    return unit([complex(rng.gauss(0, 1), rng.gauss(0, 1)) for _ in indices])


def orthogonal_to(*basis):
    v = random_unit()
    for u in basis:
        coeff = dot(u, v)
        v = [x - coeff * y for x, y in zip(v, u)]
    return unit(v)


def mv(matrix, v):
    return [sum(a * b for a, b in zip(row, v)) for row in matrix]


def close(a, b):
    assert abs(a - b) <= 1e-10 + 1e-9 * abs(b), (a, b)


def trace_power(matrix, p):
    """Jacobi diagonalization of a positive Hermitian 3 by 3 matrix."""
    a = [row[:] for row in matrix]
    for _ in range(40):
        i, j = max(((0, 1), (0, 2), (1, 2)), key=lambda ij: abs(a[ij[0]][ij[1]]))
        off = abs(a[i][j])
        if off < 1e-15:
            values = [a[k][k].real for k in indices]
            assert min(values) >= -1e-12
            close(sum(values), sum(matrix[k][k] for k in indices))
            close(sum(x*x for x in values), sum(norm(row)**2 for row in matrix))
            return sum(max(0, x)**p for x in values)
        # Rephase basis vector i to make the pivot real, then rotate.
        phase = a[i][j] / off
        tau = (a[j][j] - a[i][i]).real / (2 * off)
        t = math.copysign(1, tau) / (abs(tau) + math.hypot(1, tau))
        c = 1 / math.hypot(1, t)
        s = t * c
        k = 3 - i - j
        x, y = phase * a[k][i], a[k][j]
        a[k][i], a[k][j] = c*x - s*y, s*x + c*y
        a[i][k], a[j][k] = a[k][i].conjugate(), a[k][j].conjugate()
        a[i][i] -= t * off
        a[j][j] += t * off
        a[i][j] = a[j][i] = 0
    raise ArithmeticError("Jacobi iteration did not converge")


def svd(N, rank_one):
    """Diagonalize the Gram matrix on the first two input coordinates."""
    col1, col2, _ = zip(*N)
    a, b, d = dot(col1, col1).real, dot(col1, col2), dot(col2, col2).real
    high = (a + d + math.hypot(a - d, 2 * abs(b))) / 2
    # Use the longer of two proportional eigenvectors.
    r1 = unit([high - d, b.conjugate(), 0] if a >= d else [b, high - a, 0])
    r2 = [-r1[1].conjugate(), r1[0].conjugate(), 0]
    first, second = mv(N, r1), mv(N, r2)
    S, y = norm(first), norm(second)
    l1 = unit(first)
    if rank_one:
        close(y, 0)
        y, l2 = 0.0, orthogonal_to(l1)
    else:
        l2 = unit(second)
    close(dot(l1, l2), 0)
    close(S*S, high)
    assert S >= y
    return S, y, r1, r2, (l1, l2, orthogonal_to(l1, l2))


def check(i):
    p = (1.6, 1.9, 1.98, 1.999)[i % 4]
    q = p / (2 - p)
    x = rng.uniform(1.1, 3.5)
    angle = rng.uniform(0.1, 1.4)
    c, s = math.cos(angle), math.sin(angle)
    v, d = [math.sqrt(x)*c, s, 0], [-math.sqrt(x)*s, c, 0]
    a, b = dot(v, v), dot(d, d)
    v, d = unit(v), unit(d)
    H = [[a*v[j]*v[k] + b*d[j]*d[k] for k in indices] for j in indices]
    for j in indices:
        for k in indices:
            close(H[j][k], (x, 1, 0)[j] if j == k else 0)

    u = random_unit()
    z = orthogonal_to(u)
    rank_one = i % 11 == 0
    up = u if rank_one else random_unit()
    N = [[a*u[j]*v[k] + b*up[j]*d[k] for k in indices] for j in indices]
    S, y, r1, r2, L = svd(N, rank_one)
    inv_v = [v[0]/x, v[1], 0]
    for inp, out in [(inv_v, u), ([d[0]/x, d[1], 0], up)]:
        for actual, expected in zip(mv(N, inp), out):
            close(actual, expected)
    close(sum(abs(row[0])**2/x + abs(row[1])**2 for row in N), x + 1)
    close(x + 1 - S*S/x - y*y, (1 - 1/x)*(S*S - y*y)*abs(r1[1])**2)

    delta = (0, rng.random(), 1)[i % 3]
    h = 0 if i % 7 == 0 else rng.random() * 0.5
    w0 = [-v[1], v[0], 0]
    w = [delta*w0[0], delta*w0[1], math.sqrt(1-delta**2)*cmath.exp(6j*rng.random())]
    G = [[H[j][k] + h*w[j]*w[k].conjugate() for k in indices] for j in indices]
    den = trace_power(G, p)
    W = x**(p-1)*w0[0]**2 + w0[1]**2
    assert den + 1e-10 >= x**p + 1 + p*h*delta**2*W + h**p*(1-delta**2)**p
    M = [[N[j][k] + h*z[j]*w[k].conjugate() for k in indices] for j in indices]
    num = trace_power([[dot(brow, arow) for brow in M] for arow in M], p/2)
    rows = sum(norm([dot(left, col) for col in zip(*M)])**p for left in L)
    assert num <= rows + 1e-10
    beta = [dot(left, z) for left in L]
    rho = dot(r2, inv_v) / dot(r1, inv_v)
    close(beta[0].conjugate(), -y/S * beta[1].conjugate() * rho)
    T = (S**(p-1)*beta[0].conjugate()*dot(r1, w)
         + y**(p-1)*beta[1].conjugate()*dot(r2, w)).real
    T2 = delta * (beta[1].conjugate() * (y**(p-1)*dot(r2, w0)
                  - y*S**(p-2)*rho*dot(r1, w0))).real
    close(T, T2)
    if y > 0:
        coeff = S**(p-2)*abs(beta[0])**2 + y**(p-2)*abs(beta[1])**2
        bound = S**p + y**p + p*h*T + p/2*h*h*coeff + (h*abs(beta[2]))**p
        assert rows <= bound + 1e-10

    # Expand Y^p g_p(y/Y) and keep log Y even when Y underflows.
    logY = 0.5 * (math.log1p(x) - q*math.log(x) - math.log1p(x**(-q)))
    Y = math.exp(logY)
    loss = (x*(x+1-Y*Y))**(p/2) + Y**p - (x*(x+1-y*y))**(p/2) - y**p
    assert loss + 1e-10 >= (1-p/2)*Y**p + p/2*math.exp((p-2)*logY)*y*y - y**p


if __name__ == "__main__":
    for i in range(2000):
        check(i)
    print("Passed 2000 complex test cases including y=0, h=0 and delta=0,1.")

"""Run with plain Python 3. These finite checks supplement the proof in PROOF_NOTE.md."""
from cmath import exp
from fractions import Fraction
from math import cos, factorial, fsum, pi, sin, sqrt


def initial_q(n):
    a = [1., cos(pi / (n + 1))]
    for j in range(1, n - 1):
        a.append(((2*j + 1)*a[1]*a[j] - j*a[j - 1]) / (j + 1))
    return a


def check_constants():
    # Upper bound pi by 22/7 in the estimates in Lemma 1.
    pi_upper = Fraction(22, 7)
    r = Fraction(247, 100)
    assert pi_upper**2/4 < r
    H = sum((-r)**k / factorial(k)**2 for k in range(6))
    assert H == Fraction(-43938605023507, 144000000000000)
    assert H > Fraction(-306, 1000)
    error = 1/(1-pi_upper**2/392)-1
    assert error < Fraction(27, 1000)
    assert H-error > Fraction(-1, 3)


def dot(a, b):
    return fsum(x*y for x, y in zip(a, b))


def distance(a, b):
    assert len(a) == len(b)
    return max(abs(x-y) for x, y in zip(a, b))


# Polynomials use ascending order, with zeros retained at the declared degree.
def multiply(a, b):
    out = [0.] * (len(a)+len(b)-1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            out[i+j] += x*y
    return out


def series(a, b, length):
    """First length coefficients of a/b at zero."""
    out = []
    for j in range(length):
        k = min(j, len(b)-1)
        num = a[j] if j < len(a) else 0.
        out.append((num-dot(b[1:k+1], out[j-k:][::-1]))/b[0])
    return out


def divide(a, p):
    assert p[-1] == 1
    rem = a[:]
    q = [0.] * (len(a)-len(p)+1)
    for j in reversed(range(len(q))):
        q[j] = rem.pop()
        for k, x in enumerate(p[:-1]):
            rem[j+k] -= q[j]*x
    return q, rem


def solve(n, t):
    """Iterate the three equations near t=0 and check all residuals."""
    q = R = initial_q(n)
    angle = pi/(n+1)
    for _ in range(30):
        # (8) determines p below degree n, then R from the high terms.
        u = series([-t*x for x in reversed(q)], R, n)
        p = u + [1.]
        high = multiply(u, R)[n:] + [0.]
        R = [x-y for x, y in zip(q, high)]

        # Newton iteration on the real circle equation in Lemma 2.
        W = [x+y for x, y in zip(p[::-1]+[0.], [0.]+p)]
        freq = [j-(n+1)/2 for j in range(n+2)]
        for _ in range(4):
            value = fsum(x*cos(k*angle) for x, k in zip(W, freq))
            deriv = -fsum(k*x*sin(k*angle) for x, k in zip(W, freq))
            angle -= value/deriv
        lam = cos(angle)
        X, tail = divide(W, [1., -2*lam, 1.])

        # (10) has derivative 2Q modulo z^n at zero. Update R along with q.
        _, rem = divide(multiply(R, q), p)
        rhs = [-t*x for x in reversed(q)] + q
        if max(distance(multiply(p, R), rhs), max(map(abs, tail)),
               distance(rem, X)) < 2e-13:
            return p, R, q, X, lam
        correction = series([(x-y)/2 for x, y in zip(X, rem)], q, n)
        q = [x+y for x, y in zip(q, correction)]
        R = [x+y for x, y in zip(R, correction)]
    raise AssertionError(("polynomial iteration failed", n, t))


def check_outer(coeff):
    # Schur recursion for the reversal of a real zero-free polynomial.
    while len(coeff) > 1:
        ratio = coeff[-1]/coeff[0]
        assert abs(ratio) < 1-1e-10
        coeff = [x-ratio*y for x, y in zip(coeff[:-1], coeff[:0:-1])]


def positive(matrix, width):
    """Check positive pivots by Hermitian elimination within the given band."""
    a = [row[:] for row in matrix]
    for k in range(len(a)):
        pivot = a[k][k]
        assert abs(pivot.imag) < 1e-9 and pivot.real > 0, (k, pivot)
        end = min(k+width+1, len(a))
        for i in range(k+1, end):
            factor = a[i][k]/pivot.real
            for j in range(k+1, end):
                a[i][j] -= factor*a[k][j]


def check_certificate(n, t, R, lam, y):
    # M is banded. For C=R(B)^*(2*lambda-B-S)R(B), shift both
    # indices down by one to remove the terms involving row 0 of R(B).
    m = len(y)
    r = R + [0.]*(m+1-n)  # r[-1] is also zero
    M = [[0.]*m for _ in range(m)]
    for i in range(m):
        for j in range(max(0, i-n), i+1):
            entry = 2*lam*r[i]*r[j] - r[i-1]*r[j] - r[i]*r[j-1]
            if j:
                entry += M[i-1][j-1]
            M[i][j] = M[j][i] = entry
    for i in range(m):
        M[i][i] += (1/t if i >= n else 0.)-t
    assert max(abs(dot(row, y)) for row in M) < 1e-8
    # Lower bound the first and second eigenvalues by shifts and interlacing.
    for i in range(m):
        M[i][i] += 1e-8
    positive(M, n)
    M.pop(n-1)
    for i, row in enumerate(M):
        row.pop(n-1)
        row[i] -= 1e-8 + 1e-7
    positive(M, n)


def check(n, t):
    p, R, q, X, lam = solve(n, t)
    D = p[::-1]
    for coeff in (D, R, q):
        check_outer(coeff)
    m = 10*n + 12
    y, h, x = [series(a, D, m) for a in (q[::-1], q, X)]
    assert distance(y[n:], [t*v for v in h[:-n]]) < 1e-10
    assert distance(x, [dot(R, y[j:j+n]) for j in range(m)]) < 1e-10
    power = sqrt(dot(y[n:], y[n:])/dot(y, y))
    assert abs(power-t) < 1e-10
    check_certificate(n, t, R, lam, y)

    # Work in the nonorthogonal basis z^j/D using its Gram matrix G.
    c = series([1.], D, m)
    basis = [[0.]*j + c[:m-j] for j in range(n)]
    shifted = [v[1:]+[0.] for v in basis]
    assert all(
        distance(v, w) < 1e-11 for v, w in zip(shifted[1:], basis[:-1]))
    assert distance(shifted[0], [-dot(D[1:], row) for row in zip(*basis)]) < 1e-11
    indices = range(n)
    G = [[dot(u, v) for v in basis] for u in basis]
    positive(G, n)
    H = [[dot(u, v) for v in shifted] for u in basis]
    for i in indices:
        for j in indices:
            defect = G[i][j]-dot(shifted[i], shifted[j])
            assert abs(defect-int(i == j == 0)) < 1e-10
    positive([[(t+1e-10)**2*G[i][j]-dot(basis[i][n:], basis[j][n:])
               for j in indices] for i in indices], n)
    for k in range(25):
        phase = exp(1j*pi*k/24)
        positive([[2*(lam+1e-10)*G[i][j]-phase*H[i][j]-phase.conjugate()*H[j][i]
                   for j in indices] for i in indices], n)
    residual = [2*lam*v-u-w for v, u, w in zip(x, [0.]+x, x[1:]+[0.])]
    assert max(abs(dot(v, residual)) for v in basis) < 1e-10
    positive([[dot(x[i:], x[j:]) for j in indices] for i in indices], n)

    a = initial_q(n)
    slope = 2*sin(pi/(n+1))**2*dot(a, a)/(n+1)
    step = 1e-5
    estimate = (solve(n, step)[-1]-solve(n, -step)[-1])/(2*step)
    assert abs(estimate-slope) < 1e-8
    if n == 2:
        assert abs(slope-5/8) < 1e-14
        assert abs(lam-(sqrt(1+t)-1/(1+sqrt(1+t)))) < 1e-12
    print(f"{n:3} {t:.1e} {lam:.12f} {power:.10f} {slope:.9f}")


if __name__ == "__main__":
    check_constants()
    for n in range(2, 513):
        a = initial_q(n)
        b = [x-y for x, y in zip(a, a[1:])]
        assert min(b) > 0 and all(x+z < 2*y for x, y, z in zip(b, b[1:], b[2:]))
        assert a[-1] > -1/3 and dot(range(1, 2*n, 2), a) > 0
        if n >= 6:
            assert max(b) / sin(pi/n) < 2/3
    print("Coefficient checks passed for 2 <= n <= 512")
    print("  n    t      lambda          ||A^n||     slope")
    for n in (2, 3, 4, 5, 6, 7, 10, 16, 24, 32):
        check(n, 0.001)

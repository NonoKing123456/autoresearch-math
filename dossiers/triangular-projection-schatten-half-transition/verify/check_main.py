"""Numerical checks of PROOF_NOTE.md using only the Python 3 standard library."""
from math import exp, fsum, pi, sin, sqrt
from random import Random


def spectral_data(n, p):
    N = 2*n + 1
    theta = [pi*(2*k+1)/N for k in range(n)]
    f = [(2*sin(t/2))**(-p) for t in theta]
    mu = fsum(f)/n
    h = [4/N * fsum(v*sin(i*t)**2 for v, t in zip(f, theta)) - mu
         for i in range(1, n+1)]
    variance = fsum((v-mu)**2 for v in f)/N
    assert abs(fsum(v*v for v in h) - variance) < 2e-11
    return f, h


def quadrature(p):
    # Formula (4) with t = exp(v) and c_q = sin(pi*q)/pi.
    q = p/2
    for j in range(-320, 140):
        v = j/2
        yield exp(v), 0.5*sin(pi*q)/pi * exp(q*v)


def factor(diag, off, t):
    """LDL^T factors of I+tH for symmetric tridiagonal H."""
    pivots = [1+t*diag[0]]
    lower = []
    for i, a in enumerate(off):
        entry = t*a
        lower.append(entry/pivots[-1])
        pivots.append(1+t*diag[i+1] - entry*lower[-1])
    assert min(pivots) > 0
    return pivots, lower


def power_diagonal(diag, off, p):
    """Diagonal of H^(-p/2) by integrating (I+tH)^(-1)."""
    n = len(diag)
    result = [0.0]*n
    for t, weight in quadrature(p):
        pivots, lower = factor(diag, off, t)
        # Back substitution for the diagonal of L^(-T) D^(-1) L^(-1).
        d = 1/pivots[-1]
        result[-1] += weight*d
        for i in range(n-2, -1, -1):
            d = 1/pivots[i] + lower[i]*lower[i]*d
            result[i] += weight*d
    return result


def least_singular(diag, off):
    # H = (WW*)^(-1). Bisect at the threshold for zI-H to have
    # positive LDL^T pivots, starting with the maximum absolute row sum.
    lo = 0.0
    hi = max(v + abs(a) + abs(b)
             for v, a, b in zip(diag, [0.0]+off, off+[0.0]))
    for _ in range(55):
        z = (lo+hi)/2
        pivot = z-diag[0]
        for i, a in enumerate(off):
            if pivot <= 0:
                break
            pivot = z-diag[i+1]-a*a/pivot
        if pivot > 0:
            hi = z
        else:
            lo = z
    return 1/sqrt(hi)


def evaluate(x, y, p):
    # W^{-1} has diagonal b and subdiagonal c. Form both inverse Gram
    # matrices independently so the reversal check is nontrivial.
    b = [1/sqrt(a*d) for a, d in zip(x, y)]
    c = [-1/sqrt(a*d) for a, d in zip(x, y[1:])]
    ld = [v*v+w*w for v, w in zip(b, c+[0.0])]
    le = [v*w for v, w in zip(b[1:], c)]
    rd = [v*v+w*w for v, w in zip(b, [0.0]+c)]
    re = [v*w for v, w in zip(b, c)]
    left = power_diagonal(ld, le, p)
    right = power_diagonal(rd, re, p)
    assert abs(fsum(left)-fsum(right)) < 1e-8
    return fsum(left), left, right, least_singular(ld, le)


def target_trace(x, y, p):
    # Drop zero rows. Columns between successive retained rows are
    # proportional on the remaining rows, so their weights add in WW*.
    rows, cols = [], []
    mass = 0.0
    for a, b in zip(x, y):
        mass += b
        if a > 0:
            rows.append(a)
            cols.append(mass)
            mass = 0.0
    return evaluate(rows, cols, p)[0] if rows else 0.0


def penalty(z, p):
    return 1 + p*(z-1) - z**p


def check_global_bound(rng, n, p):
    a = [exp(rng.gauss(0, 0.6)) for _ in range(n)]
    b = [exp(rng.gauss(0, 0.6)) for _ in range(n)]
    base, left, right, sigma = evaluate(a, b, p)

    def term(z, value):
        return p*value*(z-1) - sigma**p*penalty(z, p)

    for _ in range(10):
        x = [rng.expovariate(1) if i % 3 else 0.0 for i in range(n)]
        y = [rng.expovariate(1) for _ in range(n)]
        y[-1] += n
        rhs = base + fsum(term(v/u, l) for v, u, l in zip(x, a, left))/2
        rhs += fsum(term(v/u, r) for v, u, r in zip(y, b, right))/2
        assert target_trace(x, y, p) <= rhs + 1e-8


def check_kernel(rng, n, p):
    diag = [2.0]*(n-1) + [1.0]
    off = [-1.0]*(n-1)
    K = [[0.0]*n for _ in range(n)]
    for t, weight in quadrature(p):
        pivots, lower = factor(diag, off, t)
        for i, row in enumerate(K):
            # Solve (I+tD*D)r = e_i and integrate (16).
            r = [0.0]*n
            r[i] = 1.0
            for j in range(i, n-1):
                r[j+1] = -lower[j]*r[j]
            r[-1] /= pivots[-1]
            for j in range(n-2, -1, -1):
                r[j] = r[j]/pivots[j] - lower[j]*r[j+1]
            assert max(r) <= min(1.0, t**(-0.5)) + 1e-12
            prev = 0.0
            for j, v in enumerate(r):
                row[j] += weight*(v*v + t*(v-prev)**2)
                prev = v
    f, h = spectral_data(n, p)
    mu = fsum(f)/n
    u = [rng.uniform(-1, 1) for _ in range(n)]

    def gradient(s):
        x = [1+s*v for v in u]
        left = evaluate(x, [1-s*v for v in u], p)[1]
        return [v/a for v, a in zip(left, x)]

    step = 1e-5
    plus, minus = gradient(step), gradient(-step)
    for i, row in enumerate(K):
        assert abs(fsum(row)-mu-h[i]) < 1e-10
        derivative = (plus[i]-minus[i])/(2*step)
        assert abs(derivative + fsum(v*w for v, w in zip(row, u))) < 2e-8


def compare(n, p):
    f, h = spectral_data(n, p)
    mu = fsum(f)/n
    u = [max(-0.10, min(0.10, (v-w)/(2*mu))) for v, w in zip(h, reversed(h))]
    a = [1+v for v in u]
    val, left, right, sigma = evaluate(a, [1-v for v in u], p)
    assert max(abs(l-r) for l, r in zip(left, reversed(right))) < 1e-10
    lower = val - fsum(f)
    c = sigma**p
    upper = lower
    for l, x in zip(left, a):
        e = l - mu*x
        assert e < c
        z = (1-e/c)**(-1/(1-p))
        upper += p*e*(z-1) - c*penalty(z, p)
    prediction = p/(2*mu)*fsum(v*v for v in h)
    assert upper >= max(0, lower) - 1e-10
    print(f"{n:4} {p:.3f} {lower:11.7f} {prediction:11.7f} {upper:11.7f}")


if __name__ == "__main__":
    rng = Random(1284)
    for p in (0.45, 0.50, 0.55):
        for n in (1, 2, 3, 10, 25):
            check_global_bound(rng, n, p)
            check_kernel(rng, n, p)
    print("Penalty, kernel, derivative and variance checks passed.")
    print("   n     p       trial   quadratic       upper")
    for p in (0.45, 0.50, 0.55):
        for n in (8, 32, 128, 512):
            compare(n, p)

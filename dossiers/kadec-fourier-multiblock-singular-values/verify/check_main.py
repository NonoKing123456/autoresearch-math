"""Run with Python 3.8+ and the standard library. Numerical checks only.

Small cases compare the exact inverse, compression and original Fourier
matrix. If NumPy and SciPy are installed, also run dense SVD checks and
estimate slopes for two singular clusters via FFT products.
"""
from importlib.util import find_spec
from math import ceil, cos, fsum, hypot, log, pi, prod, sin, sqrt
import os

have_fft = find_spec("numpy") is not None and find_spec("scipy") is not None
if have_fft:
    for key in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
        os.environ[key] = "1"

    import numpy as np
    from numpy.testing import assert_allclose
    from scipy.fft import rfft, irfft, next_fast_len
    from scipy.optimize import brentq
    from scipy.sparse.linalg import LinearOperator, eigsh


def eigenvalues(a):
    """Cyclic Jacobi sweeps for a small real symmetric matrix, in place."""
    m = len(a)
    for _ in range(50):
        changed = False
        for i in range(m):
            for j in range(i):
                b = a[i][j]
                if abs(b) < 1e-15:
                    continue
                changed = True
                z = (a[j][j] - a[i][i]) / (2 * b)
                t = (1 if z >= 0 else -1) / (abs(z) + hypot(1, z))
                c = 1 / hypot(1, t)
                s = t * c
                a[i][i] -= t * b
                a[j][j] += t * b
                a[i][j] = a[j][i] = 0.0
                for k in range(m):
                    if k != i and k != j:
                        x, y = a[k][i], a[k][j]
                        a[k][i] = a[i][k] = c * x - s * y
                        a[k][j] = a[j][k] = s * x + c * y
        if not changed:
            return sorted(a[i][i] for i in range(m))
    raise ArithmeticError("Jacobi iteration did not converge")


def small_checks(intervals):
    for n in (15, 31):
        selected = [j for a, b in intervals for j in range(ceil(n*a), ceil(n*b))]
        mask = {j % n for j in selected}
        assert len(mask) == len(selected)
        for tau in (-0.6, 0., 0.6):
            h = 0.5 + tau / log(n)

            def weight(i, sign):
                return n * sin(pi*h/n) / sin(pi*h) * prod(
                    sin(pi*(i-k+sign*h)/n) / sin(pi*(i-k)/n)
                    for k in selected if k != i)

            p = [weight(i, 1) for i in selected]
            q = [weight(i, -1) for i in selected]
            c = [[sin(pi*h) / (n*sin(pi*(i-j+h)/n)) for j in selected]
                 for i in selected]
            for j, col in enumerate(zip(*c)):
                row = [q[j] * x * y for x, y in zip(col, p)]
                for i, other in enumerate(zip(*c)):
                    value = fsum(x*y for x, y in zip(row, other))
                    assert abs(value - (i == j)) < 2e-12, (n, tau, j, i, value)

            # Center the frequencies by a row phase. The imaginary parts
            # of the Fourier Gram entries cancel in opposite pairs.
            nodes = [i + (h/2 if i in mask else -h/2) for i in range(n)]
            modes = range(-(n//2), n//2 + 1)
            gram = [[fsum(cos(2*pi*(x-y)*k/n) for k in modes) / n
                     for y in nodes] for x in nodes]
            cc = [[fsum(x*y for x, y in zip(u, v)) for v in c] for u in c]
            actual = eigenvalues(gram)[:len(selected)]
            # Square (1) twice to avoid cancellation at sigma(C) = 1.
            for f2, c2 in zip(actual, eigenvalues(cc)):
                assert 0 < f2 <= 1 + 1e-12, (n, tau, f2)
                assert abs(f2*(2-f2) - c2) < 2e-12, (n, tau, f2, c2)


def sine(t):
    return np.sin(pi * t)


def grid(n, intervals):
    # Intervals use increasing lifts, including for blocks crossing zero.
    blocks = np.ceil(n * np.asarray(intervals)).astype(int)
    j = np.concatenate([np.arange(a, b) for a, b in blocks])
    assert len(np.unique(j % n)) == len(j)
    return blocks, j


def coupling(intervals):
    a, b = np.array(intervals).T
    denom = sine(b[None, :] - a[:, None])
    aa = np.abs(sine(a[:, None] - a))
    bb = np.abs(sine(b[:, None] - b))
    np.fill_diagonal(aa, 1)
    np.fill_diagonal(bb, 1)
    lam = np.prod(abs(denom), axis=1) / aa.prod(axis=1)
    mu = np.prod(abs(denom), axis=0) / bb.prod(axis=1)
    return np.sqrt(lam[:, None] * mu) / denom


def inverse_operator(n, intervals, tau):
    blocks, j = grid(n, intervals)
    h = 0.5 + tau / np.log(n)
    assert 0 < h < 1

    def weights(sign):
        # Log products in Lemma 1, summed by circular prefix sums.
        m = np.arange(1, n)
        g = np.r_[0., np.log(sine((m + sign * h) / n) / sine(m / n))]
        prefix = np.r_[0., np.cumsum(np.tile(g, 2))]
        logprod = np.zeros(len(j))
        for a, b in blocks:
            start = (j - b + 1) % n
            logprod += prefix[start + b - a] - prefix[start]
        return n * sine(h / n) / sine(h) * np.exp(logprod)

    p, q = weights(1), weights(-1)
    offsets = j - j[0]
    size = int(offsets[-1]) + 1
    length = next_fast_len(2 * size, real=True)
    lags = np.arange(1 - size, size)
    column = np.zeros(length)
    column[lags] = sine(h) / (n * sine((h - lags) / n))
    symbol = rfft(column)

    def apply(x, left, right, multiplier):
        v = np.zeros(length)
        v[offsets] = x.reshape(-1) * right
        return left * irfft(rfft(v) * multiplier, n=length)[offsets]

    return LinearOperator(
        (len(j), len(j)), dtype=float,
        matvec=lambda x: apply(x, q, p, symbol),
        rmatvec=lambda x: apply(x, p, q, symbol.conj()),
    )


def dense_checks(intervals):
    o = coupling(intervals)
    assert_allclose(o.T @ o, np.eye(len(o)), atol=2e-13)
    for n in (45, 99):
        _, j = grid(n, intervals)
        mask = np.zeros(n, bool)
        mask[j % n] = True
        for tau in (-0.9, 0., 0.9):
            h = 0.5 + tau / np.log(n)
            c = sine(h) / (n * sine((j[:, None] - j + h) / n))
            op = inverse_operator(n, intervals, tau)
            inv = op @ np.eye(len(j))
            assert_allclose(inv @ c, np.eye(len(j)), atol=3e-12)
            assert_allclose(op.T @ np.eye(len(j)), inv.T, atol=3e-12)
            t = np.arange(n) + np.where(mask, h / 2, -h / 2)
            f = np.exp(2j * pi * np.outer(t, np.arange(n)) / n) / np.sqrt(n)
            actual = np.linalg.svd(f, compute_uv=False)[::-1][:len(j)]
            s = np.linalg.svd(c, compute_uv=False)[::-1]
            predicted = s / np.sqrt(1 + np.sqrt(np.maximum(0, 1 - s**2)))
            # The inner square root near s=1 amplifies roundoff.
            assert_allclose(actual, predicted, rtol=0, atol=5e-8)
            assert_allclose(actual[s < .99], predicted[s < .99], atol=2e-12, rtol=0)


def target(tau, k):
    # Robin problem (12) on an interval of length two.
    if k == 1 and tau > .5:
        w = brentq(lambda z: z / np.tanh(2 * z) - tau, 1e-10, tau + 1)
        return 1 / (pi * np.sqrt(tau**2 - w**2))
    if k == 1 and tau == .5:
        return 2 / pi
    w = brentq(lambda z: z / np.tan(2 * z) - tau,
               (k - 1) * pi / 2 + 1e-10, k * pi / 2 - 1e-10)
    return 1 / (pi * np.sqrt(tau**2 + w**2))


def leading(n, intervals, tau):
    op = inverse_operator(n, intervals, tau)
    gram = op.T @ op
    values = eigsh(gram, k=2 * len(intervals), which="LA", tol=1e-11,
                   v0=np.random.default_rng(42).normal(size=op.shape[1]),
                   return_eigenvectors=False)
    return np.sqrt(np.sort(values)[::-1])


def extended_checks(geometries, pair):
    for geometry in geometries:
        dense_checks(geometry)
    print("Coupling, inverse, transpose and Fourier checks passed.")
    sizes = [1023, 8191, 65535]
    print("Inverse singular value slopes against log n (finite differences)")
    for tau in (-.8, 0., .8):
        expected = np.repeat([target(tau, k) for k in (1, 2)], len(pair))
        print(f"tau={tau:+.1f}  limit for s(B)/log n  {expected}")
        samples = np.array([leading(n, pair, tau) for n in sizes])
        for i, slope in enumerate(np.diff(samples, axis=0) /
                                  np.diff(np.log(sizes))[:, None]):
            print(f"  {sizes[i]:5d} to {sizes[i+1]:5d}  {slope}")


if __name__ == "__main__":
    pair = [(0.04, 0.24), (0.49, 0.62)]
    geometries = ([(0., .20)], [(.76, 1.47)], pair,
                  [(-.12, .08), (.10, .45), (.65, .81)])
    for geometry in geometries:
        small_checks(geometry)
    print("Inverse and Fourier singular value checks passed for 24 small cases.")
    if have_fft:
        extended_checks(geometries, pair)
    else:
        print("Optional dense SVD and FFT experiments require NumPy and SciPy.")

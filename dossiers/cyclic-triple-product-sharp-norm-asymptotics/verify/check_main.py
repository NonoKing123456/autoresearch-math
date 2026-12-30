"""Standard-library checks, plus optional dense diagnostics with NumPy and SciPy."""
import cmath
from math import isclose, sqrt


omega = complex(-0.5, sqrt(3) / 2)
roots = (1, omega, omega.conjugate())
vertices = tuple(sign * z for sign in (-1, 1) for z in roots)


def multiply(a, b):
    cols = list(zip(*b))
    return [[sum(x * y for x, y in zip(row, col)) for col in cols] for row in a]


def scale(s, a):
    return [[s * x for x in row] for row in a]


def power(a, k):
    if k == 1:
        return a
    half = power(a, k // 2)
    square = multiply(half, half)
    return multiply(square, a) if k % 2 else square


def check_block_identity():
    # Start with three positive square roots. The trace of the sum of
    # their squares is 1 after normalization, so the triple is admissible.
    h = [[[2, 1j], [-1j, 1]], [[1, 1], [1, 1]], [[1, -1], [-1, 2]]]
    trace = sum(abs(x)**2 for m in h for row in m for x in row)
    h = [scale(1 / sqrt(trace), m) for m in h]
    a, b, c = [multiply(m, m) for m in h]
    word = scale(27, multiply(multiply(a, b), c))
    rows = [h[0][i] + h[1][i] + h[2][i] for i in range(2)]
    gram = multiply([[x.conjugate() for x in col] for col in zip(*rows)], rows)
    t = [[0j] * 6 for _ in range(6)]
    for z in roots:
        diag = [1, 1, z.conjugate(), z.conjugate(), z, z]
        for i in range(6):
            for j in range(6):
                t[i][j] += z * diag[i].conjugate() * gram[i][j] * diag[j]
    for k in (1, 2, 5):
        block = [row[4:] for row in power(t, 3 * k - 1)[:2]]
        actual = scale(3, multiply(multiply(h[0], block), h[2]))
        expected = power(word, k)
        for i in range(2):
            for j in range(2):
                assert abs(actual[i][j] - expected[i][j]) < 1e-12, (k, i, j)


def check_projection():
    for k in (1, 2, 8, 32, 128, 512, 2048):
        x = 1 / 3 - 1 / (12 * k)
        u = [sqrt(x), sqrt(1 - 2*x), sqrt(x)]
        p = [[(i == j) - u[i]*u[j] for j in range(3)] for i in range(3)]
        a, b, c = [[[v*w for w in col] for v in col] for col in zip(*p)]
        result = power(scale(27, multiply(multiply(a, b), c)), k)
        # Rank at most one makes the Frobenius and operator norms equal.
        value = sqrt(sum(abs(z)**2 for row in result for z in row))
        predicted = (1 - x) / x * (27 * x**2 * (1 - 2*x))**k
        assert isclose(value, predicted, rel_tol=2e-11), (k, value, predicted)
        correction = k * (value - 2)
        assert abs(correction - 3/8) < 0.3 / k, (k, correction)
    print(f"Projection k={k}, k*(norm-2)={correction:.8f}")


def random_matrix(rows, cols):
    return rng.normal(size=(rows, cols)) + 1j * rng.normal(size=(rows, cols))


def positive_root(a):
    v, u = np.linalg.eigh(a)
    assert min(v) >= -1e-10
    return (u * np.sqrt(v.clip(0))) @ u.conj().T


def block_test():
    for d in (1, 2, 5):
        x = random_matrix(d, 3 * d)
        x /= norm(x, 2)
        a, b, c = [z @ z.conj().T for z in np.hsplit(x, 3)]
        y = np.hstack([positive_root(h) for h in (a, b, c)])
        gram = y.conj().T @ y
        p = []
        for z in roots:
            u = np.diag(np.repeat([1, z.conjugate(), z], d))
            p.append(u.conj().T @ gram @ u)
        t = sum(z * h for z, h in zip(roots, p))
        s = positive_root(sum(p))
        for k in (1, 2, 5):
            block = (s @ matrix_power(t, 3 * k - 1) @ s)[:d, -d:]
            np.testing.assert_allclose(block, matrix_power(27 * a @ b @ c, k),
                                       atol=1e-11, rtol=1e-10)


def example(k):
    x = 1 / 3 - 1 / (12 * k)
    u = np.sqrt([x, 1 - 2 * x, x])
    gram = np.eye(3) - np.outer(u, u)
    a, b, c = [np.outer(col, col) for col in gram.T]
    val = norm(matrix_power(27 * a @ b @ c, k), 2)
    expected = (1 - x) / x * (27 * x**2 * (1 - 2 * x))**k
    np.testing.assert_allclose(val, expected, rtol=2e-11)
    p = []
    for z in roots:
        v = np.array([1, z, z.conjugate()]) * u
        p.append(np.eye(3) - np.outer(v, v.conj()))
    return p, val


def side_test():
    # Along a side at distance 1/n from a vertex the first correction
    # is of order 1/n. Omitting it would fail this scaled error check.
    for n in (50, 200, 800):
        for v in vertices:
            for neighbor in (-omega * v, -omega.conjugate() * v):
                z = (1 - 1/n) * v + neighbor/n
                approx = 0j
                for w in vertices:
                    b = 1 - w.conjugate() * z
                    approx += w**n * (1 - n*b**2/2) * cmath.exp(-n*b)
                assert n**2 * abs(z**n - approx) < 1, (n, v, neighbor)


def diagnostics(p, k):
    n = 3 * k - 1
    t = sum(z * h for z, h in zip(roots, p))
    s = positive_root(sum(p))
    full = matrix_power(t, n)
    left, sigma, right = svd(s @ full @ s)
    f, g = left[:, 0], right[0].conj()
    b = [np.eye(len(t)) - v.conjugate() * t for v in vertices]
    e = [expm(-n / 2 * h) for h in b]
    approx = sum(v**n * (np.eye(len(t)) - n / 2 * h @ h) @ a @ a
                 for v, h, a in zip(vertices, b, e))
    err = n**2 * norm(full - approx, 2)
    r = np.array([a.conj().T @ s @ f for a in e])
    w = np.array([v**n * a @ s @ g for v, a in zip(vertices, e)])
    u, w = r / norm(r), w / norm(w)
    x = np.array([a @ z for a, z in zip(e, u)])
    y = np.array([a.conj().T @ z for a, z in zip(e, w)])
    loss = (1 - norm(x)**2) + (1 - norm(y)**2)
    overlap = sum(abs(np.vdot(x[i], x[(i + 1) % 3])) for i in range(3))
    cancel = norm(x[:3].conj() @ x[:3].T + y[:3].conj() @ y[:3].T
                  - np.diag(np.sum(abs(x[:3])**2 + abs(y[:3])**2, axis=1)))
    return sigma[0], n * overlap, n * loss, n * cancel, err


def perturb(k, rank):
    # Independent rotations of three projections, with both signs of vertex.
    p = []
    for i in range(3):
        diag = np.ones(3 * rank)
        diag[i * rank:(i + 1) * rank] = 0
        diag = np.r_[diag, 1 - diag]
        z = random_matrix(len(diag), len(diag))
        q = expm((z - z.conj().T) * 0.04 / k)
        p.append((q * diag) @ q.conj().T)
    return p


def dense_checks():
    block_test()
    print("k    k*(example-2)    n*G       n*loss    n*cancel   n^2*error")
    for k in (1, 2, 8, 32, 128, 512, 2048):
        p, val = example(k)
        top, overlap, loss, cancel, err = diagnostics(p, k)
        np.testing.assert_allclose(top, val, rtol=2e-10)
        print(f"{k:4d}  {k*(val-2):12.8f}  {overlap:9.6f}  {loss:9.6f}"
              f"  {cancel:9.6f}  {err:9.6f}")
    assert abs(k * (val - 2) - 3/8) < 0.001
    assert abs(overlap - np.sqrt(3) / 4) < 0.001
    assert abs(loss - 9/8) < 0.002
    assert cancel < 0.002
    for k in (8, 64, 256):
        data = np.array([diagnostics(perturb(k, r), k)
                         for r in (1, 2, 3) for _ in range(12)])
        print(f"k={k}, maximum sampled k*(norm-2)={max(k*(data[:,0]-2)):.6f},"
              f" maximum scaled expansion error={max(data[:,-1]):.6f}")


if __name__ == "__main__":
    check_block_identity()
    side_test()
    check_projection()
    print("Standard-library block, side and projection checks passed.")
    try:
        import numpy as np
        from numpy.linalg import norm, matrix_power, svd
        from scipy.linalg import expm
    except ModuleNotFoundError as exc:
        if exc.name not in ("numpy", "scipy"):
            raise
        print(f"Optional dense diagnostics skipped ({exc.name} unavailable).")
    else:
        rng = np.random.default_rng(3257)
        dense_checks()

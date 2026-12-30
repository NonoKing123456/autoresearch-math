"""Exact checks for PROOF_NOTE.md with optional NumPy experiments.

Use the specified roots A and M for the product. Taking a sixth root of
M**6 numerically can lose small eigenvalues even at moderate scales.
"""
from fractions import Fraction
from importlib.util import find_spec

if find_spec("numpy") is not None:
    import numpy as np
else:
    np = None


def check_exact():
    """Verify the exponents and the real j=3 example without eigensolvers."""
    for j in (*range(1, 33), 100):
        k = Fraction(3**(j-1) - 1, 3**j - 1)
        alpha = [Fraction(3**j - 3**(j-i), 3**j - 1) for i in range(j+1)]
        assert alpha[0] == 0 and alpha[-1] == 1 and alpha[-2]/3 == k
        assert all(1 + a/3 - b == k for a, b in zip(alpha, alpha[1:]))
        assert Fraction(1, 3) - k == Fraction(2, 3*(3**j - 1))
        if j == 2:
            assert k/6 == Fraction(1, 24)
        if j == 3:
            assert k/6 - Fraction(1, 24) == Fraction(1, 104)

    def multiply(left, right):
        return [[sum(x*y for x, y in zip(row, col)) for col in zip(*right)]
                for row in left]

    def frobenius_sq(matrix):
        return sum(x*x for row in matrix for x in row)

    # N=t^13 makes every entry of A, M, Z^(1/6) and K rational.
    for t in map(Fraction, (1, Fraction(101, 100), 2, 10, 10**6)):
        N, h1, h2, scale = t**13, t**9, t**12, t**4
        W = [[1, 0, 0], [0, 1, 0], [1/h1, 1/h2, 1]]
        L = [[t**12, 0, 0], [0, t**16, 0], [0, 0, 1]]
        A = multiply(multiply(W, L), list(zip(*W)))
        V = [[1/h1, 1/h2, -1], [0, 1/h2, -1], [0, 0, -1]]
        M = [[Fraction(x, 3) for x in row] for row in multiply(zip(*V), V)]
        Zroot = [[N, 0, 0], [0, N, 0], [0, 0, 1]]
        K = [[-1/h1, 1, 0], [-1/h2, 0, 1], [1, 0, 0]]
        TK = multiply(multiply(Zroot, M), multiply(A, K))
        assert TK == [[-scale/3, 0, 0], [-2*t/3, -scale/3, 0],
                      [1, 2*t**3/3, scale/3]]
        # s3(T) >= |det(TK)| / (||TK||_F^2 ||K||_F).
        det = TK[0][0]*TK[1][1]*TK[2][2]
        assert det**2 >= (scale/729)**2 * frobenius_sq(TK)**2 * frobenius_sq(K)
    print("PASS: exact growth exponents and real 3 by 3 lower bound")


def power(a, p):
    vals, vecs = np.linalg.eigh(a)
    assert vals.min() >= -1e-10 * max(1.0, vals.max())
    return (vecs * np.maximum(0, vals)**p) @ vecs.conj().T


def check(j, N, small=False):
    m = j - 1
    d = 1 if small else j
    n = m + d
    k = (3**m - 1) / (3**j - 1)
    alpha = (1 - 3.0**(-np.arange(1, j))) / (1 - 3.0**(-j))
    h = N**alpha
    g = np.ones((1, 2)) if small else np.eye(j)[:, :-1] + np.eye(j)[:, 1:]
    W = np.eye(n)
    W[m:, :m] = g / h
    A = (W * np.r_[h**(4/3), np.ones(d)]) @ W.T
    if small:
        assert j == 3
        L = np.array([[1/h[0], 1/h[1], -1], [0, 1/h[1], -1], [0, 0, -1]])
        M = L.T @ L / 3
    else:
        U = np.vstack((-np.eye(j)[:-1, :] / h[:, None], np.eye(j)))
        M = U @ U.T
    Zroot = np.diag(np.r_[np.full(m, N), np.ones(d)])
    X = power(A, 1.5)
    Y = np.linalg.matrix_power(M, 6)
    S = X + Y + np.linalg.matrix_power(Zroot, 6)
    T = Zroot @ M @ A
    indices = [m] + list(range(m))
    inputs = np.linalg.inv(W.T)[:, indices]
    outputs = T @ inputs
    if small:
        expected = np.array([[-N/h[0], 0, 0],
                             [-2*N/h[1], -N*h[0]**(1/3)/h[1], 0],
                             [3, 2*h[0]**(1/3), h[1]**(1/3)]]) / 3
    else:
        expected = np.vstack((-N**k * np.eye(j)[:-1, :],
                              np.diag(np.r_[1, h**(1/3)])))
    np.testing.assert_allclose(outputs, expected, rtol=2e-10, atol=1e-9*N**k)
    assert np.linalg.norm(X[m:, m:], 2) <= 87.0001
    assert np.linalg.norm(M, 2) <= 2.00001
    sj = np.linalg.svd(T, compute_uv=False)[m]
    assert sj >= N**k / (730 if small else 3.00001)
    # At high N the bottom eigenvalues of S are lost in double precision.
    if N <= 32:
        eigs = np.linalg.eigvalsh(S)[::-1]
        assert 0.99999 <= eigs[m] <= 152.0001
        assert eigs[0] <= 92.0001 * N**6
        np.testing.assert_allclose(power(X, 2/3), A, rtol=1e-8, atol=1e-8)
    return sj


def check_gap():
    rng = np.random.default_rng(20261229)
    for n in (1, 2, 3, 5, 9):
        for rep in range(12):
            matrices = []
            for i in range(3):
                W = rng.normal(size=(n, n)) + 1j * rng.normal(size=(n, n))
                W[:, 0] *= 20
                if i == 1 and rep % 2:
                    W = W[:, :1]
                matrices.append(W @ W.conj().T)
            eig, basis = np.linalg.eigh(sum(matrices))
            basis = basis[:, ::-1]
            for j in range(1, n+1):
                X, Y, Z = [basis.conj().T @ A @ basis / eig[-j] for A in matrices]
                N = (eig[-1]/eig[-j])**(1/6)
                root = np.sqrt(np.maximum(np.linalg.eigvalsh(X), 0))
                cuts = 2*N**((1-3.0**(-np.arange(j+1)))/(1-3.0**(-j)))
                a, b = next((a, b) for a, b in zip(cuts, cuts[1:])
                            if not np.any((root > a) & (root < b)))
                A, M = power(X, 2/3), power(Y, 1/6)
                T = power(Z, 1/6) @ M @ A
                constraint = ((M + 4*np.eye(n)/b**2) @ A)[:j-1]
                kernel = np.linalg.svd(constraint, full_matrices=True)[2][j-1:].conj().T
                bound = 6*a**(1/3)*(1+2*N/b)
                assert np.linalg.norm(T @ kernel, 2) <= bound + 1e-8
                assert np.linalg.svd(T, compute_uv=False)[j-1] <= bound + 1e-8
    print("Complex gap checks passed")


def check_restricted():
    g = np.array([0.3, 0.4])
    B = np.diag([0.6, 0.7])
    ell = B @ [g[0], 0]
    H = np.array([[0.3, 0.05], [0.05, 0.2]])
    C = np.eye(2) - np.outer(g, g) - H - np.linalg.matrix_power(B, 6)
    a1 = np.linalg.norm(power(C, 1/6) @ (B @ g - ell))
    a2 = np.linalg.norm(power(H, 2/3) @ ell)
    r = (a2/a1)**0.75
    rho = 0.97
    N = 1e8
    h = r*N**0.75
    e = np.r_[1, g/h]
    e /= np.linalg.norm(e)
    E = np.linalg.qr(np.column_stack((e, np.eye(3)[:, 1:])))[0][:, 1:]
    M = np.block([[np.array([[ell@g/h**2]]), -ell[None, :]/h],
                  [-ell[:, None]/h, B]])
    Zroot = np.zeros((3, 3))
    Zroot[0, 0] = rho*N
    Zroot[1:, 1:] = power(C, 1/6)
    columns = np.column_stack((e*h**(4/3), E @ power(H, 2/3)))
    T = Zroot @ M @ columns
    ratio = np.linalg.svd(T, compute_uv=False)[1]/N**0.25
    np.testing.assert_allclose(ratio, rho*a1**0.75*a2**0.25, rtol=0.005)
    print("Restricted limit construction check passed")


def main():
    check_exact()
    if np is None:
        print("NumPy unavailable. Optional floating-point checks skipped.")
        return
    check_gap()
    check_restricted()
    for j in (2, 3, 4, 8, 16, 32):
        for N in (1, 1.01, 2, 8, 32, 1e3, 1e6):
            check(j, N)
    print("Uniform construction checks passed for j = 2, 3, 4, 8, 16, 32")
    print("Real 3 by 3, j=3. N, s3/N^(4/13), s3/N^(1/4)")
    for N in (1, 2, 8, 32, 1e3, 1e6, 1e9, 1e12):
        s = check(3, N, small=True)
        print(f"{N:9g} {s/N**(4/13):12.6g} {s/N**0.25:12.6g}")


if __name__ == "__main__":
    main()

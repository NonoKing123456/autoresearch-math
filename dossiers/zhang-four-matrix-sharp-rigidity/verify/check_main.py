"""Run with Python 3. NumPy enables additional random complex matrix tests."""

from math import sqrt

try:
    import numpy as np
except ModuleNotFoundError as error:
    if error.name != "numpy":
        raise
    np = None


rng = np.random.default_rng(20261229) if np is not None else None
h = 4 / 27
lo, hi = 0.75, 1.0
for _ in range(60):
    mid = (lo + hi) / 2
    if 4 * mid**3 - 3 * mid**2 < h:
        lo = mid
    else:
        hi = mid
a = (lo + hi) / 2
b, s = 1 - a, 2 * a - 1
k = 3 * a**2 - 2 * a
p, q = sqrt(a / 3), sqrt(b)
M = a**3 * b + h * a
c = M / 4
tol = 2e-12


def model_entries(t):
    """Construct the four matrices from the outer products in the note."""
    def outer(u, extra=0):
        return [[x*y/2 + (extra if i == j == 1 else 0)
                 for j, y in enumerate(u)] for i, x in enumerate(u)]

    return (outer((sqrt(t), 1/sqrt(3), 0)),
            outer((sqrt(1-t), 0, 1), 1/3),
            outer((sqrt(1-t), 0, -1), 1/3),
            outer((sqrt(t), -1/sqrt(3), 0)))


def check_family():
    """Evaluate the four words on every basis vector without a linear algebra package."""
    def apply_word(word, vector):
        for matrix in reversed(word):
            vector = [sum(x*y for x, y in zip(row, vector)) for row in matrix]
        return vector

    reference = model_entries(a)
    for t in [a] + [j/100 for j in range(101)]:
        matrices = model_entries(t)
        A, B, C, D = matrices
        words = [(A, B, C, D), (A, C, B, D), (D, B, C, A), (D, C, B, A)]
        f = t**3 * (1 - t) + h*t
        assert abs(M - f - (t-a)**2 * (t**2 + s*t + k)) < tol
        for j in range(3):
            basis = [int(i == j) for i in range(3)]
            assert all(abs(sum(T[i][j] for T in matrices) - basis[i]) < tol
                       for i in range(3))
            col = [sum(entries) for entries in zip(*(apply_word(w, basis) for w in words))]
            assert all(abs(col[i]) < tol for i in range(3) if i != j)
            assert -c - tol <= col[j] <= 91/1728 + tol
            if j == 0:
                assert abs(4*col[0] + f) < tol
                if t == a:
                    assert abs(col[0] + c) < tol

    # For the displaced model Z is diagonal positive, so its polar isometry is I.
    # Bound the intertwining norm below by one entry and above by Frobenius.
    for eps in (0, 1e-8, 1e-10, 1e-12, 1e-16):
        t = a + sqrt(eps)
        matrices = model_entries(t)
        deficit = (t-a)**2 * (t**2 + s*t + k)/4
        assert 0 <= deficit <= eps
        assert abs(matrices[0][0][0] - reference[0][0][0]) + tol >= sqrt(eps)/2
        for T, T0 in zip(matrices, reference):
            error = sqrt(sum((x-y)**2 for row, row0 in zip(T, T0)
                             for x, y in zip(row, row0)))
            assert error <= 4200*sqrt(eps) + tol
    print("Model, signed bounds, scalar deficit and perturbations passed (standard library).")


def adj(T):
    return T.conj().T


def norm(T):
    return np.linalg.norm(T, 2)


def close(T, U):
    error = norm(T - U)
    assert error <= tol, error


def psd(T):
    close(T, adj(T))
    low = np.linalg.eigvalsh(T)[0]
    assert low >= -tol, low


def model(t):
    return tuple(np.array(T) for T in model_entries(t))


def check(matrices):
    A, B, C, D = matrices
    I = np.eye(len(A))
    X, Y, U, V = A + D, A - D, B + C, B - C
    S = I - X - U
    for T in (*matrices, S):
        psd(T)
    BC = B @ C + C @ B
    F = A @ BC @ D + D @ BC @ A
    J = U @ U - V @ V
    close(4 * F, X @ J @ X - Y @ J @ Y)
    N = U - V @ V
    psd(N - V @ (I - U) @ V)
    psd(X - Y @ Y)
    DY = h * X - Y @ U @ U @ Y
    r = I + 3 * U
    H = U - 2 * I / 3
    psd(DY - Y @ ((I + 4 * U) @ H @ H / 3 + h * r @ S @ r) @ Y)
    psd(h * X - Y @ (U - U @ U) @ Y)
    psd(U - U @ U - 4 * U @ X @ X @ U)
    psd((1 / 16 + h) * I - 4 * F)
    L, R = X - a * I, U - b * I
    terms = [L @ L @ (s * X + k * I), X @ R @ R @ X,
             s * X @ S @ X, X @ N @ X, DY, Y @ V @ V @ Y]
    for T in terms:
        psd(T)
    close(sum(terms), M * I + 4 * F)
    assert norm(F) <= c + tol
    return F


def check_isometry(matrices, F):
    vals, vecs = np.linalg.eigh(F)
    gap = c + vals[0]
    assert -tol <= gap <= 1e-8 + tol, gap
    A, B, C, D = matrices
    e = vecs[:, 0]
    Z = np.column_stack((e, (A - D) @ e / p, (B - C) @ e / q))
    w, P = np.linalg.eigh(adj(Z) @ Z)
    assert min(w) > 0
    W = Z @ (P * w**-0.5) @ adj(P)
    close(adj(W) @ W, np.eye(3))
    errors = [norm(T @ W - W @ T0) for T, T0 in zip(matrices, model(a))]
    assert max(errors) <= 4200 * np.sqrt(max(gap, 0)) + tol
    return max(errors)


def random_array(rows, cols):
    return rng.normal(size=(rows, cols)) + 1j * rng.normal(size=(rows, cols))


def random_feasible(n, rank):
    factors = [random_array(n, rank) for _ in range(4)]
    matrices = [T @ adj(T) for T in factors]
    scale = norm(sum(matrices))
    return tuple(T / scale for T in matrices)


def embedded_model(t, n):
    Q = np.linalg.qr(random_array(n, n))[0]
    left, right = Q[:, :3], Q[:, 3:]
    if n == 3:
        return tuple(left @ T @ adj(left) for T in model(t))
    complement = random_feasible(n - 3, 1)
    return tuple(left @ T @ adj(left) + right @ R @ adj(right)
                 for T, R in zip(model(t), complement))


def main():
    print(f"a = {a:.15f}, c = {c:.15f}")
    assert 0.75 < a < 5 / 6 and M - (1 / 16 + h) > 4e-8
    check_family()
    if np is None:
        print("NumPy unavailable. Optional matrix remainder and random tests skipped.")
        return
    for t in [a, *np.linspace(0, 1, 101)]:
        check(model(t))
    print("Matrix remainders passed for the model family, including endpoints.")
    for n in (1, 2, 3, 5, 10, 20):
        check((np.zeros((n, n)),) * 4)
        for rank in (1, n):
            for _ in range(40):
                check(random_feasible(n, rank))
    print("480 random feasible samples and six zero cases passed.")
    for n in (3, 4, 8, 16):
        matrices = embedded_model(a, n)
        assert check_isometry(matrices, check(matrices)) < tol
        for eps in (1e-8, 1e-10, 1e-12):
            t = a + np.sqrt(eps)
            matrices = embedded_model(t, n)
            F = check(matrices)
            assert c - norm(F) <= eps + tol
            error = check_isometry(matrices, F)
            if n == 3:
                assert 2 * error >= t - a - tol
            noise = random_feasible(n, n)
            perturbed = tuple((1 - eps) * T + eps * R
                              for T, R in zip(matrices, noise))
            check_isometry(perturbed, check(perturbed))
    print("Polar isometry passed on exact and perturbed examples in 4 dimensions.")


if __name__ == "__main__":
    main()

"""Cold audit. Exact free-algebra checks run even without NumPy."""

from collections import defaultdict
from fractions import Fraction
from math import sqrt


class Polynomial(dict):
    """Map ordered matrix words to rational coefficients. The empty word is I."""

    def __add__(self, other):
        coeff = defaultdict(Fraction, self)
        for word, value in other.items():
            coeff[word] += value
        return Polynomial((word, value) for word, value in coeff.items() if value)

    def __rmul__(self, scalar):
        return Polynomial((word, scalar * value) for word, value in self.items()
                          if scalar * value)

    def __sub__(self, other):
        return self + (-1) * other

    def __matmul__(self, other):
        coeff = defaultdict(Fraction)
        for left, v in self.items():
            for right, w in other.items():
                coeff[left + right] += v * w
        return Polynomial((word, value) for word, value in coeff.items() if value)


def exact_checks():
    I, X, U, Y, V = [Polynomial({key: Fraction(1)}) for key in ("", "X", "U", "Y", "V")]
    S = I - X - U
    half = Fraction(1, 2)
    A, D, B, C = [half * P for P in (X + Y, X - Y, U + V, U - V)]
    J = B @ C + C @ B
    F = A @ J @ D + D @ J @ A
    h = Fraction(4, 27)
    r = I + 3 * U
    L = U - Fraction(2, 3) * I
    inside = Fraction(1, 3) * (I + 4 * U) @ L @ L + h * r @ S @ r
    assert h * X - Y @ U @ U @ Y - Y @ inside @ Y == (
        h * (X - Y @ (2 * r - r @ X @ r) @ Y))
    # After substituting h = 4a^3 - 3a^2, every word coefficient in
    # the deficit identity has degree at most four in the central scalar a.
    for a in map(Fraction, range(-2, 3)):
        h_a = 4 * a**3 - 3 * a**2
        M = a**3 * (1 - a) + h_a * a
        s, k = 2 * a - 1, 3 * a**2 - 2 * a
        L, R = X - a * I, U - (1 - a) * I
        rhs = (L @ L @ (s * X + k * I)
               + X @ (R @ R + s * S + U - V @ V) @ X
               + h_a * X - Y @ U @ U @ Y + Y @ V @ V @ Y)
        assert M * I + 4 * F == rhs
    def f(t):
        return t**3 * (1 - t) + h * t

    lo, hi = Fraction(3, 4), Fraction(5, 6)
    for _ in range(150):
        mid = (lo + hi) / 2
        if 4 * mid**3 - 3 * mid**2 < h:
            lo = mid
        else:
            hi = mid
    assert f(Fraction(3, 4)) - Fraction(1, 16) - h == Fraction(41, 6912)
    assert Fraction("0.05524706440383028") < f(lo) / 4
    assert (hi**3 * (1 - lo) + h * hi) / 4 < Fraction("0.05524706440383029")
    # Bound f(a)-f(a+d) directly by its quadratic factor, even below
    # machine precision. Both factors in the coefficient increase with a.
    for j in (4, 5, 12, 24, 50):
        d = Fraction(1, 10**j)
        def coefficient(a):
            t = a + d
            return (t*t + (2*a - 1)*t + 3*a*a - 2*a) / 4
        assert 0 < coefficient(lo) < coefficient(hi) < 1 and hi + d < 1
    print("Exact ordered-word identities (5), (9), spectral gap and rate bounds passed.")
    return float((lo + hi) / 2)


def numerical_checks(np, a):
    rng = np.random.default_rng(8154102)
    c = (a**3 * (1-a) + 4*a/27) / 4
    tol = 4e-13

    def complex_array(rows, cols):
        return rng.normal(size=(rows, cols)) + 1j * rng.normal(size=(rows, cols))

    def evaluate(effects):
        A, B, C, D = effects
        word = A @ B @ C @ D + A @ C @ B @ D
        return np.linalg.eigh(word + word.conj().T)

    def model(t):
        x = np.diag([t, 1/3, 0])
        u = np.eye(3) - x
        y = sqrt(t/3) * np.array([[0,1,0], [1,0,0], [0,0,0]])
        v = sqrt(1-t) * np.array([[0,0,1], [0,0,0], [1,0,0]])
        return [(x+y)/2, (u+v)/2, (u-v)/2, (x-y)/2]

    reference = model(a)
    count = 0
    for n in (1, 2, 3, 7, 17):
        for trial in range(30):
            # Compress a partition of the identity. The omitted fifth part
            # may be zero, singular or noncommuting with the other effects.
            rows = n + 4 + trial % 7
            isom = np.linalg.qr(complex_array(rows, n))[0]
            groups = rng.integers(0, 4 + trial % 2, size=rows)
            effects = []
            for j in range(4):
                part = isom[groups == j]
                effects.append(part.conj().T @ part)
            vals, _ = evaluate(effects)
            assert vals[0] >= -c - tol and vals[-1] <= 91/1728 + tol
            count += 1
    print(f"Signed bounds passed on {count} complex compressions.")

    def check_frame(effects, e, eps):
        A, B, C, D = effects
        X, U, Y, V = A+D, B+C, A-D, B-C
        z = np.column_stack((e, Y @ e / sqrt(a/3), V @ e / sqrt(1-a)))
        A0, B0, C0, D0 = reference
        pairs = [(X, A0+D0), (U, B0+C0), (Y, A0-D0), (V, B0-C0)]
        limits = [[3,10,18], [6,4,18], [0,28,18], [0,2,36]]
        for (T, T0), bound in zip(pairs, limits):
            error = np.linalg.norm(T @ z - z @ T0, axis=0)
            assert np.all(error <= 2 * sqrt(eps) * np.array(bound) + tol), error
        left, singular, right = np.linalg.svd(z, full_matrices=False)
        assert np.min(singular) > 0
        W = left @ right
        assert np.linalg.norm(W.conj().T @ W - np.eye(3), 2) <= tol
        for T, T0 in zip(effects, reference):
            assert np.linalg.norm(T @ W - W @ T0, 2) <= 4200 * sqrt(eps) + tol

    frames = 0
    for copies in (1, 2, 5):
        n = 3 * copies
        identity = np.eye(n)
        Q = np.linalg.qr(complex_array(n, n))[0]
        P = np.outer(Q[:, 0], Q[:, 0].conj())
        R = np.outer(Q[:, 1], Q[:, 1].conj())
        for delta in (0, 1e-5, -4e-5, 8e-5):
            t = a + delta
            A, B, C, D = [np.kron(np.eye(copies), T) for T in model(t)]
            U = B + C
            # In U-normalized coordinates rotate the contrast, then remove
            # rank-one positive slack in a different complex direction.
            L = np.diag(np.sqrt(np.diag(U)))
            inv = np.diag(1 / np.diag(L))
            rotation = identity + np.expm1(1j*delta) * P
            contraction = identity - delta**2 * R
            factor = L @ contraction @ rotation @ inv
            effects = [A, factor @ B @ factor.conj().T,
                       factor @ C @ factor.conj().T, D]
            slack = identity - sum(effects)
            assert np.linalg.eigvalsh(slack)[0] >= -tol
            if delta:
                X = A + D
                assert np.linalg.norm(slack @ X - X @ slack) > tol
            vals, vecs = evaluate(effects)
            eps = c + vals[0]
            if delta:
                assert 0 < eps < 1e-8, (copies, delta, eps)
                check_frame(effects, vecs[:, 0], eps)
            else:
                assert np.max(abs(vals[:copies] + c)) < tol
                w = complex_array(copies, 1).ravel()
                e = vecs[:, :copies] @ (w / np.linalg.norm(w))
                check_frame(effects, e, 0)
                # F is homogeneous of degree four, so this scaling puts
                # the example exactly at the other epsilon endpoint.
                scale = (1 - 1e-8/c)**0.25
                scaled = [scale*T for T in effects]
                assert abs(c + evaluate(scaled)[0][0] - 1e-8) < tol
                check_frame(scaled, e, 1e-8)
                frames += 1
            frames += 1
    print(f"All twelve column estimates and the polar isometry passed on {frames} frames.")


if __name__ == "__main__":
    root = exact_checks()
    try:
        import numpy
    except ModuleNotFoundError as error:
        if error.name != "numpy":
            raise
        print("NumPy unavailable. Complex numerical tests skipped.")
    else:
        numerical_checks(numpy, root)

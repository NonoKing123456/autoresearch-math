"""Run with Python 3 alone. Optional NumPy accelerates larger SVD tests."""
import cmath
import math
import os

for key in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[key] = "1"

try:
    import numpy as np
except ModuleNotFoundError as error:
    if error.name != "numpy":
        raise
    np = None


def evaluate(coeffs, theta):
    return sum(c * cmath.exp(1j * k * theta) for k, c in coeffs.items())


def constants(a, b, zeros):
    """Split at each zero to apply Simpson's rule on smooth pieces."""
    ends = sorted(set([0.0, *zeros, math.tau]))
    m = 0.0
    steps = 2048
    for left, right in zip(ends, ends[1:]):
        h = (right - left) / steps
        values = [abs(evaluate(a, left + i*h)) for i in range(steps + 1)]
        m += h * (values[0] + values[-1] + 4 * math.fsum(values[1::2])
                  + 2 * math.fsum(values[2:-1:2])) / (3 * math.tau)
    derivative = {k: 1j * k * c for k, c in a.items()}
    A = 0.0
    for root in zeros:
        assert abs(evaluate(a, root)) < 1e-12
        slope = abs(evaluate(derivative, root))
        assert slope > 1e-10
        A += abs(evaluate(b, root))**2 / (math.pi * slope)
    assert A > 0
    return m, A


def singular_data(matrix, column):
    """Return singular values and squared coordinates of column in the left basis."""
    if np is not None:
        U, singular, _ = np.linalg.svd(matrix, full_matrices=False)
        return singular.tolist(), (np.abs(U.conj().T @ column)**2).tolist()

    # One-sided Jacobi SVD. Orthogonalize the rows by unitary rotations,
    # applying each rotation to the test column as well. The last entry
    # tracks that column and is excluded from all row inner products.
    rows = [row + [bi] for row, bi in zip(matrix, column)]
    for _ in range(60):
        changed = False
        for i in range(len(rows)):
            for j in range(i):
                x, y = rows[i], rows[j]
                xx = sum(abs(v)**2 for v in x[:-1])
                yy = sum(abs(v)**2 for v in y[:-1])
                xy = sum(u * v.conjugate() for u, v in zip(x[:-1], y[:-1]))
                r = abs(xy)
                if r <= 1e-14 * math.sqrt(xx * yy) or min(xx, yy) < 1e-30:
                    continue
                # Multiplying y by phase makes the inner product real.
                phase = xy / r
                tau = (yy - xx) / (2 * r)
                tangent = math.copysign(1 / (abs(tau) + math.hypot(1, tau)), tau)
                c = 1 / math.hypot(1, tangent)
                s = c * tangent
                rows[i] = [c*u - s*phase*v for u, v in zip(x, y)]
                rows[j] = [s*u + c*phase*v for u, v in zip(x, y)]
                changed = True
        if not changed:
            singular = [math.sqrt(sum(abs(v)**2 for v in row[:-1])) for row in rows]
            return singular, [abs(row[-1])**2 for row in rows]
    raise ArithmeticError("Jacobi SVD failed to converge")


def check(name, a, b, zeros):
    m, A = constants(a, b, zeros)
    if name == "path":
        assert math.isclose(m, 4 / math.pi, rel_tol=1e-12)
        assert math.isclose(2 * m / A, 8, rel_tol=1e-12)
    L = 2 * sum(abs(k * c) for k, c in a.items())
    size = 2**16
    grid = [(i + 0.5) * math.tau / size for i in range(size)]
    F = [abs(evaluate(a, theta)) for theta in grid]
    G = [abs(evaluate(b, theta))**2 for theta in grid]

    def Q(s):
        return math.fsum(g / (f*f + s*s) for f, g in zip(F, G)) / size

    def clipped(delta):
        return math.fsum(g / max(f, delta) for f, g in zip(F, G)) / size

    # Independent checks of the coefficients in (1) and (2).
    slope = (clipped(0.001) - clipped(0.004)) / math.log(4)
    assert math.isclose(slope, A, rel_tol=0.005), (slope, A)
    assert math.isclose(0.001 * Q(0.001), math.pi * A / 2, rel_tol=0.005)
    print(f"\n{name}  m={m:.8g}  A={A:.8g}")
    print("   N   N*(mS-||X||_1)    N*gain-A/2*log(N)    log K threshold")
    # Dense Jacobi sweeps in pure Python are cubic. Use the same two
    # sizes in both modes and extend the range when LAPACK is available.
    sizes = (8, 16) if np is None else (8, 16, 32, 64, 128)
    for N in sizes:
        js = range(-2 * N + 1, 2 * N)
        d = {j: min(1.0, 2 - abs(j) / N) for j in js}
        S = math.fsum(v*v for v in d.values())
        X = [[d[i] * a.get(i-j, 0) * d[j] for j in js] for i in js]
        column = [b.get(j, 0) for j in js]
        assert all(d[j] == 1 for j in b)
        singular, mass = singular_data(X, column)
        assert math.isclose(sum(mass), sum(abs(v)**2 for v in column), rel_tol=1e-12)
        if name == "singular sections":
            assert min(singular) < 1e-12
        spectrum = [(v*v, w) for v, w in zip(singular, mass)]

        def QN(s):
            return math.fsum(w / (lam + s*s) for lam, w in spectrum)

        for k in range(12):
            s = (0.25 / N) * (8*N)**(k / 11)
            full = Q(s)
            if name == "path":
                exact = 1 / (s * math.sqrt(s*s + 4))
                assert math.isclose(full, exact, rel_tol=1e-10)
            assert QN(s) >= full / (1 + L / (N * s))**2 - 1e-9

        W = [row + [v / math.sqrt(N)] for row, v in zip(X, column)]
        trace = math.fsum(singular_data(W, column)[0])
        base = math.fsum(singular)
        gain = trace - base
        # Midpoint quadrature in log(s) for the integral in (7).
        scales = (math.exp(-32 + (i + 0.5)*0.02) for i in range(3200))
        integral = (0.02 / math.pi) * math.fsum(
            s * math.log1p(QN(s) / N) for s in scales)
        assert math.isclose(gain, integral, abs_tol=1e-9, rel_tol=1e-8), (gain, integral)
        assert base <= m * S + 1e-9
        deficit = N * (m * S - base)
        assert deficit <= 5 * sum(k*k * abs(c) for k, c in a.items()) + 1e-9
        remainder = N * gain - (A / 2) * math.log(N)
        # With log K = log N - m/(At^2), the arithmetic-mean bound
        # in (9) certifies growth if log K > 2*(deficit-remainder)/A.
        threshold = 2 * (deficit - remainder) / A
        print(f"{N:4d} {deficit:16.8f} {remainder:20.8f} {threshold:18.8f}")
        if name == "path":
            log_k = 1.5
            assert threshold < log_k < math.log(N)
            t = math.sqrt(m / (A * (math.log(N) - log_k)))
            test = trace / math.sqrt(S * (S + 1 / (N * t**2)))
            assert test > m
            assert (test - m) * (S + 1 / (2*N*t**2)) >= (
                A * (log_k - threshold) / (2*N) - 1e-10
            )


if __name__ == "__main__":
    print("SVD method:", "Jacobi (standard library)" if np is None else "NumPy")
    check("path", {0: 1, 1: 1}, {0: 1}, [math.pi])
    # Odd-dimensional skew-symmetric X with a nontrivial kernel.
    check("singular sections", {-1: -1, 1: 1}, {1: 1}, [0, math.pi])
    # f = z^(-2) (z-1)(z-i)(z-2), z = exp(i theta).
    symbol = {-2: -2j, -1: 2+3j, 0: -3-1j, 1: 1}
    check("two zeros", symbol, {-3: 1, 1: 0.4j, 2: 0.3}, [0, math.pi / 2])
    check("one cancelled zero", symbol, {0: -1j, 1: 1}, [0, math.pi / 2])
    print("\nAll numerical checks passed.")

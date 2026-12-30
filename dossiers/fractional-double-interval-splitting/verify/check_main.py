"""Independent alpha=1 Galerkin checks. Run with Python 3 alone.

With NumPy and SciPy installed, also run the larger problems up to n=511.
Use python -S verify/check_main.py to exercise the standard library alone.

Write x=1-cos(t), 0<t<pi, and use the zero-extended basis sin(k*t).
The Hilbert transform of its derivative on I is k*sin(k*t)/sin(t).
Indeed the principal value integral of cos(k*s)/(cos(s)-cos(t))
from 0 to pi is pi*sin(k*t)/sin(t), by the cosine recurrence
(the first two integrals for k=0,1 are 0 and pi).
Thus the |D| stiffness is diagonal, pi*k/2. The mass follows by
integrating the product of two sines against sin(t) dt.

For a=1+g+x, integration against the cross kernel gives
    K sin(k*t)(x) = k exp(-k acosh(a)) / sqrt(a*a-1).
This follows by differentiating the integral of
sin(k*t) sin(t)/(a-cos(t)), equal to pi exp(-k acosh(a))
by the cosine series of the Poisson kernel. A discrete sine transform
integrates the remaining x variable. We solve the full sector pencils.
The checks below are numerical diagnostics, independent of the proof.
"""
import math
import os

for key in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[key] = "1"

try:
    import numpy as np
    from scipy.fft import dst
    from scipy.linalg import eigh
except ImportError:
    np = None


def ratios(n, gap, even, odd):
    """Normalize the two shifts from the single-interval eigenvalue."""
    assert even < 0 < odd
    mu = n * math.pi / 2 - math.pi / 8
    split = (odd - even) * math.pi * (mu * gap)**2
    shift = (odd + even) * 3 * math.pi**2 * (mu * gap)**3
    return split, shift


def negative_count(matrix):
    """Count negative pivots by symmetric elimination on a lower triangle."""
    count = 0
    for k in range(len(matrix) - 1, -1, -1):
        row = matrix[k]
        pivot = row[k]
        assert math.isfinite(pivot) and pivot != 0
        count += pivot < 0
        for i in range(k):
            factor = row[i] / pivot
            if factor:
                target = matrix[i]
                for j in range(i + 1):
                    target[j] -= factor * row[j]
    return count


def small_galerkin(n, gap, size):
    """Use direct sine sums and bisection on the inertia of each pencil."""
    def moment(j):
        return 0.0 if j % 2 else 1.0 / (1 - j*j)

    modes = range(1, size + 1)
    mass = [[moment(i-k) - moment(i+k) for k in modes] for i in modes]
    steps = 2 * size + 128
    points = [math.pi * j / steps for j in range(1, steps)]
    sines = [[math.sin(i*t) for t in points] for i in modes]
    values = []
    for t in points:
        a = 2 + gap - math.cos(t)
        weight = math.pi / steps * math.sin(t) / math.sqrt(a*a - 1)
        values.append([weight * k * math.exp(-k * math.acosh(a)) for k in modes])
    columns = list(zip(*values))
    cross = [[math.fsum(x*y for x, y in zip(row, col)) for col in columns]
             for row in sines]
    assert max(abs(cross[i][j] - cross[j][i])
               for i in range(size) for j in range(i)) < 1e-10

    def nth(sign):
        # Since mass is positive definite, the negative index of
        # stiffness + sign*cross - z*mass counts eigenvalues below z.
        def below(z):
            matrix = [[sign * cross[i][j] - z * mass[i][j] for j in range(i+1)]
                      for i in range(size)]
            for i, row in enumerate(matrix):
                row[i] += (i+1) * math.pi / 2
            return negative_count(matrix)

        lo, hi = (n-1) * math.pi / 2, n * math.pi / 2
        assert below(lo) == n-1 and below(hi) == n
        for _ in range(43):
            mid = (lo + hi) / 2
            if below(mid) < n:
                lo = mid
            else:
                hi = mid
        return (lo + hi) / 2

    single = nth(0)
    return ratios(n, gap, nth(-1) - single, nth(1) - single)


def galerkin(n, gap, size):
    if np is None:
        return small_galerkin(n, gap, size)
    k = np.arange(1, size + 1, dtype=float)
    i = k[:, None]

    def moment(j):
        # Half the integral of sin(t)*cos(j*t) on [0,pi].
        ans = np.zeros_like(j)
        np.divide(1, 1 - j*j, where=(j % 2 == 0), out=ans)
        return ans

    mass = moment(i - k) - moment(i + k)
    stiffness = np.diag(np.pi * k / 2)
    steps = 2 * size + 128
    t = np.pi * np.arange(1, steps)[:, None] / steps
    a = 2 + gap - np.cos(t)
    values = np.sin(t) * k * np.exp(-k * np.arccosh(a)) / np.sqrt(a*a - 1)
    cross = (np.pi / (2 * steps)) * dst(values, type=1, axis=0)[:size]
    assert np.max(np.abs(cross - cross.T)) < 1e-10
    cross = (cross + cross.T) / 2

    def nth(sign):
        # Invert the pencil to avoid the poorly conditioned mass as metric.
        idx = size - n
        rec, vec = eigh(mass, stiffness + sign * cross, subset_by_index=[idx, idx])
        return 1.0 / rec[0], vec[:, 0]

    single, v = nth(0)

    def shift_from_single(sign):
        # Subtract the equations after testing against the other eigenvector.
        # This avoids subtracting two large eigenvalues to find a small shift.
        energy, w = nth(sign)
        change = sign * ((v @ cross) @ w) / ((v @ mass) @ w)
        assert abs(energy - single - change) < 1e-8
        return change

    even, odd = shift_from_single(-1), shift_from_single(1)
    return np.array(ratios(n, gap, even, odd))


def main():
    print("alpha=1. Each ratio is computed value / predicted leading term.")
    print("    n        g         ng     split ratio  midpoint ratio   max refinement change")
    for n, gap in ((15, math.log(15)/15), (32, 32**(-1/3))):
        coarse = small_galerkin(n, gap, 2*n + 12)
        fine = small_galerkin(n, gap, 2*n + 30)
        change = max(abs(a-b) for a, b in zip(coarse, fine))
        print(f"{n:5d}  {gap:9.6f}  {n*gap:8.4f}  {fine[0]:12.7f}"
              f"  {fine[1]:14.7f}  {change:16.2e}")
        assert change < 0.001
        # These small indices still have appreciable finite-n corrections.
        # Check both constants loosely, even without the SciPy comparison.
        assert max(abs(value - 1) for value in fine) < 0.4
        if np is not None:
            assert np.max(np.abs(galerkin(n, gap, 2*n + 30) - fine)) < 1e-6
    if np is None:
        print("Standard-library checks passed. Larger cases require NumPy and SciPy.")
        return
    for n in (31, 64, 127, 256, 511):
        for gap in (n**(-1/3), n**(-0.5), np.log(n)/n):
            coarse = galerkin(n, gap, 2*n + 24)
            fine = galerkin(n, gap, 2*n + 80)
            change = np.max(np.abs(coarse - fine))
            print(f"{n:5d}  {gap:9.6f}  {n*gap:8.4f}  {fine[0]:12.7f}"
                  f"  {fine[1]:14.7f}  {change:16.2e}")
            assert change < 0.001
            assert np.all(fine > 0)
            # Only test closeness at large ng. Convergence can be slow.
            if n*gap > 60:
                assert np.max(np.abs(fine - 1)) < 0.15


if __name__ == "__main__":
    main()

"""Independent finite-lattice checks for PROOF_NOTE.md.

Use the convolution with symbol (2 - 2 cos t)^(alpha/2) / dx^alpha
on the entire lattice, then compress to sites in the two intervals.
This is a numerical diagnostic only. Both continuum limits and large-index
limits have finite-size errors, especially for small fractional orders.
"""
import os

for key in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[key] = "1"

from math import gamma, pi, sin, sqrt
try:
    import numpy as np
    from scipy.linalg import eigvalsh, toeplitz
except ModuleNotFoundError:
    np = None
    from standard_library import eigenvalues


def blocks(alpha, count, gap):
    dx = 2.0 / count
    skip = round(gap / dx)
    assert abs(skip * dx - gap) < 1e-12
    # Sites are at distances (j+1/2) dx, j starting at zero.
    s = alpha / 2
    if np is None:
        weights = [gamma(1 + alpha) / gamma(1 + s)**2 / dx**alpha]
        for k in range(1, 2 * count + skip):
            weights.append(weights[-1] * (k - 1 - s) / (k + s))
        idx = range(count)
        return ([[weights[abs(i-j)] for j in idx] for i in idx],
                [[-weights[skip+1+i+j] for j in idx] for i in idx])
    k = np.arange(1, 2 * count + skip, dtype=float)
    weights = np.r_[1.0, np.cumprod((k - 1 - s) / (k + s))]
    weights *= gamma(1 + alpha) / gamma(1 + s) ** 2 / dx**alpha
    index = np.arange(count)
    return toeplitz(weights[:count]), -weights[skip + 1 + np.add.outer(index, index)]


def check_parity():
    # Compare against an independently indexed full compression.
    for alpha in (0.12, 1.0, 1.95):
        a, k = blocks(alpha, 24, 0.25)
        full, _ = blocks(alpha, 51, 2)
        if np is None:
            for i in range(24):
                for j in range(24):
                    for sign in (-1, 1):
                        left = full[23-i][23-j] + sign * full[23-i][27+j]
                        right = full[27+i][27+j] + sign * full[27+i][23-j]
                        expected = a[i][j] - sign*k[i][j]
                        for value in (left, right):
                            assert abs(value * (24/51)**alpha - expected) < 1e-10
            continue
        # Match the spacing 2/24 of the two shorter intervals.
        full *= (24 / 51) ** alpha
        idx = np.r_[0:24, 27:51]
        full = full[np.ix_(idx, idx)]
        for sign in (-1, 1):
            u = np.eye(24)
            embedding = np.vstack([u[::-1], sign * u]) / sqrt(2)
            np.testing.assert_allclose(full @ embedding,
                                       embedding @ (a - sign * k),
                                       atol=1e-11, rtol=2e-12)


def check_spectrum(alpha, count, gap, indices):
    a, k = blocks(alpha, count, gap)
    first, last = min(indices), max(indices)

    def spectrum(matrix):
        return eigvalsh(matrix, subset_by_index=[first - 1, last - 1],
                        check_finite=False, driver="evr")

    if np is None:
        def direct(sign):
            matrix = [[v + sign*w for v, w in zip(row, cross)]
                      for row, cross in zip(a, k)]
            return eigenvalues(matrix, range(first-1, last))
        lam, even, odd = map(direct, (0, -1, 1))
    else:
        lam, even, odd = map(spectrum, (a, a - k, a + k))
    c = gamma(1 + alpha) * sin(pi * alpha / 2) / pi
    for n in indices:
        i = n - first
        mu = n * pi / 2 - (2 - alpha) * pi / 8
        prediction = alpha * c / mu**2 / gap**(1 + alpha)
        mid_prediction = prediction * c / (2 * (1 + 2 * alpha) * (mu * gap)**alpha)
        split = odd[i] - even[i]
        mid = ((odd[i] - lam[i]) + (even[i] - lam[i])) / 2
        print(f"{alpha:5.2f} {count:5d} {n:4d} {gap:6.3f} "
              f"{split / prediction:12.6f} {mid / mid_prediction:12.6f}")
        assert even[i] < lam[i] < odd[i]
        assert mid > 0


if __name__ == "__main__":
    check_parity()
    print("Parity checks passed. Ratios are measured / predicted.")
    print("alpha sites    n    gap        split     midpoint")
    for order in (0.3, 0.75, 1.0, 1.5, 1.8):
        if np is None:
            # Smaller grids for the pure Python Householder reduction.
            check_spectrum(order, 96, 0.25, (15, 16))
            check_spectrum(order, 128, 0.125, (23, 24))
            continue
        for size in (512, 1024):
            check_spectrum(order, size, 0.25, (31, 32))
            check_spectrum(order, size, 0.125, (95, 96))


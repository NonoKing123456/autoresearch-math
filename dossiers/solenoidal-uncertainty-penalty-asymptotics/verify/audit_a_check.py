"""Independent Gaussian Rayleigh-Ritz audit. Requires NumPy and SciPy.

Use two families of Fourier-space vector fields and integrate all matrix
entries on the full half-line. Neither a radial mesh nor a prescribed
asymptotic coefficient enters the eigenvalue computation.
"""

from math import ceil, gamma, log, pi, sqrt

import numpy as np
from scipy.linalg import eigvalsh
from scipy.special import gamma as array_gamma


def ritz_energy(h, spacing, inner_resolution):
    # At each width use a constant angular vector and its normalized
    # tangential projection. Their spherical overlap is sqrt(2/3).
    # For the radial unknown r*v use (r/width)^p exp(-r^2/(2*width^2))
    # divided by sqrt(width), with p=1 and p=2, respectively.
    exponents = np.arange(-ceil(log(inner_resolution / h) / spacing),
                          ceil(log(8) / spacing) + 1)
    widths = np.exp(spacing * exponents)
    widths = np.tile(widths, 2)
    powers = np.repeat([1, 2], len(exponents))
    tangential = powers == 2
    width_i, width_j = widths[:, None], widths[None, :]
    p_i, p_j = powers[:, None], powers[None, :]

    tau = 1 / np.hypot(1 / width_i, 1 / width_j)
    prefactor = ((tau / width_i)**p_i * (tau / width_j)**p_j
                 * tau / np.sqrt(width_i * width_j))

    def moment(k):
        """Integral of r^k times a pair of radial basis functions."""
        order = (p_i + p_j + k + 1) / 2
        return prefactor * tau**k * 2**(order - 1) * array_gamma(order)

    inverse_square, mass, square = (moment(k) for k in (-2, 0, 2))
    radial_gradient = (p_i * p_j * inverse_square
                       - (p_i / width_j**2 + p_j / width_i**2) * mass
                       + square / (width_i * width_j)**2)
    overlap = np.where(tangential[:, None] == tangential, 1.0, sqrt(2 / 3))
    both_tangential = tangential[:, None] & tangential
    both_constant = ~(tangential[:, None] | tangential)
    # Only tangential pairs have angular gradient energy. Only constant
    # pairs have radial projection, of squared angular norm 1/3.
    energy = (overlap * (radial_gradient + square)
              + 2 * both_tangential * inverse_square
              + (h**-4 - 1) / 3 * both_constant * square)
    mass = overlap * mass

    # Solve M x = mu H x for its largest eigenvalue. This keeps the
    # sought eigenvalue numerically resolved even for very stiff H.
    scale = 1 / np.sqrt(energy.diagonal())
    last = len(scale) - 1
    mu = eigvalsh(scale[:, None] * mass * scale,
                  scale[:, None] * energy * scale,
                  subset_by_index=(last, last))[0]
    return 1 / mu


def main():
    cubic = 64 * gamma(0.25) / (3 * pi**1.5 * gamma(0.75))
    quartic = -64 / 3
    endpoint = ritz_energy(1.0, 0.22, 64)
    assert abs(endpoint - 3) < 1e-12
    # The exact t=0 Gaussian has longitudinal kinetic energy 1/2.
    t = 1e-4
    slope = (ritz_energy((1 + t)**-0.25, 0.22, 64) - endpoint) / t
    assert abs(slope - 0.5) < 1e-4
    print(f"E(0) = {endpoint:.12f}, forward slope at zero = {slope:.8f}")

    data = []
    previous = endpoint
    print(" 1/h        Ritz energy      inferred quartic    remainder/h^5   basis change/h^4")
    for inverse in (4, 8, 16, 32, 64, 128, 256):
        h = 1 / inverse
        coarse = ritz_energy(h, 0.28, 32)
        fine = ritz_energy(h, 0.22, 64)
        gap = 5 - fine
        inferred = (gap - cubic * h**3) / h**4
        remainder = (inferred - quartic) / h
        change = abs(coarse - fine) / h**4
        print(f"{inverse:4} {fine:18.12f} {inferred:20.8f}"
              f"{remainder:17.6f} {change:17.6f}")
        assert previous < fine < 5
        assert change < 0.003 and abs(remainder) < 50
        previous = fine
        data.append((h, gap / h**3))

    # Recover both coefficients jointly, without fixing either in the fit.
    h, scaled_gap = np.array(data[-3:]).T
    intercept, slope, _ = np.polynomial.polynomial.polyfit(h, scaled_gap, 2)
    print(f"Independent fit: cubic = {intercept:.8f}, quartic = {slope:.8f}")
    assert abs(intercept - cubic) < 1e-4 and abs(slope - quartic) < 0.03


if __name__ == "__main__":
    main()

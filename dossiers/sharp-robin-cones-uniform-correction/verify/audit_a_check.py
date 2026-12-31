"""Independent Galerkin sign tests on three-dimensional cones over translated disks.

Run with Python, NumPy and SciPy. Both angular coordinates are retained.
The pencil integrates the full kinetic and side terms on the spherical cone.
"""

import numpy as np
from numpy.polynomial.legendre import leggauss
from scipy.linalg import eig_banded


def angular_forms(eps, offset, degree):
    # Polynomials use disk-centered (u,v). The spherical chart uses z=(u+offset,v).
    nodes, weights = leggauss(20)
    radii = (1 + nodes[:, None]) / 2
    angles = 2 * np.pi * np.arange(64) / 64
    cos, sin = np.cos(angles), np.sin(angles)
    angle_weight = 2 * np.pi / len(angles)
    u, v = (radii * cos).ravel(), (radii * sin).ravel()
    x = u + offset
    area = np.broadcast_to(weights[:, None] * radii / 2, (20, 64)).ravel() * angle_weight
    metric_factor = 1 + eps**2 * (x*x + v*v)
    modes = [(i, k-i) for k in range(degree + 1) for i in range(k + 1)]
    values = np.column_stack([u**i * v**j for i, j in modes])
    du = np.column_stack([i * u**max(0, i-1) * v**j for i, j in modes])
    dv = np.column_stack([j * u**i * v**max(0, j-1) for i, j in modes])
    boundary = np.column_stack([cos**i * sin**j for i, j in modes])

    def gram(basis, density):
        return basis.T @ (density[:, None] * basis)

    mass = gram(values, area / metric_factor**1.5)
    gradient_weight = area / np.sqrt(metric_factor)
    stiffness = (gram(du, gradient_weight) + gram(dv, gradient_weight)
                 + eps**2 * gram(x[:, None] * du + v[:, None] * dv, gradient_weight))
    boundary_metric = 1 + eps**2 * (1 + offset**2 + 2 * offset * cos)
    side_density = np.sqrt(1 + eps**2 * (1 + offset * cos)**2) / boundary_metric
    side = gram(boundary, angle_weight * side_density)
    return mass, stiffness, side, side[0, 0] / (eps * mass[0, 0])


def radial_forms(count):
    # U_i=x exp(-x/2) L_i(x), x=2kr. Project x L_i and (x L_i exp(-x/2))'
    # into the ordinary Laguerre basis after taking out the exponential.
    # Row count+1 retains the last mode produced by multiplication by x.
    x = np.zeros((count+1, count))
    derivative = np.zeros_like(x)
    for i in range(count):
        x[i, i], x[i+1, i] = 2*i+1, -i-1
        derivative[i, i], derivative[i+1, i] = 0.5, (i+1)/2
        if i:
            x[i-1, i], derivative[i-1, i] = -i, -i/2
    return x.T @ x, derivative.T @ derivative, x[:count]


def check_case(j, sharpness, offset, degree, count):
    eps = sharpness / (2*j)
    angular_mass, angular_gradient, side, A = angular_forms(eps, offset, degree)
    radial_mass, kinetic, coulomb = radial_forms(count)
    k = A / (2*j)
    mass = np.kron(radial_mass, angular_mass)
    centered = (np.kron((2*k)**2 * kinetic + k*k * radial_mass, angular_mass)
                + (2*k/eps)**2 * np.kron(np.eye(count), angular_gradient)
                - (2*k/eps) * np.kron(coulomb, side))

    # Disk coefficients b=-1/2 and c=-1/12 are invariant under translation.
    correction = -eps * (2*j)**2 / (16*A)
    target = -0.5 + correction
    if offset == 0 and j == 1:
        # Exact ground energy -1-eps^(-2), centered without cancellation.
        target = -0.75 + 0.5 / (1 + np.hypot(1, eps))
        tolerance = 3e-8
    elif j == 1:
        tolerance = 0.4 * (eps**2 + sharpness**4)
    else:
        tolerance = 0.12 * abs(correction)

    # Inertia is preserved by diagonal congruence. At the two endpoints
    # the j-th eigenvalue of the residual must move from positive to negative.
    scale = np.maximum(1, np.abs(np.diag(centered)))**-0.5
    bandwidth = 3 * len(side) - 1
    def scaled_bands(matrix):
        bands = np.zeros((bandwidth + 1, len(matrix)))
        for i in range(bandwidth + 1):
            end = len(matrix) - i
            bands[i, :end] = np.diag(matrix, -i) * scale[i:] * scale[:end]
        return bands

    base = scaled_bands(centered)
    slopes = scaled_bands(mass)

    def residual_level(shift):
        value, = eig_banded(base - shift * slopes, lower=True, eigvals_only=True,
                            select="i", select_range=(j-1, j-1))
        return value

    for direction in (-1, 1):
        value = residual_level(target + direction * tolerance)
        if -direction * value <= 5e-14:
            raise AssertionError((j, sharpness, offset, degree, count, direction, value))
    lo, hi = target - tolerance, target + tolerance
    while hi - lo > 2e-6 * sharpness**2:
        mid = (lo + hi) / 2
        if residual_level(mid) > 0:
            lo = mid
        else:
            hi = mid
    return ((lo + hi) / 2 + 0.5) / sharpness**2


def main():
    cases = [(1, 0.25, 0.0), (1, 0.22, 0.96), (4, 0.28, 0.94),
             (9, 0.23, 0.60), (18, 0.18, 0.87), (32, 0.14, 0.98)]
    for j, sharpness, offset in cases:
        coarse = check_case(j, sharpness, offset, 4, j + 8)
        fine = check_case(j, sharpness, offset, 5, j + 12)
        if abs(coarse - fine) > 1e-5:
            raise AssertionError(("basis refinement", j, coarse, fine))
        print(f"j={j:2}  eps*d={sharpness:.2f}  offset={offset:.2f}  "
              f"scaled Ritz correction={fine:.7f}")
    print(f"Passed {len(cases)} cases on two radial and angular spaces.")


if __name__ == "__main__":
    main()

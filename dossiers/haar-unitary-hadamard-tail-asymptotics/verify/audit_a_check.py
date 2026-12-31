"""Independent checks for the Haar U(4) deficit expansion. Requires NumPy.

Compute the transverse volume intrinsically on U(4), then integrate the
quartic moments in ordered spherical sectors clipped by a cube. Running this
file requires no data, fitted constants, or functions from the proof scripts.
"""
from itertools import combinations
from math import comb, cos, gamma, log, pi, sin, sqrt

import numpy as np
from numpy.polynomial.legendre import leggauss


def real_columns(matrices):
    rows = np.asarray(matrices).reshape(len(matrices), -1)
    return np.concatenate((rows.real, rows.imag), axis=1).T


def unitary_basis():
    units = np.eye(4)
    generators = [1j * np.diag(e) for e in units]
    for i, j in combinations(range(4), 2):
        entry = np.outer(units[i], units[j])
        generators.extend(((entry - entry.T) / sqrt(2),
                           1j * (entry + entry.T) / sqrt(2)))
    basis = real_columns(generators)
    np.testing.assert_allclose(basis.T @ basis, np.eye(16), atol=1e-15)
    return np.asarray(generators)


def check_arc_geometry():
    generators = unitary_basis()
    base = np.full((4, 4), -0.5)
    np.fill_diagonal(base, 0.5)
    base[0, :] = base[:, 0] = 0.5
    rng = np.random.default_rng(20261231)
    for indices in combinations(range(1, 4), 2):
        block = np.zeros((4, 4))
        block[np.ix_(indices, indices)] = 1
        for t in (0, 0.00001, -0.04, pi / 4, 1.2, pi / 2 - 0.00001, pi / 2):
            # Apply unrelated random row and column phases at every test point.
            angles = rng.uniform(-pi, pi, size=(2, 4))
            u = base * np.exp(1j * (2*t*block + angles[0, :, None] + angles[1]))
            np.testing.assert_allclose(u @ u.conj().T, np.eye(4), atol=2e-15)
            velocities = generators @ u
            modulus_map = ((u.conj() / np.abs(u)) * velocities).real.reshape(16, 16)
            singular = np.linalg.svd(modulus_map, compute_uv=False)
            positive = singular[singular > 1e-12]
            orbit = [1j * u * e[:, None] for e in np.eye(4)]
            orbit.extend(1j * u * e for e in np.eye(4)[1:])
            all_tangents = real_columns(orbit + [2j * block * u])
            # This Gram determinant includes the speed along the arc after
            # orthogonal projection away from the seven phase tangents.
            swept_volume = sqrt(np.linalg.det(all_tangents.T @ all_tangents))
            np.testing.assert_allclose(swept_volume, 0.5, atol=2e-15)
            if t == 0 or t == pi / 2:
                assert len(positive) == 6
                np.testing.assert_allclose(positive, np.ones(6), atol=2e-15)
            else:
                assert len(positive) == 8
                normalized = swept_volume / np.prod(positive) * (sin(t)*cos(t))**2
                np.testing.assert_allclose(normalized, 0.5, rtol=2e-10)
    print("Intrinsic arc volume and endpoint ranks passed in all three blocks.")


def radial_integral(radius, qmax, degree, power):
    # Integral of s**(degree+2) * (1-a*s**4)**power up to radius,
    # where qmax = a*radius**4.
    primitive = sum((-1)**j * comb(power, j) * qmax**j / (degree + 3 + 4*j)
                    for j in range(power + 1))
    return radius**(degree + 3) * primitive


def cube_moments(limit, order):
    """Return integrals of g(Q), |u|^2 g(Q), and T(1-Q)_+^2."""
    nodes, weights = leggauss(order)
    nodes, weights = (1 + nodes) / 2, weights / 2
    total = np.zeros(3)
    # In one of 48 sectors, u=(s, s*h*cos(angle), s*h*sin(angle)).
    # The Jacobian is s**2*h. The cut s<=limit applies to the largest
    # coordinate, and the radial sublevel boundary is explicit.
    for angle, weight in zip(pi/4 * nodes, pi/4 * weights):
        k = (sin(angle)*cos(angle))**2
        # The two radial endpoints coincide when h**2+k*h**4=limit**-4.
        split = sqrt(2*limit**-4 / (1 + sqrt(1 + 4*k*limit**-4)))
        end = 1/cos(angle)
        width = log(end/split)
        outer = split * np.exp(width*nodes)
        for h, dh in ((split*nodes, weights*split), (outer, weights*width*outer)):
            a = h**2 * (1 + k*h**2)
            radius = np.minimum(limit, a**(-0.25))
            qmax = a * radius**4
            integrands = np.array([
                radial_integral(radius, qmax, 0, 3),
                (1+h**2) * radial_integral(radius, qmax, 2, 3),
                k*h**4 * radial_integral(radius, qmax, 6, 2)
            ])
            total += weight * (integrands @ (dh*h))
    return 48 * total


def check_cube_matching():
    tables = {}
    for limit in (8, 16, 32, 64):
        moments = cube_moments(limit, 48)
        np.testing.assert_allclose(cube_moments(limit, 32), moments, atol=5e-12, rtol=2e-13)
        tables[limit] = moments

    # Infer the slopes as well as the intercepts from raw positive integrals.
    # No axial-tail subtraction is used inside the quadrature.
    target_b = -135 * gamma(0.75)**3 / (4*gamma(5.25))
    estimates = []
    for limit in (8, 16, 32):
        small, large = tables[limit], tables[2*limit]
        missing_mass_slope = 2*limit*(large[0] - small[0])
        linear_moment_slope = (large[1] - small[1])/limit
        leading_mass = 2*large[0] - small[0]
        finite_part = 2*small[1] - large[1]
        b_from_cube = 0.75 * (1.5*finite_part + 9*large[2])
        estimates.append(b_from_cube)
        print(f"L={limit:2d} to {2*limit:2d}: B={b_from_cube:.10f}")
    # Double the cutoff to reduce the O(L^-3) finite-part error eightfold.
    errors = [abs(estimate - target_b) for estimate in estimates]
    for old, new in zip(errors, errors[1:]):
        assert 7.8 < old/new < 8.2, errors
    assert errors[-1] < 5e-5, errors
    extrapolated = (8*estimates[-1] - estimates[-2])/7
    np.testing.assert_allclose(extrapolated, target_b, atol=1e-9, rtol=0)
    np.testing.assert_allclose([missing_mass_slope, linear_moment_slope],
                               [6*pi/4]*2, rtol=5e-7)
    np.testing.assert_allclose(0.75*leading_mass,
                               9*gamma(0.25)**3/(4*gamma(4.75)), atol=2e-8, rtol=0)
    # The arc and vertex cutoff coefficients carry different ball volumes.
    ball6, ball8 = pi**3/gamma(4), pi**4/gamma(5)
    np.testing.assert_allclose(ball6*missing_mass_slope, 6*ball8, rtol=5e-7)
    print(f"Cube slopes, leading mass, and finite part passed. Extrapolated B={extrapolated:.10f}")


if __name__ == "__main__":
    check_arc_geometry()
    check_cube_matching()

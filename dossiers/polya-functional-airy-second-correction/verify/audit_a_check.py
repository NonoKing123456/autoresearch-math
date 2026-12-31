"""Independent audit of the endpoint limit, plateau penalty and matching domains.

Run with Python, NumPy and SciPy. All reported bounds are evaluations of
variational inequalities by floating-point quadrature, not interval arithmetic.
"""

from math import cos, hypot, pi, sin, sqrt

import numpy as np
from numpy.polynomial.legendre import leggauss
from scipy.integrate import quad
from scipy.optimize import brentq
from scipy.special import ai_zeros, airy


PI2 = pi**2
AIRY_ZERO, NEUMANN_ZERO = (roots[0] for roots in ai_zeros(1)[:2])
SCALE = (4 * PI2)**(1 / 3)
MU = -NEUMANN_ZERO * SCALE**2


def check_asymmetric_tents():
    # Match the decaying Airy solutions and their derivatives at the apex.
    energies = []
    for left in (0.5, 0.1, 0.01, 1e-4, 1e-8, 1e-12):
        slopes = [(2 * PI2 / side)**(1 / 3) for side in (left, 1-left)]

        def mismatch(energy):
            (u, du), (v, dv) = [airy(-energy / k**2)[:2] for k in slopes]
            return slopes[0] * du * v + slopes[1] * dv * u

        # Up to the lower first Dirichlet pole, both Airy branches are nodeless.
        pole = -AIRY_ZERO * min(slopes)**2
        energies.append(brentq(mismatch, 0, pole*(1-1e-10)))

    limit = -AIRY_ZERO * (2 * PI2)**(2 / 3)
    assert abs(energies[0] - MU) < 1e-10
    assert all(x < y for x, y in zip(energies, energies[1:]))
    assert 0 < limit - energies[-1] < 0.005
    print(f"Drifting tent apex: energy {energies[-1]:.6f}, half-line limit {limit:.6f}")


def check_plateaus():
    # Plateau length alpha*q gives potential 4*pi^2*(|t|-alpha/2)_+
    # and first-order torsion cost 2*pi^2*alpha. Match the even cosine
    # to the decaying Airy branch at the right edge of the plateau.
    for alpha in (1e-4, 0.005, 0.1, 1, 5, 32):
        length = alpha / 2

        def mismatch(energy):
            k = sqrt(energy)
            value, derivative = airy(-energy / SCALE**2)[:2]
            return k*sin(k*length)*value + SCALE*cos(k*length)*derivative

        energy = brentq(mismatch, 0, min(MU, (pi / alpha)**2), xtol=1e-14)
        assert energy < MU < energy + 2 * PI2 * alpha
    print("Six compensated plateau penalties positive")


def positive_airy_moment(power):
    return quad(lambda t: t**power * airy(SCALE*t + NEUMANN_ZERO)[0]**2,
                0, np.inf, epsabs=2e-14)[0]


def torsion_factors(d, b):
    # Evaluate J(chi*U) for chi = min(1, distance_to_end/d).
    # In s=2y/(d*h), U/d^2 = h^2*(1-s^2)/8. Gauss quadrature is exact
    # for the polynomial energy densities on each piece, up to roundoff.
    nodes, weights = leggauss(5)
    mean_height = (1+b)/2
    loss = 0.0
    slope = -2*(1-b)
    for left, right, cap in ((0, 0.5-d, False), (0.5-d, 0.5, True)):
        for node, weight in zip(nodes, weights):
            x = (left+right + (right-left)*node)/2
            height = 1+slope*x
            chi, derivative = ((0.5-x)/d, -1/d) if cap else (1.0, 0.0)
            dx_trial = (derivative*height**2*(1-nodes**2)/8
                        + chi*height*slope/4)
            loss_density = (2*height**3*(1-chi)**2
                            + 24*d**2*height*np.dot(weights/2, dx_trial**2))
            loss += (right-left)*weight*loss_density  # both halves
    upper = 1+b*b
    return upper-loss/mean_height, upper


def spectral_bounds(q, b, moment2, moment4):
    # Slice Poincare and 1/(1-z)^2 >= 1+2z+3z^2 give a whole-line
    # lower comparison operator with potential k^3*|t| + beta*t^2.
    # Temple's inequality in its unperturbed Airy state uses the odd
    # Airy eigenvalue as a lower bound on the second eigenvalue.
    k = SCALE*(1-b)**(1/3)
    stretch = SCALE/k
    beta = 12*PI2*(1-b)**2*q
    mean = -NEUMANN_ZERO*k*k + beta*stretch**2*moment2
    gap = -AIRY_ZERO*k*k - mean
    assert gap > 0
    variance = beta**2*stretch**4*(moment4-moment2**2)
    lower = PI2 + q*(mean-variance/gap)

    # A two-dimensional trial with half-profile Ai(k*t+a'_1), zero
    # beyond t=7. Include the longitudinal energy of the varying cosine.
    assert 7*q < 0.5
    def components(t):
        value, derivative = airy(k*t + NEUMANN_ZERO)[:2]
        cutoff = min(1.0, 7-t)
        amplitude = cutoff*value
        derivative = cutoff*k*derivative - (value if t > 6 else 0)
        height = 1-2*(1-b)*q*t
        transverse = (0.25+PI2/12)*(2*(1-b)/height)**2
        return amplitude**2, (q*derivative**2 + amplitude**2*
                               (PI2/height**2 + q**3*transverse))
    norm, energy = [quad(lambda t: components(t)[i], 0, 7, points=[6],
                         epsabs=2e-14, epsrel=4e-14)[0] for i in (0, 1)]
    upper = energy/norm
    assert lower < upper
    return lower, upper


def check_matching_families():
    norm = positive_airy_moment(0)
    m2, m4 = [positive_airy_moment(i)/norm for i in (2, 4)]
    B = 12*PI2*m2
    optimum = MU/(3*PI2)
    for r in (1/128, 1/512, 1/2048, 1/8192):
        epsilon = r**1.5
        intervals = []
        for c in (0, optimum, 2*optimum):
            b = c*r
            def aspect(d):
                return d/(hypot(1, d*b)*hypot(1, d*(1-b)))
            d = brentq(lambda d: aspect(d)-epsilon, epsilon, 2*epsilon,
                       xtol=1e-20)
            assert abs(aspect(d)/epsilon-1) < 1e-13
            q = d**(2/3)
            w_lo, w_hi = spectral_bounds(q, b, m2, m4)
            z_lo, z_hi = torsion_factors(d, b)
            assert 0 < z_lo < z_hi
            lo, hi = [(f-PI2-MU*r)/r**2 for f in (w_lo*z_lo, w_hi*z_hi)]
            target = B - 2*MU*c/3 + PI2*c*c
            # The target is a limit. The finite-r error at either end
            # of the bracket must vanish with r for these test families.
            assert max(abs(lo-target), abs(hi-target)) < 60*r
            intervals.append((lo, hi))
        assert intervals[1][1] < min(intervals[0][0], intervals[2][0])
        print(f"r=1/{round(1/r)} residual bounds "
              + " ".join(f"[{lo:.6f}, {hi:.6f}]" for lo, hi in intervals))
    print(f"Predicted limits {B:.9f}, {B-MU**2/(9*PI2):.9f}, {B:.9f}")


if __name__ == "__main__":
    check_asymmetric_tents()
    check_plateaus()
    check_matching_families()

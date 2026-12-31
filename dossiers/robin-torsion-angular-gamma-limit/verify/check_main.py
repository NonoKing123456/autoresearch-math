"""Numerical checks of PROOF_NOTE.md using only the Python standard library.

Run with python verify/check_main.py. Quadrature and the truncated series are
diagnostics. The proof does not depend on these numerical approximations.
"""

from math import cos, fsum, isclose, pi, sqrt, tan
from random import Random


def F(t, terms=256):
    return fsum(t / (k**3 * (k + t)) for k in range(1, terms + 1))


def density(s, b):
    return pi**3 / (12 * b * s**2) + pi * F(b / s) / s**3


def check_gaps():
    rng = Random(782)
    widest_ratio = 0
    for n in (128, 257, 512):
        samples = [
            [1.0] * n,
            [1.0 if j % 2 else 1e-12 for j in range(n)],
            [n**0.25] + [1.0] * (n - 1),
            [rng.random() ** 3 for _ in range(n)],
        ]
        for weights in samples:
            a = [pi * w / fsum(weights) for w in weights]
            widest_ratio = max(widest_ratio, max(a) / min(a))
            L = fsum(tan(x) for x in a)
            M = fsum(tan(x)**3 for x in a)
            r = sqrt(pi / L)
            c = r*r*(1 + M / (3*L))
            s3, s4, s5 = [fsum(x**p for x in a) for p in (3, 4, 5)]
            assert abs(1 - r - s3 / (6*pi)) < s5
            assert abs(c - 1) < s5
            assert isclose(fsum((pi/(n*x)) * (x/pi) for x in a), 1.0)
            for b in (1e-6, 0.1, 1, 100, 1e7):
                beta = b * n
                A = s3 / (12*beta)
                D = fsum(x**4 * F(beta*x/pi) / pi**3 for x in a)
                integral = fsum(x/pi * density(pi/(n*x), b) for x in a)
                assert isclose(n**3 * (A + D), integral, rel_tol=5e-14)
                assert s4 <= max(12, pi**3 / F(1/pi)) * (A + D)
                geometry = pi*(1-r)/(2*beta) + pi*(1-c)/8
                assert abs(geometry - A) <= 5 * max(a) * (A+D)
    print(f"Geometry and scaling passed. Largest gap ratio {widest_ratio:.2e}")


def check_cosines():
    # Midpoint quadrature of the difference Q-p avoids loss at small a.
    size = 16384
    nodes = [(i+0.5)/size for i in range(size)]
    for a in (0.25, 0.04, 0.002, 0.0001):
        errors = [((a*z)**2 - tan(a*z)**2)/4 for z in nodes]
        for k in (1, 2, 5, 16, 63):
            e_k = 2 * fsum(e*cos(pi*k*z) for e, z in zip(errors, nodes)) / size
            p_k = -a*a*(-1)**k / (pi*k)**2
            assert 0 < e_k / p_k < 2*a*a
    print("Cosine coefficient checks passed.")


def regular_interval(n, b, modes=48, panels=4096):
    """Approximate two-sided test from harmonic polynomials in the polygon.

    For harmonic w the trial energy is the integral of w*dn(w)+beta*(w-Q)^2
    over the sides. Subtracting the integral of (dn(w)+beta*(w-Q))^2/beta
    gives a lower bound by completing the square against any perturbation.
    Use powers of the complex coordinate divided by the circumradius.
    Each power is a multiple of n, so it suffices to integrate one half-side.
    This test uses no strip metric or relaxation of the interfaces.
    """
    a = pi/n
    r = sqrt(a/tan(a))
    beta = b*n
    c = r*r*(1+tan(a)**2/3)
    base = pi*(1-r)/(2*beta)+pi*(1-c)/8
    coeffs = [-r*r*(-1)**k / (n*k)**2 * beta/(beta+n*k/r)
              for k in range(1, modes+1)]
    costs, residuals = [], []
    for j in range(panels):
        t = tan(a)*(j+0.5)/panels
        # A point on the right side is z = r*(1+i*t).
        z = r*complex(1, t)
        step = (cos(a)*complex(1, t))**n
        power = 1.0
        w = -r*r*a*a/12
        dn = 0.0
        for k, coefficient in enumerate(coeffs, 1):
            power *= step
            w += coefficient * power.real
            dn += coefficient*n*k*(power/z).real
        mismatch = w + r*r*t*t/4
        costs.append(w*dn + beta*mismatch*mismatch)
        residuals.append((dn + beta*mismatch)**2 / beta)
    factor = 2*n*r*tan(a)/panels
    upper = n**3*(base + factor*fsum(costs))
    lower = upper - n**3*factor*fsum(residuals)
    return lower, upper


def check_regular():
    print("Regular scaled deficits from harmonic trials (numerical quadrature)")
    for b in (0.1, 1, 10):
        target = pi**3/(12*b) + pi*F(b, 100000)
        distances = []
        for n in (128, 512, 2048):
            lo, hi = regular_interval(n, b)
            print(f"b={b:4g} n={n:4}  [{lo:.7f}, {hi:.7f}]  limit={target:.7f}")
            distances.append(max(abs(lo-target), abs(hi-target))/target)
        assert distances[2] < distances[1] < distances[0]
        assert distances[2] < 0.005


def check_atom():
    # Approximate 0.6*sigma + 0.4*delta_0 by equal-arc averages.
    for b in (1e-3, 1, 1e3):
        limit = density(0.6, b)
        previous = 0
        for count in (1, 2, 8, 64, 1024, 65536):
            energy = ((count-1)*limit + density(0.6+0.4*count, b))/count
            assert previous < energy < limit
            previous = energy
        assert 1 - previous/limit < 2e-5
    print("Singular measure approximation passed.")


if __name__ == "__main__":
    check_gaps()
    check_cosines()
    check_regular()
    check_atom()

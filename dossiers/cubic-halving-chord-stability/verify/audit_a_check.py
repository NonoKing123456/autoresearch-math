"""Run python verify/audit_a_check.py. Requires SymPy, NumPy and mpmath."""
import mpmath as mp
import numpy as np
import sympy as sp
from numpy.polynomial.legendre import leggauss


def certify_width():
    """Certify the excess by two polynomials with positive coefficients."""
    t = sp.Symbol("t")
    # t is half the sum of the two roots; their product is 2t^2 - 1/t.
    width_sq = 4 / t - 4 * t**2
    level = 4 * t**4 - t**-2
    weight = level * (3 - level)
    ratio_sq = (9 - level**2) * sp.diff(width_sq, t)**2 / (
        4 * width_sq * sp.diff(level, t)**2
    )
    excess = sp.cancel((ratio_sq - 1) / weight - sp.Rational(1, 216))
    # (4x+3)/(4x+4) covers [3/4, 1), including the physical open interval.
    linear = sp.Poly(4*t + 3, t, domain=sp.QQ)
    divisor = sp.Poly(4*t + 4, t, domain=sp.QQ)
    for part in sp.fraction(excess):
        poly = sp.Poly(part, t, domain=sp.QQ)
        assert min(poly.transform(linear, divisor).all_coeffs()) > 0
    assert 2*sp.Rational(1, 500) + sp.Rational(9, 4*500**2) < sp.Rational(1, 216)
    eta = sp.Rational(3, 8000)
    assert 9*eta/32 > sp.Rational(1, 10000)
    assert 34*sp.Rational(9, 8)*(1 + 100*sp.Rational(3, 8)*sp.Rational(22, 7)) < 5000
    print("Exact positivity certificate for (4) and the final constant passed.")


def stress_action():
    """Integrate the original action, avoiding cancellation at the two roots."""
    mp.mp.dps = 95
    # F, Y, j all scale as length^4, so set b=1.
    for a in map(mp.mpf, ("0", "1e-18", "0.01", "0.35", "0.9", "0.99999",
                          "0.99999999999999")):
        c = 1 + a + a**2 + a**3
        lam = mp.cbrt(c / 4)
        top = 3 * lam**4
        angular = c*a - a**4
        gap = (lam-a)**2 * (a**2 + 2*a*lam + 3*lam**2)

        def integrand(angle):
            sine, cosine = mp.sin(angle), mp.cos(angle)
            radius = a + (1-a)*sine**2
            # (f(r)-j)=(r-a)(1-r)[r^2+(1+a)r+(1+a+a^2)].
            quadratic = radius**2 + (1+a)*radius + 1+a+a**2
            if a == 0:
                height = c - radius**3
            else:
                height = ((1-a)*sine*cosine / radius
                          * mp.sqrt(quadratic * (c*radius - radius**4 + angular)))
            return 4*(1-a)*sine*cosine*height

        action = mp.quad(integrand, [0, mp.pi/4, mp.pi/2])
        assert abs(top-angular-gap) < mp.mpf("1e-90")
        assert (action/mp.pi-gap)*top/gap**2 >= mp.mpf(9)/16000
    print("Direct action passed at zero radius and at root separation 1e-14.")


def perturbation():
    """Direct half-chord quadrature in physical space; no Fourier multipliers."""
    nodes, weights = leggauss(80)
    offsets = (nodes + 1)*np.pi/2
    starts = 2*np.pi*np.arange(160)/160
    angles = starts[:, None] + offsets
    cubic_ratios = []
    quadratic_coeffs = []
    for eps in (0.04, 0.02):
        chord = (np.pi/4) * (np.exp(1j*(angles + eps*np.cos(2*angles))) @ weights)
        tangent = np.exp(1j*(starts + eps*np.cos(2*starts)))
        corr = max(abs(np.mean(tangent*np.exp(1j*k*starts))) for k in (-1, 1))
        d_sq = 2*(1-corr)
        cubic_ratios.append((1-np.mean(abs(chord)**3))/d_sq**2)
        quadratic_coeffs.append([(np.mean(abs(chord)**p)-1)/eps**2 for p in (2, 4)])
        assert abs(d_sq/eps**2 - 0.5) < 0.0003
    # Evenness gives an O(eps^2) leading error in both ratios.
    assert abs((4*cubic_ratios[1]-cubic_ratios[0])/3 - 136/225) < 2e-6
    extrapolated = (4*np.array(quadratic_coeffs[1])-quadratic_coeffs[0])/3
    assert np.max(abs(extrapolated - np.array([-2/9, 4/9]))) < 2e-6
    print("Physical-space chord integration reproduced the limiting ratio 136/225.")


def discontinuous_tangents():
    """Reverse a circular tangent on two opposite arcs, including arcs of length zero."""
    nodes, weights = leggauss(100)
    for rho in (0, 1e-7, 0.03, np.pi/4, np.pi/2, 2.8, np.pi):
        def primitive(s):
            # Integral from zero of e^(it), with sign reversed for t<rho.
            return (np.expm1(1j*s) - 2*np.expm1(1j*np.minimum(s, rho)))/1j

        moment = 0
        for lo, hi in ((0, rho), (rho, np.pi)):
            s = (lo+hi)/2 + (hi-lo)*nodes/2
            half_chords = primitive(np.pi)/2 - primitive(s)
            moment += (hi-lo)/(2*np.pi) * np.dot(weights, abs(half_chords)**3)
        corr = max(abs(1-2*rho/np.pi), 2*abs(np.sin(rho))/np.pi)
        d_sq = 2*(1-corr)
        assert 1-moment+2e-14 >= d_sq**2/25_000_000
    print("Discontinuous tangents and both circular endpoints passed.")


if __name__ == "__main__":
    certify_width()
    stress_action()
    perturbation()
    discontinuous_tangents()

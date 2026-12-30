"""Numerical checks for PROOF_NOTE.md. Python 3, standard library only.

These are checks of the limiting strip problems, geometry and normalizations.
They do not solve the polygon PDE or supply bounds used in the proof.
"""
from cmath import exp
from math import cos, sin, pi, sqrt, fsum


ZETA3 = 1.2020569031595942854


def check_strip():
    # Free sides admit cos(m*pi*s). A cosine with amplitude a has
    # extension energy m*pi*a^2/2 on the half-strip.
    N = 4096
    s = [(j + 0.5) / N for j in range(N)]
    bubble = [(x*x - x)/4 for x in s]
    slope = [x - 0.5 for x in s]
    ep = ed = 0.0
    for m in range(1, 257):
        coeff = [2*cos(m*pi*x)/N for x in s]
        a = fsum(x*y for x, y in zip(coeff, bubble))
        b = fsum(x*y for x, y in zip(coeff, slope))
        if m % 2:
            assert abs(a) < 1e-14
        else:
            assert abs(b) < 1e-14
        ep += m*pi*a*a/2
        ed += m*pi*b*b/2
    # The odd cosine coefficients for the slope are -4/(pi*m)^2.
    assert abs(ep / (ZETA3/(16*pi**3)) - 1) < 4e-5
    assert abs(2*ed / (14*ZETA3/pi**3) - 1) < 4e-5
    print(f"Quadrature gives C* = {ep:.10f}, limiting J_dd = {2*ed:.8f}")
    return ep


def check_geometry():
    # Compare (2) to direct intersection of the ray with a Cartesian chord.
    for ell in (0.03, 0.2, 1.1, 2.8):
        for d in (-0.3, 0.0, 0.7):
            left = exp(-d)
            right = exp(d + 1j*ell)
            for i in range(33):
                s = i/32
                ray = exp(1j*s*ell)
                edge = right-left
                radius = (left.conjugate()*edge).imag/(ray.conjugate()*edge).imag
                formula = sin(ell)/(sin((1-s)*ell)*exp(d)+sin(s*ell)*exp(-d))
                assert abs(radius-formula) < 1e-13


def check_modes():
    # A complex unit Fourier mode contains both real tests. Its trace
    # is determined by one edge, including the alternating case.
    for n in (15, 16, 31, 32, 63, 64, 127, 128, 511, 512):
        h = 2*pi/n
        for k in range(1, n//2 + 1):
            z = exp(1j*k*h)
            kappa = abs(z-1)/h
            assert 2*k/pi - 1e-12 <= kappa <= k + 1e-12
            trace_sq = 0.0
            for j in range(64):
                s = (j+0.5)/64
                # Direct radial derivative of q from the chord formula.
                u, v = sin(h*(1-s)), sin(h*s)
                f = 0.5*sin(h)**2*(u+v*z)/(u+v)**3
                linear = 0.5*((1-s)+s*z)
                assert abs(f-linear) <= h*h
                trace_sq += abs(f)**2/64
            assert trace_sq > 0.07
            # Fourier coefficients of the periodic piecewise linear
            # interpolant are sinc^2 at indices m=k+jn, zero elsewhere.
            modes = (k+j*n for j in range(-60, 61))
            energy = (pi/2)*fsum(
                abs(m)*(sin(pi*m/n)/(pi*m/n))**4 for m in modes
            )
            ratio = energy / (pi*k/2)
            assert 0.32 < ratio < 1.001
            if n >= 511 and k <= 3:
                assert abs(ratio - 1) < 0.0003
    print("Chord traces and flat interpolant energies passed for all sampled modes.")


def check_projection_and_scaling(cell):
    for n in (31, 64, 257, 1024, 4096):
        h = 2*pi/n
        b = [0.8*cos(j*h) + 0.6*sin(j*h) for j in range(n)]
        # Cartesian velocities of the pure tangential mode. Removing
        # translations amounts to subtracting the vector average.
        velocities = [1j*exp(1j*j*h)*x for j, x in enumerate(b)]
        center = sum(velocities)/n
        projected = fsum(abs(v-center)**2 for v in velocities)
        assert abs(projected/fsum(x*x for x in b)-0.5) < 1e-12
        # Second difference of the leading cyclic energy, evaluated
        # directly on perturbed edge widths.
        def leading(t):
            return (8/pi)*cell*fsum(
                (h+t*(b[(j+1) % n]-b[j]))**4 for j in range(n)
            )
        t = 0.0005
        curvature = (leading(t)+leading(-t)-2*leading(0))/t**2
        scaled = n**4*curvature/projected
        print(f"n={n:4d}  projected leading energy curvature x n^4 = {scaled:.6f}")
    assert abs(scaled/(192*ZETA3)-1) < 4e-5
    print(f"Target 192 zeta(3) = {192*ZETA3:.6f}")


if __name__ == "__main__":
    check_geometry()
    cell = check_strip()
    check_modes()
    check_projection_and_scaling(cell)

"""Independent physical-space checks. Run python -I -S verify/audit_a_check.py.

The diagonal test uses a projected 3D ball autocorrelation and the heat
kernel of the higher transverse modes. The transition test integrates the
free resolvent difference with the odd image charge present. Neither test
uses the disk Fourier transform or a numerical implementation of K0.
"""

import math


GAMMA = 0.57721566490153286061
B = 2 * math.exp(-GAMMA)
# Positive abscissas and weights of the eight-point Gauss-Legendre rule.
RULE = ((0.1834346424956498, 0.3626837833783620),
        (0.5255324099163290, 0.3137066458778873),
        (0.7966664774136267, 0.2223810344533745),
        (0.9602898564975363, 0.1012285362903763))


def nodes(left, right, panels):
    half = (right - left) / (2 * panels)
    for j in range(panels):
        mid = left + (2*j + 1)*half
        for x, weight in RULE:
            yield mid - half*x, half*weight
            yield mid + half*x, half*weight


def higher_mode_density(u):
    # t = u^2 in the heat integral for the inverse transform of
    # 2*pi*sum_{n>=2} n^2/(|p|^2+n^2-1)^2. Remove the continuum density
    # sqrt(pi)/(4*u^2), whose heat integral is pi/(4*r).
    c = math.sqrt(math.pi)/4
    if u <= 0.5:
        # Differentiate the Poisson summation identity for the Gaussian.
        # The terms indexed by |k|>=2 have exponent at most -16*pi^2.
        w = (math.pi/u)**2
        image = 2*(1-2*w)*math.exp(u*u-w)
        return c*(math.expm1(u*u) + image)/(u*u) - u
    modes = math.fsum(n*n*math.exp(-(n*n-1)*u*u)
                      for n in range(2, math.ceil(8/u)+2))
    return u*modes - c/(u*u)


def regular_kernel(r, panels):
    # Resolve the moving boundary layer at u of order r. At u>=6 the
    # discarded discrete modes are O(exp(-108)); integrate the continuum
    # tail analytically.
    edges = [0, 0.5, 1, 2, 4, 6]
    if r > 0:
        u = r/4
        while u < 0.5:
            edges.append(u)
            u *= 4
    edges.sort()
    value = math.fsum(w*higher_mode_density(u)*math.exp(-(r/(2*u))**2)
                      for lo, hi in zip(edges, edges[1:])
                      for u, w in nodes(lo, hi, panels))
    tail = math.pi*math.erf(r/12)/(4*r) if r else math.sqrt(math.pi)/24
    return value - tail


def disk_difference(a, panels):
    # The model log scale uses a nonzero allowed O(1/a) perturbation.
    # The ball overlap volume gives density 3*s^2*(4+s)*(2-s)^2/16
    # for the length s of the 3D difference. Its projected length is
    # s*sin(theta), with folded polar angle density sin(theta).
    ell = 3*math.pi**2/(4*a**3) - 0.25/a
    terms = []
    for s, ws in nodes(0, 2, panels):
        radial_weight = ws * 3*s*s*(4+s)*(2-s)**2/16
        for theta, wt in nodes(0, math.pi/2, panels):
            sine = math.sin(theta)
            r = a*s*sine
            smooth = math.pi/(4*r) + regular_kernel(r, panels)
            # Coefficient of q^2 in the first mode, retaining log(1/q).
            pole = -(r*r/4)*(ell + 1 + math.log(B/r))
            terms.append(radial_weight*wt*sine*(smooth + pole))
    return math.fsum(terms)


def check_diagonal():
    assert abs(regular_kernel(0, 4) + 3/8) < 5e-13
    previous = math.inf
    for a in (1/16, 1/64, 1/256, 1/1024):
        value = disk_difference(a, 2)
        drift = abs(value - disk_difference(a, 3))
        error = abs(value + 3/8)
        assert drift < 2e-7 and error < previous, (a, value, drift)
        previous = error
        print(f"a={a:.8f}  diagonal quotient={value:.9f}  mesh drift={drift:.2g}")
    assert previous < 5e-4


def odd_increment_over_y2(y2):
    # K0(y)-log(b/y) = (1/2) int_0^inf (1-exp(-1/(4v)))*
    # (1-exp(-y^2*v)) dv/v. This follows directly by taking the
    # difference of massive and massless planar heat resolvents at
    # distances 0 and 1. Put x=log(v) and divide before integration.
    turning = -math.log(y2)
    edges = [-40, 0, turning, turning+40]
    total = []
    for lo, hi in zip(edges, edges[1:]):
        for x, weight in nodes(lo, hi, math.ceil((hi-lo)/2)):
            v = math.exp(x)
            z = y2*v
            image = -v*math.expm1(-0.25/v)
            total.append(0.5*weight*image*(-math.expm1(-z)/z))
    return math.fsum(total)


def check_transition():
    # Probe on both sides of the limiting root. Test the interaction
    # independently of the single-disk contribution checked above.
    for t in (0.38, 0.875):
        root = math.exp(2*GAMMA)*(t - 3/8)
        for factor in (0.8, 1.2):
            s = factor*root
            previous = math.inf
            for ell in (32, 80, 200):
                k2 = math.exp(-2*ell)
                scaled_y2 = B*B*s/ell*math.exp(2*t*k2)
                increment = scaled_y2*odd_increment_over_y2(k2*scaled_y2)
                relative_error = abs(increment/(s*math.exp(-2*GAMMA)) - 1)
                assert relative_error < previous
                previous = relative_error
                sign_probe = 3/8 - t + increment
                assert sign_probe*(factor - 1) > 0, (ell, t, factor, sign_probe)
            assert previous < 0.04
            print(f"t={t:g}  s/root={factor:g}  interaction relative error={previous:.3g}")


if __name__ == "__main__":
    check_diagonal()
    check_transition()

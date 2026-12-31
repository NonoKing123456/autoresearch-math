"""Numerical cross-checks for PROOF_NOTE.md using only the Python standard library.

Compute the section by radial integration on cube faces, independently
of the boundary integral in the proof. These checks are not used as proofs.
"""
from functools import lru_cache
from itertools import product
from math import cos, cosh, exp, fsum, gamma, log, pi, prod, sqrt, tanh


@lru_cache(None)
def legendre_rule(order):
    """Gauss-Legendre nodes and weights on [-1, 1] for even orders."""
    assert order >= 4 and order % 2 == 0

    def polynomial(x):
        prev, value = 1., x
        for k in range(2, order + 1):
            prev, value = value, ((2*k-1)*x*value - (k-1)*prev)/k
        return value, order*(prev - x*value)/(1 - x*x)

    rule = []
    for i in range(1, order//2 + 1):
        x = cos(pi*(i - 0.25)/(order + 0.5))
        for _ in range(20):
            value, derivative = polynomial(x)
            step = value/derivative
            x -= step
            if abs(step) < 3e-16:
                break
        else:
            raise ArithmeticError("Gauss-Legendre root failed to converge")
        _, derivative = polynomial(x)
        weight = 2/((1 - x*x)*derivative**2)
        rule.extend([(-x, weight), (x, weight)])
    for degree in (0, 2, 4, 2*order - 2):
        assert abs(fsum(w*x**degree for x, w in rule) - 2/(degree+1)) < 1e-13
    return tuple(rule)


@lru_cache(None)
def grid(m, order):
    return tuple((tuple(x for x, _ in point), prod(w for _, w in point))
                 for point in product(legendre_rule(order), repeat=m))


def section(p, h, z, order):
    """Integrate over the 2k faces in (r, x_tail) space, k = m+1."""
    k = len(z) + 1
    # Opposite faces contribute equally. Integrating the radial Jacobian
    # rho^(k-1) up to power^(-1/p) gives power^(-k/p) / k.
    def radial(r, s, tail_power):
        shift = (h*r + s) / p
        power = abs(r + shift)**p + abs(r - shift)**p + tail_power
        return power**(-k/p)

    a = z[0] / sqrt(2)
    if k == 2:
        def faces(x):
            return radial(1., a*x, abs(x)**p) + radial(x, a, 1.)
    elif k == 3:
        b = z[1] / sqrt(2)

        def faces(x, y):
            yp = abs(y)**p
            return (radial(1., a*x + b*y, abs(x)**p + yp)
                    + radial(x, a + b*y, 1. + yp)
                    + radial(x, a*y + b, 1. + yp))
    else:
        raise ValueError("Section checks cover tail dimensions one and two")
    total = 2 * fsum(w * faces(*point) for point, w in grid(k-1, order)) / k
    volume = (2 * gamma(1 + 1/p))**k / gamma(1 + k/p)
    return sqrt(2) * sqrt(1 + (h*h + sum(a*a for a in z))/p**2) * total / volume


def limit(h, z):
    def integrand(point):
        shift = fsum(a * x for a, x in zip(z, point)) / sqrt(2)
        return log(cosh(h + shift))
    return sqrt(2) * fsum(w * integrand(x) for x, w in grid(len(z), 48)) / 2**len(z)


def cases(m, t):
    for share in (1., 0.25, 1e-4):
        yield t * sqrt(share), [t * sqrt((1 - share)/m)] * m
    if m == 2:
        for skew in (1., 0.5, 0.01):
            yield 0., [t * sqrt((1 + skew)/2), -t * sqrt((1 - skew)/2)]
        yield -0.6*t, [0., -0.8*t]


def check_gaussian_bound():
    """Check (21) by integrating the Gaussian and uniform laws separately."""
    def gaussian(t, order):
        # By symmetry integrate over [0,10]. Beyond 10, log cosh(x) <= |x|
        # bounds the omitted contribution by 2*t*exp(-50)/sqrt(6*pi).
        return 10/sqrt(pi) * fsum(
            w * exp(-g*g/2) * log(cosh(t*g/sqrt(6)))
            for x, w in legendre_rule(order) for g in [5*(x+1)])

    count = 0
    for t in (0.025, 0.25, 1., 3.):
        target = gaussian(t, 96)
        assert abs(target - gaussian(t, 64)) < 1e-13
        alpha = 3*sqrt(2) / (16*cosh(2*t)**2)
        beta = sqrt(2) * tanh(2*t) / (360*2*t*cosh(2*t)**2)
        for m in (1, 2):
            flat = [t/sqrt(m)] * m
            for h, z in [(0., flat), *cases(m, t)]:
                bound = alpha*h*h/2 + beta*fsum(x**4 for x in z)/4
                assert limit(h, z) - target > bound + 1e-13, (t, h, z)
                count += 1
    print(f"Gaussian deficit (21) passed {count} comparisons")


def check_sections():
    for p in (48.5, 96., 192.5):
        minimum = float("inf")
        worst_error = 0.
        worst_change = 0.
        for m in (1, 2):
            ball = sqrt(2) * 2**(-1/p)
            assert abs(section(p, 0, [0.]*m, 180) - ball) < 1e-11
            for t in (0.25, 1., 3.):
                flat = [t/sqrt(m)] * m
                top = section(p, 0, flat, 180)
                flat_limit = limit(0, flat)
                assert abs(section(p, 0, [-a for a in flat], 180) - top) < 1e-12
                alpha = 3*sqrt(2) / (16*cosh(2*t)**2)
                beta = sqrt(2) * tanh(2*t) / (360*2*t*cosh(2*t)**2)
                for h, z in cases(m, t):
                    value = section(p, h, z, 180)
                    change = p * abs(value - section(p, h, z, 144))
                    gap = p * (top - value)
                    mean = sum(a*a for a in z)/m
                    variance = sum((a*a - mean)**2 for a in z)
                    penalty = h*h + variance
                    f = limit(h, z)
                    assert f - flat_limit >= alpha*h*h + beta*variance/2 - 1e-13
                    assert gap > max(10 * change, min(alpha/2, beta/4)*penalty)
                    minimum = min(minimum, gap / penalty)
                    worst_error = max(worst_error, abs(p*(ball - value) - f))
                    worst_change = max(worst_change, change)
        print(f"p={p:5.1f}  min gap/penalty={minimum:.7f}  "
              f"max p*error={p*worst_error:.6f}  "
              f"max scaled quadrature change={worst_change:.2e}")
        assert p*worst_error < 25


def check_tail_quotient():
    # At (y1,y2)=(0,0) use the exact fourth derivative of the convolution.
    # Integrating by parts twice gives K'''' = -16 sqrt(2) int (B'')^2/(p^3 C_p).
    # B''(x)=p^2 x^(2p-2) B(x) - p(p-1)x^(p-2) B(x) for x>0.
    target = sqrt(2)/180
    for p in (48.5, 192.5, 1000., 10000.):
        def integral(a):
            r = (a+1)/p
            return 2*gamma(r)*2**(-r)/p

        norm = 2*gamma(1 + 1/p)
        square = (p**4 * integral(4*p-4) - 2*p**3*(p-1) * integral(3*p-4)
                  + p**2*(p-1)**2 * integral(2*p-4))
        fourth = -16*sqrt(2)*square / (p**3*norm)
        m2 = gamma(3/p)/gamma(1/p)
        m4 = gamma(5/p)/gamma(1/p)
        quotient = fourth * (m4 - 3*m2*m2) / 48
        assert quotient > 0 and abs(quotient - target) < 0.1/p
        print(f"p={p:7.1f}  origin quotient={quotient:.9f}  limit={target:.9f}")


if __name__ == "__main__":
    check_gaussian_bound()
    check_sections()
    check_tail_quotient()

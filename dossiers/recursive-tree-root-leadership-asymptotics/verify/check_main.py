"""Deterministic numerical checks for PROOF_NOTE.md. Python standard library only."""
from decimal import Decimal as Dec, localcontext
from math import e, exp, expm1, floor, fsum, isclose, lgamma, log, log1p, sqrt


def check_strict_gap():
    # Parameterize stationary points of L(q exp(z))/z by the odds d.
    # Check the untransformed inequality (13) with high precision at both ends.
    with localcontext() as ctx:
        ctx.prec = 100
        one = Dec(1)
        for exponent in range(-30, 31):
            d = Dec(10) ** exponent
            z = (one + d).ln() / d
            r = z + (one + one / d).ln()
            lhs = (r.exp() - one) * (-(one - (z - r).exp()).ln()) / one.exp()
            assert lhs > z, (d, lhs, z)
    for r in [1e-16, 1e-10, 0.0001, 0.1, 0.5, 1, 2, 5, 10, 20, 30]:
        for j in range(1000):
            z = r * j / 1000
            log_tail = -log(-expm1(z-r)) if r-z < 0.5 else -log1p(-exp(z-r))
            assert expm1(r) * log_tail / e > z, (r, z)
    a0 = 0.0001
    assert (1 - 1.2*a0) * exp(-0.05) > 0.95
    assert exp(0.95)/2 - 1.2 - 1.2*a0*exp(0.95)/2 > 0.08
    print("Strict gap and small-q coefficients passed")


def check_geometric_bound():
    # Compute log E[(aY-h+1)_+] exactly by geometric memorylessness.
    # Include thresholds at and immediately around lattice points.
    for a in [1e-5, 0.0001, 0.01, 0.1, 0.75]:
        for av in [a, sqrt(a), (1+a)/2, 1-1e-12]:
            rate = -log1p(-av)/a
            for z in [0.01, 1-1e-11, 1, 1+1e-11, 5, 1000, 10000.25]:
                cutoff = a*z
                k = floor(cutoff / a)
                exact = k*log1p(-av) + log(a/av + (a*k-cutoff))
                upper = -(cutoff-a)*rate - log(rate)
                assert exact <= upper + 1e-9, (a, av, z, exact, upper)
    print("Geometric bound (16) passed")


def midpoint(f, lo, hi, n=16000):
    step = (hi-lo)/n
    return step * fsum(f(lo+(i+0.5)*step) for i in range(n))


def check_intensity():
    # Integrate directly in z=ps centered at the stationary point.
    for p in (1/50, 1/500, 1/5000, 1/50000):
        b = exp(p*lgamma(1+1/p))
        for y in (-1.25, 0, 1.25):
            h = b+y
            z0 = -log(p*h)
            def density(z):
                return exp(z/p-h*exp(z))/p
            exact = exp(-log1p(y/b)/p)
            for power in (0, 1):
                measured = midpoint(lambda z: density(z)*exp(power*z),
                                    z0-16*sqrt(p), z0+16*sqrt(p))
                assert isclose(measured, exact/(p*h)**power, rel_tol=2e-9)
        band = midpoint(lambda z: exp(z/p-b*exp(z))/p, 0.95, 1.05)
        if p <= 1/500:
            assert band > 0.5
        print(f"p={p:.5g}, b={b:.9g}, mass in band={band:.9g}")
    print("Terminal intensity and density passed")


def check_final_integral():
    for k in (1, 1.01, 3, 10, 1e5, 1e12):
        def integrand(x):
            return exp(-x-(1+1/e)*log1p(k*exp(-e*x)))
        integral = midpoint(integrand, -25, 55)
        assert isclose(integral, k**(-1/e), rel_tol=1e-12)
    print("Final integral passed")


if __name__ == "__main__":
    check_strict_gap()
    check_geometric_bound()
    check_intensity()
    check_final_integral()

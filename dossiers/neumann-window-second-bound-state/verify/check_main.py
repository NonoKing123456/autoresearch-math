"""Scalar checks for PROOF_NOTE.md using only the Python 3 standard library.

Run python3 -I -S verify/check_main.py. No PDE discretization is involved.
"""

import math
from decimal import Decimal, localcontext


def gauss_legendre(n):
    """Gauss nodes and weights on (-1, 1) for even n."""
    def polynomial(x):
        prev, cur = 1.0, x
        for k in range(2, n + 1):
            prev, cur = cur, ((2*k - 1)*x*cur - (k - 1)*prev) / k
        return cur, n * (prev - x*cur) / (1 - x*x)

    assert n % 2 == 0
    for i in range(1, n//2 + 1):
        x = math.cos(math.pi * (i - 0.25) / (n + 0.5))
        for _ in range(20):
            value, derivative = polynomial(x)
            step = value / derivative
            x -= step
            if abs(step) < 3e-16:
                break
        else:
            raise ArithmeticError("Legendre root iteration failed")
        _, derivative = polynomial(x)
        weight = 2 / ((1 - x*x) * derivative**2)
        yield -x, weight
        yield x, weight


RULE = tuple(gauss_legendre(40))


def integrate(func, edges):
    return math.fsum(
        (hi - lo)/2 * weight * func((hi + lo + (hi - lo)*x)/2)
        for lo, hi in zip(edges, edges[1:]) for x, weight in RULE
    )


def check_pole_normalization():
    # Integrate 1/(x^2+y^2+q^2) on the unit disk by Cartesian slices.
    # Integrate y exactly in the first quadrant, then put x = sin(u).
    for k in (0, 4, 20, 100):
        q = 2.0**(-k)

        def slice_integral(u):
            height = math.cos(u)
            scale = math.hypot(math.sin(u), q)
            return height * math.atan(height / scale) / scale

        edges = [0.0] + [2.0**j for j in range(-k, 1)] + [math.pi / 2]
        area = 4 * integrate(slice_integral, edges)
        pole = -2 * math.pi * area / (2 * math.pi)**2
        expected = math.log(q) - 0.5 * math.log1p(q*q)
        assert math.isclose(pole, expected, rel_tol=2e-14), (q, pole, expected)
    print("Cartesian disk integral confirms the pole normalization.")


def disk_transform(p):
    if abs(p) < 0.5:
        # Taylor series avoids cancellation in sin(p) - p*cos(p).
        total = term = 1.0
        for k in range(1, 9):
            term *= -p*p / (2*k * (2*k + 3))
            total += term
        return total
    return 3 * (math.sin(p) - p * math.cos(p)) / p**3


def check_disk():
    # Direct polar Fourier integrals, independent of the marginal argument.
    edges = [math.pi*j for j in range(33)]
    radius = edges[-1]

    def tail(n):
        # Integrate exp(2ip) p^(-n) by parts from radius to infinity.
        # The boundary phase is one. Stop after sixteen integrations.
        result = 0j
        for j in reversed(range(n, n+16)):
            result = (j*result - radius**(-j)) / 2j
        return result

    def integral(power):
        core = integrate(lambda p: p**power * disk_transform(p)**2, edges)
        n = 4 - power
        rest = (radius**(1-n)/(n-1) + radius**(-1-n)/(n+1)
                + tail(n).real - 2*tail(n+1).imag - tail(n+2).real)
        return (core + 4.5*rest) / (2*math.pi)

    p0, j0 = integral(2), integral(0)
    # Use u = sqrt(1-r^2) to remove the endpoint singularity.
    mass = integrate(lambda u: 3*u*u, [0, 1])
    moment = integrate(lambda u: 3*u*u*(1-u*u), [0, 1])
    s0 = 2 * mass * moment
    print("P, J, S", *(f"{v:.12g}" for v in (p0, j0, s0)))
    assert abs(p0 - 3/4) < 1e-14
    assert abs(j0 - 3/10) < 1e-14
    assert abs(s0 - 4/5) < 1e-14
    assert abs(j0/2 - p0*s0/4) < 1e-14


def smooth_derivative(p):
    """Evaluate h'(p^2) with the first transverse pole removed."""
    if p <= 1:
        # Differentiate (2) starting at n=2 to avoid p^(-4) cancellation.
        # The tail after N is the sum of n^-2 + 2(1-p^2)n^-4 + O(n^-6).
        # Euler-Maclaurin gives the following terms through order N^-3.
        limit = 4096
        d = 1 - p*p
        modes = math.fsum(n*n / (n*n - d)**2 for n in range(2, limit+1))
        tail = 1/limit - 0.5/limit**2 + (1/6 + 2*d/3)/limit**3
        return (2/math.pi) * (modes + tail)
    # Use only negative exponentials for large frequencies.
    w = math.sqrt(p*p - 1)
    decay = math.exp(-2*math.pi*w)
    return ((1 + decay)/(2*w*(1 - decay))
            - 2*math.pi*decay/(1 - decay)**2 - 2/(math.pi*p**4))


def check_finite_part():
    # Integrate the subtracted symbol with the disk Fourier weight in (15).
    previous = math.inf
    for k in (3, 6, 9, 12):
        a = 2.0**(-k)
        endpoints = [0] + [2**j for j in range(k + 7)]
        value = (math.pi/2) * integrate(
            lambda p: (p*smooth_derivative(p) - 0.5)*disk_transform(a*p)**2,
            endpoints,
        )
        print(f"a = 2^-{k}, finite part {value:.12g}")
        error = abs(value + 3/8)
        assert error < previous
        previous = error
    assert previous < 0.0002


GAMMA = Decimal("0.577215664901532860606512090082402431042159335939923598805767")


def k0(y):
    # Full convergent K0 series, with H_k the kth harmonic number.
    # The independent audit script instead uses the defining integral.
    log_term = (2/y).ln() - GAMMA
    z = y*y / 4
    total = log_term
    weight, harmonic = Decimal(1), Decimal(0)
    for k in range(1, 100):
        weight *= z / (k*k)
        harmonic += Decimal(1) / k
        updated = total + weight * (log_term + harmonic)
        if updated == total:
            return total
        total = updated
    raise ArithmeticError("K0 series did not converge")


def check_transition():
    # Use the same gamma in b and K0. Enough precision is needed to
    # subtract quantities of order ell and resolve exp(-2*ell).
    for length in (16, 64, 160):
        with localcontext() as ctx:
            ctx.prec = 2*length + 50
            ell = Decimal(length)
            b = 2*(-GAMMA).exp()
            kappa = (-ell).exp()
            t = Decimal("0.625")
            distance = b/kappa * (t*kappa**2).exp()
            root = (2*GAMMA).exp() * (t - Decimal(3)/8)
            for factor in (Decimal("0.5"), Decimal("1.5")):
                s = factor * root
                q = kappa**2 * (s/ell).sqrt()
                delta = (q.ln() + k0(q*distance) - (b/distance).ln()) / kappa**2
                predicted = (-2*GAMMA).exp() * s
                assert abs(delta/predicted - 1) < (2 + ell.ln())/ell
                assert (Decimal(3)/8 - t + delta)*(factor - 1) > 0
                print(f"ell = {length}, s/root = {factor}, "
                      f"relative scale {delta/predicted:.10g}")


if __name__ == "__main__":
    check_pole_normalization()
    check_disk()
    check_finite_part()
    check_transition()
    print("All checks passed.")

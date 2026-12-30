"""Run with python -IS verify/check_main.py (Python 3 standard library).

Exact rational certification of the rank table, then independent numerical
quadratures for the Gaussian kernels in PROOF_NOTE.md. No project imports.
"""
from fractions import Fraction as F
import math


def atan_partial(q, n):
    return sum(F((-1)**j, (2*j+1)*q**(2*j+1)) for j in range(n+1))


def rank_checks():
    p, q = F(314159, 100000), F(314160, 100000)
    assert p < 16*atan_partial(5, 5) - 4*atan_partial(239, 2)
    assert 16*atan_partial(5, 6) - 4*atan_partial(239, 1) < q

    def sequence(pi):
        b = [0, F(1), 4/pi]
        for k in range(3, 13):
            b.append(k*b[k-2]/(k-1))
        return b

    low, high = sequence(q), sequence(p)
    def maximum(x):
        return x + max(F(0), x-2)**2/4
    gaps = [low[k+1]-maximum(high[k]) for k in range(1, 11)]
    table = [int(g*1000) for g in gaps]
    assert table == [273,226,197,177,162,149,131,105,72,34]
    assert all(1000*g > n for g, n in zip(gaps, table))
    assert high[12] < maximum(low[11])  # limit of this comparison
    print("Certified gap lower bounds in thousandths", table)


def density_constant(r):
    return math.gamma(r/2)/(math.sqrt(math.pi)*math.gamma((r-1)/2))


def average_abs(b, a, d):
    """E|b+a*w_1| for uniform w on S^(d-1), a,b nonnegative."""
    if b >= a:
        return b
    # Pair opposite coordinates, then integrate max(b, a*sin(t))
    # against 2*alpha_d*cos(t)**(d-2) on [0, pi/2].
    s = b/a
    c = math.sqrt((1-s)*(1+s))
    # I[k] is the integral of cos(t)**k from 0 to asin(s).
    I = [math.asin(s), s]
    for k in range(2, d-1):
        I.append((s*c**(k-1) + (k-1)*I[k-2])/k)
    return 2*density_constant(d)*(b*I[d-2] + a*c**(d-1)/(d-1))


def kernel(v, r):
    """Approximate K(v) for nonnegative v. Only used for numerical checks."""
    if v <= 20:
        # Kummer transformation of -(r-1) * 1F1((r+1)/2, 1/2, -x).
        # The transformed series terminates for even r. For odd r the
        # terms have constant sign after the first few and decay for j>x.
        x = v*v/2
        terms = [math.exp(-x)]
        for j in range(600):
            term = terms[-1] * (j-r/2) * x / ((j+0.5)*(j+1))
            terms.append(term)
            if term == 0 or (j > x+10 and abs(term) < 1e-32):
                break
        else:
            raise ArithmeticError("Kummer series did not converge")
        return -(r-1)*math.fsum(terms)

    # Use 12 boundary terms from the expansion in Section 4.
    # Even ranks have only an exponentially small Gaussian derivative.
    if r % 2 == 0:
        return 0.0
    Z = 2**((r-3)/2)*math.gamma((r-1)/2)
    term = (-1)**((r-1)//2)*math.factorial(r)/Z/v**(r+1)
    total = term
    for j in range(1, 12):
        term *= (r+2*j-1)*(r+2*j)/(2*j*v*v)
        total += term
    return total


def open_rule(n):
    """Fejer's first quadrature rule on [0,1], avoiding both endpoints."""
    nodes = []
    for i in range(n):
        t = math.pi*(i+0.5)/n
        w = (1-math.fsum(2*math.cos(2*k*t)/(4*k*k-1)
                         for k in range(1, n//2+1)))/n
        nodes.append(((1+math.cos(t))/2, w))
    for degree in (0, 1, 2, 10):
        moment = math.fsum(w*x**degree for x, w in nodes)
        assert abs(moment-1/(degree+1)) < 1e-14
    return nodes


def kernel_checks(r):
    d, alpha = r-1, density_constant(r)
    c = 2*alpha/d
    worst = 0.
    scaled_variances = []
    nodes = open_rule(64)
    for L in (2, 5, 16):
        def average(f, split=0.):
            # z=sin(theta). Split at the kink of average_abs and at
            # the natural scales of the belt and cap. The square change
            # of variable smooths the left side of the kink for d=2.
            end = math.pi/2
            points = sorted({0., split, 1/L, math.atan(4/L),
                             math.atan(20/L), end-1/L, end})
            terms = []
            for lo, hi in zip(points, points[1:]):
                for x, w in nodes:
                    theta = hi-(hi-lo)*x*x
                    z, t = math.sin(theta), math.cos(theta)
                    weight = 4*alpha*w*(hi-lo)*x*t**(r-2)
                    g = kernel(L*z/t, r)/(2*alpha*t**(r+1))
                    terms.append(weight*f(z, t, g))
            return math.fsum(terms)

        def H(s):
            if s == 0:
                return 0.
            return s*math.exp(-0.5*L*L*(1-s*s)/(s*s))

        mean = average(lambda z, t, g: g)
        cap = average(lambda z, t, g: H(z))
        worst = max(worst, abs(c*L*L*mean-cap))
        scaled_variances.append(L*average(lambda z, t, g: (g-mean)**2))
        for s in (0., .2, .75, .95, L/math.sqrt(1+L*L), 1.):
            y = math.sqrt(1-s*s)
            integral = average(lambda z, t, g: g*average_abs(s*z, y*t, d),
                               math.acos(s))
            worst = max(worst, abs(L*L*integral-H(s)))
    print(f"r={r:2d}   max absolute residual={worst:.2e}   "
          f"L Var(g)={[round(x, 4) for x in scaled_variances]}")
    assert worst < 2e-8
    assert min(scaled_variances) > 0.


if __name__ == "__main__":
    rank_checks()
    for rank in range(3, 12):
        kernel_checks(rank)

"""Exact integer checks of both polynomial signs in PROOF_NOTE.md."""
from itertools import product
from math import log, sqrt, isclose

class Poly(tuple):
    """Integer coefficients in ascending order, with no trailing zeros."""
    def __add__(self, other):
        out = [0] * max(len(self), len(other))
        for p in (self, other):
            for i, c in enumerate(p):
                out[i] += c
        while out and not out[-1]:
            out.pop()
        return Poly(out)

    def __mul__(self, other):
        if isinstance(other, int):
            other = Poly([other])
        out = [0] * (len(self) + len(other) - 1)
        for i, a in enumerate(self):
            for j, b in enumerate(other):
                out[i+j] += a*b
        return Poly(out)

    __rmul__ = __mul__

    def __sub__(self, other):
        return self + (-1)*other


def h(n, m):
    return 2*(n-m), n+m


def upper(n, m):
    return (n-m)*(n*n + 10*n*m + m*m), 6*n*m*(n+m)


def polynomial_checks():
    w, z = Poly([5, 5]), Poly([5, 2])
    p = w*w + z*z
    b = 2*w*(w-z)
    a, r = 2*p-b, 2*w*(w+z)
    d, e = p+4*b, 3*b
    c = a*d-e*p
    t = (p+a)*d
    u = upper(p*r+(r+p)*b, p*r)
    common = [(-1*c, h(c, a*d)), (-2*p*d, u)]
    g = [(b*d+e*p, h(r*r*d, p*p*(d+3*p))),
         (2*b*d, h(d+e, d)), (-2*b*e, (Poly([1]), Poly([1])))] + common
    j = [(e*p+2*b*d, h(r, p)), (e*p-t, upper(t, t-e*p))] + common
    # Check every reported entry of the coefficient table in Section 9.
    cases = [(g, 24, 28, 2, 393884330772775989961728000),
             (j, 30, 34, 1, 1044626027025558348763279310016000)]
    for terms, deg_den, deg_num, order, minimum in cases:
        num, den = Poly([]), Poly([1])
        for mult, (n, m) in terms:
            num, den = num*m + den*mult*n, den*m
        assert (len(den)-1, len(num)-1) == (deg_den, deg_num)
        assert all(v > 0 for v in den)
        assert not any(num[:order]) and all(v > 0 for v in num[order:])
        assert min(num[order:]) == minimum
        print('order, degree, first, min positive, last, degree of denominator:',
              order, len(num)-1, num[order], min(num[order:]), num[-1], len(den)-1)

def packing_checks():
    # Test the bound by exact weighted interval scheduling, allowing
    # arbitrary odd steps, even ones that cannot arise from searches.
    count = 0
    for steps in product((-5, -3, -1, 1, 3, 5, 7, 9), repeat=6):
        intervals = []
        i = 0
        for d in steps:
            if d >= 3:
                intervals.append((i+d, i+2, 2*d-4))
            i += d
        best = [(-100, 0)]
        for end, start, gain in sorted(intervals):
            prior = next(value for x, value in reversed(best) if x <= start)
            best.append((end, max(best[-1][1], prior+gain)))
        assert best[-1][1] >= i-len(steps), steps
        count += 1
    print('Odd-step paths tested:', count)


def loss(a, s, t):
    return s*log((1+a)*s/(s+t)) + t*log((1+a)*t/(a*(s+t)))


def scalar_checks():
    for k in range(1, 10001):
        b = k/10000
        a = 2-b
        r = 1+sqrt(1+a*b)
        d = 3*b/(1+4*b)
        c = 1+(1+1/r)*b
        alpha = a/(r+(1+r)*a)
        beta = b/(r+(1+r)*b)
        H = 1/(alpha+beta)
        p, q = H*alpha, H*beta
        formula = (r*r+r*sqrt((p-q)**2*r*r+4*p*q))/(2*(r-1))
        assert isclose(H, formula, rel_tol=1e-12)
        assert isclose((p*r*r+q*c)/(r-1), H, rel_tol=1e-12)
        assert isclose((q*r*r+p*r*r/c)/(r-1), H, rel_tol=1e-12)
        m = log(c)-b*log(r)
        g = (2*d*log(r) - loss(a, 1+d, a-d)
             - loss(b, 1, b+d) - loss(b, 1+d, b))
        j = d*log(r)-loss(a, 1, a-d)
        assert m >= -1e-14 and min(g, j) >= 2*m
        assert loss(b, 1+d, b+d) <= loss(b, 1+d, b)+loss(b, 1, b+d)
    print('Scalar and peak checks passed at 10000 parameter values.')


if __name__ == '__main__':
    polynomial_checks()
    packing_checks()
    scalar_checks()

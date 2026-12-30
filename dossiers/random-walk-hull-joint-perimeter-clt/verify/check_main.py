"""Run with python verify/check_main.py. Uses only the standard library."""
from collections import Counter
from fractions import Fraction as F
from itertools import permutations
from math import hypot, isclose
from decimal import Decimal, getcontext


def coefficient():
    # Bound A = 9/2 - 2*zeta(2) - log 2 + sum_{k>=2} -log(1-k^-2)/k^2.
    n, m, scale = 20000, 40, 10**25
    z = F(sum(scale // (k*k) for k in range(1, n+1)), scale) + F(2, 2*n+1)
    # Tail comparison with 1/(k^2-1/4), excess <= 1/(3*k^4).
    zlo, zhi = z - F(1, 9*n**3), z + F(n, scale)
    log2lo = sum(F(1, j*2**j) for j in range(1, m+1))
    log2hi = log2lo + F(1, (m+1)*2**m)
    # For each term round down in units of 1/scale.
    s = 0
    for k in range(2, n+1):
        d = k*k
        for j in range(1, m+1):
            d *= k*k
            s += scale // (j*d)
    slo = F(s, scale)
    # For j>m use sum_{k>=2} k^-2 <= 1 and k^-2 <= 1/4.
    shi = slo + F(m*n, scale) + F(1, 3*4**m) + F(4, 9*n**3)
    lo = F(9, 2) - 2*zhi - log2hi + slo
    hi = F(9, 2) - 2*zlo - log2lo + shi
    assert F("0.609649435511") < lo < hi < F("0.609649435512")
    getcontext().prec = 20
    print("Perimeter coefficient bounds (display rounded):",
          *(Decimal(x.numerator)/x.denominator for x in (lo, hi)))


def check_wedge():
    # Each tuple contains the x and y coefficients of a form in (6).
    for r in (F(1, 1000), F(2, 7), F(1), F(7, 2), F(1000)):
        prev_c = prev_d = (0, 0)
        for k in range(1, 51):
            u, v = k+(k-1)*r, k-1+k*r
            a = (k*u, (k-1)*u)
            b = ((k-1)*v, k*v)
            c = (k*(k+(k+1)*r), k*v)
            d = (k*u, k*(k+1+k*r))
            for x, y in (a, b, c, d):
                assert x + r*y == (x-y)**2
            assert a[1] == prev_d[1] and b[1] == c[1]
            assert b[0] == prev_c[0] and a[0] == d[0]
            if k == 1:
                base = 1/(c[0]*c[1]) + 1/(d[0]*d[1]) - 1/r
                assert base == 1/(r+2) - 1/(r+F(1, 2))
            prev_c, prev_d = c, d
    print("Wedge martingale, boundary and first-term identities passed")


def cumulative(xs):
    y = [0]
    for x in xs:
        y.append(y[-1]+x)
    return y


def upper_length(xs):
    hull = []
    for i, y in enumerate(cumulative(xs)):
        while len(hull) >= 2:
            a, b = hull[-2]
            c, d = hull[-1]
            if (d-b)*(i-c) > (y-d)*(c-a):
                break
            hull.pop()
        hull.append((i, y))
    return sum(hypot(c-a, d-b) for (a,b), (c,d) in zip(hull, hull[1:]))


def support(xs):
    y = cumulative(xs)
    cuts = {F(0)}
    for j in range(1, len(y)):
        for i in range(j):
            if y[j] > y[i]:
                cuts.add(F(y[j]-y[i], j-i))
    cuts = sorted(cuts)
    ans = 0.0
    for l, r in zip(cuts, cuts[1:]):
        k = max(range(len(y)), key=lambda i: y[i]-i*(l+r)/2)
        def primitive(a):
            return (y[k]*float(a)+k)/hypot(1, a)
        ans += primitive(r)-primitive(l)
    return ans


def cycle_length(p, xs):
    seen = set()
    length = 0.0
    for i in range(len(p)):
        if i in seen:
            continue
        count = total = 0
        while i not in seen:
            seen.add(i)
            total += xs[i]
            count += 1
            i = p[i]
        length += hypot(count, total)
    return length


def check_paths(xs):
    hist = [Counter() for _ in range(3)]
    for p in permutations(range(len(xs))):
        hist[2][round(cycle_length(p, xs), 9)] += 1
        for slot, sign in enumerate((1, -1)):
            path = [sign*xs[i] for i in p]
            length = upper_length(path)
            rhs = len(xs)+support(path)+support([-x for x in reversed(path)])
            assert isclose(length, rhs, rel_tol=1e-12), (path, length, rhs)
            hist[slot][round(length, 9)] += 1
    assert hist[0] == hist[1] == hist[2], xs
    print("Support and cycle formulas passed:", xs)


if __name__ == "__main__":
    coefficient()
    check_wedge()
    for sample in ([0], [3, 3, 3], [-3, 0, 0, 1, 2], [-5, -2, 1, 3, 4, 8]):
        check_paths(sample)

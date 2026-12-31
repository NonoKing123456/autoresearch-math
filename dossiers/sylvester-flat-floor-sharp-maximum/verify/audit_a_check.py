"""Cold audit. Run with python -IS verify/audit_a_check.py.

All integrations and comparisons before the shooting test use fractions.
The cap computation uses neither B nor its adjoint.
"""
from bisect import bisect_right
from decimal import Decimal
from fractions import Fraction as F
from functools import lru_cache
from math import comb
from random import Random


def decimal(x):
    return Decimal(x.numerator) / Decimal(x.denominator)


def integrate7(func, lo, hi):
    """Closed Newton-Cotes rule, exact through degree seven."""
    if lo == hi:
        return F(0)
    weights = (41, 216, 27, 272, 27, 216, 41)
    return (hi-lo) * sum(w * func(lo + (hi-lo)*F(i, 6))
                         for i, w in enumerate(weights)) / 840


def tent(t, x):
    if t == 0:
        return 2*(1-x)
    if t == 1 or x <= t:
        return 2*x/t
    return 2*(1-x)/(1-t)


def polygon_volumes(knots, heights):
    def roof(x):
        i = min(bisect_right(knots, x)-1, len(knots)-2)
        lo, hi = knots[i:i+2]
        return ((hi-x)*heights[i] + (x-lo)*heights[i+1])/(hi-lo)

    @lru_cache(None)
    def at_apex(x):
        h = roof(x)
        cap_loss = b_roof = F(0)
        cuts = sorted(set(knots + [x]))
        for lo, hi in zip(cuts, cuts[1:]):
            yl, yr = roof(lo), roof(hi)
            if hi <= x:
                width, dl, dr = x, lo, hi
                kl, kr = 1-lo, 1-hi
            else:
                width, dl, dr = 1-x, 1-lo, 1-hi
                kl, kr = lo, hi
            # Above the floor-to-apex chord the excess height is affine.
            el, er = yl-h*dl/width, yr-h*dr/width
            cap_loss += width*(hi-lo)*(el*el+el*er+er*er)/6
            b_roof += (hi-lo)*(2*kl*yl+kl*yr+kr*yl+2*kr*yr)/6
        cap = h*((1-h/2)**2-cap_loss)
        cubic = h*h*((F(1, 12)+x*(1-x)/3)*h-F(3, 2)*b_roof)
        return cap, cubic

    assert sum((b-a)*(h+k)/2 for a, b, h, k in
               zip(knots, knots[1:], heights, heights[1:])) == 1
    # After summing all segments on a side, the squared chord term
    # is width^2 * h^2 / 3. Both outer integrands have degree <= 5.
    return tuple(i + sum(integrate7(lambda x: at_apex(x)[i], a, b)
                         for a, b in zip(knots, knots[1:])) for i in (0, 1))


def check_polygons():
    for t in map(F, ('0', '1/1000000', '1/2', '999999/1000000', '1')):
        knots = sorted({F(0), t, F(1)})
        heights = [tent(t, x) for x in knots]
        assert polygon_volumes(knots, heights) == (F(1, 18),)*2
        if t == F(1, 2):
            mixed = [(4+h)/5 for h in heights]
            assert polygon_volumes(knots, mixed) == (F(5, 36)+F(1, 500),)*2

    rng = Random(314159)
    for _ in range(20):
        knots = sorted({F(0), F(1), *(F(rng.randrange(1, 997), 997) for _ in range(4))})
        weights = [rng.randrange(1, 32) for t in knots]
        heights = [sum(w*tent(t, x) for t, w in zip(knots, weights))/sum(weights)
                   for x in knots]
        cap, cubic = polygon_volumes(knots, heights)
        assert cap == cubic
    print("Both geometric and cubic volumes agree on all polygon tests.")


def add(*arrays):
    return tuple(sum(a[i] for a in arrays if i < len(a))
                 for i in range(max(map(len, arrays))))


def scale(a, k):
    return tuple(c*k for c in a)


def multiply(a, b):
    out = [F(0)]*(len(a)+len(b)-1)
    for i, c in enumerate(a):
        for j, d in enumerate(b):
            out[i+j] += c*d
    return tuple(out)


@lru_cache(None)
def moment(p, k=0):
    return sum(F(c, i+k+1) for i, c in enumerate(p))


@lru_cache(None)
def reflect(p):
    return tuple((-1)**k*sum(c*comb(i, k) for i, c in enumerate(p) if i >= k)
                 for k in range(len(p)))


@lru_cache(None)
def chord_pair(i, j):
    # Integral of (t^i-t)(t^j-t) on [0,1].
    return F(1, i+j+1)-F(1, i+2)-F(1, j+2)+F(1, 3)


def left_cap_loss(p, a, b):
    # Put y=t*x. Subtract the chord t*a(x) from a(y) and likewise
    # for b. Integrating their product contributes x^(i+j+2) when
    # the cap width and the Jacobian are both included.
    return sum(c*d*chord_pair(i, j)*moment(p, i+j+2)
               for i, c in enumerate(a) for j, d in enumerate(b) if c and d)


def cap_form(p, a, b):
    # Choose the point of largest relative height y/f(x). Rescaling all
    # heights puts it on the roof. Given x, each other point must lie in
    # the union of the two caps, of area integral(f)-f(x)/2. Two points
    # in the same cap fail precisely when one is in the other's triangle
    # on the cap chord. Polarize this cubic volume, keeping p as apex.
    ca = add((moment(a),), scale(a, F(-1, 2)))
    cb = add((moment(b),), scale(b, F(-1, 2)))
    both_caps = sum(c*moment(p, k) for k, c in enumerate(multiply(ca, cb)))
    left = left_cap_loss(p, a, b)
    right = left_cap_loss(reflect(p), reflect(a), reflect(b))
    return both_caps - (left+right)/2


def positive_on_left_half(p):
    # Bernstein coefficients of p(t/2) for 0 <= t <= 1.
    n = len(p)-1
    return all(sum(p[j]*F(comb(k, j), 2**j*comb(n, j)) for j in range(k+1)) > 0
               for k in range(n+1))


def check_certificate():
    assert cap_form((1,), (1,), (1,)) == F(5, 36)
    parabola = (0, 6, -6)
    assert cap_form(parabola, parabola, parabola) == F(3, 35)

    raw = (-2619467570, -11592441, -14723067, -19136, -289736, -30750)
    # Work in the physical coordinate x, expanding each (1-2x)^(2j).
    q = add(*(tuple(F(c*comb(2*j, k)*(-2)**k, 10**10) for k in range(2*j+1))
              for j, c in enumerate(raw, 1)))
    q = add(q, (1-moment(q),))
    assert reflect(q) == q and moment(q) == 1
    slope = multiply(q, (1, -2))
    bq = (moment(q, 1),) + tuple(c/(i+1) for i, c in enumerate(slope))
    m = add(bq, multiply(q, (F(-1, 6), F(-2, 3), F(2, 3))))
    for p in (add(q, (F(-4, 5),)), add(m, (F(-9, 25),)),
              tuple(-k*(k-1)*q[k] for k in range(2, len(q)))):
        assert p == reflect(p) and positive_on_left_half(p)

    value = cap_form(q, q, q)
    # Project the polarized geometric volume derivative onto all nonconstant
    # shifted Legendre polynomials up to the exact degree bound on G.
    norm2 = F(0)
    for n in range(1, 2*(len(q)-1)+3):
        h = tuple((-1)**(n-k)*comb(n, k)*comb(n+k, k) for k in range(n+1))
        assert moment(h) == 0 and moment(multiply(h, h)) == F(1, 2*n+1)
        derivative = cap_form(h, q, q) + 2*cap_form(q, h, q)
        assert n % 2 == 0 or derivative == 0
        norm2 += (2*n+1)*derivative**2
    variance = norm2*F(4, 9)
    assert 0 < variance < F(6, 10**21)
    assert F("0.1417923157813867870") < value < F("0.1417923157813867871")
    assert value + 15*variance < F("0.1417923157813867872")
    print("Independent cap certificate: Q(q) =", decimal(value),
          "variance =", decimal(variance))


def check_kernel():
    for t in map(F, range(7)):
        t /= 6
        knots = sorted({F(0), t, F(1)})

        @lru_cache(None)
        def row(x):
            f = tent(t, x)
            first = second = F(0)
            cuts = sorted(set(knots + [x]))
            for lo, hi in zip(cuts, cuts[1:]):
                def kernel(y):
                    g = tent(t, y)
                    if hi <= x:
                        return f*(1-y)+g*x
                    return f*y+g*(1-x)
                left, right = kernel(lo), kernel(hi)
                first += (hi-lo)*(left+right)/2
                second += (hi-lo)*(left**2+left*right+right**2)/3
            return first, second

        def integral(f):
            return sum(integrate7(f, lo, hi) for lo, hi in zip(knots, knots[1:]))

        mean = integral(lambda x: row(x)[0])
        squared = integral(lambda x: row(x)[1] - 2*row(x)[0]**2) + mean**2
        rho = t*(1-t)
        assert squared == (2-rho+5*rho**2)/45
        assert squared <= F(11, 240) < F(43, 200)**2
    # In unit coordinates on each tent branch, K is affine in t on each
    # side of the diagonal, the tent is independent of t, and each
    # Jacobian is affine in t. The squared centered norm has degree <= 6.
    # The seven exact nodes therefore determine it on the entire family.
    assert (2*F(13, 40)-3*F(43, 200))/2 == F(1, 400)
    print("The tent kernel identity holds, including both endpoint tents.")


def check_barriers():
    # All polynomials below use z=s^2. The bounds on u give bounds on
    # (3/2s) integral(u^2) - u(s)^2/2 and on the integral of w'.
    low, high = map(F, ("0.4", "0.6"))
    lower_u, upper_u = (1, -high/2), (1, -low/2)
    lower_sq, upper_sq = multiply(lower_u, lower_u), multiply(upper_u, upper_u)

    def average(p):
        return tuple(F(c, 2*i+1) for i, c in enumerate(p))

    def w_bound(b, u, v_over_s):
        deriv_over_s = add(scale(u, -1), scale((2, -1), v_over_s))
        return (b,) + tuple(F(c, 2*i+2) for i, c in enumerate(deriv_over_s))

    w_lo = w_bound(F("1.97"), upper_u, low)
    w_hi = w_bound(F("2.16"), lower_u, high)
    prod_lo = add(scale(average(lower_sq), F(3, 2)), scale(upper_sq, F(-1, 2)))
    prod_hi = add(scale(average(upper_sq), F(3, 2)), scale(lower_sq, F(-1, 2)))
    assert sum(w_lo) == F("1.82") and all(c <= 0 for c in w_lo[1:])
    critical = -w_hi[1]/(2*w_hi[2])
    assert w_hi[2] < 0 and 0 < critical < 1
    assert sum(c*critical**i for i, c in enumerate(w_hi)) < F("2.2")
    assert sum(prod_lo) > low*F("2.2") and sum(prod_hi) < high*F("1.82")
    assert max(prod_lo[1], prod_lo[1]+2*prod_lo[2]) < 0
    assert min(prod_hi[1], prod_hi[1]+2*prod_hi[2]) > 0
    assert 2*sum(lower_u) > 2*high

    def boundary(p):
        return 3*sum(c*(F(1, 2*i+1)+F(1, 2*i+2)) for i, c in enumerate(p))-2

    assert boundary(lower_u) > F("1.97") and boundary(upper_u) < F("2.16")
    assert F("1.82")/(6*sum(average(upper_u))) == F(13, 40)
    print("Exact barrier and residual bounds hold on the entire shooting interval.")


def shoot(b, steps):
    # Eliminate v using the integrated conservation identity. J accumulates
    # u^2, so the v' equation is not used by this solver.
    def rhs(s, state):
        u, w, j, _, _ = state
        v = (3*j-s*u*u)/(2*w)
        assert w > 0 and u > 0
        return (-v, (2-s*s)*v-s*u, u*u, u, (1+s)*u)

    def advance(state, timescale, deriv):
        return tuple(y+timescale*d for y, d in zip(state, deriv))

    h = 1/steps
    state = (1., b, 0., 0., 0.)
    for k in range(steps):
        s = k*h
        a = rhs(s, state)
        c = rhs(s+h/2, advance(state, h/2, a))
        d = rhs(s+h/2, advance(state, h/2, c))
        e = rhs(s+h, advance(state, h, d))
        state = advance(state, h/6, (i+2*j+2*k+l for i, j, k, l in zip(a, c, d, e)))
    _, _, j, area, weighted = state
    return 3*weighted-2-b, 1-((1+b)/6+j/4)/area**2


def check_shooting():
    for steps in (256, 512):
        lo, hi = 1.97, 2.16
        assert shoot(lo, steps)[0] > 0 > shoot(hi, steps)[0]
        for _ in range(42):
            mid = (lo+hi)/2
            if shoot(mid, steps)[0] > 0:
                lo = mid
            else:
                hi = mid
        mid = (lo+hi)/2
        res, val = shoot(mid, steps)
        assert abs(res) < 1e-12 and abs(val-0.1417923157813867871) < 1e-10
        print(f"Reduced shooting ({steps} steps): b={mid:.12f}, Q={val:.12f}")


if __name__ == "__main__":
    check_polygons()
    check_certificate()
    check_kernel()
    check_barriers()
    check_shooting()

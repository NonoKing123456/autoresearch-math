"""Reproduce the angle certificate and stress-test the estimates in PROOF_NOTE.md.

Run with Python 3, no third-party packages required. Only the angle
certificate uses exact arithmetic. The numerical tests are diagnostics.
"""

from fractions import Fraction as Q
from math import cos, sin, sqrt, pi, radians
from random import Random


def angle_certificate():
    def atan_sum(x, terms):
        return sum((-1)**i * x**(2*i+1) / (2*i+1) for i in range(terms))

    p_lo, p_hi = Q("3.14159"), Q("3.14160")
    for terms in (10, 11):
        assert p_lo < 4 * (atan_sum(Q(1, 2), terms) + atan_sum(Q(1, 3), terms)) < p_hi
    r_lo, r_hi = Q("1.73205080756"), Q("1.73205080757")
    assert r_lo**2 < 3 < r_hi**2
    for e, q, sign in [(Q("0.0006048"), Q("0.0669899372"), 1),
                       (Q("0.0006049"), Q("0.0669899374"), -1)]:
        lo, hi = e*p_lo/180, e*p_hi/180
        q_lo = Q(1, 2) - r_hi/4 + (lo - lo**3/6)/4
        q_hi = Q(1, 2) - r_lo*(1-hi**2/2)/4 + hi/4
        assert (q_hi < q if sign == 1 else q_lo > q)
        d = 4/(1+15*q) - 1/(1+3*q) - Q(1, 4)
        assert d > Q(9, 10)
        assert sign*(d*d - 1/(1+3*q)) > Q(1, 10**9)
    print("Exact rational transition bracket (degrees): (30.0006048, 30.0006049)")


def radius(k, q):
    return k/sqrt(1+(4*k*k-1)*q)


def cost(k, q):
    return k/6 - radius(k, q)/3


def moments(parts):
    return tuple(sum((b**j-a**j)/j for a, b in parts) for j in (1, 2, 3))


def ray_cost(left, right, q):
    # Direct integral of squared norm minus squared first moment / mass.
    a, x, xx = moments(left)
    b, y, yy = moments(right)
    return xx + yy - (x*x+y*y+2*(1-2*q)*x*y)/(a+b) - (a+b)/4 + 1/6


def check_ordered_sets():
    rng = Random(59391)
    trials = 0
    for degrees in (0.25, 2, 7, 15, 29.999, 30.00060485, 30.001, 45, 90, 150, 179.99):
        q = sin(radians(degrees)/2)**2
        # k >= 1/sqrt(q) gives nonnegative cost.
        k = min(range(1, int(1/sqrt(q))+2), key=lambda j: cost(j, q))
        f, h = cost(k, q), radius(k, q)/k
        assert f < 0
        packed = [[(i*h, (i+1)*h)] for i in range(k)]
        assert abs(sum(ray_cost(a, a, q) for a in packed) - f) < 1e-8
        for _ in range(300):
            starts = [0., 0.]
            total = 0.
            count = rng.choice([k, k+1, rng.randint(1, 9)])
            noise = 10**rng.uniform(-5, 0)
            for _ in range(count):
                arms = []
                for side in range(2):
                    start = starts[side] + noise*rng.random()
                    length = h*(1+noise*rng.uniform(-0.99, 1))
                    if rng.random() < 0.05:
                        length *= 1e-6
                    cut = start + length*rng.random()
                    gap = noise*rng.random()
                    end = start + length + gap
                    arms.append([(start, cut), (cut+gap, end)])
                    starts[side] = end
                total += ray_cost(*arms, q)
            assert total >= f - 1e-8, (degrees, total, f)
            trials += 1
    print(f"Two-ray lower bound passed for {trials} ordered disconnected families")


def sinc(x):
    return sin(x)/x if x else 1.


def arc_mean(mid, length, curvature, tangent, inward):
    # Mean of an exact unit-speed circular arc as a complex coordinate.
    if not curvature:
        return mid*tangent
    scale = sinc(curvature*length/2)
    return (tangent*scale*sin(curvature*mid)
            + inward*(1-scale*cos(curvature*mid))) / curvature


def check_curvature():
    for degrees, k in [(2, 17), (15, 3), (30, 2), (30, 1), (80, 1), (168, 1)]:
        theta = radians(degrees)
        w = complex(cos(theta), sin(theta))
        r = radius(k, sin(theta/2)**2)
        h = r/k
        for a, b in [(0, 1.3), (2., .7), (1., 1.)]:
            # The within-arm variances are even in signed curvature.
            def between(eps):
                ans = 0.
                for i in range(k):
                    z = (i+.5)*h
                    x = arc_mean(z, h, eps*a, 1., 1j)
                    y = arc_mean(z, h, eps*b, w, -1j*w)
                    ans += h*abs(x-y)**2/2
                return ans

            eps = 1e-4/max(1., r)
            derivative = (between(eps)-between(-eps))/(2*eps)
            prediction = -(a+b)*sin(theta)*r**4*(3-k**-2)/24
            assert abs(derivative-prediction) < 2e-7*max(1., abs(prediction))
    print("Corner curvature coefficient passed exact circular-arc centroid tests")
    # One equal arc on a perimeter-one circle has centroid radius sinc(pi/n)/(2*pi).
    for n in (80, 160, 320):
        error = (1-sinc(pi/n)**2)/(4*pi*pi)
        coefficient = n**4*(error-1/(12*n*n))
        assert abs(coefficient+4*pi*pi/360) < 1/n**2
    print("Smooth coefficient passed equal-arc circle check")


if __name__ == "__main__":
    angle_certificate()
    check_ordered_sets()
    check_curvature()

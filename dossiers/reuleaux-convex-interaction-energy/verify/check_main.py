"""Exact checks for PROOF_NOTE.md and independent floating-point diagnostics.

Run with python verify/check_main.py. Only the standard library is needed.
"""
from fractions import Fraction as Q
from math import acos, atan, cos, pi, sin, sqrt, tan


def exact_checks():
    # Enclose pi via pi/4 = atan(1/2) + atan(1/3).
    def series(x, n):
        return sum((-1)**k * x**(2*k+1) / (2*k+1) for k in range(n))

    lo, hi = Q("3.14"), Q(22, 7)
    assert lo < 4 * sum(series(Q(1, j), 8) for j in (2, 3))
    assert hi > 4 * sum(series(Q(1, j), 9) for j in (2, 3))
    root = Q("1.732")
    assert root**2 < 3 < Q(97, 56)**2
    assert 13 > Q("3.6")**2
    assert 7 - 4*Q(97, 56) == Q(1, 14)
    assert Q("1.8") + root > Q(7, 2)
    assert Q(1, 2) / Q(7, 2) < Q(".15")
    assert 2 - root < Q(".27")
    assert Q(1, 2) * (2-root)/(2+root) < Q(".04")
    b, eps, m = Q(".42"), Q(".01"), Q(2, 7)
    assert 1 - 1/root > b and 1/(2*(root-1)) < Q(".7")
    assert m + m**3/3 > 1/(2*root)
    assert 1 - m*m/6 > Q(".98")
    shift = Q(".7")*m**2/(6*Q(".98"))
    assert shift < eps
    d = Q(".05")
    far = Q(".75") - Q(".36")*d/(Q(".15")+d)
    near_area = (hi-root)/2 + 2*d*(d+Q(".04"))
    assert near_area < Q(".72") and far == Q(".66")
    assert max(Q(".75")*Q(".72"), far * hi/4) <= Q(".54")
    S, T = Q(1, 4), Q(3, 4)
    assert S/(2*b) < Q(".3") and T < 2*b
    small = lo/6-S/(8*b)-eps/S
    assert small > Q(".4") > hi/8
    assert Q(".54") < lo*b*b < hi*b*b < T*T
    lower = lo*b*b*T - Q(32, 9)*b**3 - eps*T*T
    upper = Q(3, 4)*T**3*(hi/6-T/12)
    assert lower > Q(".146") > upper
    print("Exact inequalities passed.")
    print("Mean shift bound:", shift)
    print("At T=3/4, lower and upper bounds:", lower, upper)


def numerical_checks():
    # Integrate directly over the positive-speed part of a half-cap.
    # Compare against area from the polar sectors of the boundary.
    H = pi/6
    largest = [0.0]*3
    for i in range(1, 501):
        h = H*i/500
        q = .5/cos(h)
        r = 1-q
        m = atan(.5*tan(h))
        p = tan(m/2)
        neg = p - (1-cos(h))**2/sin(h)
        pos = p + 2*r*(H-h)
        # Integral of det(x,dx)/2 around six arcs and incircle gaps.
        area = 3*(h-q*sin(h)+2*(H-h)*r*r)
        ratio = neg/pos
        n = 400
        shift = 0.0
        for j in range(n):
            z = (j+.5)*m/n
            speed = cos(z)-2*sin(z)/tan(h)
            shift += (sqrt(r*r+2*q*(1-cos(z)))-r)*speed
        shift *= m/n/pos
        values = (ratio, ratio*area, shift)
        largest = [max(u, v) for u, v in zip(largest, values)]
    assert all(x < bound for x, bound in zip(largest, (.75, .54, .01)))
    print("Sample maxima of N/P, area*N/P, mean shift:", *largest)
    # Test the lower comparison using the actual tangent-disk integral.
    b, T = .42, .75
    smallest = 1.0
    for i in range(250, 1001):
        t = i/1000
        n = 1200
        step = min(2*b, t)/n
        potential = 0.0
        for j in range(n):
            u = (j+.5)*step
            potential += (t-u)*u*2*acos(u/(2*b))
        lower = step*potential-.01*min(t*t, pi*b*b)
        v = min(t, T)
        upper = .75*v**3*(pi/6-v/12)+.54*(t-v)
        smallest = min(smallest, (lower-upper)/t**3)
    assert smallest > 0
    print("Sample minimum normalized margin on [1/4,1]:", smallest)


if __name__ == "__main__":
    exact_checks()
    numerical_checks()

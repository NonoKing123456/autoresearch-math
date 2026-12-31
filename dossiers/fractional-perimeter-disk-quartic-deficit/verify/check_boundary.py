"""Numerical boundary-integral cross-check using only the standard library.

For smooth curves the boundary expression for s^2 P_s is the integral
of X'(t).X'(u) |X(t)-X(u)|^(-s) dt du. It follows by two integrations
by parts with a regularized kernel (|x-y|^2+eps^2)^(-s/2) on E x E^c.
The mixed derivatives are dominated by C |x-y|^(-2-s) there.
The boundary Jacobian and constants cancel upon dividing by the disk.
"""
from math import cos, sin, pi, fsum, prod


def chord_rule(s, n):
    # Integrate the cosine interpolant on [0, pi] against the normalized
    # weight sin(h/2)^(-s). Its cosine moments follow by integrating
    # d[sin(h/2)^(1-s) cos((k-1/2)h)] from 0 to pi.
    moments = [1.0]
    for k in range(1, n):
        moments.append(moments[-1]*(2*k-2+s)/(2*k-s))
    for j in range(n):
        h = pi*(j+0.5)/n
        weight = (1+2*fsum(moments[k]*cos(k*h) for k in range(1, n)))/n
        yield h, weight


def evaluate(s, x, fourth, third, rule, count=128):
    # Average over the initial angle by periodic trapezoidal quadrature.
    # After that average the integrand is even in angle difference h.
    # The quadrature weights incorporate the disk chord singularity.
    c = (1 + (x*x+x**4*(fourth**2+third**2))/2)**(-0.5)

    def curve(t):
        r = c*(1+x*cos(2*t)+x*x*(fourth*cos(4*t)+third*sin(3*t)))
        dr = c*(-2*x*sin(2*t)+x*x*(-4*fourth*sin(4*t)+3*third*cos(3*t)))
        return r, complex(dr, r)*complex(cos(t), sin(t))

    start = [(t, *curve(t)) for t in (2*pi*i/count for i in range(count))]
    classical = fsum(abs(speed)-1 for _, _, speed in start)/count
    corrections = []
    for h, weight in rule:
        chord, disk_dot = 2*sin(h/2), cos(h)
        samples = []
        for theta, r, speed in start:
            r2, speed2 = curve(theta+h)
            distance_ratio_squared = r*r2+((r-r2)/chord)**2
            dot = (speed*speed2.conjugate()).real
            samples.append(dot*distance_ratio_squared**(-s/2)-disk_dot)
        corrections.append(weight*fsum(samples)/count)
    fractional = fsum(corrections)/(s/(2-s))
    return (fractional - s*(s+2)*classical/3)/classical**2


for s in (0.2, 0.5, 0.8):
    rule = list(chord_rule(s, 64))
    assert abs(fsum(w for h, w in rule)-1) < 1e-13
    assert abs(fsum(w*cos(h) for h, w in rule)-s/(2-s)) < 1e-13
    beta = (s*s-6*s+72)/(16*(12-s))
    K = s*(s+2)*(1-s)*(288+34*s*s-5*s**3)/(144*(4-s)*(12-s))
    a = s*(s+2)/3
    g3 = 5*a/2 - 3*a/2*(4+s)/(4-s)
    g4 = 2*s*(s+2)*(1-s)*(12-s)/((4-s)*(6-s))
    for b, t in [(beta, 0), (0.75, 0), (beta, 0.25)]:
        expected = K - 8/9*(g4*(b-beta)**2 + g3*t**2)
        # Lagrange extrapolation to zero allows both odd and even powers.
        xx = [0.06, 0.05, 0.04, 0.03, 0.02]
        measured = fsum(evaluate(s, x, b, t, rule) *
                        prod(y/(y-x) for y in xx if y != x) for x in xx)
        print(f"s={s}, fourth={b:.6f}, third={t:.2f}, predicted={expected:.8f}, measured={measured:.8f}")
        assert abs(measured-expected) < 3e-6

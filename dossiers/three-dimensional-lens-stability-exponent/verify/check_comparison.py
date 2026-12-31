"""Independent quadrature and derivative checks for Lemmas 1, 2, 4, 5 and 6.

Run with Python 3. No external dependencies. These checks are numerical only.
"""
from math import cos, sin, sqrt, pi, isclose
from random import Random


def dot(c, w):
    return c[0]*w[0] + c[1]*w[1] + c[2]*w[2]


def density(r, U):
    return 2*r**3/(r*r+U)


def radius(q, U):
    z = sqrt(q*q+U)
    return z+q if q >= 0 else U/(z-q)


def check_global():
    # Each contact set has zero barycenter, forcing the stated enclosing radius.
    tri = [(cos(2*pi*i/3), sin(2*pi*i/3), 0.) for i in range(3)]
    tet = [(x/sqrt(3), y/sqrt(3), x*y/sqrt(3))
           for x in (-1, 1) for y in (-1, 1)]
    n = 40000
    points = []
    for i in range(n):
        z = (2*i+1)/n-1
        t = i*pi*(3-sqrt(5))
        p = sqrt(1-z*z)
        points.append((p*cos(t), p*sin(t), z))
    for contacts in (tri, tet):
        maxima = [max(dot(w, c) for c in contacts) for w in points]
        assert min(maxima) >= -1.e-14
        for i in range(1, 100):
            s = i/100
            assert sum(m >= s for m in maxima)/n >= 1-s-0.001
        for D in (0.03, 0.4, 0.85, 0.99):
            B = 1-D*D
            x = 1-D
            U = 1-(0.96*D)**2
            area = volume = 0.
            for w, m in zip(points, maxima):
                r = radius(-D*m, B)
                # Extra center inside the enclosing sphere.
                r_extra = radius(-0.96*D*w[2], U)
                r, u = (r_extra, U) if r_extra < r else (r, B)
                area += density(r, u)/n
                volume += r**3/(3*n)
            a = 1-area
            e = a-D
            assert 0 < e < D*x
            ell = sqrt((D*e)**2+4*B*D*e)-D*e
            deficit = volume-(1-a)**2*(2+a)/6
            lower = x*e*ell/6
            assert deficit > lower
            print(f'{len(contacts)} contacts D={D:.2f}  gap={deficit:.7g}  bound={lower:.7g}')


def check_derivatives():
    rng = Random(21341)
    worst = 0.
    negative = switches = samples = 0
    for A in (0.02, 0.4, 0.8, 0.995):
        B = 1-A*A
        b = sqrt(B)
        for t in (1e-6, 1e-9):
            # Start with a center just outside radius A. Its distance from
            # the opposite endpoint is exactly 2A.
            p = t/(3*b)
            centers = [(0., 0., A), (0., 0., -A),
                       (p, 0., sqrt(4*A*A-p*p)-A)]
            for i in range(120):
                p = (1-b)*(t/(2*b*(1-b)))**rng.random()
                angle = rng.uniform(-1, 1)*sqrt(t/p)
                z2 = A*A-p*p-2*b*p+t*rng.uniform(0.1, 1)
                if z2 < 0:
                    continue
                c = (-p*cos(angle), -p*sin(angle), rng.choice((-1, 1))*sqrt(z2))
                if all(sum((u-v)**2 for u, v in zip(c, d)) <= 4*A*A for d in centers):
                    centers.append(c)
            data = [(c, 1-dot(c, c)) for c in centers]
            for c, U in data:
                assert 2*b*sqrt(c[0]**2+c[1]**2)-(U-B) <= t+2e-15
                assert U-B >= -t*t/(4*B)-2e-15
            for theta in (0., 0.3, -0.5, 2*sqrt(t), pi):
                xi = (cos(theta), sin(theta), 0.)
                prev, _ = min(data, key=lambda pair: radius(dot(pair[0], xi), pair[1]))
                sign = 1 if prev[2] <= 0 else -1
                for j in range(121):
                    s = A*(1-A)*10**(-2-j/12)
                    f = sqrt(1-s*s)
                    w = (xi[0]*f, xi[1]*f, sign*s)
                    c, U = min(data, key=lambda pair: radius(dot(pair[0], w), pair[1]))
                    assert sign*c[2] <= A/2
                    switches += int(c != prev)
                    prev = c
                    negative += int(U < B-2e-15)
                    q = dot(c, w)
                    dq = sign*c[2]-s*dot(c, xi)/f
                    dr = dq*(1+q/sqrt(q*q+U))
                    dR = -A*(1-A*s/sqrt(B+(A*s)**2))
                    ratio = abs(dR-dr)/(max(0., U-B)+t)
                    worst = max(worst, ratio)
                    # Generous bound from (17) and derivatives of H_q.
                    assert ratio <= 100/(A*B**2)
                    y = radius(q, U)
                    fp = 2*y*y*(y*y+3*B)/(y*y+B)**2
                    assert isclose(B*fp/2-y*y,
                                   y*y*(B-y*y)*(y*y+2*B)/(y*y+B)**2,
                                   abs_tol=1e-14)
                    samples += 1
    assert negative and switches
    print(f'{samples} derivative checks, {switches} switches, {negative} negative g, '
          f'max derivative ratio {worst:.5g}')


if __name__ == '__main__':
    check_global()
    check_derivatives()

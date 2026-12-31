"""Numerical cross-checks for PROOF_NOTE.md. Run with Python 3, no dependencies."""
from math import acos, cos, pi, sin, sqrt, isclose
from random import Random


def simpson(f, lo, hi, n):
    step = (hi - lo) / n
    return step/6 * sum(f(lo+i*step)+4*f(lo+(i+0.5)*step)+f(lo+(i+1)*step) for i in range(n))


def lens_radius(A, s):
    B = 1 - A*A
    return B / (sqrt(B + (A*s)**2) + A*s)


def f(B, r):
    return 2*r**3/(r*r+B)


def check_truncations():
    for D in (0.01, 0.18, 0.5, 0.94, 0.999):
        B = 1-D*D
        x = 1-D
        for s in (0.001, 0.11, 0.5, 0.93, 1):
            r = lens_radius(D, s)
            e = (B-r*r)**2/(2*D*(B+r*r))
            v = (B-r*r)**2/(8*D)
            ds = simpson(lambda u: f(B, lens_radius(D, u))-f(B, r), 0, s, 12000)
            dv = simpson(lambda u: (lens_radius(D, u)**3-r**3)/3, 0, s, 12000)
            assert isclose(ds, e, abs_tol=1e-10, rel_tol=2e-7)
            assert isclose(dv, v, abs_tol=1e-10, rel_tol=2e-7)
            assert e <= D*x + 1e-13
            assert (B/2-D*e/2-e*e/6)*e-v >= x*e*(B-r*r)/6-1e-14


def check_overlaps():
    # Active centers on a meridian selected by the equatorial minimizer.
    rng = Random(541713)
    count = 0
    switches = 0
    for A in (0.2, 0.55, 0.88):
        b = sqrt(1-A*A)
        for t in (1e-3, 1e-5, 1e-7):
            centers = [(0., 0., A), (0., 0., -A)]
            for i in range(140):
                p = (t/(2*b))**rng.random() * (1-b) if i else t/(2*b)
                tau = t*rng.uniform(0.1, 1.) if i else t
                z2 = A*A-p*p-2*b*p+tau
                if z2 < 0:
                    continue
                phi = rng.uniform(-1, 1)*min(3., sqrt(t/p))
                c = (-p*cos(phi), -p*sin(phi), rng.choice((-1, 1))*sqrt(z2))
                if all(sum((u-v)**2 for u, v in zip(c, d)) <= 4*A*A for d in centers):
                    centers.append(c)
            for theta in (0., sqrt(t)/2, -sqrt(t)/2, 0.6):
                def radius(c, s):
                    x, y, z = c
                    dot = (x*cos(theta)+y*sin(theta))*sqrt(1-s*s)+s*z
                    return dot+sqrt(dot*dot+1-x*x-y*y-z*z)
                prev = min(centers, key=lambda c: radius(c, 0.))
                sign = 1 if prev[2] <= 0 else -1
                for j in range(151):
                    s = sign*(A/10)*10**(-9*j/150)
                    c = min(centers, key=lambda c: radius(c, s))
                    assert sign*c[2] <= A/2
                    switches += int(c != prev)
                    prev = c
                    count += 1
    print('Meridian samples', count, 'active-center changes', switches)


def losses(A, h, n=96):
    # Both hemispheres and both signs of longitude. Return unnormalized losses.
    B = 1-A*A
    d = 1-sqrt(B)+h
    smax = min(1., (2*h+h*h)/(2*A*(1-A)))
    ds = dv = 0.
    for i in range(n):
        s = smax*(i+0.5)/n
        R = lens_radius(A, s)
        p = d*sqrt(1-s*s)
        limit = (A*A-d*d+2*A*R*s)/(2*R*p)
        if limit >= 1:
            continue
        angle = acos(max(-1., limit))
        wt = 4*angle*smax/n**2
        for j in range(n):
            dot = -p*cos(angle*(j+0.5)/n)
            r = dot+sqrt(dot*dot+1-d*d)
            assert r <= R+1e-12
            ds += wt*(f(B, R)-f(1-d*d, r))
            dv += wt*(R**3-r**3)/3
    return ds, dv


def check_sharpness():
    print('a    h        (a-A)/h^1.5    deficit/h^1.5    removed volume/h^2.5')
    for a in (0.2, 0.55, 0.88):
        for h in (1e-3, 1e-4, 1e-5):
            lo, hi = a-h, a
            assert losses(lo, h)[0] < 4*pi*h
            for _ in range(33):
                A = (lo+hi)/2
                if 4*pi*(a-A) > losses(A, h)[0]:
                    lo = A
                else:
                    hi = A
            ds, dv = losses(A, h)
            e = a-A
            deficit = 2*pi*e*(1-A*A-A*e-e**2/3)-dv
            assert abs(4*pi*e-ds) < 1e-8*h
            assert deficit > 0 and dv > 0
            print(f'{a:.2f} {h:.0e} {e/h**1.5:15.7f} {deficit/h**1.5:17.7f} {dv/h**2.5:18.7f}')


if __name__ == '__main__':
    check_truncations()
    check_overlaps()
    check_sharpness()


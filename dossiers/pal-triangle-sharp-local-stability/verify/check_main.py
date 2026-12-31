"""Independent numerical checks of the local Pal estimates. Standard library only."""
import math
import random

sqrt = math.sqrt
ell = 1 / sqrt(3)


def dot(a, b):
    return sum(x*y for x, y in zip(a, b))


def sub(a, b):
    return a[0]-b[0], a[1]-b[1]


def point_distance(p, poly):
    # Counterclockwise polygon.
    outside = False
    best = math.inf
    for a, b in zip(poly, poly[1:]+poly[:1]):
        d, w = sub(b, a), sub(p, a)
        if d[0]*w[1] < d[1]*w[0]:
            outside = True
        u = max(0, min(1, dot(w, d)/dot(d, d)))
        best = min(best, math.hypot(w[0]-u*d[0], w[1]-u*d[1]))
    return best if outside else 0


def hausdorff(a, b):
    return max(max(point_distance(p, b) for p in a),
               max(point_distance(p, a) for p in b))


def widths(poly):
    for a, b in zip(poly, poly[1:]+poly[:1]):
        x, y = sub(a, b)
        values = [dot(p, (-y, x)) for p in poly]
        yield (max(values)-min(values))/math.hypot(x, y)


def equilateral(p, y, theta):
    c, s = math.cos(theta), math.sin(theta)
    return [(p-ell*c, -y-ell*s), (p+ell*c, -y+ell*s), (p-s, -y+c)]


def check_kites(rng):
    for t in (0.02, 0.01, 0.005, 0.002, 0.001, 0.0005):
        h = 1-t
        L = h/sqrt(4*h*h-1)
        m = (1-h*h)/(h+sqrt(h*h-(1/L**2-1)*(1-h*h)))
        kite = [(-L, 0), (0, -m), (L, 0), (0, h)]
        assert all(abs(w-1) < 1e-13 for w in widths(kite))
        r = m/L
        y = (m*math.hypot(1, r)+r*(L-ell))/(1+math.hypot(1, r))
        d = hausdorff(kite, equilateral(0, y, 0))
        assert abs(d-(m-y)) < 1e-13
        excess = L*(h+m)/ell-1
        e1 = (d-t/2)/t**2
        e2 = (excess-2*d/3)/d**2
        print(f't={t:.5f}  distance coefficient {e1:.7f}  normalized area coefficient {e2:.7f}')
        assert abs(e1-7/12) < 5*t
        assert abs(e2-64/9) < 30*t
        for _ in range(500):
            p = rng.uniform(-0.2, 0.2)*t
            theta = rng.uniform(-1, 1)*t*t
            trial = equilateral(p, y+rng.uniform(-1, 1)*t*t, theta)
            assert hausdorff(kite, trial) >= d-10*t**3


def check_cones():
    # Fix the right vertex. Reflect the two modes whose apex is elsewhere.
    for j in range(12001):
        a = math.radians(-90+j/100)
        apex = -0.5*math.cos(a+math.pi/6)
        forward = [apex]
        reverse = [-apex]
        for angle in (a, -math.pi/3-a):
            n = math.cos(angle), math.sin(angle)
            plain = dot(n, (ell/3, 0.5))
            extended = dot(n, (-2*ell/3, -0.5))
            forward.append(max(plain, extended))
            reverse.append(-plain)
        for values in (forward, reverse):
            assert max(values) <= 0.5+1e-12
            assert sorted(values)[-2] < 0.49


def check_trapezoids(rng):
    for _ in range(20000):
        t = 10**rng.uniform(-6, -2)
        D = t+1.5*t*t
        # Two shallow supports.
        r = t/4
        xm, xp = sorted((rng.uniform(-1, 1), rng.uniform(-1, 1)))
        delta = xp-xm
        zm, zp = D+r*xm, D-r*xp
        trap = ((1+xm)*zm+delta*(zm+zp)+(1-xp)*zp)/2
        assert abs(trap-(D+(D-r)*delta/2+r*xp*xm)) < 1e-15
        assert trap >= D+t*delta/4-1e-15
        # Two steep supports with a central point between them.
        r = t-12*t*t
        x0 = rng.uniform(-5*t, 5*t)
        z0 = t+rng.uniform(-5, 5)*t*t
        xm, xp = rng.uniform(-1, x0), rng.uniform(x0, 1)
        delta = xp-xm
        zm, zp = D+r*xm, D-r*xp
        area = ((1+xm)*zm+(x0-xm)*(zm+z0)
                +(xp-x0)*(z0+zp)+(1-xp)*zp)/2
        bound = D+(z0-r)*delta/2+r*x0*(xm+xp)/2
        assert abs(area-bound) < 1e-15
        assert area >= D-1e-15


def check_flat_caps(rng):
    # A horizontal bottom segment spans [-a*t, c*t] in X coordinates.
    # Choose the depth so the less steep of the inclined lower edges
    # has the same slope magnitude as for the kite.
    for t in (0.01, 0.003, 0.001, 0.0003):
        h = 1-t
        L = h/sqrt(4*h*h-1)
        m = (1-h*h)/(h+sqrt(h*h-(1/L**2-1)*(1-h*h)))
        for i in range(500):
            a = rng.uniform(0, 1.45)
            c = a if i % 2 == 0 else rng.uniform(0, 1.45)
            b = m*(1-min(a, c)*t)
            poly = [(-L, 0), (-a*t*L, -b), (c*t*L, -b), (L, 0), (0, h)]
            assert abs(min(widths(poly))-1) < 1e-13
            area_over_L = b*(1+(a+c)*t/2)
            assert area_over_L >= t+1.5*t*t-4*t**3
            u = (b+t*t/3)/2
            d_upper = hausdorff(poly, equilateral(0, u, 0))
            assert d_upper <= b/2-t*t/6+4*t**3
            excess = L*(h+area_over_L)/ell-1
            assert excess >= 2*d_upper/3+64*d_upper**2/9-10*t**3


if __name__ == '__main__':
    random_source = random.Random(2026)
    check_cones()
    check_trapezoids(random_source)
    check_kites(random_source)
    check_flat_caps(random_source)
    print('All checks passed.')

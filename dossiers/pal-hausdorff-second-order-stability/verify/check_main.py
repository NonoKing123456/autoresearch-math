"""Numerical checks for PROOF_NOTE.md. Run with Python 3, standard library only."""
from math import cos, sin, sqrt, hypot
from random import Random

root3 = sqrt(3)
a = 1 / root3
rng = Random(70423)


def cross(o, p, q):
    return (p[0]-o[0])*(q[1]-o[1]) - (p[1]-o[1])*(q[0]-o[0])


def hull(points):
    def chain(pts):
        part = []
        for p in pts:
            while len(part) >= 2 and cross(part[-2], part[-1], p) <= 0:
                part.pop()
            part.append(p)
        return part[:-1]

    ordered = sorted(set(points))
    return chain(ordered) + chain(reversed(ordered))


def edges(poly):
    return zip(poly, poly[1:] + poly[:1])


def area(poly):
    return sum(cross((0, 0), p, q) for p, q in edges(poly)) / 2


def edge_widths(poly):
    for p, q in edges(poly):
        yield max(cross(p, q, z) for z in poly) / hypot(q[0]-p[0], q[1]-p[1])


def distance(z, poly):
    if all(cross(p, q, z) >= 0 for p, q in edges(poly)):
        return 0
    best = float("inf")
    for p, q in edges(poly):
        dx, dy = q[0]-p[0], q[1]-p[1]
        x, y = z[0]-p[0], z[1]-p[1]
        u = max(0, min(1, (x*dx+y*dy)/(dx*dx+dy*dy)))
        best = min(best, hypot(x-u*dx, y-u*dy))
    return best


def hausdorff(poly, other):
    return max(max(distance(p, other) for p in poly),
               max(distance(q, poly) for q in other))


def kite(t):
    lo, hi = 1-t, 1
    for _ in range(60):
        y = (lo+hi)/2
        x = y/sqrt(4*y*y-1)
        if y+t < hypot(1, t/x):
            lo = y
        else:
            hi = y
    return [(-x, 0), (0, -t), (x, 0), (0, y)]


def equilateral(H, d, theta):
    c, s = cos(theta), sin(theta)
    return [(H-a*c, -d-a*s), (H+a*c, -d+a*s), (H-s, -d+c)]


def check_kites():
    # Test the explicit comparison and sample alternative rigid motions.
    print(" t        (D-t/3)/t^2    (rho-t/2)/t^2    (D-2rho/3)/rho^2")
    for t in (0.02, 0.01, 0.005, 0.002, 0.001, 0.0005, 0.0002, 0.0001):
        poly = kite(t)
        x = poly[2][0]
        assert max(abs(w-1) for w in edge_widths(poly)) < 1e-14
        deficit = root3*area(poly)-1
        d0 = t/2+t*t/6
        R = t-d0
        upper = hausdorff(poly, equilateral(0, d0, 0))
        assert abs(upper-R) < 3*t**3
        assert abs(deficit-t/3-5*t*t/3) < 3*t**3
        best = upper
        for i in range(1000):
            H = rng.uniform(-0.3, 0.3)*t
            d = d0+rng.uniform(-1, 1)*t**(1+i%3)
            theta = t*H/(a*x)+rng.uniform(-1, 1)*t**(1+i%3)
            rho = hausdorff(poly, equilateral(H, d, theta))
            assert rho+1e-14 >= (t-d)*cos(theta)-H*sin(theta)
            assert rho*hypot(1, t/x)+1e-14 >= (
                d-t+t*a*cos(theta)/x+abs(t*H/x-a*sin(theta)))
            best = min(best, rho)
        assert best >= R-3*t**3
        coeff = (deficit-2*best/3)/best**2
        assert abs(coeff-64/9) < 30*t
        print(f"{t:7.4f}    {(deficit-t/3)/t**2:11.7f}     "
              f"{(best-t/2)/t**2:11.7f}      {coeff:11.7f}")


def check_caps():
    # Rescale x=t=1. Equation (13) becomes 2*(area-1) >= H+ + H- - 2.
    for i in range(5000):
        p = [-1, -0.999999, 0, 0.999999, 1, rng.uniform(-1, 1)][i % 6]
        points = [(-1, 0), (1, 0), (p, -1)]
        for _ in range(i % 12):
            points.append((rng.uniform(-1, 1), -rng.random()))
        if i % 4 == 0:
            points.append((rng.uniform(-1, 1), -1))
        excess = area(hull(points))-1
        for r in (1/3, rng.random()/(1+abs(p)), 1/(1+abs(p))):
            gain = sum(max(-y+sign*r*x for x, y in points)
                       for sign in (-1, 1))-2
            assert -1e-14 <= gain <= 2*excess+1e-14
    print("5000 caps passed, including flat bottoms and endpoint limits.")


def check_cones():
    for k in range(10001):
        y = -1+1.5*k/10000
        x = sqrt(1-y*y)
        for sign in (-1, 1):
            ux = sign*x
            v = sign*a*ux/3+y/2
            q = -sign*2*a*ux/3-y/2
            assert -0.5 <= v <= 5/12+1e-15
            assert q <= 0.5
    print("Normal cone projection checks passed.")


if __name__ == "__main__":
    check_cones()
    check_caps()
    check_kites()

"""Numerical cross-checks for PROOF_NOTE.md. Uses only the standard library."""
from math import acos, atan2, cos, sin, pi, sqrt, fsum, hypot, isclose
from random import Random


def cross(p, q):
    return p[0]*q[1] - p[1]*q[0]


def hull(points):
    def chain(seq):
        out = []
        for x, y in seq:
            while len(out) >= 2:
                p, q = out[-2:]
                if cross((q[0]-p[0], q[1]-p[1]), (x-p[0], y-p[1])) > 0:
                    break
                out.pop()
            out.append((x, y))
        return out[:-1]
    pts = sorted(set(points))
    return chain(pts) + chain(reversed(pts))


def disk_identity(poly, a):
    """Check the multiplier on arbitrary polygons inside the disk containing 0."""
    s, c = sin(a), cos(a)
    k = s**3/(s-a*c)
    lam = c + k*a/s
    area2, perim, atoms, slack = [], [], [], []
    for p, q in zip(poly, poly[1:]+poly[:1]):
        dx, dy = q[0]-p[0], q[1]-p[1]
        length = hypot(dx, dy)
        h = cross(p, q)/length
        assert 0 < h <= 1
        t = acos(h)
        atoms.append(length*(h-lam + k*t/sin(t)))
        area2.append(cross(p, q))
        perim.append(length)
    # Integrate the slack over each normal cone by composite Simpson.
    for i, p in enumerate(poly):
        u, v = poly[i-1], poly[(i+1)%len(poly)]
        start = atan2(u[0]-p[0], p[1]-u[1])
        stop = atan2(p[0]-v[0], v[1]-p[1])
        span = (stop-start) % (2*pi)
        r2 = p[0]**2+p[1]**2
        def integrand(theta):
            h = p[0]*cos(theta)+p[1]*sin(theta)
            t = acos(h)
            return k*(sin(t)-t*h)/sin(t)**3*(1-r2)
        N = 200
        slack.append(span/(3*N)*fsum(
            (1 if j in (0, N) else 4 if j%2 else 2)*integrand(start+j*span/N)
            for j in range(N+1)))
    lhs = fsum(area2)-lam*fsum(perim)+2*pi*k
    rhs = fsum(atoms)+fsum(slack)
    assert abs(lhs-rhs) < 1e-9, (lhs, rhs)
    return abs(lhs-rhs)


def check_geometry(arcs, a, angle):
    """Compare actual widths with the cosines from the subdivision normals."""
    vertices, normals = [], []
    for j, arc in enumerate(arcs):
        rotation = j*2*pi/3
        # Unit equilateral triangle centered at zero with first corner on the left.
        center = (-cos(rotation)/sqrt(3), -sin(rotation)/sqrt(3))
        beta = rotation-pi/6
        for t in arc:
            vertices.append((center[0]+cos(beta), center[1]+sin(beta)))
            normals.extend([beta, beta+pi])
            beta += 2*t
        normals.extend([beta, beta+pi])
    assert len(hull(vertices)) == len(vertices)
    for theta in [j*2*pi/367 for j in range(367)] + normals:
        projections = [x*cos(theta)+y*sin(theta) for x, y in vertices]
        width = max(projections)-min(projections)
        assert abs(width-max(cos(theta-v) for v in normals)) < 1e-13
    for theta in (-pi/6, -pi/6+angle):
        projections = [x*cos(theta)+y*sin(theta) for x, y in vertices]
        assert abs(max(projections)-min(projections)-1) < 1e-13
    perim = fsum(hypot(p[0]-q[0], p[1]-q[1])
                 for p, q in zip(vertices, vertices[1:]+vertices[:1]))
    assert abs(perim-6*len(arcs[0])*sin(a)) < 1e-13


def sharpness(n):
    a = pi/(6*n)
    m, delta = n//2, 1/32
    b = delta*a/m
    loss = 4*m*sin(a)*sin(b/2)**2
    def gain(x):
        return 4*sin(a/2)*sin(x/2)*sin((a-x)/2)
    lo, hi = 0., a/2
    assert gain(hi) > loss
    for _ in range(80):
        r = (lo+hi)/2
        if gain(r) < loss:
            lo = r
        else:
            hi = r
    assert isclose(gain(r), loss, rel_tol=1e-12)
    assert r <= 10*delta**2*a/m
    first = [a+b]*m + [a-b]*m + [a]*(n-2*m)
    second = [r, a-r] + [a]*(n-1)
    all_gaps = first + second + [a]*n
    if n <= 16 or n in (33, 100):
        check_geometry([first, second, [a]*n], a, 2*m*(a+b))
    assert abs(fsum(first)-pi/6) < 1e-14
    assert abs(fsum(second)-pi/6) < 1e-14
    assert abs(fsum(map(sin, all_gaps))-3*n*sin(a)) < 1e-14
    # Stable evaluation of F(cos t) via divided differences of the integral.
    k = sin(a)**3/(sin(a)-a*cos(a))
    def F(t):
        c, h = cos(a), cos(t)
        diff = 2*sin((a+t)/2)*sin((a-t)/2)
        # substitution v=tanh(u/2) in the integral for phi
        N = 150
        def term(v):
            d = 1-v*v
            return 2*d*d/((1+v*v+c*d)**2*(1+v*v+h*d))
        return k*diff**2*fsum((1 if j in (0,N) else 4 if j%2 else 2)*term(j/N)
                              for j in range(N+1))/(3*N)
    D = m*sin(a+b)*F(a+b)+m*sin(a-b)*F(a-b)+sin(r)*F(r)+sin(a-r)*F(a-r)
    assert 0 < D < a**6
    direct = (fsum(sin(2*t) for t in all_gaps)-3*n*sin(2*a))/2
    assert abs(direct-D) < 2e-15, (D, direct)
    d_lower = sin(delta*a/2)**2
    return D/a**6, n**2*D/d_lower**2


if __name__ == '__main__':
    rng = Random(21)
    errors = []
    for _ in range(40):
        points = []
        for j in range(20):
            angle = (j+rng.random())*pi/10
            radius = rng.uniform(.68, .99)
            points.append((radius*cos(angle), radius*sin(angle)))
        errors.append(disk_identity(hull(points), pi/(6*rng.randint(2, 80))))
    print('Maximum disk identity error', max(errors))
    print('n, deficit/a^6, n^2 * deficit / distance_lower_bound^2')
    for n in list(range(2,101)) + [200, 999, 1000, 10000]:
        result = sharpness(n)
        if n <= 6 or n >= 100:
            print(n, *result)

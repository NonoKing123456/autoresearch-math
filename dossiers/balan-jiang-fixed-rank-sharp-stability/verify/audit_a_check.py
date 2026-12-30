"""Independent cold audit. Run with python -IS verify/audit_a_check.py."""

import itertools
import math
import random
from fractions import Fraction


def dot(x, y):
    return sum(a * b for a, b in zip(x, y))


def orbit(v):
    return sorted({
        tuple(sign * a for sign, a in zip(signs, perm))
        for perm in itertools.permutations(v)
        for signs in itertools.product((-1, 1), repeat=3)
    })


def cross(a, b):
    return tuple(a[(i+1) % 3] * b[(i+2) % 3] - a[(i+2) % 3] * b[(i+1) % 3]
                 for i in range(3))


def height(rows, x):
    return sum(abs(dot(v, x)) for v in rows)


def check_certificates():
    # In a 3D chamber cut out by v.x=0, h is linear. Its minimum on
    # the sphere is achieved on an extreme ray by the triangle inequality.
    # Each such ray is perpendicular to two independent arrangement normals.
    cases = 0
    largest_ratio = Fraction(0)
    for seed in [(1, 1, 1), (2, 1, 0), (3, 2, 1), (1000, 999, 1)]:
        block = orbit(seed)
        rays = {cross(v, w) for v, w in itertools.combinations(block, 2)}
        rays.discard((0, 0, 0))
        floor, minimizer = min((Fraction(height(block, x)**2, dot(x, x)), x)
                               for x in rays)
        frame = orbit(minimizer)
        scale = Fraction(len(frame) * dot(minimizer, minimizer), 3)
        for rank in range(3, 12):
            # Orthogonal sum with anisotropic one-dimensional blocks (plus a
            # zero row). This destroys scalar optimality in higher dimensions.
            weights = [(1, 17, 100000)[j % 3] for j in range(rank-3)]
            axes = [tuple(int(i == j) for i in range(rank)) for j in range(3, rank)]
            rows = [v + (0,) * len(weights) for v in block]
            rows += [tuple(w*a for a in axis) for w, axis in zip(weights, axes)]
            rows.append((0,) * rank)
            # h is the sum of block heights. Squaring proves feasibility of
            # diag(floor*I_3, weights^2); the orbit gives a primal certificate.
            factors = [(y + (0,) * len(weights), 1 / scale) for y in frame]
            factors.extend((axis, Fraction(1)) for axis in axes)
            for i in range(rank):
                for j in range(i + 1):
                    assert sum(t*y[i]*y[j] for y, t in factors) == int(i == j)
            primal = sum(t*height(rows, y)**2 for y, t in factors)
            dual = 3*floor + sum(w*w for w in weights)
            assert primal == dual
            denominator = sum(height(rows, row) for row in rows)
            ratio = primal / denominator
            b = rank*math.gamma(rank/2)/(math.sqrt(math.pi)*math.gamma((rank+1)/2))
            assert 1 <= ratio < b
            largest_ratio = max(largest_ratio, ratio)
            cases += 1
    assert largest_ratio > 1
    print(f"{cases} exact primal/dual certificates, largest factorization ratio {largest_ratio}")


def check_contraction():
    # Positive definiteness of (1+delta)I - sum vv^T/d_i by exact Schur
    # complements, including spectra at distance far below machine precision
    # from saturation. Repeat with zero shift allowing exact zero pivots.
    rng = random.Random(19037)
    cases = 0
    for r in range(3, 12):
        axes = [tuple(int(i == j) for i in range(r)) for j in range(r)]
        generic = [tuple(rng.randrange(-4, 5) for _ in range(r)) for _ in range(2*r)]
        thin = [tuple((10**18 if j == 0 else 0) + v[j] for j in range(r)) for v in axes]
        for rows in (axes, axes + generic, axes + thin + thin):
            degrees = [height(rows, v) for v in rows]
            for shift in (0, Fraction(1, 10**30)):
                a = [[(1+shift)*int(i == j) - sum(Fraction(v[i]*v[j], d)
                      for v, d in zip(rows, degrees)) for j in range(r)] for i in range(r)]
                for i in range(r):
                    pivot = a[i][i]
                    assert pivot >= 0
                    if pivot == 0:
                        assert shift == 0 and not any(a[i][i:])
                        continue
                    for j in range(i+1, r):
                        for k in range(i+1, r):
                            a[j][k] -= a[j][i]*a[i][k]/pivot
            cases += 1
    print(f"{cases} exact semidefinite contraction checks including equality and ill-conditioning")


def belt(length, z, s):
    if s == 0:
        return 0.0
    v = length*z/s
    # K = -(d/dv)^4 exp(-v^2/2), the radial integral for d=3.
    return -math.pi*(v**4-6*v*v+3)*math.exp(-v*v/2)/(4*s**5)


def zonal_values(length, count):
    # On S^3 the angular law is (2/pi)sin(theta)^2 dtheta. Both
    # endpoints are removable and no endpoint evaluation is needed.
    for j in range(count):
        theta = math.pi*(j+0.5)/count
        s, z = math.sin(theta), math.cos(theta)
        g = belt(length, z, s)
        h = abs(z)*math.exp(-0.5*(length*s/z)**2) if z else 0.0
        yield theta, s, g, h


def cosine_multiplier(n):
    # sin((n+1)t)/sin(t) is U_n(cos(t)), orthonormal for the S^3 zonal
    # law. Integrate |cos(t)|sin(t)sin((n+1)t) by product-to-sum
    # on [0,pi/2], double, normalize and divide by U_n(1)=n+1.
    return 4*(-1)**(n//2+1)/(math.pi*(n-1)*(n+1)*(n+3))


def check_harmonics():
    # This route tests Tg numerically without integrating |x.u|g(u)
    # in the coordinates used to derive (15). Test even modes of both
    # multiplier signs at degrees below, near, and above the cap bandwidth.
    c = 4/(3*math.pi)
    worst = 0.0
    modes = 0
    for length in (2, 4, 9, 17):
        samples = list(zonal_values(length, 2048))
        count = len(samples)
        mass = 2/count*math.fsum(s*s*h for _, s, _, h in samples)
        mean = 2/count*math.fsum(s*s*g for _, s, g, _ in samples)
        assert 0.2 < mass*length**3 < 2
        assert abs(c*length**2*mean/mass-1) < 2e-8
        variance = 2/count*math.fsum(s*s*(g-mean)**2 for _, s, g, _ in samples)
        assert length*variance > 1
        # A kinked even 1-Lipschitz test f(p)=|p.u| attains U_L(u)=1/M_L.
        kink = 2/count*math.fsum(s*s*abs(math.cos(t))*g for t, s, g, _ in samples)
        # Composite midpoint has O(step^2) error at this equatorial kink.
        assert abs(length**2*kink-1) < 0.0003

        for n in range(0, 6*length+1, 2):
            ghat = 2/count*math.fsum(s*math.sin((n+1)*t)*(g-mean)
                                     for t, s, g, _ in samples)
            hhat = 2/count*math.fsum(s*math.sin((n+1)*t)*(h-mass)
                                     for t, s, _, h in samples)
            raw = abs(length**2*cosine_multiplier(n)*ghat-hhat)/((n+1)*mass)
            assert raw < 2e-8, (length, n, raw)
            worst = max(worst, raw)
            modes += 1
    print(f"{modes} centered S^3 harmonic checks, max normalized residual {worst:.3g}")


def gauss_panels(count, end):
    half = end/(2*count)
    for j in range(count):
        middle = (2*j+1)*half
        for sign in (-1, 1):
            node = math.sqrt((3+sign*2*math.sqrt(6/5))/7)
            weight = half*(18-sign*math.sqrt(30))/36
            yield middle-half*node, weight
            yield middle+half*node, weight


def check_signed_sums():
    # Polar coordinates about the test point x put the kink at an integration
    # endpoint. Conditional on x.u = cos(t), the transverse direction is
    # uniform on S^2, so any of its coordinates has density 1/2 on [-1,1].
    # Termwise conditioning integrates the sum even for noncoplanar axes.
    length = 6
    samples = list(zonal_values(length, 1024))
    mean = 2/1024*math.fsum(s*s*g for _, s, g, _ in samples)
    mass = 2/1024*math.fsum(s*s*h for _, s, _, h in samples)
    axes = [(1, 0, 0, 0), (-1, 1e-6, 0, 0), (0, 0, 1, 0),
            (2, 1, 0, -3), (0, 1, 1, 2), (-2, 4, 1, 3)]
    def unit(v):
        return tuple(a / math.sqrt(dot(v, v)) for a in v)
    axes = [unit(p) for p in axes]
    circle = [(math.cos(phi), w*math.sin(phi)/2) for phi, w in gauss_panels(64, math.pi)]
    worst = 0.0
    for x in [axes[0], axes[2], unit((3, -5, 1, -2))]:
        cosines = [max(-1.0, min(1.0, dot(p, x))) for p in axes]
        slopes = [math.sqrt((1-z)*(1+z)) for z in cosines]
        target = math.fsum(abs(z)*math.exp(-0.5*(length*s/z)**2)
                           for z, s in zip(cosines, slopes) if z) - length*mass
        terms = []
        for t, w in gauss_panels(64, math.pi/2):
            st, ct = math.sin(t), math.cos(t)
            inner = []
            for z, s in zip(cosines, slopes):
                for y, wy in circle:
                    u = ct*z + st*s*y
                    inner.append(wy*(belt(length, u, math.sqrt(max(0, (1-u)*(1+u)))) - mean))
            terms.append(w*(4/math.pi)*st**2*ct*math.fsum(inner))
        residual = abs(length**2*math.fsum(terms)-target)/(length*mass)
        assert residual < 3e-8, (cosines, residual)
        worst = max(worst, residual)
    print(f"3 direct signed-sum transforms on S^3, max residual / (L M_L) {worst:.3g}")


if __name__ == "__main__":
    check_certificates()
    check_contraction()
    check_harmonics()
    check_signed_sums()

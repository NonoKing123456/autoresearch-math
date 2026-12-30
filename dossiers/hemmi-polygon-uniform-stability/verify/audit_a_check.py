"""Independent audit of sections 4-7. Run with Python 3 and the standard library."""
from decimal import Decimal, localcontext
from math import atan2, cos, fsum, pi, sin, sqrt, tau
from random import Random


def cross(p, q):
    return p.real * q.imag - p.imag * q.real


def dot(p, q):
    return p.real * q.real + p.imag * q.imag


def hull(points):
    points = sorted(set(points), key=lambda p: (p.real, p.imag))

    def half(sequence):
        chain = []
        for p in sequence:
            while len(chain) >= 2 and cross(chain[-1]-chain[-2], p-chain[-1]) <= 0:
                chain.pop()
            chain.append(p)
        return chain[:-1]

    return half(points) + half(reversed(points))


def edges(poly):
    return list(zip(poly, poly[1:] + poly[:1]))


def perimeter(poly):
    return fsum(abs(q-p) for p, q in edges(poly))


def area(poly):
    return fsum(cross(p, q) for p, q in edges(poly)) / 2


def subdivision(n, jitter, rng):
    # Arc centers are the vertices of a fixed unit equilateral triangle.
    centers = (0j, 1+0j, complex(0.5, sqrt(3)/2))
    points = list(centers)
    for i, center in enumerate(centers):
        for j in range(1, n):
            angle = i*tau/3 + (j + jitter*rng.uniform(-1, 1))*pi/(3*n)
            points.append(center + complex(cos(angle), sin(angle)))
    return hull(points)


def directed_distance(source, target):
    segments = [(p, q-p, abs(q-p)**2) for p, q in edges(target)]
    result = 0.0
    for v in source:
        if all(cross(e, v-p) >= 0 for p, e, _ in segments):
            continue
        def distance(segment):
            p, e, norm2 = segment
            t = max(0.0, min(1.0, dot(v-p, e)/norm2))
            return abs(v-p-t*e)
        result = max(result, min(map(distance, segments)))
    return result


def energy(poly, a):
    """Integrate E exactly on a polygon using edge masses and vertex cone angles."""
    normals, atoms = [], []
    for p, q in edges(poly):
        normal = -1j*(q-p)/abs(q-p)
        normals.append(normal)
        atoms.append(abs(q-p)*(dot(p, normal)-cos(a))**2)
    slack = []
    for i, p in enumerate(poly):
        u, v = normals[i-1], normals[i]
        turn = atan2(cross(u, v), dot(u, v))
        assert turn >= 0 and abs(p) <= 1+2e-13
        slack.append(turn * max(0.0, 1-abs(p)**2))
    return fsum(atoms) + fsum(slack)


def check_mixtures():
    rng = Random(730721)
    cases = fine = 0
    disk_ratios, phase_ratios = [], []
    for n in (2, 3, 4, 7, 12):
        a = pi/(6*n)
        reference = subdivision(n, 0, rng)
        q = hull([p-r for p in reference for r in reference])
        target = 6*n*sin(a)
        for jitter in (0.0005/n, 0.001, 0.025, 0.24):
            low = subdivision(n, jitter, rng)
            high = subdivision(2*n, 0.19, rng)
            weight = (target-perimeter(low))/(perimeter(high)-perimeter(low))
            assert 0 < weight < 1
            for reflected in (False, True):
                # The two summands share [0,1] even under reflection.
                top = [v.conjugate() if reflected else v for v in high]
                k = hull([(1-weight)*p + weight*v for p in low for v in top])
                b = hull([p-v for p in k for v in k])
                assert abs(max(map(abs, b))-1) < 3e-13
                assert abs(perimeter(k)-target) < 5e-12
                e = energy(b, a)
                disk = area(b)-area(q)
                d = area(k)-area(reference)
                mixed = (area(b)-2*area(k))/2
                assert abs(d-disk/2-(sqrt(3)/2-mixed)) < 3e-14
                assert sqrt(3)/2-mixed >= -3e-14 and d > 0
                placed_distance = max(directed_distance(k, reference),
                                      directed_distance(reference, k))
                assert a*placed_distance < 8*sqrt(d)
                # With shared corners the mixed-area term vanishes exactly.
                if not reflected:
                    assert abs(mixed-sqrt(3)/2) < 2e-12
                assert 0.05*e-3e-14 <= 2*disk <= 5*e+3e-14
                if e > 1e-12:
                    disk_ratios.append(2*disk/e)
                if e < 0.01*a**6:
                    # Positive real axis endpoints persist, hence t0=0.
                    dh = max(directed_distance(b, q), directed_distance(q, b))
                    ratio = a*dh/sqrt(e)
                    assert ratio < 8, (n, jitter, reflected, ratio)
                    phase_ratios.append(ratio)
                    fine += 1
                cases += 1
    assert fine >= 5
    print(f"{cases} exact-perimeter mixtures, {fine} fine-regime tests, "
          f"max phase ratio {max(phase_ratios):.6g}, "
          f"2*disk excess / energy [{min(disk_ratios):.6g}, {max(disk_ratios):.6g}]")


def decimal_sine(x):
    term = value = x
    for j in range(1, 100):
        term *= -x*x / ((2*j)*(2*j+1))
        previous, value = value, value+term
        if previous == value:
            return value
    raise ArithmeticError("Taylor sum did not converge")


def upper_certificate(n):
    # Solve the exact chord equation as a quadratic in tan(r/2).
    # Read the area from the split angles without a root finder or F.
    pi_dec = Decimal("3.141592653589793238462643383279502884197169399375105820974944592307816406286208998628034825342117067982148086513282306647")
    m = n//2
    a = pi_dec/(6*n)
    b = a/(32*m)
    s = decimal_sine(a)
    c = 1-2*decimal_sine(a/2)**2
    loss = 4*m*s*decimal_sine(b/2)**2
    u = 1-c
    t = loss/(u+(u*u-loss*(2*s+loss)).sqrt())
    sr, cr = 2*t/(1+t*t), (1-t*t)/(1+t*t)
    su, cu = s*cr-c*sr, c*cr+s*sr
    assert 0 < sr < decimal_sine(a/2) and su > 0
    p_half = (m*(decimal_sine(a+b)+decimal_sine(a-b))
              + (3*n-2*m-1)*s + sr+su)
    assert abs(p_half-3*n*s) < Decimal("1e-104")
    d = (m*(decimal_sine(2*(a+b))+decimal_sine(2*(a-b)))
         - (2*m+1)*decimal_sine(2*a))/2 + sr*cr+su*cu
    # Separation modulo the width period is 2mb. The two-direction test
    # gives half of 1-cos(mb) as the Hausdorff lower bound.
    distance_bound = decimal_sine(m*b/2)**2
    assert Decimal("0.003") < d/a**6 < Decimal("0.006")
    return n*n*d/distance_bound**2


if __name__ == "__main__":
    check_mixtures()
    with localcontext() as context:
        context.prec = 115
        indices = [*range(2, 32), 100, 101, 10**6, 10**6+1, 10**12, 10**12+1]
        bounds = [upper_certificate(n) for n in indices]
        print(f"{len(indices)} direct sharpness checks through n={max(indices)}, "
              f"scaled upper certificates [{min(bounds):.6f}, {max(bounds):.6f}]")

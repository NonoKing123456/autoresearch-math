"""Run with python verify/check_main.py. Uses only the standard library."""

import cmath
from fractions import Fraction as F
from math import comb, cos, factorial, fsum, pi, sin, sqrt
from random import Random


def check_factorization():
    # Clear the denominator in the identity for R^2 - 1. Both
    # polynomials have degree at most 18, so 19 exact tests suffice.
    for n in range(1, 20):
        t = F(n, 20)
        numerator = ((9*t**4 - (4*t**6 - 1)**2)*(1+2*t**3)**2
                     - 4*t*(8*t**6+1)**2*(1-t**3))
        h = (1+6*t+7*t**2-2*t**3-4*t**4+18*t**5+36*t**6
             +16*t**7-16*t**8-8*t**9)
        assert numerator == (1-t)**2*(2*t**2+1)**2*(2*t**3-1)*h
    assert F(1, 216) >= 2*F(1, 500) + F(9, 4)*F(1, 500)**2
    eta = F(3, 16*500)
    assert 9*eta/32 > F(1, 10000)
    assert 34*F(9, 8)*(1 + F(3, 8)*F(22, 7)*100) < 5000
    print("Polynomial identity and constant checks passed.")


def roots(u):
    # Direct bisection on the two monotone branches.
    def branch(lo, hi, increasing):
        for _ in range(65):
            mid = (lo + hi)/2
            if (4*mid - mid**4 < u) == increasing:
                lo = mid
            else:
                hi = mid
        return (lo + hi)/2
    return branch(0, 1, True), branch(1, 2, False)


def check_roots():
    smallest = float("inf")
    for n in range(1, 3000):
        u = n/1000
        a, b = roots(u)
        ratio = sqrt(9-u*u)*(1/(4-4*a**3) + 1/(4*b**3-4))
        smallest = min(smallest, (ratio-1)/(u*(3-u)))
        assert (b-a)**2 <= 4*(3-u)/3
    assert smallest > 1/500
    print(f"Smallest sampled (R-1)/(u(3-u)) = {smallest:.9f}")


def check_taylor():
    # Laurent polynomials in q. Strip off i^k in degree k so all
    # intermediate coefficients are rational.
    def product(*polys):
        result = {0: F(1)}
        for poly in polys:
            new = {}
            for n, x in result.items():
                for m, y in poly.items():
                    new[n+m] = new.get(n+m, 0) + x*y
            result = new
        return result

    z = []
    for k in range(5):
        z.append({k-2*l: F(comb(k, l), 2**k*factorial(k)*(1+2*(k-2*l)))
                  for l in range(k+1)})
    coeff = []
    for k in range(5):
        terms = {}
        for m in range(k+1):
            conjugate = {-n: (-1)**m*x for n, x in z[m].items()}
            for n, x in product(z[k-m], conjugate).items():
                terms[n] = terms.get(n, 0) + x
        coeff.append(terms)
    _, a, b, c, d = coeff
    assert -b[0] == F(-2, 9) and -product(a, a)[0] == F(8, 9)
    means = (d[0], product(a, c)[0], product(b, b)[0],
             product(a, a, b)[0], product(a, a, a, a)[0])
    assert means == (F(2, 75), F(-16, 45), F(118, 2025), F(-56, 405), F(32, 27))
    weights = (F(3, 2), F(3, 4), F(3, 8), F(-3, 16), F(3, 128))
    assert sum(x*y for x, y in zip(means, weights)) == F(-34, 225)
    print("Exact Taylor coefficient checks passed.")


def perturbation_data(eps, n):
    # A sliding trapezoid rule integrates the tangent directly.
    s = [2*pi*k/n for k in range(n)]
    tangent = [cmath.exp(1j*(v+eps*cos(2*v))) for v in s]
    assert abs(sum(tangent))/n < 1e-12
    m = n//2
    acc = sum(tangent[:m])
    radii = []
    for k in range(m):
        radii.append(abs(acc+(tangent[k+m]-tangent[k])/2)*pi/n)
        acc += tangent[k+m]-tangent[k]
    # Remove the circle's own trapezoid error.
    circle = (pi/n)*cos(pi/n)/sin(pi/n)
    moments = {p: fsum((r/circle)**p for r in radii)/m
               for p in (2, 2.75, 3, 3.25, 4)}
    d2 = 2-2*max(abs(sum(z*cmath.exp(sign*1j*v)
                         for v, z in zip(s, tangent)))/n for sign in (-1, 1))
    return moments, d2


def check_perturbation(eps):
    coarse, _ = perturbation_data(eps, 2048)
    fine, d2 = perturbation_data(eps, 4096)
    # Richardson extrapolation removes the leading quadrature error.
    moments = {p: (4*fine[p]-coarse[p])/3 for p in fine}
    for p in (2, 2.75, 3.25, 4):
        assert abs((moments[p]-1)/eps**2 - p*(p-3)/9) < eps**2
    assert abs(d2/eps**2 - 0.5) < eps**2
    ratio = (1-moments[3])/d2**2
    assert abs(ratio-136/225) < eps**2
    print(f"eps={eps:g}  d^2/eps^2={d2/eps**2:.8f}  (1-M3)/d^4={ratio:.8f}")


def check_polygons():
    # Opposite edge pairs may be freely shuffled. This gives many closed
    # unit-speed polygons without imposing central symmetry. Integrate the
    # first tangent modes exactly and use the trapezoid upper bound for
    # the convex function |x|^3 on each linear piece.
    rng = Random(1347)
    for trial in range(500):
        m = rng.randrange(1, 65)
        half = [cmath.exp(2j*pi*rng.random()) for _ in range(m)]
        edges = half + [-z for z in half]
        if trial % 2:
            rng.shuffle(edges)
        step = pi/m
        points = [0j]
        for z in edges:
            points.append(points[-1]+step*z)
        assert abs(points[-1]) < 1e-12
        r = [abs(points[k+m]-points[k])/2 for k in range(m)]
        def mode(n):
            return abs(sum(z*cmath.exp(-1j*n*step*(k+0.5))
                           for k, z in enumerate(edges)))*sin(step/2)/pi
        d2 = 2-2*max(mode(1), mode(-1))
        # Refine each piece for cases with few edges, including m=1.
        upper = 0.0
        for k in range(m):
            start = (points[k+m]-points[k])/2
            diff = step*(edges[k+m]-edges[k])/2
            upper += sum(abs(start+j*diff/16)**3 for j in range(16))
        deficit_lower = 1-upper/(16*m)
        assert deficit_lower >= (max(r)-min(r))**4/10000
        assert deficit_lower >= d2**2/25_000_000
    print("500 polygon tests passed, including retraced segments.")


if __name__ == "__main__":
    check_factorization()
    check_roots()
    check_taylor()
    for epsilon in (0.12, 0.06, 0.03, 0.015):
        check_perturbation(epsilon)
    check_polygons()

"""Deterministic sanity checks for PROOF_NOTE.md. Run with Python 3."""
from fractions import Fraction as F
from itertools import product
from math import asin, cos, e, log, pi, sin, sqrt


def check_angles():
    # Normalize rho=1. Use the smallest spacing and both extremes of
    # perturbation in each coefficient, including nearly opposite directions.
    cases = 0
    for eps in (1, .99999, .75, .5, .1, .01, 1e-4, 1e-7):
        for side, i, j, k in product((-1, 1), range(-4, 5), range(-4, 5), range(41)):
            u, up = i * eps / 128, j * eps / 128
            a = asin(eps)
            z = up + side * (a + (pi - 2*a) * k / 40)
            w, t = side * eps / 4, 64 / eps
            det = sin(z - u)
            assert side * det >= 15 * eps / 16
            alpha, beta = sin(z - w) / det, sin(w - u) / det
            assert .5 < alpha <= 4/3 and 0 < beta <= 1/3
            for coeff in (alpha, beta):
                assert 0 < coeff*t - 2/abs(det)
                assert coeff*t + 2/abs(det) < 2*t
            cases += 1
    print("Angular intersection cases:", cases)


def check_mesh():
    # Leg length 4 yields a unit grid. Each child is specified by its
    # right-angle vertex and the common sign of its two leg directions.
    cells = [(x, y, 1) for x in range(4) for y in range(4-x)]
    cells += [(x, y, -1) for x in range(1, 4) for y in range(1, 5-x)]
    assert len(cells) == 16
    gx = gy = 0
    integrals = {2: F(0), 4: F(0)}
    for x, y, d in cells:
        verts = [(x, y), (x+d, y), (x, y+d)]
        assert all(i >= 0 and j >= 0 and i+j <= 4 for i, j in verts)
        a, b, c = [int(point == (1, 1)) for point in verts]
        dx, dy = d*(b-a), d*(c-a)
        assert dx*dx + dy*dy <= 2
        gx += dx
        gy += dy
        for p in integrals:
            integrals[p] += F(a+b+c, (p+1)*(p+2))
    assert gx == gy == 0
    assert integrals == {2: F(1, 2), 4: F(1, 5)}
    assert 2*integrals[2] >= F(4**4, 1536)
    print("Mesh gradients and exact hat integrals:", integrals)


def check_constants():
    assert (sqrt(2)+1)**2 <= 6
    assert 9*(e-1)-27 <= -9
    assert 1536*99 < 400**2
    assert 3 + F(1536, 16) == 99
    # sqrt(2) < 3/2 is sufficient even with rational rounding.
    gain = 2*(F(1, 400) - F(3, 2*4096)) - F(2, 3000)
    assert gain > F(36, 10000) > F(8196, 3000000)
    for s in range(1, 65):
        vals = [4*sin(pi*p/(2*s))**2 for p in range(s)]
        for p, eigenvalue in enumerate(vals):
            v = [cos(pi*p*(x+.5)/s) for x in range(s)]
            for x in range(s):
                lv = 2*v[x] - v[max(0, x-1)] - v[min(s-1, x+1)]
                assert abs(lv - eigenvalue*v[x]) < 1e-11
        energy = sum(3/(a+b) for a in vals for b in vals if a+b > 0)
        assert energy <= 9*s*s*(1+log(s))/4
        assert 4*s*s*energy + 4*(s**4+s*s) <= 20*s**4*(1+log(s))
    print("Cost constants and path spectra for sides 1 through 64 passed.")


if __name__ == "__main__":
    check_angles()
    check_mesh()
    check_constants()

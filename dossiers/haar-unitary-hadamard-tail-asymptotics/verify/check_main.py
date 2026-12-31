"""Verify the geometry, finite part and matching in PROOF_NOTE.md with Python 3."""

import math
from fractions import Fraction as F
from itertools import permutations, product


G = range(4)
N = range(1, 4)
cells = list(product(G, repeat=2))


def chi(i, j):
    return (-1)**bin(i & j).count("1")


def swap(i):
    return ((i & 1) << 1) | (i >> 1)


skew = [(d, e) for d, e in cells if chi(d, e) == -1]
defect = [(a, swap(a)) for a in N]


# Store each entry as a pair of fractions, in row-major order.
def word(u, d, e, imaginary=False):
    result = []
    for i, j in cells:
        r, s = u[4*(i ^ d) + j]
        if imaginary:
            r, s = -s, r
        result.append((chi(i, e)*r, chi(i, e)*s))
    return result


def path(pairs):
    u = [(F(chi(i, j), 2), 0) for i, j in cells]
    for (d, e), (c, s) in zip(defect, pairs):
        assert c*c + s*s == 1
        v = word(u, d, e, True)
        u = [(c*r+s*x, c*t+s*y) for (r, t), (x, y) in zip(u, v)]
    # Test the row inner products, including off the axes.
    for i, j in cells:
        rows = list(zip(u[4*i:4*i+4], u[4*j:4*j+4]))
        assert sum(r*x+t*y for (r, t), (x, y) in rows) == int(i == j)
        assert sum(r*y-t*x for (r, t), (x, y) in rows) == 0
    return u


def gram(columns):
    return [[sum(x*y for x, y in zip(a, b)) for a in columns] for b in columns]


def determinant(m):
    # Positive definite Gram matrices have positive pivots.
    a = [row[:] for row in m]
    det = 1
    for i, row in enumerate(a):
        assert row[i] > 0
        det *= row[i]
        for j in range(i+1, len(a)):
            f = a[j][i] / row[i]
            a[j] = [x-f*y for x, y in zip(a[j], row)]
    return det


def check_axes():
    assert len(skew) == 6
    for a in N:
        for p, q in [(0, 1), (1, 3), (-2, 5), (12, 29)]:
            c, s = F(q*q-p*p, q*q+p*p), F(2*p*q, q*q+p*p)
            ct, st = c*c-s*s, 2*c*s
            u = path([(c, s) if j == a else (1, 0) for j in N])
            assert all(r*r+t*t == F(1, 4) for r, t in u)
            phases = [[(-t, r) if ij[axis] == k else (0, 0)
                       for ij, (r, t) in zip(cells, u)]
                      for axis, labels in enumerate((G, N)) for k in labels]
            coords = [[(r*F(1, 2), t*F(1, 2))
                       for r, t in word(u, d, e, (d, e) in defect)]
                      for d, e in skew + defect]
            columns = [[x for pair in col for x in pair] for col in phases + coords]
            assert determinant(gram(columns)) == ct**4/4
            diffs = [[2*(r*x+t*y) for (r, t), (x, y) in zip(u, v)] for v in coords]
            diag = [1 if d == a else ct**2 for d, e in skew]
            diag += [0 if j == a else st**2 for j in N]
            assert gram(diffs) == [[x if i == j else 0 for j in range(9)]
                                   for i, x in enumerate(diag)]
    print("Exact axis Jacobians and transverse forms passed (12 samples).")


def check_moduli():
    for signs in product([-1, 1], repeat=3):
        pairs = [(F(k*k-1, k*k+1), F(sign*2*k, k*k+1))
                 for sign, k in zip(signs, [3, 5, 8])]
        u = path(pairs)
        z = {a: 2*c*s for a, (c, s) in zip(N, pairs)}
        for (i, j), (r, t) in zip(cells, u):
            expected = 1 + sum(chi(i, swap(a))*chi(j, a) *
                               math.prod(z[b] for b in N if b != a) for a in N)
            assert 4*(r*r+t*t) == expected
        for d, e in skew:
            v = word(u, d, e)
            assert any(word(word(word(u, a, b), d, e), a, b) ==
                       [(-r, -t) for r, t in v] for a, b in defect)
    print("Exact moduli and signed permutation symmetries passed.")


def check_graph():
    vertices = {tuple(chi(i, ((0,) + perm)[j]) for i, j in cells)
                for perm in permutations(N)}
    assert len(vertices) == 6
    edges = {}
    for v in vertices:
        for r in N:
            c, = [j for j in N if v[4*r+j] == 1]
            block = [4*i+j for i in N for j in N if i != r and j != c]
            end = tuple(-x if k in block else x for k, x in enumerate(v))
            assert end in vertices and end != v
            for sign in (-1, 1):
                mid = tuple(sign*1j*x if k in block else x for k, x in enumerate(v))
                for i, j in cells:
                    assert sum(mid[4*i+k]*mid[4*j+k].conjugate() for k in G) == 4*(i == j)
                edges.setdefault(mid, set()).add((v, end))
    assert len(edges) == 18
    for incidence in edges.values():
        assert len(incidence) == 2
        assert all((v, u) in incidence for u, v in incidence)
    print("Six vertices, 18 arcs and 36 oriented ends passed.")


def integrate(f, n=4096):
    # Composite Simpson rule on [0,1].
    return (f(0) + f(1) + math.fsum((4 if k % 2 else 2)*f(k/n)
                                    for k in range(1, n))) / (3*n)


def check_coefficients():
    # The moment polynomials have degree at most three in each variable.
    for a, b, c in product(range(-1, 3), repeat=3):
        values = [s*b*c+t*c*a+s*t*a*b for s, t in product([-1, 1], repeat=2)]
        assert sum(values) == 0
        assert sum(x*x for x in values) == 4*((a*b)**2+(b*c)**2+(c*a)**2)
        assert sum(x**3 for x in values) == 24*(a*b*c)**2

    # Integrate the subtracted axis density and the regular arcs separately.
    def remainder(s):
        if s == 0:
            return 0
        return math.expm1(-1.5*math.log1p(-s*s))/(s*s) - 1.5

    for delta in (0.03, 0.125, 0.25, 0.5):
        endpoint = -1/delta + 1.5*delta + delta*integrate(lambda x: remainder(delta*x))
        alpha = math.asin(delta)
        length = math.pi/2 - 2*alpha
        arc = length*integrate(lambda x: 4/math.sin(2*(alpha+length*x))**2, 16384)
        assert math.isclose(arc, -2*endpoint, rel_tol=1e-10)
    # Cancel powers of pi before checking volume factors.
    assert F(1, 6)*F(1, 4) == F(1, 24)
    assert 6*F(3, 4)*F(1, 6) == F(3, 4)
    ratio = math.factorial(3)*(-4)//math.factorial(2)
    assert F(3, 4)*(F(9, 2)*ratio + 9) == F(-135, 4)
    print("Taylor moments, cutoff cancellation and coefficient factors passed.")


def check_finite_part():
    # In (15) put r=x^2 and invert v on [1,infinity).
    a = 2*integrate(lambda s: (1-s*s)**3)
    b = 4*integrate(lambda x: x*x*(1-x**4)**3.5)

    def combined(x):
        root = math.sqrt(1+x**4)
        return x*x/root - 1 - x*x/(root*(root+1))

    direct = 2*a*b*integrate(combined)
    expected = math.gamma(4)*math.gamma(-0.25)*math.gamma(0.75)**2/(2*math.gamma(5.25))
    assert math.isclose(direct, expected, rel_tol=1e-12)
    print(f"Subtracted moment matches the gamma expression, I2 = {direct:.13g}.")


if __name__ == "__main__":
    check_graph()
    check_moduli()
    check_axes()
    check_coefficients()
    check_finite_part()

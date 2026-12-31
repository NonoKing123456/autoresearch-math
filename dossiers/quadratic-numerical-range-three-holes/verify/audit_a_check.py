"""Independent exact checks of the three-hole proof. Requires SymPy."""
from fractions import Fraction
from itertools import combinations

import sympy as sp


def check_matrix_fibers():
    # Move a single bottom-row entry in a purely imaginary direction. The
    # discriminant is now a space curve instead of four parallel chords.
    x, y, t, z, k, p = sp.symbols("x y t z k p", real=True)
    w = x + sp.I*y
    rho = sp.Matrix([[1+t, sp.conjugate(w)], [w, 1-t]]) / 2
    matrix = sp.Matrix([[0, -4, 0], [0, 0, 1], [-1, sp.I*k, 0]])
    polynomial = z*(z*sp.eye(2) - matrix[:2, :2]) - matrix[:2, 2:]*matrix[2:, :2]
    q = sp.Poly((rho*polynomial).trace(), z)
    assert q.LC() == 1
    discr = sp.expand(q.discriminant()/4)
    assert sp.simplify(discr - (w**2 - sp.conjugate(w)/2 + sp.I*k*(1-t)/2)) == 0

    # Re F = 0 factors as (x-1/4+y)(x-1/4-y) = 1/16.
    # Thus p=x-1/4+y runs bijectively through R minus zero.
    xx = sp.Rational(1, 4) + (p + 1/(16*p))/2
    yy = (p - 1/(16*p))/2
    tt = 1 + (4*xx+1)*yy/k
    assert sp.cancel(discr.subs({x: xx, y: yy, t: tt})) == 0
    assert sp.cancel(xx - sp.Rational(1, 4) + yy - p) == 0
    ball = sp.cancel(p**4*(xx**2 + yy**2 + tt**2 - 1))
    for delta in [sp.Rational(sign, den) for sign in (-1, 1) for den in (256, 512)]:
        poly = sp.Poly(ball.subs(k, delta), p)
        assert poly.degree() == 8 and poly.LC() > 0 and poly.eval(0) > 0
        assert sp.gcd(poly, poly.diff()).degree() == 0
        assert poly.count_roots(-sp.oo, sp.oo) == 8
    print("Sturm counts give four disjoint discriminant intervals at all four perturbations.")

    # A rank-one s with beta=a+y has a quartic feasibility test. At
    # a=5/4 its only feasible x values are double roots on the sphere.
    a = sp.Symbol("a")
    feasibility = sp.Poly(x**2 + (x**2-a)**2 - 1, x)
    at = sp.Rational(5, 4)
    assert sp.expand(feasibility.as_expr().subs(a, at) - (x*x-sp.Rational(3, 4))**2) == 0
    for offset, count in [(-1, 4), (0, 2), (1, 0)]:
        poly = sp.Poly(feasibility.as_expr().subs(a, at + sp.Rational(offset, 256)), x)
        assert poly.count_roots(-sp.oo, sp.oo) == count
    print("Rank-one tangency has two singleton fibers, with the expected two-sided transition.")


def reduce_column(basis, value, labels):
    """Eliminate a mod-two column, carrying its preimage as a bit mask."""
    while value:
        pivot = value.bit_length()-1
        if pivot not in basis:
            basis[pivot] = value, labels
            return None
        column, history = basis[pivot]
        value ^= column
        labels ^= history
    return labels


def rank(columns):
    basis = {}
    for value in columns:
        reduce_column(basis, value, 0)
    return len(basis)


class FanQuotient:
    """Disk covering a disk by cone on a 16-cycle -> cone on an 8-cycle.

    The center is a branch point with sign-changing monodromy. Collapse both
    sheets over selected additional vertices and closed edges of the base.
    """
    def __init__(self, rim_vertices, rim_edges, spokes):
        def vertex(i):
            return i % 8 if i % 8 in rim_vertices else i

        self.edge_map = {}
        edge_boundaries = {}
        for i in range(16):
            j = (i+1) % 16
            for edge, collapsed, boundary in (
                (i, i % 8 in spokes, (1 << 16) ^ (1 << vertex(i))),
                (16+i, i % 8 in rim_edges, (1 << vertex(i)) ^ (1 << vertex(j))),
            ):
                target = edge-8 if collapsed and i >= 8 else edge
                self.edge_map[edge] = target
                if target in edge_boundaries:
                    assert edge_boundaries[target] == boundary
                edge_boundaries[target] = boundary
        basis = {}
        self.cycles = []
        for edge, endpoints in edge_boundaries.items():
            relation = reduce_column(basis, endpoints, 1 << edge)
            if relation is not None:
                self.cycles.append(relation)
        self.boundaries = [
            self.project((1 << i) ^ (1 << ((i+1) % 16)) ^ (1 << (16+i)))
            for i in range(16)
        ]
        for face in self.boundaries:
            endpoints = 0
            for edge, boundary in edge_boundaries.items():
                if face & (1 << edge):
                    endpoints ^= boundary
            assert endpoints == 0

    def project(self, chain):
        output = 0
        for edge, target in self.edge_map.items():
            if chain & (1 << edge):
                output ^= 1 << target
        return output

    def image_rank(self, source):
        images = [self.project(cycle) for cycle in source.cycles]
        assert rank(self.boundaries + [self.project(b) for b in source.boundaries]) == rank(self.boundaries)
        return rank(self.boundaries + images) - rank(self.boundaries)


def check_branched_quotients():
    stages = [
        FanQuotient({0, 2, 4}, set(), set()),
        FanQuotient({0, 1, 2, 4}, {0, 1}, set()),
        FanQuotient({0, 1, 2, 4}, {0, 1}, {0}),
        FanQuotient(set(range(8)), set(range(8)), set(range(8))),
    ]
    for j, target in enumerate(stages):
        assert len(target.cycles) - rank(target.boundaries) == 3-j
    for i, j in combinations(range(len(stages)), 2):
        assert stages[j].image_rank(stages[i]) == 3-j
    print("Twisted double-cover quotients have Betti numbers 3, 2, 1, 0. All six maps are onto.")


def check_margins():
    eta, r, tolerance = Fraction(1, 256), Fraction(1, 16), Fraction(1, 40)
    # Bound 2 sqrt(2) by 3. This check uses the entire closed perturbation ball.
    assert 8 < 3**2
    error = (4 + 3*eta)*3*eta/4 + 3*eta + 2*eta**2
    assert error < tolerance < r/2 - r*r
    assert 2*(r*r + tolerance) < r
    assert 2*(2*r + 4*tolerance) < 1
    assert Fraction(1, 2) + r + Fraction(1, 4) < 1
    print("Uniform perturbation, separation, and contraction margins hold as strict rational inequalities.")


if __name__ == "__main__":
    check_matrix_fibers()
    check_branched_quotients()
    check_margins()

"""Independent first-derivative collocation audit. Run with python -I -S, without -O.

Fix each vertex mass to one. Solve U'(s)=0 directly for a piecewise polynomial
density and use U(0)-U(g) to locate the free boundary. All kernel evaluations
come from physical distances. These floating-point tests complement the exact
integer certificate in check_main.py.
"""
from cmath import exp
from fractions import Fraction
from functools import lru_cache
from math import cos, fsum, pi, sin, sqrt
from random import Random

if not __debug__:
    raise RuntimeError("Run without -O")

L = pi / 3
MID = L / 2
LEFT, RIGHT = 0.000412, 0.000414
C = complex(0.5, sqrt(3) / 2)
CENTER = (1 + C) / 3
ROT = complex(-0.5, sqrt(3) / 2)


def check_scalar_margins():
    f = Fraction
    b, g0, g1 = map(f, ("0.524", "0.000412", "0.000414"))
    radius = b/2
    # Bound exp(radius) by a geometric majorant starting at its quadratic term.
    exp_upper = 1 + radius + radius**2/(2*(1-radius/3))
    assert f(".95") - exp_upper/2 > f(".25")
    assert 4*128/g0 < 1300000
    ratio = f(2, 7)
    mesh_error = 2*b*1300000*100000*ratio**48/(1-ratio)
    gap_error = 2*g1*100000*f(1, 4)**48/f(".75")
    assert mesh_error < f("1e-14") and gap_error < f("1e-21")
    assert gap_error + f("1.1e-11")*g1**2/4 < f("1e-18")
    assert f("2.5")*25*f(".0014")*(g1-g0)/f(".02") < f("1e-5")
    assert f(3, 8)*f(".5")*f(".49")*f("1.3")**2 > f(".15")
    for t_min, t_max, lower in [(g0, f(".01"), 40), (f(".01"), b, f(".4"))]:
        assert f(".15")/(t_max**2*(1+g1/t_min)**5) > lower


def legendre(x, count):
    terms = [1., x]
    for k in range(2, count):
        terms.append(((2*k-1)*x*terms[-1] - (k-1)*terms[-2])/k)
    return terms[:count]


@lru_cache(None)
def rule(order):
    result = []
    for k in range(1, order + 1):
        x = cos(pi*(k - 0.25)/(order + 0.5))
        for _ in range(12):
            prev, val = legendre(x, order+1)[-2:]
            deriv = order*(prev-x*val)/(1-x*x)
            step = val/deriv
            x -= step
            if abs(step) < 1e-16:
                break
        prev, val = legendre(x, order+1)[-2:]
        deriv = order*(prev-x*val)/(1-x*x)
        result.append((x, 2/((1-x*x)*deriv**2)))
    assert abs(fsum(w for x, w in result)-2) < 5e-15
    return sorted(result)


def orbit(t):
    direct = [exp(1j*t), exp(1j*(L-t))]
    return tuple(CENTER + r*(y-CENTER) for r in (ROT, ROT.conjugate())
                 for y in direct) + tuple(direct)


def linear_solve(rows):
    n = len(rows)
    for k in range(n):
        pivot = max(range(k, n), key=lambda i: abs(rows[i][k]))
        rows[k], rows[pivot] = rows[pivot], rows[k]
        head = rows[k]
        assert abs(head[k]) > 1e-13
        for row in rows[k+1:]:
            ratio = row[k]/head[k]
            for j in range(k+1, n+1):
                row[j] -= ratio*head[j]
    sol = [0.]*n
    for i in reversed(range(n)):
        sol[i] = (rows[i][-1]-fsum(a*b for a,b in
                  zip(rows[i][i+1:n], sol[i+1:])))/rows[i][i]
    return sol


class Equilibrium:
    def __init__(self, g, panels, order):
        self.g = g
        self.order = order
        cuts = [g] + [g*(MID/g)**(k/panels) for k in range(1, panels)] + [MID]
        self.panels = list(zip(cuts, cuts[1:]))
        self.cache = {}
        rows = []
        for lo, hi in self.panels:
            for x, _ in rule(order):
                s = lo+(hi-lo)*(1+x)/2
                arc_row = self.integrate(self.slope_kernel(s), (s,))
                # Center vertex has constant distance. The two endpoints have
                # slopes of opposite sign along the open arc.
                atom_slope = cos(s/2)-cos((L-s)/2)
                rows.append(arc_row + [-atom_slope])
        self.coeffs = linear_solve(rows)
        self.mass = 3 + 6*fsum((hi-lo)*self.coeffs[k*order]
                               for k, (lo, hi) in enumerate(self.panels))

    def samples(self, panel, lo, hi):
        key = (panel, lo, hi)
        if key not in self.cache:
            left, right = panel
            data = []
            for x, w in rule(16):
                t = lo+(hi-lo)*(1+x)/2
                basis = legendre(2*(t-left)/(right-left)-1, self.order)
                data.append((t, orbit(t), [v*w*(hi-lo)/2 for v in basis]))
            self.cache[key] = data
        return self.cache[key]

    def integrate(self, kernel, cuts):
        row = []
        for panel in self.panels:
            lo, hi = panel
            knots = [lo] + sorted({c for c in cuts if lo < c < hi}) + [hi]
            part = [0.]*self.order
            for a, b in zip(knots, knots[1:]):
                for t, ys, basis in self.samples(panel, a, b):
                    value = kernel(t, ys)
                    for i, v in enumerate(basis):
                        part[i] += value*v
            row.extend(part)
        return row

    @staticmethod
    def slope_kernel(s):
        x = exp(1j*s)
        tangent = 1j*x
        def slope(t, ys):
            # Handle the chord cusp analytically on the same arc.
            direct = (1 if s > t else -1)*cos((s-t)/2)-cos((s-(L-t))/2)
            return direct + fsum((tangent*(x-y).conjugate()).real/abs(x-y)
                                  for y in ys[:4])
        return slope

    def apply(self, kernel, cuts):
        return fsum(v*c for v, c in zip(self.integrate(kernel, cuts), self.coeffs))

    def potential_difference(self, s, ref):
        # Rationalize each distance difference before integration. Form the
        # short displacement with a sine to retain precision inside the gap.
        if s == ref:
            return 0.
        x, base = exp(1j*s), exp(1j*ref)
        delta = 2j*exp(0.5j*(s+ref))*sin((s-ref)/2)
        def difference(y):
            u, v = x-y, base-y
            return (delta*(u+v).conjugate()).real/(abs(u)+abs(v))
        knots = (s, L-s, ref, L-ref)
        ac = self.apply(lambda t, ys: fsum(difference(y) for y in ys), knots)
        return (ac + difference(1) + difference(C))/self.mass

    def edge_mismatch(self):
        return self.potential_difference(0, self.g)

    def energy(self):
        x = exp(1j*MID)
        ac = self.apply(lambda t, ys: fsum(abs(x-y) for y in ys), ())
        return (1 + abs(x-1) + abs(x-C) + ac)/self.mass

    def density(self, panel_index, u):
        i = panel_index*self.order
        return fsum(a*b for a,b in zip(self.coeffs[i:i+self.order],
                    legendre(u, self.order)))/self.mass


def audit(order):
    def mismatch(g):
        return Equilibrium(g, 14, order).edge_mismatch()

    lo, hi = LEFT, RIGHT
    dlo, dhi = mismatch(lo), mismatch(hi)
    assert 4e-13 < dlo < 5e-13 and -4.5e-13 < dhi < -3e-13, (dlo, dhi)
    for _ in range(5):
        g = hi-dhi*(hi-lo)/(dhi-dlo)
        assert LEFT < g < RIGHT
        model = Equilibrium(g, 14, order)
        val = model.edge_mismatch()
        # A height tolerance of 2e-18 resolves the crossing to about
        # 5e-12 in arclength at the slope measured across the bracket.
        if abs(val) < 2e-18:
            break
        lo, dlo, hi, dhi = hi, dhi, g, val
    assert abs(val) < 2e-18, (g, val)
    assert abs(g-0.0004130981887) < 4e-11
    atom = 1/model.mass
    edge = model.density(0, -1.)
    assert abs(atom-0.2993810637) < 2e-9 and 0.000464 < edge < 0.000466
    for i in range(len(model.panels)):
        assert min(model.density(i, j/24) for j in range(-24,25)) > 0.00046

    rng = Random(934125)
    points = [0, L, L-g, MID] + [rng.uniform(g,L-g) for _ in range(13)]
    spread = max(abs(model.potential_difference(s, g)) for s in points)
    assert spread < 2e-14, spread
    dips = []
    for fraction in (0.001, 0.01, 0.1, 0.3, 0.5, 0.8, 0.95):
        for s in (g*fraction, L-g*fraction):
            dips.append(model.potential_difference(s, g))
    assert max(dips) < 0 and -1.3e-11 < min(dips) < -1.1e-11
    energy = model.energy()
    assert abs(energy-0.667527736432366) < 3e-14
    print(f"order={order}, g={g:.13f}, atom={atom:.10f}, edge={edge:.10f}, "
          f"energy={energy:.15f}, support spread={spread:.2e}, min dip={min(dips):.3e}")
    return g


if __name__ == "__main__":
    check_scalar_margins()
    coarse, fine = audit(12), audit(14)
    assert abs(coarse-fine) < 2e-11
    print("Independent potential audit passed.")

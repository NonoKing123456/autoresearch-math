"""Independent cold audit of fixed-angle section gaps, standard library only.

Fourier invert the density of W = (1+h/p)X1 + (1-h/p)X2 + sum(sqrt(2) z_j X_j/p).
Here X has density exp(-|x|**p)/C_p, so A_p = sqrt(2)*D*C_p*density_W(0).
Compute characteristic functions directly on a spatial mesh for that density.
Two different meshes, inversion periods and frequency cutoffs test resolution.
These are numerical checks, not certified quadrature enclosures.
"""

from collections import Counter
from decimal import Decimal, localcontext
from math import ceil, cos, cosh, exp, factorial, fsum, gamma, hypot, log, pi, prod, sqrt, tanh
from random import Random


def constant(t):
    return sqrt(2) * tanh(2*t) / (1440 * (2*t) * cosh(2*t)**2)


class Projection:
    def __init__(self, p, resolution, period_radius, cutoff):
        self.p = p
        self.norm = 2 * gamma(1 + 1/p)
        self.radius = exp(log(64)/p)
        self.period_radius = period_radius
        self.step = pi / period_radius
        self.count = ceil(cutoff * p / self.step)
        # Trapezoidal quadrature on the positive half of the even density.
        n = ceil(self.radius * resolution * p)
        dx = self.radius / n
        self.mesh = [(i*dx, (1 if i in (0, n) else 2) * dx
                      * exp(-(i*dx)**p) / self.norm) for i in range(n+1)]
        assert abs(fsum(w for _, w in self.mesh)-1) < 3e-14
        self.coefficients = [(-1)**j * gamma((2*j+1)/p)
                             / (gamma(1/p)*factorial(2*j)) for j in range(15)]
        self.spectra = {}

    def characteristic(self, x):
        if x < 2:
            # Even moments of X give its Taylor polynomial at zero.
            value = 0.
            for coefficient in reversed(self.coefficients):
                value = value * (x*x) + coefficient
            return value
        return fsum(w*cos(x*r) for r, w in self.mesh)

    def spectrum(self, scale):
        scale = abs(scale)
        if scale not in self.spectra:
            self.spectra[scale] = [self.characteristic(k*self.step*scale)
                                   for k in range(1, self.count+1)]
        return self.spectra[scale]

    def section(self, h, z):
        scales = [1+h/self.p, 1-h/self.p, *(sqrt(2)*v/self.p for v in z)]
        assert self.radius*fsum(map(abs, scales)) < self.period_radius
        powers = Counter(abs(a) for a in scales if a)
        spectra = [self.spectrum(a) for a in powers]
        multiplicities = tuple(powers.values())
        terms = (prod(x**m for x, m in zip(row, multiplicities)) for row in zip(*spectra))
        density = (0.5 + fsum(terms)) / self.period_radius
        return sqrt(2) * hypot(1, hypot(h, *z)/self.p) * self.norm * density

    def tiny_ratio(self, t, m, skew):
        # At h=0 change just two equal squares to y*(1+skew) and y*(1-skew).
        # Subtract spectra before inversion. Using squares directly makes the
        # cancellation of the order-two term exact up to decimal rounding.
        with localcontext() as ctx:
            ctx.prec = 96
            y = t*t / m
            dispersion = 2 * (y*skew)**2
            coeff = [Decimal(str(c)) for c in self.coefficients[:5]]
            def char(squared_argument):
                value = coeff[-1]
                for c in reversed(coeff[:-1]):
                    value = value*squared_argument + c
                return value
            total = Decimal(0)
            for k, head in enumerate(self.spectrum(1), 1):
                u = Decimal(str(2*(k*self.step/self.p)**2))*y
                flat = char(u)
                pair = char(u*(1+skew)) * char(u*(1-skew))
                change = flat**(m-2) * (flat*flat - pair)
                total += Decimal.from_float(head*head) * (change/dispersion)
            # Bound the effect of replacing each tail characteristic function
            # by its degree-eight polynomial in the finite sum. Taylor error
            # is <= E[X^10] * |argument|^10/10!, and all true factors are <=1.
            arg = sqrt(2*float(y*(1+skew))) * self.count*self.step/self.p
            moment10 = gamma(11/self.p)/gamma(1/self.p)
            error = moment10*arg**10/factorial(10)
            assert m*error < 0.1
            factor = self.p*sqrt(2)*hypot(1, float(t)/self.p)*self.norm/self.period_radius
            assert factor*self.count*4*m*error/float(dispersion) < 1e-13
            return factor * float(total)


def competitors(m, t, rng):
    yield t, [0.]*m
    if m > 1:
        yield 0., [-t] + [0.]*(m-1)
        skew = 0.075 if m < 10 else 0.45
        base = t/sqrt(m)
        yield 0., [base*sqrt(1-skew), -base*sqrt(1+skew)] + [base]*(m-2)
    h = -t*rng.uniform(0.1, 0.5)
    active = [rng.uniform(-1, 1) for _ in range(min(m, 4))]
    scale = sqrt(t*t-h*h) / hypot(*active)
    yield h, [x*scale for x in active] + [0.]*(m-len(active))


def run():
    rng = Random(78354)
    finite, tiny = [], []
    for p in (33.75, 58.5):
        grids = [Projection(p, 14, 7., 16), Projection(p, 20, 8.5, 23)]
        for m, t in ((1, 0.025), (2, 0.72), (3, 2.25), (32, 1.15), (256, 1.65)):
            flat = [t/sqrt(m)]*m
            tops = [g.section(0., flat) for g in grids]
            signed = [v if i%2 else -v for i, v in enumerate(flat)]
            assert grids[1].section(0., signed) == tops[1]
            for h, z in competitors(m, t, rng):
                assert abs(hypot(h, *z)-t) < 2e-15*t
                sections = [g.section(h, z) for g in grids]
                if h == t:
                    exact = sqrt(2)*hypot(1, t/p)/((1+t/p)**p+(1-t/p)**p)**(1/p)
                    assert max(abs(value-exact) for value in sections) < 2e-12
                mean = fsum(v*v for v in z)/m
                penalty = h*h + fsum((v*v-mean)**2 for v in z)
                gaps = [p*(a-b) for a,b in zip(tops, sections)]
                change = abs(gaps[1]-gaps[0])
                assert min(gaps)-8*change-1e-13*p > constant(t)*penalty, (p, m, t, h, gaps)
                finite.append(gaps[1]/penalty)
        for t in map(Decimal, ('1e-9', '1e-13')):
            for m in (2, 32, 256):
                for skew in map(Decimal, ('1', '1e-3', '1e-7')):
                    ratios = [g.tiny_ratio(t, m, skew) for g in grids]
                    assert abs(ratios[1]-ratios[0]) < 1e-10, (p, m, t, skew, ratios)
                    assert min(ratios) > constant(float(t)) + 1e-8
                    tiny.append(ratios[1])
    print(f'{len(finite)} finite-angle comparisons passed, minimum gap/penalty {min(finite):.9g}')
    print(f'{len(tiny)} tiny-angle comparisons passed, minimum gap/penalty {min(tiny):.9g}')


if __name__ == '__main__':
    run()

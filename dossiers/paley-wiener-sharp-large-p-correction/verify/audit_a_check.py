"""Independent audit of PROOF_NOTE.md. Run with python -S verify/audit_a_check.py."""

from decimal import Decimal, localcontext
from math import cos, exp, expm1, fsum, log, log1p, pi, sin, sqrt, tanh
from random import Random


def simpson(function, left, right, steps=192):
    h = (right - left) / steps
    interior = fsum((4 if j % 2 else 2) * function(left + j*h)
                    for j in range(1, steps))
    return h * (function(left) + interior + function(right)) / 3


def langevin(z):
    """coth(z) - 1/z, including the removable zero."""
    if z < 0.02:
        return z * (1/3 + z*z * (-1/45 + 2*z*z/945))
    return 1/tanh(z) - 1/z


class Trial:
    """Stieltjes integral evaluation of (13), independent of (14)-(15).

    For a=2/p, insert k^-a = (2 sin(pi*a/2)/pi) int y^(1-a)/(k^2+y^2) dy
    into (13). Partial fractions and the cotangent/coth sums evaluate the
    k-sum. Substituting y=x*u gives the integral in integral_term(). Its
    measure in v=log(u) is exp((1-a)v)/(1+exp(2v)) dv. Endpoint truncation
    on either side costs at most 2*pi*exp(-32) for 0<a<=1/2.
    """

    def __init__(self, p, step=0.25):
        self.p = p
        self.a = 2/p
        self.log_scale = -log(pi*pi*p)/p
        nodes = round(64/step)
        self.rule = []
        for j in range(-nodes, nodes+1):
            v = step*j
            weight = 2*sin(pi*self.a/2) * exp((1-self.a)*v)/(1+exp(2*v))
            self.rule.append((pi*exp(v), step*weight))

    def integral_term(self, x):
        return fsum(w*langevin(z*x) for z, w in self.rule)

    def center(self, x):
        if x == 0:
            return 1.
        x = abs(x)
        s = exp(self.log_scale - self.a*log(x))
        sinc = sin(pi*x)/(pi*x)
        return sinc + s*(cos(pi*x)-sinc + sin(pi*x)*self.integral_term(x)/pi)

    def correction(self, n, t):
        # R for the n-th cell. Avoid subtracting two nearly equal cosines.
        x = n+t
        log_ratio = -self.a*log1p(t/n)
        ratio = exp(log_ratio)
        inverse_minus_ratio = ratio*expm1(-self.log_scale+self.a*log(n)-log_ratio)
        if t == 0:
            cot_term = -self.a/n
        else:
            cot_term = expm1(log_ratio)*pi*cos(pi*t)/sin(pi*t)
        return cot_term + inverse_minus_ratio/x + ratio*self.integral_term(x)

    def relative(self, n, t):
        return cos(pi*t) + sin(pi*t)*self.correction(n, t)/pi


def check_representation():
    rng = Random(30541)
    for p in (4., 7.375, 53., 513.5):
        trial = Trial(p)
        fine = Trial(p, step=0.125)
        for n in (0, 1, 3, 8):
            for t in (rng.uniform(.15, .49), rng.uniform(-.49, -.15)):
                x = n+t
                # Direct cardinal sum up to K, then integrate its leading
                # power tail using the midpoint cutoff. Test only |x|<9.
                kmax = 24000
                partial = fsum(k**(-trial.a)/((x-k)*(x+k))
                               for k in range(1, kmax+1))
                tail = -(kmax+.5)**(-1-trial.a)/(1+trial.a)
                direct = sin(pi*x)/pi * (1/x+2*x*exp(trial.log_scale)*(partial+tail))
                def value(model):
                    if n == 0:
                        return model.center(x)
                    sample = (-1)**n*exp(model.log_scale-model.a*log(n))
                    return sample*model.relative(n, t)
                assert abs(value(trial)-direct) < 3e-10, (p, x)
                assert abs(value(trial)-value(fine)) < 3e-13, (p, x)


def mass(f, p, steps=192, full_cell=False):
    # y=pi*sqrt(p)*t resolves narrow peaks. The cutoff is used only
    # for the numerical comparisons, and is checked again on a wider grid.
    def integrate(cutoff, count):
        width = min(pi*sqrt(p)/2, cutoff)
        return simpson(lambda y: abs(f(y/(pi*sqrt(p))))**p,
                       -width, width, count)/sqrt(2*pi)
    wide = pi*sqrt(p)/2 if full_cell else 15
    result = integrate(wide if full_cell else 13, steps)
    for _ in range(8):
        steps *= 2
        refined = integrate(wide, steps)
        if abs(result-refined) < 3e-11*max(1., abs(refined)):
            return refined
        result = refined
    raise ArithmeticError(f"Unresolved quadrature for p={p}, mass={result}")


def coefficient(shift):
    # Midpoint-integrated tail. Replacing 1/(k^2-shift) by 1/k^2
    # changes it by O(log(K)/K^3), also the midpoint rule error order.
    kmax = 150_000
    cutoff = kmax+.5
    main = fsum(2*log(pi*k)/(k*k-shift) for k in range(1, kmax+1))
    return main + 2*(log(pi*cutoff)+1)/cutoff


def check_cells_and_zero():
    kappa = 1/12+2*coefficient(0)/pi**2
    zero_constant = coefficient(.25)
    assert abs(kappa-1.226460585963) < 5e-13
    print(f"kappa={kappa:.12f}, first-zero sum={zero_constant:.12f}")
    for p in (4., 11.25, 137.5, 2048., 16384.75):
        trial = Trial(p)
        delta = log(p)/p
        b_mass = mass(lambda t: cos(pi*t), p)
        center = mass(trial.center, p)
        predicted = 1 + (log(p)/3 + kappa - 1/3)/p
        assert abs(center-predicted) < 5*delta**2, (p, center)
        max_cell_error = 0.
        for n in (1, 2, 31, 10**8, 10**250):
            for t in (-.5, -1e-9, 0., 1e-9, .5):
                r = trial.correction(n, t)
                h = 2e-5
                dr = (trial.correction(n, t+h)-trial.correction(n, t-h))/(2*h)
                assert abs(r)+abs(dr) < 30*delta, (p, n, t, r, dr)
            normalized = mass(lambda t: trial.relative(n, t), p)
            max_cell_error = max(max_cell_error, abs(normalized-b_mass)/(p*delta**2))
        assert max_cell_error < 12, (p, max_cell_error)
        print(f"p={p:g}, max scaled cell mass error={max_cell_error:.6g}")
        if p >= 100:
            low, high = .5, .75
            assert trial.center(low)>0>trial.center(high)
            for _ in range(48):
                mid = (low+high)/2
                if trial.center(mid)>0:
                    low = mid
                else:
                    high = mid
            predicted_shift = (2*log(p)+zero_constant)/(pi*pi*p)
            assert abs((low+high)/2-.5-predicted_shift) < delta**2


def check_central_deficits():
    # Finite perturbations of the cosine may have isolated sign-flipped
    # samples and arbitrarily remote defects. Central positivity survives.
    rng = Random(71093)
    for p in (4.125, 53.75, 512.):
        b_mass = mass(lambda t: cos(pi*t), p)
        for amplitude in (0., .002, .1, 2.):
            for start in (1, 2, 10**7):
                deficits = [(start, amplitude)] + [
                    (start+j, amplitude*rng.random()) for j in range(1, 6)]
                total = fsum(d/(n*n) for n, d in deficits)
                def perturbed(x):
                    kernel = fsum(d/((n-x)*(n+x)) for n, d in deficits)
                    return cos(pi*x) + 2*x*sin(pi*x)/pi*kernel
                excess = mass(perturbed, p, full_cell=True) - b_mass*(1+2*total/pi**2)
                assert excess >= -4e-12, (p, start, amplitude, excess)
                if total < .2:
                    assert excess <= 2*(total/p+total**2)+4e-12


def check_stability():
    # x=v/b eliminates n exactly. Dividing the actual cost gap by B*w*b
    # gives x+(|1-x|^q-1)/q. The cusp in the scale is at |q*x|=1,
    # and x=1 is where the signed sample crosses zero.
    with localcontext() as ctx:
        ctx.prec = 85
        one = Decimal(1)
        for q in map(Decimal, ("4.5", "20.625", "513", "16385.25")):
            for direction in (-1, 1):
                points = [direction*Decimal(y)/q for y in
                          ("1e-25", ".999999999", "1", "1.000000001", "4")]
                points += [direction*Decimal(y) for y in
                           (".999999999", "1", "1.000000001", "2")]
                for x in points:
                    gap = x + (abs(one-x)**q-one)/q
                    assert gap >= min(q*x*x, abs(x))/8, (q, x, gap)


if __name__ == "__main__":
    check_representation()
    check_central_deficits()
    check_stability()
    check_cells_and_zero()
    print("All independent checks passed.")

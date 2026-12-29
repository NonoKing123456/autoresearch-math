"""Check the identities in DERIVATION.md and certify the finite stationary grid."""

from dataclasses import dataclass
from fractions import Fraction
from itertools import product

import sympy as sp


def require(condition, message):
    if not condition:
        print(f"FAILED {message}")
        raise SystemExit(1)


def identity(left, right, name):
    residual = sp.simplify(sp.powsimp(left - right, force=True))
    require(residual == 0, f"{name}: {residual}")


def check_routing_identities():
    m = sp.Symbol("m", integer=True, positive=True)
    a, b, k, eta, v, z, h, x = sp.symbols(
        "a b k eta v z h x", positive=True
    )
    f = z * (1 + z)**m
    own, others = sp.symbols("own others", nonnegative=True)
    player_cost = own*(1 + others + own)**m
    identity(sp.diff(player_cost, own, 2),
             m*(1 + others + own)**(m - 2)
             * (2*(1 + others + own) + (m - 1)*own),
             "strict convexity of player cost")
    first = (1 + z)**(m - 1) * (1 + (m + 1)*z)
    identity(sp.diff(f, z), first, "routing social marginal")
    identity(sp.diff(f, z, 2),
             m * (1 + z)**(m - 2) * (2 + (m + 1)*z),
             "routing strict convexity")
    threshold = (1 + x)**m * (1 + a*x/(1 + x))
    normalized = ((x - h)*(1 + x - h)**m
                  + threshold*h*(1 + h/b)**m) / f.subs(z, x)
    identity(sp.diff(normalized, h).subs(h, 0), (a - m)/(1 + x),
             "threshold cheap endpoint slope")
    identity(k * sp.diff(h * (1 + h/b)**m, b),
             -k*m*h**2*(1 + h/b)**(m - 1)/b**2,
             "threshold link-count comparison")
    print("PASS threshold objective, endpoint slope and strict link-count comparison")

    p, w = sp.symbols("p w", positive=True)
    below_threshold = (1 - w)*(1 - w*p)**m + k*w*(1 - p + w*p/b)**m
    identity(sp.diff(below_threshold, p),
             -m*w*(1 - w)*(1 - w*p)**(m - 1)
             -m*k*w*(1 - w/b)*(1 - p + w*p/b)**(m - 1),
             "below-threshold cost-ratio comparison")
    marginal = sp.diff((z - eta)*z**m, z)
    equal_marginal = (1 + a - a*eta/v)*v**m - k*(1 + a - a*eta)
    gap = marginal.subs(z, v) - k*marginal.subs(z, 1)
    identity(gap - (m - a)*eta*(k - v**(m - 1))/(1 + a),
             (m + 1)*equal_marginal/(1 + a), "initial transfer gap")
    dv = -sp.diff(equal_marginal, eta)/sp.diff(equal_marginal, v)
    denominator = v**(m - 2)*(m*(1 + a)*v - a*eta*(m - 1))
    identity(dv * denominator, a*(v**(m - 1) - k), "implicit load derivative")
    moving = marginal.subs(z, v - h) - k*marginal.subs(z, 1 + h/b)
    response = sp.diff(marginal, z)
    identity(sp.diff(moving, eta) + dv*sp.diff(moving, v),
             m*(k*(1 + h/b)**(m - 1) - (v - h)**(m - 1))
             + dv*response.subs(z, v - h),
             "transfer gap along the equilibrium branch")
    identity(sp.diff(response, z),
             m*(m - 1)*z**(m - 3)*((m + 1)*z - (m - 2)*eta),
             "monotone marginal response")
    print("PASS below- and above-threshold comparative-statics identities")


def check_curvature_identities():
    m = sp.Symbol("m", integer=True, positive=True)
    q, r, b, a = sp.symbols("q r b a", positive=True)
    saving_factor = 1 - (1 - r)**m
    geometric_sum = saving_factor / (r * (1 - r)**(m - 1))
    identity(r * sp.diff(saving_factor, r) * geometric_sum,
             m * saving_factor, "cheap factor elasticity")
    transfer_share = r/(1 - q)

    def log_derivative(expr, coordinate):
        return coordinate * sp.diff(expr, coordinate)

    z_q = q/(1 - q)
    z_qq = q/(1 - q)**2
    identity(log_derivative(z_q, q), z_qq, "log feasible boundary curvature")
    du, dv = sp.symbols("du dv", real=True)

    def direction(expr):
        return du*log_derivative(expr, q) + dv*log_derivative(expr, r)

    identity(-direction(direction(sp.log(1 - transfer_share))),
             transfer_share*(du*z_q + dv)**2/(1 - transfer_share)**2
             + transfer_share*du**2*z_qq/(1 - transfer_share),
             "negative curvature of remaining cheap share")
    j = sp.Symbol("j", integer=True, nonnegative=True)
    monomial = (j + 1)*sp.log(r) - j*sp.log(q)
    identity(direction(direction(monomial)), 0, "expense monomial curvature")
    identity(direction(direction(monomial - sp.log(1 - q))),
             du**2*z_qq, "expense monomial with denominator curvature")

    w = sp.Symbol("w", positive=True)
    exp_factor = (1 + r/(b*q))**m
    ratio = (1 - transfer_share)*(1 - r)**m + transfer_share * (
        1 + a*(1 - q))*exp_factor
    saving = saving_factor*(1 - transfer_share) - a*r*exp_factor - (
        transfer_share*(exp_factor - 1))
    # Treat the two powers as atoms in the distributive identity.
    cheap, expensive = sp.symbols("cheap expensive")
    symbolic_ratio = (1 - w)*cheap + w*(1 + a*(1 - q))*expensive
    symbolic_saving = (1 - cheap)*(1 - w) - a*w*(1 - q)*expensive - (
        w*(expensive - 1))
    identity(symbolic_saving, 1 - symbolic_ratio, "saving complement")
    identity(saving.subs({(1 - r)**m: cheap, exp_factor: expensive}),
             1 - ratio.subs({(1 - r)**m: cheap, exp_factor: expensive}),
             "transformed saving")
    print("PASS uniform saving identity and logarithmic curvature identities")

    arbitrary_ratio = sp.Function("R")
    x, h = sp.symbols("x h", real=True)
    original = arbitrary_ratio(x, h)
    location = {x: (1 - q)/q, h: r/q}
    identity(q**2*sp.diff(-original.subs(location), q),
             (sp.diff(original, x) + r*sp.diff(original, h)).subs(location),
             "coordinate derivative relation for stationary transfers")
    print("PASS derivative relation between original and transformed coordinates")


@dataclass(frozen=True)
class Interval:
    lo: Fraction
    hi: Fraction

    @staticmethod
    def of(value):
        if isinstance(value, Interval):
            return value
        exact = Fraction(value)
        return Interval(exact, exact)

    def __add__(self, other):
        other = Interval.of(other)
        return Interval(self.lo + other.lo, self.hi + other.hi)

    __radd__ = __add__

    def __neg__(self):
        return Interval(-self.hi, -self.lo)

    def __sub__(self, other):
        return self + -Interval.of(other)

    def __rsub__(self, other):
        return Interval.of(other) + -self

    def __mul__(self, other):
        other = Interval.of(other)
        values = (self.lo*other.lo, self.lo*other.hi,
                  self.hi*other.lo, self.hi*other.hi)
        return Interval(min(values), max(values))

    __rmul__ = __mul__

    def __truediv__(self, other):
        other = Interval.of(other)
        require(other.sign() is not None, "division by interval containing zero")
        return self * Interval(1/other.hi, 1/other.lo)

    def __pow__(self, exponent):
        require(isinstance(exponent, int) and exponent >= 0, "interval exponent")
        if exponent == 0:
            return Interval.of(1)
        if exponent % 2 == 1 or self.lo >= 0:
            return Interval(self.lo**exponent, self.hi**exponent)
        if self.hi <= 0:
            return Interval(self.hi**exponent, self.lo**exponent)
        return Interval(Fraction(0), max((-self.lo)**exponent, self.hi**exponent))

    def sign(self):
        if self.lo > 0:
            return 1
        if self.hi < 0:
            return -1
        return None


@dataclass(frozen=True)
class Routing:
    m: int
    K: int
    N: int

    @property
    def a(self):
        return Fraction(self.m, self.K)

    @property
    def b(self):
        return self.N - 1

    def f(self, load):
        return load*(1 + load)**self.m

    def marginal(self, load):
        return (1 + load)**(self.m - 1)*(1 + (self.m + 1)*load)

    def threshold(self, x):
        return (1 + x)**(self.m - 1)*(1 + (1 + self.a)*x)

    def original_x_numerator(self, x, h):
        threshold_slope = ((self.m - 1)*(1 + x)**(self.m - 2)
                           * (1 + (1 + self.a)*x)
                           + (1 + x)**(self.m - 1)*(1 + self.a))
        expensive = self.b*self.f(h/self.b)
        value = self.f(x - h) + self.threshold(x)*expensive
        slope = self.marginal(x - h) + threshold_slope*expensive
        return slope*self.f(x) - value*self.marginal(x)

    def transformed_saving_q(self, q, r):
        t = 1 + self.a*(1 - q)
        base = 1 + r/(self.b*q)
        expense = base**self.m
        expense_q = -self.m*r*base**(self.m - 1)/(self.b*q*q)
        return (r/(1 - q)*(self.a*expense - t*expense_q)
                - r/(1 - q)**2*(t*expense - (1 - r)**self.m))

    def common_inner_root(self, q, x):
        h = sp.Symbol("h")
        inner = sp.Poly(self.marginal(x - h)
                        - self.threshold(x)*self.marginal(h/self.b), h, domain=sp.QQ)
        outer = sp.Poly(self.transformed_saving_q(q, q*h), h, domain=sp.QQ)
        common = sp.gcd(inner, outer)
        count = common.count_roots(0, x) if common.degree() > 0 else 0
        require(count in (0, 1), f"common-root count {self} {q}")
        return count == 1

    def envelope_signs(self, q):
        x = (1 - q)/q
        threshold = self.threshold(x)

        def inner(h):
            return self.marginal(x - h) - threshold*self.marginal(h/self.b)

        lo, hi = Fraction(0), x
        require(inner(lo) > 0 and inner(hi) < 0, f"inner bracket {self} {q}")
        iteration = 0
        while True:
            h = Interval(lo, hi)
            original = self.original_x_numerator(x, h)
            transformed = self.transformed_saving_q(q, q*h)
            original_sign, transformed_sign = original.sign(), transformed.sign()
            if original_sign is not None and transformed_sign is not None:
                require(original_sign == transformed_sign,
                        f"original and transformed derivative signs {self} {q}")
                return original_sign, transformed_sign
            if iteration == 48 or lo == hi:
                if self.common_inner_root(q, x):
                    return 0, 0
                require(lo < hi, f"undecided sign at a rational inner root {self} {q}")
            middle = (lo + hi)/2
            residual = inner(middle)
            if residual >= 0:
                lo = middle
            if residual <= 0:
                hi = middle
            iteration += 1


def check_grid():
    size = 0
    for m, K, N in product((2, 3), (2, 3, 5, 10), (2, 3, 5, 10)):
        routing = Routing(m, K, N)
        lo, hi = Fraction(0), Fraction(1)
        for _ in range(12):
            middle = (lo + hi)/2
            _, direction = routing.envelope_signs(middle)
            if direction == 0:
                quarter = (hi - lo)/4
                lo, hi = middle - quarter, middle + quarter
                break
            if direction > 0:
                lo = middle
            else:
                hi = middle
        require(0 < lo < hi < 1, f"interior outer bracket {routing}")
        require(routing.envelope_signs(lo) == (1, 1)
                and routing.envelope_signs(hi) == (-1, -1),
                f"outer bracket signs {routing}")
        print(f"PASS m={m} K={K} N={N} q=({lo},{hi}) G=(+,-)"
              f" x=({1/hi - 1},{1/lo - 1}) R_min'=(-,+)")
        size += 1
    require(size == 32, f"finite grid count {size}")
    print("PASS 32/32 stationary pairs bracketed with opposite exact signs")
    routing = Routing(2, 5, 10)
    require(routing.envelope_signs(Fraction(1, 3)) == (-1, -1)
            and routing.envelope_signs(Fraction(1, 4)) == (1, 1),
            "specific envelope derivatives at x=2 and x=3")
    print("PASS m=2 K=5 N=10 R_min'(2)<0<R_min'(3)")


def main():
    check_routing_identities()
    check_curvature_identities()
    check_grid()
    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    main()

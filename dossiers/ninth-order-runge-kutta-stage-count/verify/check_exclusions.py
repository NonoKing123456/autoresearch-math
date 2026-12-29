"""Reconstruct the finite exclusions in the proof note using exact arithmetic."""

from dataclasses import dataclass
from fractions import Fraction
from itertools import combinations, permutations

from sympy import Matrix, Poly, QQ, Rational, symbols


def require(condition, context):
    if not condition:
        print(f"FAILED: {context}", flush=True)
        raise SystemExit(1)


@dataclass(frozen=True)
class Interval:
    lo: Fraction
    hi: Fraction

    @classmethod
    def point(cls, value):
        return cls(Fraction(value), Fraction(value))

    def __add__(self, other):
        return Interval(self.lo + other.lo, self.hi + other.hi)

    def __neg__(self):
        return Interval(-self.hi, -self.lo)

    def __sub__(self, other):
        return self + (-other)

    def __mul__(self, other):
        products = (
            self.lo * other.lo,
            self.lo * other.hi,
            self.hi * other.lo,
            self.hi * other.hi,
        )
        return Interval(min(products), max(products))

    def scale(self, value):
        return self * Interval.point(value)

    def avoids_zero(self, margin):
        return self.lo > margin or self.hi < -margin


def evaluate(coefficients, point):
    value = Interval.point(0)
    for coefficient in reversed(coefficients):
        value = value * point + coefficient
    return value


def product_from_roots(roots):
    coefficients = [Interval.point(1)]
    for root in roots:
        expanded = [Interval.point(0) for _ in range(len(coefficients) + 1)]
        for degree, coefficient in enumerate(coefficients):
            expanded[degree] = expanded[degree] - root * coefficient
            expanded[degree + 1] = expanded[degree + 1] + coefficient
        coefficients = expanded
    return coefficients


def interval_integral(coefficients, endpoint):
    integrated = [Interval.point(0)]
    integrated.extend(c.scale(Fraction(1, k + 1)) for k, c in enumerate(coefficients))
    return evaluate(integrated, endpoint)


def quartic():
    moment_matrix = Matrix(4, 4, lambda i, j: Rational(1, i + j + 2))
    monic_column = Matrix([-Rational(1, i + 6) for i in range(4)])
    coefficients = [Fraction(entry) for entry in moment_matrix.inv() * monic_column]
    coefficients.append(Fraction(1))
    require(
        coefficients == [Fraction(5, 126), Fraction(-10, 21), Fraction(5, 3),
                         Fraction(-20, 9), Fraction(1)],
        f"weight-t monic quartic coefficients {coefficients}",
    )
    # The quadrature remainder modulo tD has degree at most four. For
    # degree-eight exactness, the quotient requires these four moments.
    for power in range(4):
        moment = sum(
            (coefficient / (degree + power + 2)
             for degree, coefficient in enumerate(coefficients)),
            Fraction(0),
        )
        require(moment == 0, f"tD orthogonality moment {power}: {moment}")
    print("QUADRATURE: reconstructed D and verified all four orthogonality moments", flush=True)
    return coefficients


def isolate_roots(coefficients):
    def at(point):
        value = Fraction(0)
        for coefficient in reversed(coefficients):
            value = value * point + coefficient
        return value

    brackets = []
    lo = Fraction(0)
    f_lo = at(lo)
    for numerator in range(1, 1001):
        hi = Fraction(numerator, 1000)
        f_hi = at(hi)
        require(f_hi != 0, f"unexpected rational grid root {hi}")
        if f_lo * f_hi < 0:
            brackets.append((lo, hi))
        lo, f_lo = hi, f_hi
    require(len(brackets) == 4, f"expected four brackets, got {brackets}")

    enclosures = []
    for lo, hi in brackets:
        f_lo = at(lo)
        for _ in range(70):
            middle = (lo + hi) / 2
            f_middle = at(middle)
            if f_middle == 0:
                lo = hi = middle
                break
            if f_lo * f_middle < 0:
                hi = middle
            else:
                lo, f_lo = middle, f_middle
        enclosures.append(Interval(lo, hi))
    require(
        0 < enclosures[0].lo and enclosures[-1].hi < 1
        and all(a.hi < b.lo for a, b in zip(enclosures, enclosures[1:])),
        "root intervals are disjoint and interior",
    )
    # The stated brackets are checked against the independently found enclosures.
    stated_left = (13975986434378055215, 41640956763108317994,
                   72315698636187617231, 94289580388548231780)
    stated_enclosures = []
    for root, numerator in zip(enclosures, stated_left):
        a = Fraction(numerator, 10**20)
        b = Fraction(numerator + 1, 10**20)
        require(a < root.lo <= root.hi < b and at(a) * at(b) < 0,
                f"stated bracket endpoint signs and containment for {numerator}")
        stated_enclosures.append(Interval(a, b))
    print("ROOTS: four disjoint interior brackets, refined by independent rational bisection",
          flush=True)
    return stated_enclosures


def bilinear_interval(coefficients, outer_power, inner_power):
    value = Interval.point(0)
    for i, first in enumerate(coefficients):
        for j, second in enumerate(coefficients):
            denominator = (j + inner_power + 1) * (i + j + outer_power + inner_power + 2)
            value = value + (first * second).scale(Fraction(1, denominator))
    return value


def check_interval_exclusions(roots):
    for assignment in permutations(range(4)):
        y, z, r, s = (roots[index] for index in assignment)
        u = product_from_roots((r, s))
        first_integral = interval_integral([Interval.point(0), *u], y)
        scaled_integral = first_integral.scale(12)
        normalized_margin = (y * y).scale(Fraction(1, 1000))
        require(scaled_integral.avoids_zero(normalized_margin.hi),
                f"four-stage first nonzero node at assignment {assignment}")

        j1, j2, j3 = (bilinear_interval(u, 0, k) for k in (1, 2, 3))
        k1, k2 = (bilinear_interval(u, 1, k) for k in (1, 2))
        # Wedge the constant and linear columns of the two equations in x.
        determinant = (j3 - y * j2) * (k1 - z * j1) - (j2 - y * j1) * (k2 - z * j2)
        require(determinant.avoids_zero(Fraction(1, 10**10)),
                f"four-stage unweighted first node at assignment {assignment}")
    print("SUPPORT INTERVALS: 24/24 normalized integrals exceed 1/1000 in magnitude "
          "and 24/24 determinants exceed 1/10^10", flush=True)

    # Solve the two weighted orthogonality equations for a monic quadratic
    # with normalized roots d/x and e/x.
    moment_matrix = Matrix([[Rational(1, 2), Rational(1, 3)],
                            [Rational(1, 3), Rational(1, 4)]])
    constant, linear = map(Fraction, moment_matrix.inv() *
                           Matrix([-Rational(1, 4), -Rational(1, 5)]))
    for d, x in permutations(roots, 2):
        value = ((d * d) + (d * x).scale(linear) + (x * x).scale(constant)).scale(10)
        require(value.avoids_zero(Fraction(1, 1000)), f"scaled root pair {d}, {x}")
    print("SCALED ROOTS: 12/12 ordered pairs exceed 1/1000 in magnitude", flush=True)

    cardinals = []
    for excluded in range(4):
        factors = [Interval.point(0), *(root for j, root in enumerate(roots) if j != excluded)]
        cardinals.append(product_from_roots(factors))
    integrals = [interval_integral(p, Interval.point(1)) for p in cardinals]
    cases = 0
    for a, polynomial in enumerate(cardinals):
        for x, y in combinations((j for j in range(4) if j != a), 2):
            difference = (integrals[x] * interval_integral(polynomial, roots[x])
                          - integrals[y] * interval_integral(polynomial, roots[y]))
            require(difference.avoids_zero(Fraction(1, 10**9)),
                    f"cardinal-integral case {(a, x, y)}")
            cases += 1
    require(cases == 12, f"cardinal-integral case count {cases}")
    print("CARDINAL INTEGRALS: 12/12 differences exceed 1/10^9 in magnitude", flush=True)


def check_scaled_quartic(coefficients):
    t = symbols("t")
    f = sum((126 * coefficient * t**k for k, coefficient in enumerate(coefficients)), Fraction(0))
    g = 16 * f.subs(t, 3 * t / 2)
    left = Poly(f, t, modulus=11)
    right = Poly(g, t, modulus=11)
    require(left.degree() == right.degree() == 4, "quartic degrees preserved modulo 11")
    require(left == Poly(5*t**4 - 5*t**3 + t**2 - 5*t + 5, t, modulus=11)
            and right == Poly(-2*t**4 + 5*t**3 + 3*t**2 + t + 3, t, modulus=11),
            "stated quartic reductions modulo 11")
    a = Poly(3*t**3 + 4*t**2 - 3*t + 3, t, modulus=11)
    b = Poly(2*t**3 + 2*t**2 + 3*t - 1, t, modulus=11)
    require(a * left + b * right == Poly(1, t, modulus=11), "stated Bezout identity modulo 11")
    require(Poly(f, t, domain=QQ).gcd(Poly(g, t, domain=QQ)).degree() == 0,
            "rational gcd of quartic and scaled quartic")
    print("RATIO 3/2: verified Bezout identity modulo 11 and independent rational gcd 1",
          flush=True)


def integrate_t(expression, t, at_one=False):
    return sum(
        (coefficient * (1 if at_one else t**(power + 1)) / (power + 1)
         for (power,), coefficient in Poly(expression, t).terms()),
        Fraction(0),
    )


def support_polynomials(degree, x, ell):
    t = symbols("t")
    monic_part = t if degree == 1 else t**2 + ell * t
    constant = -2 * integrate_t(t * monic_part, t).subs(t, x) / x**2
    u = monic_part + constant.cancel()
    r = t * (t - x)
    u_times_r = u * r
    inner = integrate_t(u_times_r, t)
    j0 = integrate_t(u * inner, t, at_one=True)
    ny = integrate_t(u * integrate_t(t * u_times_r, t), t, at_one=True)
    nz = integrate_t(t * u * inner, t, at_one=True)
    combined = u_times_r * (j0*t - ny) * (j0*t - nz)
    equations = [integrate_t(t**k * combined, t, at_one=True) for k in range(3)]
    return (j0, ny, nz), equations


def check_polynomial_exclusions():
    x, ell = symbols("x ell")
    moments, equations = support_polynomials(1, x, ell)
    for name, expressions in (("linear common moments", moments), ("linear F equations", equations)):
        first, second, third = (Poly(expr, x, domain=QQ) for expr in expressions)
        require(first.gcd(second).gcd(third).degree() == 0, name)
    print("LINEAR SUPPORT: both three-polynomial gcds are 1 over Q[x]", flush=True)

    moments, equations = support_polynomials(2, x, ell)
    # Primitive integer polynomials reduce coefficient growth. Their coefficient
    # scalings are nonzero rational constants, so their zero sets are unchanged.
    def univariate_in_ell(expression):
        integer_poly = Poly(expression, ell, x, domain=QQ).clear_denoms(convert=True)[1]
        return Poly(integer_poly.primitive()[1].as_expr(), ell)

    def elimination_pair(expressions):
        first, second, third = map(univariate_in_ell, expressions)
        first_resultant, sequence = first.resultant(second, includePRS=True)
        second_resultant = first.resultant(third)
        common = Poly(first_resultant, x, domain=QQ).gcd(Poly(second_resultant, x, domain=QQ))
        return common.monic(), sequence

    moment_gcd, _ = elimination_pair(moments)
    require(moment_gcd.degree() == 0, f"quadratic common moment resultant gcd {moment_gcd}")
    print("QUADRATIC SUPPORT: gcd of the two common-moment resultants is 1", flush=True)

    common, sequence = elimination_pair(equations)
    require(common.degree() == 24, f"quadratic F resultant gcd degree {common.degree()}")
    # A degree-one polynomial subresultant is in the ideal of F0,F1 over
    # Q[x,ell]. This supplies the linear equation without the proof's minors.
    linear_subresultants = [polynomial for polynomial in sequence if polynomial.degree() == 1]
    require(len(linear_subresultants) == 1, "degree-one polynomial subresultant of F0,F1")
    linear = linear_subresultants[0]
    lead = Poly(linear.nth(1), x, domain=QQ).rem(common)
    constant = Poly(linear.nth(0), x, domain=QQ).rem(common)
    require(lead.gcd(common).degree() == 0, "linear subresultant coefficient invertible modulo G")

    j0 = Poly(moments[0], ell)
    j_coefficients = [Poly(j0.nth(i), x, domain=QQ).rem(common) for i in range(3)]
    specialized = sum(
        ((coefficient * (-constant)**i * lead**(2-i)).rem(common)
         for i, coefficient in enumerate(j_coefficients)),
        Poly(Fraction(0), x, domain=QQ),
    ).rem(common)
    require(specialized.is_zero, f"quadratic J0 remainder {specialized}")
    print("QUADRATIC SUPPORT: resultant gcd degree 24, linear subresultant lead "
          "coprime to G, J0 specialization remainder 0", flush=True)


def main():
    coefficients = quartic()
    roots = isolate_roots(coefficients)
    check_interval_exclusions(roots)
    check_scaled_quartic(coefficients)
    check_polynomial_exclusions()
    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    main()

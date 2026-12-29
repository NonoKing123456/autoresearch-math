"""Independent exact checks of the computational claims in PROOF_NOTE.md §4."""

from fractions import Fraction
from itertools import combinations, permutations
from typing import NamedTuple


def require(condition, detail):
    if not condition:
        print(f"FAIL: {detail}", flush=True)
        raise SystemExit(1)


class Interval(NamedTuple):
    lower: Fraction
    upper: Fraction

    @staticmethod
    def enclose(value):
        if isinstance(value, Interval):
            return value
        point = Fraction(value)
        return Interval(point, point)

    def __add__(self, other):
        other = self.enclose(other)
        return Interval(self.lower + other.lower, self.upper + other.upper)

    __radd__ = __add__

    def __neg__(self):
        return Interval(-self.upper, -self.lower)

    def __sub__(self, other):
        return self + (-self.enclose(other))

    def __rsub__(self, other):
        return self.enclose(other) + (-self)

    def __mul__(self, other):
        other = self.enclose(other)
        corners = [a * b for a in self for b in other]
        return Interval(min(corners), max(corners))

    __rmul__ = __mul__

    def min_abs(self):
        if self.lower > 0:
            return self.lower
        if self.upper < 0:
            return -self.upper
        return Fraction(0)


def evaluate(coefficients, argument):
    result = Fraction(0)
    for coefficient in reversed(coefficients):
        result = result * argument + coefficient
    return result


def integrate(coefficients, upper):
    primitive = [Fraction(0)]
    for power, coefficient in enumerate(coefficients, start=1):
        primitive.append(coefficient * Fraction(1, power))
    return evaluate(primitive, upper)


def multiply(left, right):
    coefficients = [Fraction(0)] * (len(left) + len(right) - 1)
    for i, a in enumerate(left):
        for j, b in enumerate(right):
            coefficients[i + j] += a * b
    return coefficients


def bilinear(coefficients, left_power, right_power):
    primitive = [Fraction(0)] * (right_power + 1)
    for power, coefficient in enumerate(coefficients, start=right_power + 1):
        primitive.append(coefficient * Fraction(1, power))
    return integrate(
        [Fraction(0)] * left_power + multiply(coefficients, primitive), 1
    )


def solve_monic_quartic():
    # Integral of t^(test+1) times D(t) is zero for test from 0 to 3.
    matrix = [
        [Fraction(1, test + power + 2) for power in range(4)]
        + [-Fraction(1, test + 6)]
        for test in range(4)
    ]
    for column in range(4):
        candidates = [i for i in range(column, 4) if matrix[i][column]]
        require(candidates, f"singular quartic moment matrix at column {column}")
        pivot = candidates[0]
        matrix[column], matrix[pivot] = matrix[pivot], matrix[column]
        scale = matrix[column][column]
        matrix[column] = [entry / scale for entry in matrix[column]]
        for row in range(4):
            if row != column:
                factor = matrix[row][column]
                matrix[row] = [a - factor * b for a, b in zip(matrix[row], matrix[column])]
    quartic = tuple(row[-1] for row in matrix) + (Fraction(1),)
    require(
        quartic == (Fraction(5, 126), -Fraction(10, 21), Fraction(5, 3),
                    -Fraction(20, 9), Fraction(1)),
        f"quartic moment coefficients {quartic}",
    )
    return quartic


def isolate_roots(quartic):
    grid = [Fraction(i, 64) for i in range(65)]
    values = [evaluate(quartic, point) for point in grid]
    require(all(values), "grid unexpectedly contains an exact root")
    roots = []
    for left, right, left_value, right_value in zip(
        grid, grid[1:], values, values[1:]
    ):
        if left_value * right_value >= 0:
            continue
        for _ in range(85):
            middle = (left + right) / 2
            value = evaluate(quartic, middle)
            if value == 0:
                left = right = middle
                break
            if value * left_value > 0:
                left, left_value = middle, value
            else:
                right = middle
        roots.append(Interval(left, right))
    require(len(roots) == 4, f"expected four sign brackets, got {len(roots)}")
    require(all(0 < root.lower <= root.upper < 1 for root in roots), "roots outside (0,1)")
    require(
        all(a.upper < b.lower for a, b in zip(roots, roots[1:])),
        "overlapping root brackets",
    )
    # Compare the printed certificate endpoints against independent isolation.
    labels = (
        13975986434378055215, 41640956763108317994,
        72315698636187617231, 94289580388548231780,
    )
    for index, (numerator, root) in enumerate(zip(labels, roots), start=1):
        left, right = Fraction(numerator, 10**20), Fraction(numerator + 1, 10**20)
        require(left < root.lower <= root.upper < right, f"published bracket {index}")
        require(
            evaluate(quartic, left) * evaluate(quartic, right) < 0,
            f"published bracket signs at root {index}",
        )
    print("Quartic: four moment equations and all four published sign brackets verified", flush=True)
    return roots


def test_bound(label, cases, expected_count, threshold):
    gaps = []
    for indices, value in cases:
        gap = value.min_abs()
        require(gap > threshold, f"{label}, root indices {indices}, enclosure {value}")
        gaps.append(gap)
    require(len(gaps) == expected_count, f"{label}, number of cases {len(gaps)}")
    denominator = 10**12
    floor = (min(gaps) * denominator).__floor__()
    print(f"{label}: {len(gaps)}/{expected_count} cases, |expression| >= "
          f"{floor}/{denominator}, each strictly > {threshold}", flush=True)


def interval_checks():
    quartic = solve_monic_quartic()
    roots = isolate_roots(quartic)

    early, unweighted = [], []
    for indices in permutations(range(4)):
        y, z, r, s = (roots[i] for i in indices)
        u = multiply([-r, Fraction(1)], [-s, Fraction(1)])
        # Take the primitive first, then remove y^2/12 symbolically.
        early.append((indices, 12 * u[0] * Fraction(1, 2)
                      + 12 * u[1] * y * Fraction(1, 3)
                      + 12 * u[2] * y * y * Fraction(1, 4)))
        # Read the constant and x coefficients from R=t^2-x*t.
        first_constant = bilinear(u, 0, 3) - y * bilinear(u, 0, 2)
        first_slope = y * bilinear(u, 0, 1) - bilinear(u, 0, 2)
        second_constant = bilinear(u, 1, 2) - z * bilinear(u, 0, 2)
        second_slope = z * bilinear(u, 0, 1) - bilinear(u, 1, 1)
        unweighted.append((indices, first_slope * second_constant
                           - first_constant * second_slope))
    test_bound("Four-stage support, first nonzero weighted", early, 24, Fraction(1, 1000))
    test_bound("Four-stage support, first nonzero unweighted", unweighted, 24, Fraction(1, 10**10))

    scaled = []
    for i, j in permutations(range(4), 2):
        d, x = roots[i], roots[j]
        scaled.append(((i, j), 10 * d * d - 12 * d * x + 3 * x * x))
    test_bound("Scaled roots, quadratic condition", scaled, 12, Fraction(1, 1000))

    numerators = []
    for omitted in range(4):
        # The other factors of Q form the numerator of the cardinal polynomial.
        polynomial = [Fraction(0), Fraction(1)]
        for index, root in enumerate(roots):
            if index != omitted:
                polynomial = multiply(polynomial, [-root, Fraction(1)])
        numerators.append(polynomial)

    differences = []
    for a in range(4):
        for x, y in combinations([index for index in range(4) if index != a], 2):
            difference = (
                integrate(numerators[x], 1) * integrate(numerators[a], roots[x])
                - integrate(numerators[y], 1) * integrate(numerators[a], roots[y])
            )
            differences.append(((a, x, y), difference))
    test_bound("Cardinal integral", differences, 12, Fraction(1, 10**9))
    return quartic


def scaled_identity(quartic, sp):
    f = [126 * coefficient for coefficient in quartic]
    g = [16 * coefficient * Fraction(3, 2)**i for i, coefficient in enumerate(f)]
    require(all(c.denominator == 1 for c in f + g), "integer-scaled quartics")
    reduced_f = [int(c) % 11 for c in f]
    reduced_g = [int(c) % 11 for c in g]
    require(reduced_f == [5, 6, 1, 6, 5], f"first reduction {reduced_f}")
    require(reduced_g == [3, 1, 3, 5, 9], f"second reduction {reduced_g}")
    one = [a + b for a, b in zip(multiply([3, -3, 4, 3], reduced_f),
                                 multiply([-1, 3, 2, 2], reduced_g))]
    require([c % 11 for c in one] == [1] + [0] * 7, "displayed Bezout identity")
    t = sp.Symbol("t")
    first = sp.Poly.from_list(list(reversed(f)), t, domain=sp.QQ)
    second = sp.Poly.from_list(list(reversed(g)), t, domain=sp.QQ)
    degree = sp.gcd(first, second).degree()
    require(degree == 0, f"gcd of integer-scaled quartics has degree {degree}")
    print("Scaled roots, ratio 3/2: Bezout identity verified modulo 11 and rational gcd = 1", flush=True)


def support_polynomials(u, t, x, sp):
    def integral(poly, upper):
        primitive = sp.Poly(poly, t).integrate()
        return sp.expand(primitive.as_expr().subs(t, upper) - primitive.as_expr().subs(t, 0))

    def nested(left, right):
        return integral(left * u * integral(right * u, t), 1)

    row_input = t * (t - x)
    base = nested(1, row_input)
    at_y = nested(1, t * row_input)
    at_z = nested(t, row_input)
    moment_polynomial = sp.Poly(u * row_input, t)
    moments = [integral(t**power * moment_polynomial.as_expr(), 1) for power in range(5)]
    fs = [
        sp.expand(base**2 * moments[k + 2] - base * (at_y + at_z) * moments[k + 1]
                  + at_y * at_z * moments[k])
        for k in range(3)
    ]
    return (base, at_y, at_z), fs


def polynomial_checks(sp):
    t, x, ell = sp.symbols("t x ell")

    def univariate(expression):
        return sp.Poly(expression, x, domain=sp.QQ)

    rows, fs = support_polynomials(t - 2*x/3, t, x, sp)
    for name, family in (("J0, Ny, Nz", rows), ("F0, F1, F2", fs)):
        first, second, third = (univariate(expr) for expr in family)
        gcd = first.gcd(second).gcd(third).monic()
        require(gcd.degree() == 0, f"linear U gcd({name}) = {gcd.as_expr()}")
        print(f"Linear U: gcd({name}) = 1", flush=True)

    rows, fs = support_polynomials(t**2 + ell*t - x**2/2 - 2*ell*x/3, t, x, sp)
    domain = sp.QQ.poly_ring(x)
    js, fpoly = ([sp.Poly(expr, ell, domain=domain) for expr in family] for family in (rows, fs))
    require([p.degree() for p in fpoly] == [5, 5, 5], "degrees of F0, F1, F2 in ell")

    def resultant_gcd(family):
        r01 = univariate(family[0].resultant(family[1]))
        r02 = univariate(family[0].resultant(family[2]))
        return sp.gcd(r01, r02).monic()

    common_rows = resultant_gcd(js)
    require(common_rows.degree() == 0, "quadratic U common zero of J0, Ny, Nz not excluded")
    print("Quadratic U: gcd of the two J0 resultants = 1", flush=True)

    modulus = resultant_gcd(fpoly)
    require(modulus.degree() == 24, f"gcd of F resultants has degree {modulus.degree()}")
    print("Quadratic U: gcd of the two F0 resultants has degree 24", flush=True)

    # The degree-one subresultant uses the shifted rows of the Sylvester
    # construction. Its coefficients are polynomial, so common roots make
    # it vanish even when specialized leading coefficients vanish.
    linear = [p for p in fpoly[0].subresultants(fpoly[1]) if p.degree() == 1]
    require(len(linear) == 1, "expected one degree-one subresultant")
    e, f = (univariate(linear[0].nth(i)) for i in (1, 0))
    require(sp.gcd(e, modulus).degree() == 0, "linear subresultant slope is not invertible modulo G")
    j0, j1, j2 = (univariate(js[0].nth(i)) for i in range(3))
    e, f = e.rem(modulus), f.rem(modulus)
    remainder = (j2*f*f - j1*f*e + j0*e*e).rem(modulus)
    require(remainder.is_zero, "J0 at the recovered ell has nonzero remainder modulo G")
    print("Quadratic U: gcd of linear subresultant slope and G = 1, cleared J0 remainder = 0",
          flush=True)


def main():
    import sympy as sp

    quartic = interval_checks()
    scaled_identity(quartic, sp)
    polynomial_checks(sp)
    print("ALL CHECKS PASSED", flush=True)


if __name__ == "__main__":
    main()

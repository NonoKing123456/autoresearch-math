"""Exact symbolic checks of branch reductions and endpoint bounds."""

from itertools import product

from sympy import Rational, cancel, symbols

from check_polygons import main as check_rational_strips


def check(condition, label):
    if not condition:
        print(f"FAIL {label}")
        raise SystemExit(1)


def identity(label, left, right):
    residual = cancel(left - right)
    check(residual == 0, f"{label}: residual {residual}")


a, b, s, B, d, m, mu, eps = symbols("a b s B d m mu eps")
Y = 1 - d
ab = a * b
c = 1 - ab
u = (1 - b) / c
v = (1 - a) / c
k1 = Rational(0)
k2 = (B + b * Y - 1) / 2
k3 = b * (a * B - d) / (1 + ab)
shape = 1 - a * (2 - b)
mu_bound = a * (1 - b) - c * d


def width_allocation():
    forms = "xypq"
    count = 0
    for owners in product(range(4), repeat=len(forms)):
        violation = [{form for form, owner in zip(forms, owners) if owner == color}
                     for color in range(1, 4)]
        if any(not group for group in violation):
            continue
        count += 1
        singletons = {next(iter(group)) for group in violation if len(group) == 1}
        check(len(singletons) >= 2, f"two singletons {violation}")
        if not singletons & {"p", "q"}:
            check(singletons == {"x", "y"}, f"symmetric shape {violation}")
        if "p" not in singletons and not {"x", "y"} <= singletons:
            check("q" in singletons and len(singletons) == 2,
                  f"asymmetric shape {violation}")
            other = (singletons - {"q"}).pop()
            check(set(forms) - {"q", other} in violation, f"asymmetric third color {violation}")
    check(count == 60, "expected count of nonempty allocations")
    for n in range(1, 6):
        for r in range(n + 1):
            check((r + 1) // 2 + (n - r + 1) // 2 <= 3, f"two part sizes {n}, {r}")
    identity("shape complement", 2 - a * (2 - b) - b * (2 - a), 2 * (1 - a) * (1 - b))
    Z, e = symbols("Z e")
    inequality_slack = a * (1 - e) + c * (2 - Y) - 1
    identity("singleton q bound", inequality_slack,
             a * (1 - b - e) + c * (1 - Y))
    identity("singleton y bound", a * (1 - e) + c - 1, a * (1 - b - e))
    identity("q weighted total", 3 - (Z + b * Y + 1 + e),
             (1 - Z) + (1 - b - e) + b * (1 - Y))
    print(f"{count} nonempty violation allocations and all 20 partitions of sizes 1 through 5 checked")


def geometric_reductions():
    # Use the four claimed normal forms of the affine basis change
    # directly. Positivity follows from convexity, u0,v0>0 and u0+v0>1.
    u0, v0 = symbols("u0 v0")
    denominator = u0 + v0 - 1
    for label, origin, basis_x, basis_y, coefficients, target in (
        ("switch at (0,1)", (0, 1), (u0, v0-1), (0, -1),
         (1/u0, 1+(v0-1)/u0), (1, 0)),
        ("switch at (1,0)", (1, 0), (u0-1, v0), (-1, 0),
         (1/v0, 1+(u0-1)/v0), (0, 1)),
        ("switch at the opposite vertex", (u0, v0), (1-u0, -v0), (-u0, 1-v0),
         (u0/denominator, v0/denominator), (0, 0)),
    ):
        for i in range(2):
            identity(label, origin[i] + coefficients[0]*basis_x[i] + coefficients[1]*basis_y[i], target[i])
    identity("normalization p corner", a*u+v, 1)
    identity("normalization q corner", u+b*v, 1)
    identity("normalization u+v>1", u+v-1, (1-a)*(1-b)/c)

    # In equal-sign quadrants the proposed difference body is L or -L.
    # With opposite signs it is a unit square: on x>=0>=y, p and q
    # are in [-1,1] at all four corners. The off-axis corner is (1,0)-(0,1).
    for x, y in product((0, 1), (0, -1)):
        p, q = a*x+y, x+b*y
        identity("opposite quadrant p lower margin", p-y, a*x)
        identity("opposite quadrant p upper margin", x+y-p, (1-a)*x)
        identity("opposite quadrant q lower margin", q-x-y, (1-b)*(-y))
        identity("opposite quadrant q upper margin", x-q, b*(-y))

    # These weights give the two paired concavity estimates for the lens.
    # When t1=t2=0, both endpoint pairs and both intermediate pairs are (0, 0).
    # Otherwise use t1,t2>=0 with t1+t2>0, so the weights are defined.
    t1, t2 = symbols("t1 t2", nonnegative=True)
    left_weight, right_weight = t1/(t1+t2), t2/(t1+t2)
    identity("concavity complementary weights", left_weight + right_weight, 1)
    for low, high, first, second in ((-t1, t2, 0, t2-t1), (-t2, t1, t1-t2, 0)):
        identity("first interior point", low*right_weight + high*left_weight, first)
        identity("second interior point", low*left_weight + high*right_weight, second)
    print("Affine basis changes, opposite-sign difference-body margins, and disjoint-pair concavity weights checked")


def overlap_and_two_cuts():
    # All equalities below express differences using the indicated bounds
    # on the original variables. No evaluation uses a numerical tolerance.
    identity("shape conversion v-au", v - a * u, shape / c)
    identity("shape conversion 1-2au", 1 - 2 * a * u, shape / c)
    identity("B.2 third lower bound", c * B + b * d - d - b * mu,
             c * (B - ab * u - (u - b) * d) + b * (mu_bound - mu))
    A_formula = B - (m + d) / a
    C_formula = B + b * Y - 1 - b * m
    t_formula = (1 - B) / b + m
    identity("overlap A with second t", A_formula - b * t_formula - eps,
             2 * B - 1 - eps - (1 + ab) * m / a - d / a)
    identity("overlap C with second t", C_formula - b * t_formula - eps,
             2 * B - 2 - eps + b * Y - 2 * b * m)
    identity("overlap height", c * (a * u - d), mu_bound)
    identity("overlap lower bound B", b * (a * u - d - t_formula),
             B - (1 + b * m - ab * u + b * d))
    target_B = ab*u + (u-b)*d
    identity("L.3 A failure, first t", B-target_B,
             (A_formula-b*v) + b*(v-a*u) + m/a + (1/a-u+b)*d)
    identity("L.3 A failure, second t", B-target_B,
             (B-(1+d)/2) + (b/2-ab*u) + (1-b)*Y/2 + (1+b/2-u)*d)
    identity("L.3 C failure, first t", B-target_B,
             (C_formula-b*v) + b*(v-a*u) + (1-b) + b*m + (2*b-u)*d)
    identity("L.3 C failure, second t", B-target_B,
             (B-(1-b*Y/2)) + (b/2-ab*u) + (1-b)*Y + (1+b/2-u)*d)
    from_height = 1+b*m-ab*u+b*d
    identity("L.3 height failure, first two bounds", from_height-d/a,
             b-ab*u+b*m+(1/a-b)*(a*u-d))
    identity("L.3 height failure, third bound", from_height-target_B,
             b*m+(b-2*ab*u)+(1-b)*Y+(1+b-u)*d)

    identity("k2 lower cut margin", B - 2 * k2 - d, (1 - b) * Y)
    identity("k3 lower cut margin", B - 2 * k3 - d,
             (c * (B - d) + 2 * b * (1 - a) * d) / (1 + ab))
    identity("k2 is at most B/2", B / 2 - k2, (1 - b * Y) / 2)
    identity("k3 is at most B/2", B / 2 - k3, (c * B / 2 + b * d) / (1 + ab))
    height_form = lambda k: a * (1 + d - B) + (a + 1 / b) * k
    identity("two cuts first height k1", a - height_form(k1), a * (B - d))
    identity("two cuts first height k2", 1 - height_form(k2),
             (1 / b - a) * (b * Y - B + 1) / 2 + (1 - a) * d)
    identity("two cuts first height k3", height_form(k3), a + (a - 1) * d)

    second_height = lambda k: a * (d - B) + (a * a * b + 1 / b) * k
    identity("M.5 k3", second_height(k3), (a - 1) * d - a * c * k3)
    expression = second_height(k2)
    bound = expression.subs(B, b * Y)
    identity("M.5 k2 monotonic in B", bound - expression, c**2 * (b * Y - B) / (2 * b))
    d_star = 1 - 1 / (2 * b)
    identity("M.5 d upper endpoint", bound.subs(d, d_star), a * (d_star - Rational(1, 2)))
    at_zero = bound.subs(d, 0)
    factor_one = 3 * (b - Rational(2, 3))**2 + Rational(2, 3)
    factor_two = 2 * (b - Rational(1, 4))**2 + Rational(7, 8)
    identity("M.5 shape endpoint", at_zero.subs(a, 1 / (2 - b)),
             (b - 1) * factor_one / (b * (2 - b)**2))
    identity("M.5 a=1 endpoint", at_zero.subs(a, 1), (b - 1) * factor_two / (2 * b))
    identity("M.5 convex coefficient", at_zero.diff(a, 2), (2 * b - 1) * b)

    coefficient = (-1 - ab + 3 * b - ab * b) / 2
    identity("B.2 k2 q allowance", B - (1 + ab) * k2 - d - b * mu,
             c * (B - d + 1 - b) / 2 + coefficient * d + b * (mu_bound - mu))
    identity("B.2 k2 coefficient sign", coefficient,
             (1 - b) * (2 * b - 1) / (2 - b) + shape * b * (1 + b) / (2 * (2 - b)))

    target = lambda k: B - (1 + ab) * k - d - eps - b * mu
    mu_eps = mu_bound - a * eps
    identity("N.6 k3", target(k3),
             c * (B - eps - ab * u) + (b * (1 + c) - 1) * d + b * (mu_eps - mu))
    identity("N.6 positive factor", b * (1 + c) - 1,
             b * (2 - a) - 1 + ab * (1 - b))
    identity("N.6 k2", target(k2),
             c * (k2 - eps) + c * (1 - b) * Y + (b - ab) * d + b * (mu_eps - mu))
    print("Overlap reductions, B.2 and B.5 lower-copy margins, and M.5 endpoints checked symbolically")


def raised_cut_endpoints():
    # Treat s=ab as an independent variable after expanding the endpoint
    # expressions. This isolates the exact sign certificates in a and s.
    def change_variables(expression):
        return cancel(expression.subs(b, s / a))

    lhs_11 = lambda k: 2 * a + 2 * a * d - a * B + 3 * a * k + 2 * mu_bound
    lhs_12 = lambda k: (a * ab + a * (1 + ab) * d - a * ab * B
                        + a * (1 + 2 * ab) * k + (1 + ab) * (mu_bound - 1))
    for formula, expected, B_value, k, derivative in (
        (lhs_11, (4*a-2*s, 5*a-2), d, k1, -a),
        (lhs_11, (5*a/2, 9*a/2-2), b*Y, k2, a/2),
        (lhs_11, (4*a-3*s/(1+s), 6*a-2-3*s/(1+s)), b*Y, k3, a*(2*ab-1)/(1+ab)),
        (lhs_11, (4*a-2*s, 6*a-2+(a*(2*s-1)-3*s)/(1+s)), d, k3, a*(2*ab-1)/(1+ab)),
        (lhs_12, (a*(1+2*s)-(1+s)**2, 2*(a-1)*(1+s)), d, k1, -a*ab),
        (lhs_12, (-a/2+(1+s)*(a-1), -a/2+2*(a-1)*(1+s)), b*Y, k2, a/2),
        (lhs_12, (a*(1+2*s)-(1+s)**2+s**3/(1+s),
                  a*s+2*(a-1)*(1+s)-s*(1+2*s)/(1+s)), b*Y, k3, a*ab**2/(1+ab)),
    ):
        expression = formula(k)
        identity("B coefficient for endpoint reduction", expression.diff(B), derivative)
        reduced = change_variables(expression.subs(B, B_value))
        identity("affine interpolation", reduced, expected[0] * Y + expected[1] * d)

    shape_slack = 3 - 4 * a + 2 * s
    for label, expression, positive in (
        ("11 zero endpoint 0, large s", shape_slack, 4*(1-a) + 2*s-1),
        ("11 zero endpoint 1", 5-5*a, 5*(1-a)),
        ("11 second endpoint 0", 3-5*a/2, Rational(1, 2)+5*(1-a)/2),
        ("11 second endpoint 1", 5-9*a/2, Rational(1, 2)+9*(1-a)/2),
        ("11 third upper endpoint 0", 3-4*a+3*s/(1+s), 4*(1-a)+(2*s-1)/(1+s)),
        ("11 third upper endpoint 1", 5-6*a+3*s/(1+s), 6*(1-a)+(2*s-1)/(1+s)),
        ("11 third lower endpoint 1", 5-6*a-(a*(2*s-1)-3*s)/(1+s),
         (1-a)*(5+8*s)/(1+s)),
        ("12 zero endpoint 0", (1+s)**2-a*(1+2*s), (1-a)*(1+2*s)+s**2),
        ("12 zero endpoint 1", -2*(a-1)*(1+s), 2*(1-a)*(1+s)),
        ("12 second endpoint 0", a/2-(1+s)*(a-1), a/2+(1-a)*(1+s)),
        ("12 second endpoint 1", a/2-2*(a-1)*(1+s), a/2+2*(1-a)*(1+s)),
        ("12 third endpoint 0", (1+s)**2-a*(1+2*s)-s**3/(1+s),
         (1-a)*(1+2*s)+s**2/(1+s)),
        ("12 third endpoint 1", -a*s-2*(a-1)*(1+s)+s*(1+2*s)/(1+s),
         (1-a)*(2+3*s)+s**2/(1+s)),
        ("11 strong asymmetry", 3-2-s*(1+4*s)/(1+s), (1-2*s)*(1+2*s)/(1+s)),
    ):
        identity(label, expression, positive)

    U, k = symbols("U k")
    H = mu + a*k
    for candidate in (U+b*H-1, U+(H-1)/a):
        left_p = 2*a*candidate + H - (1-a*B+m)
        left_q = (1+ab)*candidate + b*H - (1-B+b*m)
        uncertainty = 1+d-B-U
        if candidate == U+b*H-1:
            expected_p = (2*a*d-a*B+a*(1+2*ab)*k+2*ab*mu-1
                          -2*a*uncertainty-(m-mu))
            expected_q = ((1+ab)*d-ab*B+b*(1+ab)*mu+ab*(2+ab)*k-1
                          -(1+ab)*uncertainty-b*(m-mu))
        else:
            expected_p = (2*a+2*a*d-a*B+3*a*k+2*mu-3
                          -2*a*uncertainty-(m-mu))
            expected_q = (a*ab+a*(1+ab)*d-a*ab*B+a*(1+2*ab)*k+(1+ab)*(mu-1)
                          -a*(1+ab)*uncertainty-ab*(m-mu)) / a
        identity("raised cut p formula", left_p, expected_p)
        identity("raised cut q formula", left_q, expected_q)
    print("M.10 substitutions, all 14 M.11–M.12 endpoints, and their sign factorizations checked")


def remaining_cover_margins():
    U, k, h, n, Z, Q, E = symbols("U k h n Z Q E")
    half = Rational(1, 2)
    box_shape = 1 - b * (2 - a)
    ell = b * (1 + m - a)
    t = m - a * half
    identity("B.1 first split", half - ell, box_shape / 2 + b * (a * half - m))
    identity("B.1 upper right allowance", half + b * t - ell, box_shape / 2)
    identity("B.1 upper left allowance", 1 + ab * half - (half + b), box_shape / 2)
    identity("B.1 lower right allowance", t / a - b * t, c * t / a)

    S = 1 - b * Y + b * h
    identity("B.4 midpoint bound", 1 - a - c * Y / 2, (shape + c * d) / 2)
    identity("B.4 q height cut", 1 - S - b * h, b * (Y - 2 * h))
    identity("B.4 p height cut", 1 - a * S - h,
             (shape + c * d) / 2 + (1 + ab) * (Y / 2 - h))
    identity("B.4 bound on P term", 1 - a + a * E - (m - a * S),
             (h - m + a * E) + c * (Y / 2 - h) + d + c * Y / 2)
    identity("B.4 bound on Q term", 1 - a + a * E - (m + 1 - a - S / b),
             (h - m + a * E) + (1 - b * Y) / b)
    identity("B.4 weighted Q term", 1 + E - Z - (Q - 1 - S),
             3 - (Z + b * Y + Q - n) + (E - n + b * h))
    identity("B.4 weighted P term", (m - h) / a - b * (m - a * S),
             b * (a * S - h) + (1 / a - b) * (m - h))

    r_third = (1 - B - b * Y + b * m) / (1 + ab)
    identity("B.3 r third numerator", (1 + ab) * r_third, d - B + (1 - b) * Y + b * m)
    identity("B.3 r third height", 2 * a * r_third - mu,
             2 * a * (d - B + b * m) / (1 + ab) + a * (1 - b) * c * Y / (1 + ab)
             + (1 - a) * d + (mu_bound - mu))
    H = mu + a * k
    identity("B.3 large ab, q-defined shift", Y - (2 * H - k / b),
             (ab - half) * Y + 2 * (1 - a) + 2 * (mu_bound - mu)
             + (2 * a - 1 / b) * (b * Y / 2 - k))
    identity("B.3 small ab, q-defined shift p allowance",
             1 - (2*a*d - a*B + a*(1+2*ab)*k + 2*ab*mu),
             (1-a)*d + (c**2+ab**2)*Y + a*(B-d-2*k) + a*(1-2*ab)*k + 2*ab*(c*Y-mu))
    identity("B.3 small ab, q-defined shift q allowance",
             1 - ((1+ab)*d - ab*B + b*(1+ab)*mu + ab*(2+ab)*k),
             (1-b+b*ab**2/2)*Y + ab*(B-d-2*k) + b*(1+ab)*(c*Y-mu)
             + ab**2*(b*Y/2-k))

    excess = (1 + ab) * (a * U + mu - 1) - 2 * a * (1 - B - b * Y + b * m)
    identity("N.1 q allowance", ab - 1 - excess,
             (1+ab)*a*(1+d-B-U) + 2*ab*(m-mu) + c*(mu_bound-mu)
             + c*(ab*Y-a*B) + (1+ab)*(1-a)*d)
    identity("N.1 p allowance", d - a*B + m - (a*U+mu-1),
             a*(1+d-B-U) + (m-mu) + (1-a)*(1+d))
    first = 2*a+2*a*d-a*B+3*a*k+2*mu
    second = a*ab+a*(1+ab)*d-a*ab*B+a*(1+2*ab)*k+(1+ab)*(mu-1)
    identity("M.11 strong asymmetry using m", 2+ab*(1+4*ab)/(1+ab)-first,
             2*(1-a)*(1+d)+2*(a*B-d-mu) + 3*a*(ab*B/(1+ab)-k)
             + (1+4*ab)*(ab-a*B)/(1+ab))
    identity("M.12 strong asymmetry using m", Rational(5, 3)*ab-1-second,
             (1+ab)*(a*B-d-mu) + (1-a)*(ab+(1+ab)*d) + (ab-a*B)
             + 2*(ab/3-a*k) + (1-2*ab)*a*k)
    print("B.1 box cuts, B.4 weighted cut, and the remaining B.3 shift margins checked symbolically")


if __name__ == "__main__":
    geometric_reductions()
    width_allocation()
    overlap_and_two_cuts()
    raised_cut_endpoints()
    remaining_cover_margins()
    check_rational_strips()
    print("ALL CHECKS PASSED")

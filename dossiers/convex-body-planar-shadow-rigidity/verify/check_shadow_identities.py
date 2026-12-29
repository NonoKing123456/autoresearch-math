"""Exact checks from frame rotations and Laurent Fourier coefficient extraction."""

from fractions import Fraction
from math import comb

from sympy import (
    I,
    Matrix,
    Poly,
    Rational,
    cancel,
    diff,
    eye,
    symbols,
)


def require(condition, label, detail=""):
    if not condition:
        print(f"FAIL {label}: {detail}", flush=True)
        raise SystemExit(1)


def equal(actual, expected, label):
    error = cancel(actual - expected)
    require(error == 0, label, error)


def equal_matrix(actual, expected, label):
    require(actual.shape == expected.shape, label, (actual.shape, expected.shape))
    for index, (entry, target) in enumerate(zip(actual, expected)):
        equal(entry, target, f"{label}, entry {index}")


def unit_circle(parameter):
    return Matrix([
        (parameter + 1 / parameter) / 2,
        (parameter - 1 / parameter) / (2 * I),
    ])


def generators():
    axes = [eye(3).col(j) for j in range(3)]
    return [Matrix.hstack(*(axis.cross(column) for column in axes)) for axis in axes]


def frame_checks():
    t = symbols("t", nonzero=True)
    u = unit_circle(t).col_join(Matrix([0]))
    j1, j2, j3 = generators()
    change1, change2 = j1 * u, j2 * u
    equal_matrix(change1, Matrix([0, 0, u[1]]), "first frame normal derivative")
    equal_matrix(change2, Matrix([0, 0, -u[0]]), "second frame normal derivative")
    equal_matrix(j3 * u, I * t * u.diff(t), "vertical rotation increases circle angle")
    equal(change1[2] + I * change2[2], -I * t, "X+ Fourier multiplier")
    equal(change1[2] - I * change2[2], I / t, "X- Fourier multiplier")
    plus, minus = j1 + I * j2, j1 - I * j2
    equal_matrix(plus * minus - minus * plus, -2 * I * j3, "complex frame bracket")
    print("PASS frame generators, both mode shifts, and the commutator (A.1)", flush=True)


def projected_rotation_checks():
    t, z = symbols("t z", nonzero=True)
    theta_x, theta_y = symbols("theta_x theta_y")
    l_x, l_y = symbols("l_x l_y")
    m11, m12, m21, m22 = symbols("m11 m12 m21 m22")
    slope, slope_shift, fn, fn_shift, gn, gn_before = symbols(
        "slope slope_shift fn fn_shift gn gn_before"
    )
    v = unit_circle(t)
    vp = unit_circle(t * z)
    vm = unit_circle(t / z)
    sin_theta = unit_circle(z)[1]
    clockwise = Matrix([[0, 1], [-1, 0]])
    angle_gradient = Matrix([theta_x, theta_y])
    l_prime = Matrix([l_x, l_y]).dot(-clockwise * v)
    matrix_m = Matrix([[m11, m12], [m21, m22]])
    m_at, m_before = matrix_m * v, matrix_m * vm

    def residual(here, after, normal_g, normal_f, shifted_slope):
        return (
            clockwise * here * normal_g
            - clockwise * after * normal_f
            - angle_gradient * shifted_slope
            - matrix_m * here
        )

    at = residual(v, vp, gn, fn_shift, slope_shift)
    before = residual(vm, v, gn_before, fn, slope)
    a, ap, am = (direction.dot(angle_gradient) for direction in (v, vp, vm))
    h, hp, j = v.dot(m_at), vm.dot(m_before), vp.dot(m_at)

    equal(v.dot(at), -sin_theta * fn_shift - a * slope_shift - h, "first projection")
    equal(vp.dot(at), -sin_theta * gn - ap * slope_shift - j, "second projection")
    equal(vm.dot(before), -sin_theta * fn - am * slope - hp, "shifted first projection")
    equal(am - ap, 2 * sin_theta * (theta_x * v[1] - theta_y * v[0]), "denominator")

    for sign in (-1, 1):
        at_on_sign = vp.dot(at).subs({gn: sign * fn, slope_shift: sign * slope - l_prime})
        eliminated = at_on_sign - sign * vm.dot(before)
        expected = sign * (am - ap) * slope - (j - sign * hp - ap * l_prime)
        equal(eliminated, expected, f"normal-derivative elimination for sign {sign}")
    print("PASS projected rotation and both sign eliminations (A.2)-(A.4)", flush=True)


def phase_checks():
    z = symbols("z", nonzero=True)
    r = symbols("r", integer=True)
    low, center, high, plus, minus, angle_plus, angle_minus = symbols(
        "low center high plus minus angle_plus angle_minus"
    )
    # Differentiate g_k=z^k f_k, divide by z^r, and apply the mode-pair identities to f.

    def normalized_change(offset, coefficient, derivative, angle_derivative):
        return z**offset * (derivative + I * (r + offset) * coefficient * angle_derivative)

    from_lower_pair = normalized_change(0, center, plus, angle_plus) + normalized_change(
        -2, low, -plus, angle_minus
    )
    from_upper_pair = normalized_change(0, center, minus, angle_minus) + normalized_change(
        2, high, -minus, angle_plus
    )
    equal(
        from_lower_pair,
        (1 - z**-2) * plus + I * (r * center * angle_plus + (r - 2) * z**-2 * low * angle_minus),
        "A.5 lower mode pair",
    )
    equal(
        from_upper_pair,
        (1 - z**2) * minus + I * (r * center * angle_minus + (r + 2) * z**2 * high * angle_plus),
        "A.5 upper mode pair",
    )
    # Laurent conjugation on the unit circle sends z to z^-1.
    upper = 1 - z**2
    lower = 1 - z**-2
    equal(upper * upper.subs(z, 1 / z), lower * lower.subs(z, 1 / z), "equal divisor norms")

    k = symbols("k", integer=True)
    bezout_rows = (
        (2*k + 1, 2, k + 1, -k),
        (4*k + 1, 4, k + 1, -k),
        (4*k + 3, 4, -k - 2, k + 1),
    )
    for m, shift, first_multiplier, second_multiplier in bezout_rows:
        equal(first_multiplier * m + second_multiplier * (m + shift), 1, "odd-mode coprimality")

    a, c, slack = symbols("a c slack", nonnegative=True)
    b = 4 * (a + c) + slack
    coefficient_lists = [
        Poly(b - a, a, c, slack).coeffs(),
        Poly(b - a - 3 * (a + c), a, c, slack).coeffs(),
    ]
    for coefficients in coefficient_lists:
        require(all(coefficient >= 0 for coefficient in coefficients), "one-third bound", coefficients)
    require(all(Poly(b - a, a, c, slack).coeff_monomial(v) > 0 for v in (a, c, slack)),
            "strict lower multiplier when b > 0")
    print("PASS both phase identities (A.5), odd-mode coprimality, and the 1/3 bound", flush=True)


def chart_checks():
    s, t = symbols("s t", real=True)
    scale = 2 / (1 + s**2 + t**2)
    n = Matrix([scale*s, scale*t, scale - 1])
    ds, dt = n.diff(s), n.diff(t)
    x, y = ds / scale, dt / scale
    frame = Matrix.hstack(x, y, n)
    equal_matrix(frame.T * frame, eye(3), "orthonormal stereographic frame")
    equal_matrix(x.cross(y), n, "stereographic orientation")
    j1, j2, _ = generators()
    e3 = eye(3).col(2)

    def coordinates(generator):
        projected = frame * generator * e3
        coeff = Matrix([ds.dot(projected), dt.dot(projected)]) / scale**2
        equal_matrix(Matrix.hstack(ds, dt) * coeff, projected, "chart tangent lifting")
        return coeff

    dx1, dx2 = coordinates(j1), coordinates(j2)
    equal_matrix(scale * (dx1 + I * dx2), Matrix([I, -1]), "X+ is 2i times d_bar")
    equal_matrix(scale * (dx1 - I * dx2), Matrix([-I, -1]), "X- is -2i times d_w")
    print("PASS both Wirtinger signs from an oriented stereographic frame", flush=True)


def null_cone_checks():
    a, b = symbols("a b", real=True)
    w = a + I*b
    wvec = Matrix([1 - w**2, -I * (1 + w**2), 2*w])
    equal(wvec.dot(wvec), 0, "null parameterization")
    equal(wvec.dot(wvec.conjugate()), 2*(1 + a*a + b*b)**2, "Hermitian normalization")
    equal(wvec[0] + I*wvec[1], 2, "null-chart normalization")
    equal(wvec[0] - I*wvec[1], -2 * w*w, "null-chart recovery")
    p, q = symbols("p q")
    vec = Matrix([p*p-q*q, I*(p*p+q*q), 2*p*q])
    equal(vec.dot(vec), 0, "homogeneous null parameterization")
    equal((vec[0] - I*vec[1])/2, p*p, "first inverse square")
    equal(-(vec[0] + I*vec[1])/2, q*q, "second inverse square")

    v, vbar = symbols("v0:3"), symbols("q0:3")
    T = symbols("T")
    coords = [(u*T**2 + ubar) / 2 for u, ubar in zip(v, vbar)]
    count = 0
    for powers in monomials(3):
        numerator = Poly(product_powers(coords, powers), T)
        equal(numerator.nth(6), product_powers(v, powers)/8, "top cubic Fourier coefficient")
        count += 1
    print(f"PASS null-cone parameterizations and T3 normalization on all {count} cubic monomials",
          flush=True)


def monomials(degree):
    for first in range(degree + 1):
        for second in range(degree - first + 1):
            yield first, second, degree - first - second


def product_powers(components, powers):
    result = 1
    for component, power in zip(components, powers):
        result *= component**power
    return result


def fourier_checks():
    # Use (X,Y,Z)=(e1,e2,e3) and rescale the circle point by S*T,
    # which turns both Laurent variables into ordinary polynomial variables.
    S, T = symbols("S T")
    components = [
        (S*S + 1)*(T*T + 1)/4,
        S*(T*T - 1)/(2*I),
        (S*S - 1)*(T*T + 1)/(4*I),
    ]
    max_degree = 11
    powers = [
        [Poly(component, S, T, domain="QQ_I")**d for d in range(max_degree + 1)]
        for component in components
    ]
    monomial_count = 0
    for j in range(3, max_degree + 1, 2):
        for a, b, c in monomials(j):
            numerator = powers[0][a] * powers[1][b] * powers[2][c]
            require(numerator.degree(S) <= 2*j, "maximum S exponent")
            null_value = (-I)**c if b == 0 else 0
            expected = Rational(comb(j, (j-3)//2), 4**j) * null_value
            for mode in (-3, 3):
                equal(numerator.coeff_monomial(S**(2*j)*T**(j+mode)), expected,
                      f"top Laurent coefficient, degree {j}, monomial {(a, b, c)}, mode {mode}")
            monomial_count += 1
    for k in range(25):
        # Count length-2k walks in the frequency exponent, using rational weights.
        coefficients = {0: Fraction(1)}
        for _ in range(2*k):
            coefficients = {
                position: sum(
                    (coefficients.get(position + step, Fraction(0)) / 2 for step in (-1, 1)),
                    Fraction(0),
                )
                for position in range(-2*k, 2*k + 1)
            }
        require(coefficients[0] == Fraction(comb(2*k, k), 4**k), "even circle moment", k)
    print(f"PASS both top Laurent modes on {monomial_count} monomials (odd degrees 3-11)"
          " and even circle moments k=0-24", flush=True)


def reduction_checks():
    f, g, bp, bm = symbols("f g bp bm", real=True)
    F, G = f + (bp-bm)/2, g - (bp+bm)/2
    equal((G-F)*(G+F), (g-f-bp)*(g+f-bm), "spatial rebase")
    px, py, qx, qy = symbols("px py qx qy", real=True)
    p, q = Matrix([px, py]), Matrix([qx, qy])
    equal((p+q).dot(p-q), p.dot(p)-q.dot(q), "B polarization")
    threshold = Fraction(3, 4)
    require(threshold**2 > Fraction(1, 2), "arc length less than pi/4")
    first, second = (1, 2, -1, -2), (1, -2, -1, 2)
    for shift in range(len(first)):
        require(first[shift:] + first[:shift] != second, "center value rotations", shift)
    print("PASS spatial rebase, B polarization, and all four obstruction-example rotations",
          flush=True)


def main():
    frame_checks()
    projected_rotation_checks()
    phase_checks()
    chart_checks()
    null_cone_checks()
    fourier_checks()
    reduction_checks()
    print("ALL CHECKS PASSED", flush=True)


if __name__ == "__main__":
    main()

"""Independent exact checks derived from PROOF_NOTE.md and its definitions."""

from fractions import Fraction
from math import comb

from sympy import I, Matrix, MatrixBase, Rational, cancel, eye, symbols
from sympy.polys.domains import QQ_I
from sympy.polys.rings import ring


def require(condition, label):
    if not condition:
        print(f"FAILED {label}")
        raise SystemExit(1)


def zero(label, *residuals):
    for residual in residuals:
        entries = list(residual) if isinstance(residual, MatrixBase) else [residual]
        for entry in entries:
            reduced = cancel(entry)
            require(reduced == 0, f"{label}, residual {reduced}")


def circle_moments():
    # Multiply by cos(t) using its two Fourier frequencies and compare the
    # retained constant with the independent integration-by-parts recurrence.
    coefficients = {0: Fraction(1)}
    integral = Fraction(1)
    for power in range(49):
        if power % 2 == 0:
            k = power // 2
            if k:
                integral *= Fraction(2 * k - 1, 2 * k)
            expected = Fraction(comb(2 * k, k), 4**k)
            require(coefficients[0] == integral == expected, f"A.1, k={k}")
            require(
                sum(coefficients.values(), Fraction(0)) == 1,
                f"A.1, Fourier mass at t=0, k={k}",
            )
        coefficients = {
            mode: (coefficients.get(mode - 1, Fraction(0))
                   + coefficients.get(mode + 1, Fraction(0))) / 2
            for mode in range(-power - 1, power + 2, 2)
        }

    # This is the factorial ratio of consecutive central binomial terms
    # after division by 4. It is the same recurrence for every k >= 1.
    k = symbols("k", positive=True, integer=True)
    zero("A.1, recurrence for arbitrary k", 2 * k * (2 * k - 1) / (4 * k**2)
         - (2 * k - 1) / (2 * k))
    print("A.1 PASS: all-order moment recurrence; exact Fourier extraction for k=0..24")


def frame_differentiation():
    basis = [eye(3).col(index) for index in range(3)]
    generators = [Matrix.hstack(*(axis.cross(vector) for vector in basis))
                  for axis in basis]
    first, second, third = generators
    plus, minus = first + I * second, first - I * second
    zero("B.1, real commutator", first * second - second * first - third)
    zero("B.1, complex commutator", plus * minus - minus * plus + 2 * I * third)

    # Take the actual tangents of the Fourier circle under body rotations.
    q = symbols("q", nonzero=True)
    cosine, sine = (q + 1 / q) / 2, (q - 1 / q) / (2 * I)
    point = Matrix([cosine, sine, 0])
    tangent_plus, tangent_minus = plus * point, minus * point
    zero("B.1, individual mode shifts", tangent_plus + I * q * basis[2],
         tangent_minus - I / q * basis[2])
    zero("B.1, shifts compared at the same Fourier index",
         tangent_plus + q**2 * tangent_minus,
         tangent_minus + tangent_plus / q**2)
    zero("B.1, vertical tangent", third * point - I * q * point.diff(q))
    print("B.1 PASS: both mode shifts, vertical action and both commutators symbolically")
    return generators


def null_geometry():
    s, t = symbols("s t", real=True)
    w = s + I * t
    vector = Matrix([1 - w**2, -I * (1 + w**2), 2 * w])
    size = 1 + s**2 + t**2
    zero("B/E, null cone and normalization", vector.dot(vector),
         vector.dot(vector.conjugate()) - 2 * size**2)
    x = vector.applyfunc(lambda entry: entry.as_real_imag()[0]) / size
    y = -vector.applyfunc(lambda entry: entry.as_real_imag()[1]) / size
    zero("B/E, real orthonormal frame", x.dot(x) - 1, y.dot(y) - 1, x.dot(y))
    zero("B/E, null chart coordinates", vector[0] + I * vector[1] - 2,
         vector[0] - I * vector[1] + 2 * w**2, vector[2] - 2 * w)
    zero("B/E, normalized frame at the chart center",
         x.subs({s: 0, t: 0}) - eye(3).col(0),
         y.subs({s: 0, t: 0}) - eye(3).col(1))
    print("B/E PASS: null parameterization, real frame and chart coordinates symbolically")


def phase_equations(generators):
    z = symbols("z", nonzero=True)
    order, current, adjacent, derivative, angle_plus, angle_minus = symbols(
        "r f_r f_adj df angle_plus angle_minus"
    )
    for shift, angle_here, angle_there in ((-2, angle_plus, angle_minus),
                                          (2, angle_minus, angle_plus)):
        # Differentiate g_j=z^j f_j using Xz/z=iXtheta. The B.1
        # equation gives -df for the derivative of the adjacent f mode.
        differentiated = (derivative + I * order * current * angle_here
                          + z**shift * (-derivative + I * (order + shift)
                                        * adjacent * angle_there))
        claimed_residual = ((1 - z**shift) * derivative + I * (
            order * current * angle_here
            + (order + shift) * z**shift * adjacent * angle_there
        ))
        zero(f"C.1, adjacent shift {shift}", differentiated - claimed_residual)

    a, b, c, spare = symbols("a b c spare", nonnegative=True)
    # A nonnegative slack encodes a+c <= b/4 and makes the derivative
    # bound 3(a+c) <= b-a an identity with a nonnegative slack polynomial.
    zero("C.2, derivative bound slack", (b - a - 3 * (a + c)).subs(
        b, 4 * (a + c) + spare) - (c + spare))
    m = symbols("m", odd=True, positive=True)
    zero("C, Bezout identity for consecutive odd modes",
         (m + 1) / 2 * m - (m - 1) / 2 * (m + 2) - 1)

    s, t = symbols("s t", real=True)
    size = 1 + s**2 + t**2
    scale = 2 / size
    n = Matrix([2 * s, 2 * t, 1 - s**2 - t**2]) / size
    x, y = n.diff(s) / scale, n.diff(t) / scale
    frame = Matrix.hstack(x, y, n)
    zero("C.3, metric and orientation", frame.T * frame - eye(3), x.cross(y) - n)

    vertical = frame * generators[2]
    first_vertical = y.dot(x.diff(t)) / scale
    second_vertical = -y.dot(x.diff(s)) / scale
    zero("C.3, full lifts including connection terms",
         frame * generators[0] + frame.diff(t) / scale - first_vertical * vertical,
         frame * generators[1] - frame.diff(s) / scale - second_vertical * vertical)

    ds, dt, value = symbols("ds dt J")
    a1, a2, lam = symbols("a1 a2 lambda", real=True, nonzero=True)
    derivative_1 = -dt / lam + a1 * I * order * value
    derivative_2 = ds / lam + a2 * I * order * value
    wirtinger_w, wirtinger_bar = (ds - I * dt) / 2, (ds + I * dt) / 2
    zero("C.3, Wirtinger signs",
         derivative_1 + I * derivative_2 - 2 * I / lam * wirtinger_bar
         - I * order * (a1 + I * a2) * value,
         derivative_1 - I * derivative_2 + 2 * I / lam * wirtinger_w
         - I * order * (a1 - I * a2) * value)
    require(Rational(0) <= Rational(1, 3) < 1, "C, strict ellipticity")
    print("C.1-C.3 PASS: product rule, derivative bound, coprime modes, full frame lifts and ellipticity constant")


def product_condition():
    # Use a rational chart on the circle to verify the identities on a
    # dense set of angles. The checked expressions extend by continuity.
    u, c, d = symbols("u c d", real=True)
    v = Matrix([1 - u**2, 2 * u]) / (1 + u**2)
    clockwise = Matrix([[0, 1], [-1, 0]])
    rotate = Matrix([[c, -d], [d, c]])
    forward, backward = rotate * v, rotate.T * v
    theta = Matrix(symbols("theta1 theta2"))
    derivatives_l = Matrix(symbols("m1 m2"))
    normal_f, normal_g, angular_f = symbols("normal_f normal_g angular_f")
    residual = (clockwise * v * normal_g - clockwise * forward * normal_f
                - theta * angular_f - derivatives_l)
    zero("D.2, projection along v(t)", v.dot(residual)
         + d * normal_f + v.dot(theta) * angular_f + v.dot(derivatives_l))
    zero("D.2, projection along v(t+theta)", forward.dot(residual)
         + d * normal_g + forward.dot(theta) * angular_f
         + forward.dot(derivatives_l))
    difference = (backward - forward).dot(theta)
    zero("D.3, denominator", difference - 2 * d * (clockwise * v).dot(theta))

    # Eliminate the normal derivative using the two projected equations,
    # after imposing both derivative relations on an open sign set.
    slope, slope_l, h_back, j_here = symbols("f_t l_t H_back J_here")
    for sign in (1, -1):
        shifted = d * normal_f + backward.dot(theta) * slope + h_back
        current = (-d * sign * normal_f
                   - forward.dot(theta) * (sign * slope - slope_l) - j_here)
        numerator = j_here - sign * h_back - forward.dot(theta) * slope_l
        zero(f"D.3, elimination at sign {sign}",
             sign * shifted + current - (sign * difference * slope - numerator))

    alpha, beta, gamma = symbols("alpha beta gamma")
    x, y = v
    numerator = alpha + beta * (x*x - y*y) + 2 * gamma * x * y
    zero("D.3, numerator value at denominator zero", numerator.subs(u, 1) - alpha + beta)
    zero("D.3, first-harmonic quotient", numerator.subs(alpha, beta)
         - 2 * x * (beta * x + gamma * y))
    print("D.2-D.3 PASS: arbitrary projected equations, elimination for both signs and exact division")


def laurent_non_degeneracy():
    # Derive the b exponent bound and its coefficient for an arbitrary
    # scalar coordinate of X, Y, Z. No frame coordinates are specialized.
    b_symbol, q_symbol = symbols("b q", nonzero=True)
    x_coord, y_coord, z_coord = symbols("x_coord y_coord z_coord")
    q_cosine = (q_symbol**2 + 1) / 2
    q_sine = (q_symbol**2 - 1) / (2 * I)
    bx_generic = ((x_coord - I * z_coord) * b_symbol**2 + x_coord + I * z_coord) / 2
    cleared = (bx_generic * q_cosine + b_symbol * y_coord * q_sine).expand()
    require(cleared.as_poly(b_symbol).degree() == 2, "E.2, generic scalar b degree")
    zero("E.2, generic leading coefficient", cleared.coeff(b_symbol, 2)
         - (x_coord - I * z_coord) * (q_symbol**2 + 1) / 4)

    field, b, q = ring("b,q", QQ_I)
    imaginary = QQ_I.convert(I)
    half = QQ_I.convert(Rational(1, 2))
    x, y, z = [Matrix(vector) / 3 for vector in ((2, -2, -1), (-2, -1, -2), (1, 2, -2))]
    basis = Matrix.hstack(x, y, z)
    zero("E.2, exact test frame", basis.T * basis - eye(3), z.cross(x) - y)
    cosine = (q**2 + 1) * half  # q cos(t)
    sine = (q**2 - 1) * half / imaginary  # q sin(t)
    coordinates = []
    for index in range(3):
        # Start with b X(b) and multiply by q cos(t); lift q sin(t) by b.
        bx = (b*b * QQ_I.convert(x[index] - I * z[index])
              + QQ_I.convert(x[index] + I * z[index])) * half
        coordinates.append(bx * cosine + b * QQ_I.convert(y[index]) * sine)

    cases = 0
    for degree in (3, 5, 7, 9, 11):
        cache = [[coordinate**power for power in range(degree + 1)]
                 for coordinate in coordinates]
        for a_1 in range(degree + 1):
            for a_2 in range(degree - a_1 + 1):
                powers = (a_1, a_2, degree - a_1 - a_2)
                polynomial = field.one
                leading_value = QQ_I.one
                for axis, power in enumerate(powers):
                    polynomial *= cache[axis][power]
                    leading_value *= QQ_I.convert(x[axis] - I * z[axis])**power
                for mode in (-3, 3):
                    expected = (leading_value * comb(degree, (degree - mode) // 2)
                                * (half * half)**degree)
                    require(polynomial.get((2 * degree, degree + mode), QQ_I.zero)
                            == expected, f"E.2, powers={powers}, mode={mode}")
                    cases += 1

    # For arbitrary degree, the coefficient at b**(2*degree) must use
    # the b**2 term of each factor. Extracting q**(degree+mode) from
    # (q**2+1)**degree gives the binomial factor for every odd degree.
    print(f"E.2 PASS: generic leading factor and {cases} Gaussian-rational monomial/mode pairs")


def rebasing_and_stability():
    f, g, b_plus, b_minus = symbols("f g b_plus b_minus")
    rebased_f = f + (b_plus - b_minus) / 2
    rebased_g = g - (b_plus + b_minus) / 2
    zero("Theorem 1, spatial rebasing", rebased_g - rebased_f - (g - f - b_plus),
         rebased_g + rebased_f - (g + f - b_minus))
    print("Theorem 1 PASS: both spatial rebasing identities")
    p_re, p_im, q_re, q_im = symbols("p_re p_im q_re q_im", real=True)
    p = Matrix([p_re, p_im])
    q = Matrix([q_re, q_im])
    zero("E.3, polarization", (p + q).dot(p - q) - p.dot(p) + q.dot(q))
    a, b = symbols("a b", nonnegative=True)
    zero("E, squared-magnitude estimate factorization", a*a - b*b - (a-b)*(a+b))
    zero("E, spatial sum and difference", ((p + q) + (p - q)) / 2 - p,
         ((p + q) - (p - q)) / 2 - q)
    print("E.3 PASS: polarization, squared-magnitude factorization and recovery from sum/difference")


if __name__ == "__main__":
    circle_moments()
    frame_generators = frame_differentiation()
    null_geometry()
    phase_equations(frame_generators)
    product_condition()
    laurent_non_degeneracy()
    rebasing_and_stability()
    print("ALL CHECKS PASSED")

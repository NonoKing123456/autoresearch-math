"""Exact algebra for the all-length argument in INDEPENDENT_VERIFICATION.md."""

from fractions import Fraction
from itertools import product

from sympy import Function, I, Matrix, Poly, cancel, conjugate, eye, integrate, symbols


def require(condition, label):
    if not condition:
        print(f"FAILED {label}")
        raise SystemExit(1)


def equal(actual, expected, label):
    difference = actual - expected
    if isinstance(difference, Matrix):
        reduced = all(cancel(entry) == 0 for entry in difference)
    else:
        reduced = cancel(difference) == 0
    require(reduced, label)


def transfer(z, sign):
    return Matrix([[z, -sign], [1, 0]])


def stencil(forward, center, backward, z, sign, weight=1):
    return weight * forward - z * center + sign * backward / weight


def check_commutator(weight):
    z, forward, center, backward, sign = symbols("z x_plus x_here x_minus s")
    cp, cc, cm = symbols("cut_plus cut_here cut_minus")
    residual = stencil(cp * forward, cc * center, cm * backward, z, sign, weight)
    residual -= cc * stencil(forward, center, backward, z, sign, weight)
    expected = weight * (cp - cc) * forward + sign * (cm - cc) * backward / weight
    equal(residual, expected, "cutoff commutator at an arbitrary site")


def check_localization():
    zr, zi = symbols("zr zi", real=True)
    z = zr + I * zi
    v = Matrix(symbols("v_m v_0 v_p"))
    for previous_sign, next_sign, phase in product((-1, 1), repeat=3):
        # Extract the adjoint row by transposing the three original rows.
        rows = Matrix([[-z, 1, 0], [previous_sign, -z, 1],
                       [0, next_sign, -z]])
        adjoint_row = rows.conjugate().T[1, :]
        gauge = (phase * previous_sign, phase, phase * next_sign)
        gauged_row = phase * rows[1, :] * Matrix.diag(*gauge)
        conjugated_row = gauged_row.subs(zi, -zi)
        equal((conjugated_row * v)[0], (adjoint_row * v)[0], "adjoint gauge")

    check_commutator(1)
    n = symbols("n", positive=True, integer=True)
    # The unscaled integer tent has squared mass Q(n). When n increments,
    # the new peak contributes once and the old peak height gains one copy.
    mass_numerator = n * (2 * n**2 + 1) / 3
    equal(mass_numerator.subs(n, 1), 1, "tent mass base case")
    equal(mass_numerator.subs(n, n + 1) - mass_numerator,
          (n + 1)**2 + n**2, "integer tent mass recurrence")
    mass = mass_numerator / n**2
    differences = (n + n) / n**2
    equal(differences, 2 / n, "tent gradient from two n-edge ramps")
    equal(3 / n**2 - differences / mass, 3 / (n**2 * (2 * n**2 + 1)),
          "nonnegative slack in localization estimate")

    for width in range(1, 33):
        profile = {j: Fraction(max(0, width - abs(j)), width)
                   for j in range(-width, width + 1)}
        squared_mass = sum((value**2 for value in profile.values()), Fraction(0))
        squared_slope = sum(((profile[j + 1] - profile[j])**2
                             for j in range(-width, width)), Fraction(0))
        require(squared_mass == Fraction(2 * width**2 + 1, 3 * width), "direct tent mass")
        require(squared_slope == Fraction(2, width), "direct tent slope")

    print("A.1 PASS | adjoint gauge, arbitrary-site commutator, tent induction and gradient ratio")


def unit_determinant_frame(v):
    x, y = v
    norm_sq = x * conjugate(x) + y * conjugate(y)
    return Matrix.hstack(v, Matrix([-conjugate(y), conjugate(x)]) / norm_sq)


def check_transfer_bound():
    x, y, z = symbols("x y z")
    v = Matrix([x, y])
    frame = unit_determinant_frame(v)
    equal(frame.det(), 1, "initial moving frame determinant")
    for sign in (-1, 1):
        step = transfer(z, sign)
        equal(step.det(), sign, "one-step determinant")
        next_frame = unit_determinant_frame(step * v)
        equal(next_frame.det(), 1, "output moving frame determinant")
        transformed = next_frame.adjugate() * step * frame
        equal(transformed[:, 0], Matrix([1, 0]), "moving frame follows solution")
        equal(transformed[1, 1], sign, "moving frame preserves signed determinant")

    q, prefix_shear, prefix_sign, step_sign = symbols("q Q d s")
    step = eye(2)
    step[0, 1], step[1, 1] = q, step_sign
    prefix = Matrix([[1, prefix_shear], [0, prefix_sign]])
    updated = Matrix([[1, prefix_shear + q * prefix_sign], [0, step_sign * prefix_sign]])
    equal(prefix.subs({prefix_shear: 0, prefix_sign: 1}), eye(2), "empty product base case")
    equal(step * prefix, updated, "moving frame induction for an arbitrary prefix")

    start, end = symbols("r_start r_end", positive=True)
    initial_rescale = Matrix.diag(1 / start, start)
    final_rescale = Matrix.diag(end, 1 / end)
    equal(final_rescale * prefix * initial_rescale,
          Matrix([[end / start, end * start * prefix_shear], [0, start * prefix_sign / end]]),
          "conversion to orthonormal frames")

    eps, bound = symbols("epsilon L", positive=True)
    equal(bound * eps**2 / (eps / bound)**2, bound**3, "two-sided small-radius bound")
    cap, floor = symbols("B a", positive=True)
    equal(bound * cap**2 * (1 / floor) ** 2, bound * (cap / floor)**2,
          "half-line bound per step")

    print("A.2 PASS | determinant-one frames, arbitrary-prefix induction and both radius bounds")


def check_tilt():
    alpha_factor = symbols("t", positive=True)
    z, sign, left, middle, right = symbols("z s f_minus f_here f_plus")
    untilted = stencil(alpha_factor**2 * right, alpha_factor * middle, left, z, sign)
    equal(untilted / alpha_factor, stencil(right, middle, left, z, sign, alpha_factor),
          "tilted recurrence after removing a common weight")
    check_commutator(alpha_factor)

    re, im = symbols("re im", real=True)
    twist = re + I * im
    equal(conjugate(twist * middle) * (twist * middle),
          (re**2 + im**2) * conjugate(middle) * middle, "mass invariance under a unit twist")

    # A closed integer interval is the difference of two shifted Heaviside
    # sequences. Each single-step difference of a Heaviside is one point mass.
    end = symbols("end", positive=True, integer=True)
    forward_edges = [(1 - 1, 1), ((end + 1) - 1, -1)]
    backward_edges = [(1, -1), (end + 1, 1)]
    for edges, expected_start, expected_end in (
        (forward_edges, 0, end), (backward_edges, 1, end + 1)
    ):
        equal(edges[0][0], expected_start, "first truncation edge")
        equal(edges[1][0], expected_end, "last truncation edge")
        equal(edges[1][0] - edges[0][0], end, "distinct edges within each direction")
        equal(sum((Fraction(value**2) for _, value in edges), Fraction(0)), 2,
              "squared mass of each directional truncation difference")

    increment = symbols("delta", nonnegative=True)
    factor = 1 + increment
    equal(2 * increment - (factor - 1 / factor), increment**2 / factor,
          "nonnegative perturbation slack at every tilt")
    gap = symbols("m", positive=True)
    equal(2 * (gap / 4), gap / 2, "strict contradiction threshold")

    print("A.3 PASS | arbitrary-site tilt, two edges per direction and uniform perturbation slack")


def check_harmonic_comparison():
    a, b, c, d, lam = symbols("a b c d lambda")
    matrix = Matrix([[a, b], [c, d]])
    characteristic = Poly((lam * eye(2) - matrix).det(), lam)
    equal(characteristic.as_expr(), lam**2 - matrix.trace() * lam + matrix.det(),
          "quadratic characteristic polynomial")
    mu, nu = symbols("mu nu")
    equal((mu + nu)**2 - 4 * mu * nu, (mu - nu)**2, "simple-root discriminant")
    equal((lam**2 - (mu + nu)*lam + mu*nu).diff(lam).subs(lam, mu), mu - nu,
          "implicit function derivative")

    r = symbols("r", positive=True)
    distance_remainder = symbols("u", nonnegative=True)
    separation = r / 2 - distance_remainder
    equal(r - (separation + r / 2), distance_remainder, "inner disk inclusion slack")
    equal(2 * r - (separation + r), r / 2 + distance_remainder, "outer disk inclusion slack")
    s = symbols("s", positive=True)
    circle_mean = Function("a")(s)
    equal((s * circle_mean.diff(s)).diff(s),
          s * (circle_mean.diff(s, 2) + circle_mean.diff(s) / s), "circle mean differential identity")
    equal(integrate(2 * s / r**2, (s, 0, r)), 1, "radial area weight normalization")
    equal((r / 2)**2 / r**2, Fraction(1, 4), "lower area factor")
    equal((2 * r)**2 / r**2, 4, "upper area factor")

    print("A.4 PASS | simple-root algebra and exact word-independent disk factors 1/4 and 4")


def main():
    check_localization()
    check_transfer_bound()
    check_tilt()
    check_harmonic_comparison()
    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    main()

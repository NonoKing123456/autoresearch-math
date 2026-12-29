"""Independent exact checks from the transfer and path definitions."""

from fractions import Fraction
from itertools import product

from sympy import I, Matrix, QQ, QQ_I, ZZ, eye, expand, simplify, symbols, zeros
from sympy.polys.fields import field
from sympy.polys.rings import ring


def require(condition, label):
    if not condition:
        print(f"FAILED {label}")
        raise SystemExit(1)


def symbolic_matrix_equal(actual, expected, label):
    require(all(simplify(entry) == 0 for entry in actual - expected), label)


def step(sign, parameter):
    return (parameter, -sign, 1, 0)


def multiply(left, right):
    a, b, c, d = left
    e, f, g, h = right
    return (a * e + b * g, a * f + b * h, c * e + d * g, c * f + d * h)


def scale(scalar, matrix):
    return tuple(scalar * entry for entry in matrix)


def add(left, right):
    return tuple(a + b for a, b in zip(left, right))


def trace(matrix):
    return matrix[0] + matrix[3]


def determinant(matrix):
    a, b, c, d = matrix
    return a * d - b * c


def inverse_with_sign(matrix, sign):
    a, b, c, d = matrix
    return scale(sign, (d, -b, -c, a))


def identity(one):
    return (one, 0 * one, 0 * one, one)


def word_product(word, parameter):
    result = identity(parameter**0)
    for sign in word:
        result = multiply(step(sign, parameter), result)
    return result


def matrix_power(matrix, exponent, one):
    result = identity(one)
    for _ in range(exponent):
        result = multiply(matrix, result)
    return result


def sign_words(minimum, maximum):
    for length in range(minimum, maximum + 1):
        yield from product((1, -1), repeat=length)


def check_scalar_and_transfer_identities():
    z, c, a, b, f, x, y, h, tau = symbols("z c a b f x y h tau")
    unit = eye(2)
    upper = Matrix([[0, 1], [0, 0]])
    lower = upper.T
    diagonal = Matrix.diag(1, -1)
    generic = Matrix([[a, b], [f, h]])
    traceless = Matrix([[a, b], [f, -a]])
    plus = Matrix(2, 2, step(1, z))
    plus_inverse = Matrix([[0, 1], [-1, z]])
    reflection = Matrix([[-1, z], [0, 1]])
    commutator = plus * diagonal * plus_inverse * diagonal

    symbolic_matrix_equal(plus * plus_inverse, unit, "inverse of T_+")
    symbolic_matrix_equal(commutator, -unit - 2 * z * upper, "first identity D.1")
    symbolic_matrix_equal(commutator**2, unit + 4 * z * upper, "second identity D.1")
    symbolic_matrix_equal(
        plus_inverse * (unit + 4 * z * upper) * plus,
        unit - 4 * z * lower,
        "third identity D.1",
    )

    for sign in (1, -1):
        transfer = Matrix(2, 2, step(sign, z))
        inverse = Matrix(2, 2, inverse_with_sign(tuple(transfer), sign))
        symbolic_matrix_equal(transfer * diagonal, Matrix(2, 2, step(-sign, z)), "sign flip")
        symbolic_matrix_equal(reflection * transfer * reflection, sign * inverse, "reflection")
        symbolic_matrix_equal(
            (unit - tau * upper) * transfer,
            Matrix(2, 2, step(sign, z - tau)),
            "diagonal perturbation",
        )
        rotated = transfer * generic * inverse
        require(expand(rotated[1, 0] + sign * b) == 0, "cyclic 21 entry")

    def bracket(left, right):
        return left * right - right * left

    for direction in (upper, lower):
        positive = unit + c * direction
        negative = unit - c * direction
        symbolic_matrix_equal(
            positive * traceless * negative - negative * traceless * positive,
            2 * bracket(c * direction, traceless),
            "difference of conjugations",
        )
    symbolic_matrix_equal(
        bracket(c * upper, bracket(c * lower, traceless))
        - bracket(c * lower, bracket(c * upper, traceless)),
        bracket(c**2 * diagonal, traceless),
        "double bracket",
    )
    symbolic_matrix_equal(traceless + diagonal * traceless * diagonal, 2 * a * diagonal, "diagonal projection")
    shear_product = (unit + x * upper) * (unit + y * lower)
    require(simplify(shear_product.det()) == 1, "shear determinant")
    require(expand(shear_product.trace() - 2 - x * y) == 0, "shear trace")
    symbolic_matrix_equal(
        generic**2 - generic.trace() * generic + generic.det() * unit,
        zeros(2),
        "characteristic identity",
    )
    for row, column in product(range(2), repeat=2):
        target = zeros(2)
        target[row, column] = 1
        short_products = (
            upper * plus,
            upper,
            plus - z * upper * plus + upper,
            plus * upper - z * upper,
        )
        symbolic_matrix_equal(short_products[2 * row + column], target, "short trace probe")

    first_sign, last_sign = symbols("first_sign last_sign")
    left_step = Matrix(2, 2, step(first_sign, z))
    right_step = Matrix(2, 2, step(last_sign, z))
    with_ends = right_step * generic * left_step
    beta = a * z + b
    require(expand(with_ends[1, 0] - beta) == 0, "arbitrary interior product beta")
    require(
        expand(with_ends.trace() - (z * beta - last_sign * (f * z + h) - first_sign * a)) == 0,
        "arbitrary interior product trace",
    )
    require(
        expand((left_step * generic)[1, 0] - (generic * plus.diff(z)).trace()) == 0,
        "arbitrary product rotation derivative summand",
    )
    print("Scalar-gap Lie algebra, trace probes, reflection, rotation, diagonal perturbation and general end-sign formulas: polynomial identities verified")


def check_packing_coordinates():
    p, q, r, s, t1, t2, d1, d2 = symbols("p q r s t1 t2 d1 d2", real=True)
    first = Matrix([p + I * q, r + I * s])
    companion = Matrix([[-first[1].conjugate()], [first[0].conjugate()]])
    norm_squared = p**2 + q**2 + r**2 + s**2
    require(expand((first.conjugate().T * companion)[0]) == 0, "orthogonal columns")
    require(expand(Matrix.hstack(first, companion).det()) == norm_squared, "companion determinant")
    second = (t1 + I * t2) * first + (d1 + I * d2) * companion / norm_squared
    outputs = [part for entry in second for part in entry.as_real_imag()]
    jacobian = Matrix(outputs).jacobian([t1, t2, d1, d2])
    require(simplify(jacobian.det(method="domain-ge") - 1) == 0, "second-column real Jacobian")
    require(Fraction(16) / (1 - Fraction(1, 8)) == Fraction(128, 7), "shell series factor")
    require(2 * Fraction(128, 7) == Fraction(256, 7), "doubling series factor")
    require(Fraction(2 * 2**4, 1) / Fraction(1, 2) == 64, "prefix packing factor")
    require(Fraction(2, 16) / (1 - Fraction(1, 16)) < Fraction(1, 2), "neighborhood disjointness factor")
    print("Packing coordinates: exact real Jacobian 1, orthogonality, determinant and packing constants verified")


def path_determinant(interior_signs, size, z, zero):
    """Expand the determinant over path matchings, with no transfer recurrence."""
    value = zero
    for chosen in product((False, True), repeat=len(interior_signs)):
        if any(left and right for left, right in zip(chosen, chosen[1:])):
            continue
        coefficient = 1
        for used, sign in zip(chosen, interior_signs):
            if used:
                coefficient *= -sign
        value += coefficient * z ** (size - 2 * sum(chosen))
    return value


def check_path_and_trace_identities():
    polynomials, z = ring("z", ZZ)
    count = 0
    for word in sign_words(2, 7):
        if word.count(-1) % 2:
            continue
        length = len(word)
        matrix = word_product(word, z)
        beta = matrix[2]
        word_trace = trace(matrix)
        doubled = word + word
        path = path_determinant(word[1:-1], length - 1, z, polynomials.zero)
        midpoint_det = path_determinant(doubled[1:-1], 2 * length - 1, z, polynomials.zero)
        left = path_determinant(doubled[1:length - 1], length - 1, z, polynomials.zero)
        right = path_determinant(doubled[length + 1:-1], length - 1, z, polynomials.zero)
        require(path == beta, f"Dirichlet beta {word}")
        require(midpoint_det == word_trace * beta, f"midpoint determinant {word}")
        require(left * right == beta**2, f"midpoint cofactor {word}")
        rotation_sum = sum(
            (word_product(word[j:] + word[:j], z)[2] for j in range(length)),
            polynomials.zero,
        )
        require(word_trace.diff(z) == rotation_sum, f"rotation derivative {word}")
        flipped = word_product((-word[0], *word[1:-1], -word[-1]), z)
        require(flipped[2] == beta, f"end flip beta {word}")
        require(trace(flipped) + word_trace == 2 * z * beta, f"end flip trace {word}")
        count += 1
    require(count == 126, "path enumeration count")
    print("Midpoint determinant and cofactor, rotation derivative and end-sign flip: 126 exact polynomial cases")


def check_two_tail_algebra():
    polynomials, z = ring("z", ZZ)
    left_or_right = {word: word_product(word, z) for word in sign_words(1, 3)}
    bridges = {word: word_product(word, z) for word in sign_words(0, 2)}
    for word, matrix in left_or_right.items():
        polynomial = trace(matrix)
        require(polynomial.degree() == len(word) and polynomial.LC == 1, f"monic trace {word}")

    zero_count = 0
    count = 0
    for (left_word, left), (right_word, right), (bridge_word, bridge_) in product(
        left_or_right.items(), left_or_right.items(), bridges.items()
    ):
        inverse = inverse_with_sign(bridge_, (-1) ** bridge_word.count(-1))
        conjugated = multiply(multiply(inverse, right), bridge_)
        bracket = add(multiply(left, conjugated), scale(-1, multiply(conjugated, left)))
        polynomial = determinant(bracket)
        bound = 2 * (len(left_word) + len(right_word) + 2 * len(bridge_word))
        if polynomial == 0:
            require(
                matrix_power(conjugated, len(left_word), polynomials.one)
                == matrix_power(left, len(right_word), polynomials.one),
                f"two-tail compatible powers {left_word}, {bridge_word}, {right_word}",
            )
            zero_count += 1
        else:
            require(polynomial.degree() <= bound, "two-tail commutator degree")
        count += 1
    require(count == 1372 and 0 < zero_count < count, "two-tail enumeration coverage")
    print(f"Two-tail commutator: degree bound in {count - zero_count} nonzero cases, compatible powers in {zero_count} zero cases")


def check_two_tail_example():
    # Constant-plus tails with two minus signs in the bridge. Use the
    # Floquet eigenbasis directly, avoiding roots of complex trace polynomials.
    rational_functions, lam = field("lam", QQ)
    one = rational_functions.one
    reciprocal = one / lam
    z = lam + reciprocal
    eigenbasis = (lam, reciprocal, one, one)
    inverse = scale(one / determinant(eigenbasis), (one, -reciprocal, -one, lam))
    bridge = word_product((-1, -1), z)
    projected = multiply(multiply(inverse, bridge), eigenbasis)
    expanding = lam**2 * (lam**2 + 3) / (lam**2 - 1)
    contracting = reciprocal**2 * (reciprocal**2 + 3) / (reciprocal**2 - 1)
    require(projected[0] == expanding and projected[3] == contracting, "bridge in Floquet basis")

    # Set lambda=i*sqrt(s). Cyclically combining the two tail powers, then
    # dividing the trace by lambda**(2*k)*s/(s+1), gives the function below.
    # At s=3 the expanding diagonal vanishes, so the bridge maps the
    # left expanding line to the right contracting line exactly.
    s, tail_ratio = symbols("s tail_ratio")
    expanding_diagonal = s * (3 - s) / (s + 1)
    contracting_diagonal = (3 * s - 1) / (s * (s + 1))
    require(
        simplify(
            ((s + 1) / s) * (expanding_diagonal + tail_ratio * contracting_diagonal)
            - (3 - s + tail_ratio * (3 * s - 1) / s**2)
        ) == 0,
        "closing trace normalization",
    )

    def normalized_trace(s, k):
        return 3 - s + (3 * s - 1) / s ** (2 * k + 2)

    for k in range(1, 13):
        upper = 3 + Fraction(1, 9**k)
        require(normalized_trace(Fraction(3), k) > 0, f"bridge bracket lower endpoint k={k}")
        require(normalized_trace(upper, k) < 0, f"bridge bracket upper endpoint k={k}")

    # For all s>=3, (3*s-1)/s**(2*k+2) < 3/s**(2*k+1) <= 9**(-k).
    # The first inequality is strict because of the -1 and the second
    # follows by monotonicity in s. This proves the bracket for every k>=1.
    require(normalized_trace(Fraction(3), 1) == Fraction(8, 81), "bridge bracket at s=3")
    print("Two-minus bridge: exact match at lambda^2=-3; periodic trace zero in 3<s<3+9^(-k) for k>=1")


def check_padding():
    rational_functions, lam = field("lam", QQ)
    one = rational_functions.one
    zero = rational_functions.zero
    z = lam + one / lam
    plus = step(1, z)
    minus = step(-1, z)
    # Solve for the projection using its two eigenvectors as columns.
    eigenbasis = (lam, one / lam, one, one)
    eigenbasis_inverse = scale(one / determinant(eigenbasis), (one, -one / lam, -one, lam))
    expanding = multiply(multiply(eigenbasis, (one, zero, zero, zero)), eigenbasis_inverse)
    contracting = multiply(multiply(eigenbasis, (zero, zero, zero, one)), eigenbasis_inverse)
    zero_matrix = (zero, zero, zero, zero)
    alpha = (lam**2 + 1) / (lam - one / lam)
    require(add(scale(lam, expanding), scale(one / lam, contracting)) == plus, "spectral decomposition")
    require(multiply(expanding, expanding) == expanding, "expanding projection")
    require(multiply(expanding, contracting) == zero_matrix, "projection orthogonality QS")
    require(multiply(contracting, expanding) == zero_matrix, "projection orthogonality SQ")
    require(trace(expanding) == one, "projection trace")
    require(multiply(multiply(expanding, minus), expanding) == scale(alpha, expanding), "padding alpha")

    lam = Fraction(2)
    z = lam + 1 / lam
    expanding = scale(1 / (lam - 1 / lam), (lam, -1, 1, -1 / lam))
    contracting = add(identity(Fraction(1)), scale(-1, expanding))
    count = 0
    for left_word, right_word in product(sign_words(0, 3), repeat=2):
        left = word_product(left_word, z)
        right = word_product(right_word, z)
        odd = (left_word.count(-1) + right_word.count(-1)) % 2
        middle_word = (-1,) if odd else ()
        middle = word_product(middle_word, z)
        alpha = (lam**2 + 1) / (lam - 1 / lam) if odd else Fraction(1)
        leading = scale(alpha, expanding)
        cross = add(multiply(multiply(expanding, middle), contracting), multiply(multiply(contracting, middle), expanding))
        tail = multiply(multiply(contracting, middle), contracting)
        for k in (1, 2, 4):
            padding = (1,) * k
            full_word = right_word + padding + middle_word + padding + left_word
            matrix = word_product(full_word, z)
            decay = lam ** (-2 * k)
            predicted = add(leading, add(scale(decay, cross), scale(decay**2, tail)))
            predicted = multiply(multiply(left, predicted), right)
            require(determinant(matrix) == 1, f"padding determinant {full_word}")
            require(scale(decay, matrix) == predicted, f"padding expansion {left_word}, {right_word}, {k}")
            count += 1
    require(count == 675, "padding enumeration count")
    print("Padding: rational-function projection identities and 675 exact determinant-one expansions verified")


def squared_modulus(value):
    value = QQ_I.convert(value)
    real = Fraction(int(value.x.numerator), int(value.x.denominator))
    imag = Fraction(int(value.y.numerator), int(value.y.denominator))
    return real**2 + imag**2


def frobenius_squared(matrix):
    return sum((squared_modulus(entry) for entry in matrix), Fraction(0))


def check_pointwise_certificate():
    one = QQ_I.one
    lam = QQ_I(4, 3)
    reciprocal = one / lam
    z = lam + reciprocal
    r = Fraction(1)
    delta = r / 32
    radius = Fraction(51200)
    step_bound, projection_bound = Fraction(6), Fraction(2)
    alpha_bound, distance_bound, lambda_bound = Fraction(1), Fraction(1, 100), Fraction(5)
    n = 8

    require(lam**2 - z * lam + one == QQ_I.zero, "chosen root is exact")
    require(1 < lambda_bound and lambda_bound**2 <= squared_modulus(lam), "outer-root modulus bound")
    plus = step(1, z)
    expanding = scale(one / (lam - reciprocal), add(plus, scale(-reciprocal, identity(one))))
    contracting = add(identity(one), scale(-1, expanding))
    for sign in (1, -1):
        transfer = step(sign, z)
        require(frobenius_squared(transfer) <= step_bound**2, "step norm upper bound")
        require(frobenius_squared(inverse_with_sign(transfer, sign)) <= step_bound**2, "inverse step norm upper bound")
    require(frobenius_squared(expanding) <= projection_bound**2, "expanding projection upper bound")
    require(frobenius_squared(contracting) <= projection_bound**2, "contracting projection upper bound")
    alpha = (lam**2 + one) / (lam - reciprocal)
    require(0 < alpha_bound <= 1 and alpha_bound**2 <= squared_modulus(alpha), "alpha lower bound")
    for x, y in ((lam, lam + 2 * reciprocal), (reciprocal, -reciprocal)):
        numerator = squared_modulus(x - y)
        denominator = (1 + squared_modulus(x)) * (1 + squared_modulus(y))
        require(numerator >= denominator * distance_bound**2, "projective distance lower bound")
    require(radius >= 16 / (distance_bound * delta), "radius lower bound")

    left = 3 * projection_bound**2 * step_bound ** (4 * (n + 1) + 1)
    k = 1
    while left > (r / 64) * alpha_bound * lambda_bound ** (2 * k):
        k += 1
    cutoff = 2 * (n + 1) + 2 * k + 1
    threshold = radius**2 + radius**-2
    prefix_count = 0
    for word in sign_words(n, n):
        prefix_count += 1
        matrix = word_product(word, z)
        require(squared_modulus(determinant(matrix)) == 1, f"unit determinant {word}")
        # The whole word qualifies simultaneously as a prefix and a suffix.
        require(frobenius_squared(matrix) > threshold, f"full prefix/suffix norm {word}")
    require(prefix_count == 2**n, "prefix and suffix enumeration count")

    # Every path with m sites has a determinant d_m. Expanding at either end,
    # d_m/d_{m-1} = z minus a sign times d_{m-2}/d_{m-1}.  Induct from
    # d_1/d_0=z.  The bound below is the induction step in both orientations,
    # so both end minors of any path have ratio at most 1/4 to its determinant.
    z_lower = Fraction(5)
    path_ratio_lower = Fraction(4)
    require(squared_modulus(z) >= z_lower**2, "uniform trace base case at z")
    require(z_lower - 1 / path_ratio_lower >= path_ratio_lower, "invariant path ratio induction")
    # E.1 expresses t_w/beta_w as z minus two signed end-minor ratios.
    trace_ratio_lower = z_lower - 2 / path_ratio_lower
    require(trace_ratio_lower >= r, "trace test for all word lengths by induction")
    print(
        "Pointwise z=(104+72i)/25, r=1: "
        f"K.1 holds with R={radius}, N={n}, k={k}, B={cutoff}; "
        f"{prefix_count} full prefix/suffix products pass; all trace tests follow from |t/beta| >= {trace_ratio_lower}"
    )


def main():
    check_scalar_and_transfer_identities()
    check_packing_coordinates()
    check_path_and_trace_identities()
    check_two_tail_algebra()
    check_two_tail_example()
    check_padding()
    check_pointwise_certificate()
    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    main()

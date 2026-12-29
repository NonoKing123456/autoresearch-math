"""Exact Gate 2 Track A checks from the definitions in the proof note."""

from fractions import Fraction
from itertools import product

from sympy import I, Matrix, QQ_I, ZZ, cancel, eye, symbols, zeros
from sympy.polys.rings import ring


SIGNS = (-1, 1)
IDENTITY = (1, 0, 0, 1)


def require(condition, label):
    if not condition:
        print(f"FAIL: {label}", flush=True)
        raise SystemExit(1)


def symbolic_equal(actual, expected, label):
    difference = actual - expected
    entries = list(difference) if isinstance(difference, Matrix) else [difference]
    require(all(cancel(entry) == 0 for entry in entries), label)


def words(first_length, last_length):
    for length in range(first_length, last_length + 1):
        yield from product(SIGNS, repeat=length)


def step(sign, z):
    return z, -sign, 1, 0


def multiply(left, right):
    a, b, c, d = left
    e, f, g, h = right
    return a * e + b * g, a * f + b * h, c * e + d * g, c * f + d * h


def determinant(matrix):
    a, b, c, d = matrix
    return a * d - b * c


def subtract(left, right):
    return tuple(a - b for a, b in zip(left, right))


def trace(matrix):
    return matrix[0] + matrix[3]


def is_unit_determinant(det):
    unit = QQ_I.one if QQ_I.of_type(det) else 1
    return det == unit or det == -unit


def inverse_unit_determinant(matrix):
    det = determinant(matrix)
    require(is_unit_determinant(det), "inverse expects determinant +1 or -1")
    a, b, c, d = matrix
    return det * d, -det * b, -det * c, det * a


def monodromy(word, z):
    out = IDENTITY
    for sign in word:
        out = multiply(step(sign, z), out)
    return out


def matrix_power(matrix, exponent):
    out = IDENTITY
    for _ in range(exponent):
        out = multiply(matrix, out)
    return out


def sign_slices(word):
    for cut in range(len(word)):
        yield word[cut:] + word[:cut]


def path_determinant(site_count, bonds, z):
    """Expand the determinant over disjoint adjacent transpositions."""
    require(len(bonds) == max(0, site_count - 1), "path bond count")
    coefficients = [0] * (site_count + 1)

    def visit(first_free_site, degree, weight):
        if first_free_site >= site_count:
            coefficients[degree] += weight
            return
        visit(first_free_site + 1, degree + 1, weight)
        if first_free_site + 1 < site_count:
            visit(first_free_site + 2, degree, -weight * bonds[first_free_site])

    visit(0, 0, 1)
    return sum((coefficient * z**degree for degree, coefficient in enumerate(coefficients)), 0)


def check_local_algebra():
    z, a, b, c, d, h, x, y, tau = symbols("z a b c d h x y tau")
    identity = eye(2)
    upper = Matrix([[0, 1], [0, 0]])
    lower = upper.T
    diagonal = Matrix.diag(1, -1)
    transfer = {sign: Matrix(2, 2, step(sign, z)) for sign in SIGNS}
    T = transfer[1]
    M = Matrix([[a, b], [c, d]])
    X = Matrix([[a, b], [c, -a]])
    reflection = Matrix([[-1, z], [0, 1]])

    def bracket(left, right):
        return left * right - right * left

    symbolic_equal(T * T.inv(), identity, "inverse")
    symbolic_equal(T.inv(), Matrix([[0, 1], [-1, z]]), "explicit plus inverse")
    symbolic_equal(reflection**2, identity, "reflection squares to identity")
    for sign, A in transfer.items():
        symbolic_equal(A * diagonal, transfer[-sign], f"sign flip {sign}")
        symbolic_equal(reflection * A * reflection, sign * A.inv(), f"reflection {sign}")
        symbolic_equal((identity - tau * upper) * A, A.subs(z, z - tau), "diagonal twist")
        rotated = A * M * A.inv()
        symbolic_equal(rotated[1, 0], -sign * b, f"first rotation {sign}")
        symbolic_equal(rotated[0, 1], z * (a - d) - sign * c + sign * z**2 * b,
                       f"rotated upper entry {sign}")
        for next_sign, B in transfer.items():
            after_two = B * rotated * B.inv()
            recovered = sign * c + z**2 * rotated[1, 0] - next_sign * after_two[1, 0]
            symbolic_equal(recovered, z * (a - d), f"three-cut reconstruction {sign, next_sign}")

    symbolic_equal(M**2 - M.trace() * M + M.det() * identity, zeros(2), "Cayley-Hamilton")
    symbolic_equal(((identity - tau * upper) * M).trace(), M.trace() - tau * M[1, 0],
                   "twisted trace")
    symbolic_equal(((identity - tau * upper) * M).det(), M.det(), "twisted determinant")
    upper_from_steps = (transfer[-1] - T) / 2
    symbolic_equal(upper_from_steps, upper, "upper trace probe")
    symbolic_equal(upper_from_steps * T, Matrix.diag(1, 0), "first diagonal trace probe")
    symbolic_equal(T * upper_from_steps - z * upper_from_steps, Matrix.diag(0, 1),
                   "second diagonal trace probe")
    symbolic_equal(T - z * upper_from_steps * T + upper_from_steps, lower, "lower trace probe")

    commutator = T * diagonal * T.inv() * diagonal
    symbolic_equal(commutator, -(identity + 2 * z * upper), "first (D.1) identity")
    symbolic_equal(commutator**2, identity + 4 * z * upper, "second (D.1) identity")
    symbolic_equal(T.inv() * commutator**2 * T, identity - 4 * z * lower, "third (D.1) identity")
    for unit in (upper, lower):
        difference = (identity + h * unit) * X * (identity - h * unit)
        difference -= (identity - h * unit) * X * (identity + h * unit)
        symbolic_equal(difference, 2 * bracket(h * unit, X), "conjugation difference")
    symbolic_equal(bracket(h * upper, bracket(h * lower, X))
                   - bracket(h * lower, bracket(h * upper, X)), bracket(h**2 * diagonal, X),
                   "iterated brackets")
    symbolic_equal(bracket(h * upper, X.subs(a, 0)), h * c * diagonal, "upper bracket")
    symbolic_equal(bracket(h * lower, X.subs(a, 0)), -h * b * diagonal, "lower bracket")
    symbolic_equal(X + diagonal * X * diagonal, 2 * a * diagonal, "diagonal extraction")
    shear_product = (identity + x * upper) * (identity + y * lower)
    symbolic_equal(shear_product.det(), 1, "shear product determinant")
    symbolic_equal(shear_product.trace(), 2 + x * y, "shear product trace")

    p, q, r, s, t1, t2, d1, d2 = symbols("p q r s t1 t2 d1 d2", real=True)
    u = Matrix([p + I * q, r + I * s])
    perpendicular = Matrix([[-u[1].conjugate()], [u[0].conjugate()]])
    length_sq = (u.conjugate().T * u)[0].expand()
    symbolic_equal((u.conjugate().T * perpendicular)[0], 0, "fiber orthogonality")
    symbolic_equal(Matrix.hstack(u, perpendicular).det(), length_sq, "fiber determinant")
    v = (t1 + I * t2) * u + (d1 + I * d2) * perpendicular / length_sq
    real_coordinates = Matrix([part for entry in v for part in entry.as_real_imag()])
    symbolic_equal(real_coordinates.jacobian((t1, t2, d1, d2)).det(), 1, "fiber Jacobian")

    count = 0
    initial = Matrix(symbols("u0 u1"))
    forces = symbols("f0 f1")
    source = Matrix([1, 0])
    for orientation in (1, -1):
        for sign_pair in product(SIGNS, repeat=2):
            propagated = initial
            prefix = identity
            pulled_back = initial
            for sign, forcing in zip(sign_pair, forces):
                A = transfer[sign]
                symbolic_equal(A.inv() * source, Matrix([0, -sign]), "backward forcing direction")
                if orientation == 1:
                    B = A
                    increment = forcing * source
                else:
                    B = A.inv()
                    increment = -forcing * B * source
                propagated = B * propagated + increment
                prefix = B * prefix
                pulled_back = pulled_back + prefix.inv() * increment
                symbolic_equal(prefix.inv() * propagated, pulled_back, f"forced prefix {orientation, sign_pair}")
                count += 1
    print(f"LOCAL ALGEBRA: scalar-gap identities, fiber Jacobian=1, cyclic reconstruction, "
          f"diagonal twist, and {count} symbolic forced prefixes passed", flush=True)


def check_packing_constants():
    n = symbols("n")
    # Sum of the squared linear ramps via a discrete antiderivative for j^2.
    squares = n * (n - 1) * (2 * n - 1) / 6
    symbolic_equal(squares.subs(n, n + 1) - squares, n**2, "square sum increment")
    symbolic_equal(squares.subs(n, 1), 0, "square sum initial condition")
    symbolic_equal(1 + 2 * squares / n**2, (2 * n**2 + 1) / (3 * n), "tent mass")
    symbolic_equal(2 * n / n**2, 2 / n, "tent difference mass")
    ball_coefficient = Fraction(1, 2)
    for column_squares, target in (((4, 4), 64), ((8, 4), 128), ((36, 4), 576)):
        require(2 * column_squares[0] * column_squares[1] / ball_coefficient == target,
                f"packing factor {target}")
    require(Fraction(1, 2)**2 * 2 < 1, "forcing bootstrap constant")
    distance_remainder = Fraction(1, 32 * 64)
    require(Fraction(2, 8) + distance_remainder < 1, "unforced line distance")
    require(Fraction(6, 16) + distance_remainder < 1, "forced line distance")
    require((1 - 2 * Fraction(1, 32)) / 4 - Fraction(1, 64) > Fraction(1, 8),
            "large off-diagonal entry in K.3")
    require(1 / (1 - Fraction(1, 8)) == Fraction(8, 7), "shell summation constant")
    print("PACKING: symbolic tent masses and exact volume factors 64, 128, 576 passed; "
          "forced, unforced, and K.3 margins strict", flush=True)


def check_paths_and_tails():
    _, z = ring("z", ZZ)
    count_paths = 0
    count_cuts = 0
    for word in words(2, 7):
        n = len(word)
        M = monodromy(word, z)
        det = -1 if word.count(-1) % 2 else 1
        require(determinant(M) == det, f"transfer determinant {word}")
        beta = path_determinant(n - 1, word[1:-1], z)
        left = path_determinant(n - 2, word[1:-2], z)
        right = path_determinant(n - 2, word[2:-1], z)
        t = trace(M)
        require(M[2] == beta and t == z * beta - word[-1] * left - word[0] * right,
                f"Dirichlet path and trace formula {word}")
        if det != 1:
            continue
        flipped = (-word[0],) + word[1:-1] + (-word[-1],)
        flipped_M = monodromy(flipped, z)
        require(determinant(flipped_M) == 1 and flipped_M[2] == beta
                and trace(flipped_M) == 2 * z * beta - t, f"end sign flips {word}")
        revolving_betas = []
        for rotated in sign_slices(word):
            rotated_M = monodromy(rotated, z)
            beta_cut = rotated_M[2]
            doubled = rotated + rotated
            midpoint_minor = path_determinant(n - 1, doubled[1:n-1], z)
            midpoint_minor *= path_determinant(n - 1, doubled[n+1:-1], z)
            require(trace(rotated_M) == t, f"cyclic trace {rotated}")
            require(path_determinant(2*n - 1, doubled[1:-1], z) == t * beta_cut,
                    f"doubled path determinant {rotated}")
            require(midpoint_minor == beta_cut**2, f"midpoint cofactor {rotated}")
            revolving_betas.append(beta_cut)
            count_cuts += 1
        require(t.diff(z) == sum(revolving_betas, z.ring.zero), f"trace derivative {word}")
        count_paths += 1
    require(count_paths == 126 and count_cuts == 768, "path coverage counts")
    print(f"PATHS: {count_paths} determinant-one words and {count_cuts} rotations passed "
          "matching expansion, midpoint cofactor, trace derivative and end flips", flush=True)

    tails = [(len(word), monodromy(word, z)) for word in words(1, 3)]
    bridges = [(len(word), monodromy(word, z)) for word in words(0, 2)]
    nonzero = zero = 0
    for (m, A), (n, R), (length, Q) in product(tails, tails, bridges):
        B = multiply(inverse_unit_determinant(Q), multiply(R, Q))
        H = determinant(subtract(multiply(A, B), multiply(B, A)))
        if H:
            require(H.degree() <= 2 * (m + n + 2 * length), f"commutator degree {A, R, Q}")
            nonzero += 1
        else:
            require(matrix_power(B, m) == matrix_power(A, n), f"persistent matching power identity {A, R, Q}")
            zero += 1
    require(nonzero + zero == 1372 and zero == 78, "bridge coverage counts")
    print(f"TAILS: {nonzero + zero} triples passed; {nonzero} degree bounds and {zero} zero-commutator-"
          "determinant power identities", flush=True)


def sign_at_smaller_root(constant, coefficient, trace_gram):
    """Sign of constant + coefficient*u for u+1/u=trace_gram and 0<u<1."""
    if coefficient == 0:
        return int(constant > 0) - int(constant < 0)
    crossing = -constant / coefficient
    if crossing <= 0:
        comparison = 1
    elif crossing >= 1:
        comparison = -1
    else:
        # On (0, 1) the polynomial strictly decreases and has only the root u.
        polynomial = crossing**2 - trace_gram * crossing + 1
        comparison = int(polynomial > 0) - int(polynomial < 0)
    return comparison if coefficient > 0 else -comparison


def check_padding_and_corollary():
    lam = symbols("lambda", nonzero=True)
    z = lam + 1 / lam
    eigenvectors = Matrix([[lam, 1 / lam], [1, 1]])
    change_back = eigenvectors.inv()
    T = Matrix(2, 2, step(1, z))
    T_minus = Matrix(2, 2, step(-1, z))
    Q = eigenvectors * Matrix.diag(1, 0) * change_back
    S = eigenvectors * Matrix.diag(0, 1) * change_back
    alpha = (lam**2 + 1) / (lam - 1 / lam)
    symbolic_equal(Q, (T - eye(2) / lam) / (lam - 1 / lam), "spectral projector")
    symbolic_equal(Q**2, Q, "projector idempotence")
    symbolic_equal(Q * S, zeros(2), "Q times S")
    symbolic_equal(S * Q, zeros(2), "S times Q")
    symbolic_equal(Q.trace(), 1, "projector trace")
    symbolic_equal(lam * Q + S / lam, T, "transfer spectral decomposition")
    symbolic_equal(Q * T_minus * Q, alpha * Q, "padding bridge coefficient")
    x = symbols("epsilon")
    for F, coefficient in ((eye(2), 1), (T_minus, alpha)):
        symbolic_equal((Q + x * S) * F * (Q + x * S),
                       coefficient * Q + x * (Q * F * S + S * F * Q) + x**2 * S * F * S,
                       "symbolic padding identity in epsilon")

    def scale(matrix, number):
        return tuple(number * entry for entry in matrix)

    z = Fraction(5, 2)
    lam = Fraction(2)
    # Evaluate the eigenspace decomposition in exact rational arithmetic.
    T = step(1, z)
    Q0 = scale(subtract(T, scale(IDENTITY, 1 / lam)), 1 / (lam - 1 / lam))
    S0 = subtract(IDENTITY, Q0)
    alpha0 = (lam**2 + 1) / (lam - 1 / lam)
    short_products = [monodromy(word, z) for word in words(0, 3)]
    cases = 0
    for A, C in product(short_products, repeat=2):
        F, coefficient = (IDENTITY, 1) if determinant(A) == determinant(C) else (step(-1, z), alpha0)
        for k in (1, 2, 4):
            pad = matrix_power(T, k)
            W = multiply(A, multiply(pad, multiply(F, multiply(pad, C))))
            leading = scale(Q0, coefficient)
            cross_left = multiply(Q0, multiply(F, S0))
            cross_right = multiply(S0, multiply(F, Q0))
            last = multiply(S0, multiply(F, S0))
            epsilon = lam**(-2*k)
            padded = tuple(d + epsilon * (a + b) + epsilon**2 * c
                           for d, a, b, c in zip(leading, cross_left, cross_right, last))
            require(determinant(W) == 1 and scale(W, epsilon) == multiply(A, multiply(padded, C)),
                    f"numeric padding identity {A, C, k}")
            cases += 1
    require(cases == 675, "padding coverage count")
    print(f"PADDING: spectral projector and expansion passed symbolically, plus {cases} exact padded products",
          flush=True)

    short_words = [(word, z) for word in words(2, 7) if word.count(-1) % 2 == 0]
    near_edge = Fraction(200000001, 100000000)
    long_words = [((1,) * 192, near_edge), ((-1, -1) + (1,) * 62, near_edge)]
    checks = positive_nonzero_offset = 0
    for word, z in short_words + long_words:
        n = len(word)
        trace_gram = z**2 + 2
        for sign in SIGNS:
            A = step(sign, z)
            for step_matrix in (A, inverse_unit_determinant(A)):
                require(sum((entry**2 for entry in step_matrix), Fraction(0)) == trace_gram,
                        f"Gram trace at {z}")
        require(trace_gram > Fraction(17, 4), f"larger Gram eigenvalue exceeds 4 at {z}")
        # Unit absolute determinant makes the Gram eigenvalues reciprocal, so
        # u = L^-2 is the smaller root and u**2 = trace_gram*u - 1.
        power = (Fraction(1), Fraction(0))
        powers = [power]
        for _ in range(3):
            constant, coefficient = power
            power = (-coefficient, constant + trace_gram * coefficient)
            powers.append(power)
        M = monodromy(word, z)
        t = trace(M)
        require(t != 0, f"nonzero trace at {z} for {word}")
        G = []
        at_cut = M
        for sign in word:
            G.append(abs(at_cut[2] / t))
            A = step(sign, z)
            at_cut = multiply(A, multiply(at_cut, inverse_unit_determinant(A)))
        require(at_cut == M, "cut cycle closes")
        C = 2 + z + 2 / z
        for cut in range(n):
            for k, (constant, coefficient) in enumerate(powers):
                lhs = max(G[(cut + k + h) % n] for h in range(3))
                rhs_constant = G[cut] * constant - 1
                rhs_coefficient = G[cut] * coefficient
                require(sign_at_smaller_root(C * lhs - rhs_constant, -rhs_coefficient, trace_gram) >= 0,
                        f"corollary at {word, cut, k}")
                checks += 1
                positive_nonzero_offset += int(
                    k > 0 and sign_at_smaller_root(rhs_constant, rhs_coefficient, trace_gram) > 0)
    require(checks == 4096 and positive_nonzero_offset > 0, "corollary coverage counts")
    print(f"COROLLARY: {checks} cut-offset inequalities passed; {positive_nonzero_offset} "
          "positive right sides at nonzero offsets, using exact quadratic signs for L^-2", flush=True)


def abs_sq(value):
    gaussian = QQ_I.convert(value)
    return Fraction(gaussian.x.numerator, gaussian.x.denominator)**2 + Fraction(
        gaussian.y.numerator, gaussian.y.denominator)**2


def frobenius_sq(matrix):
    return sum((abs_sq(value) for value in matrix), Fraction(0))


def check_pointwise_certificate():
    lam = QQ_I(4, 3)
    z = QQ_I(104, 72) / 25
    one = QQ_I.one
    require(z == lam + one / lam and abs_sq(lam) == 25 and z.y != 0, "pointwise Floquet root")
    eigenvectors = (lam, one / lam, one, one)
    a, b, c, d = eigenvectors
    det = determinant(eigenvectors)
    inverse_basis = tuple(entry / det for entry in (d, -b, -c, a))
    Q = multiply(eigenvectors, multiply((1, 0, 0, 0), inverse_basis))
    S = subtract(IDENTITY, Q)
    require(frobenius_sq(Q) <= 4 and frobenius_sq(S) <= 4, "H <= 2")
    require(abs_sq((lam**2 + 1) / (lam - one / lam)) >= 1, "alpha_* >= 1")
    T_minus = step(-1, z)
    for A, eigenline in ((T_minus, lam), (inverse_unit_determinant(T_minus), one / lam)):
        a, b, c, d = A
        image_first = a * eigenline + b
        image_second = c * eigenline + d
        distance_sq = abs_sq(eigenline * image_second - image_first) / (
            (abs_sq(eigenline) + 1) * (abs_sq(image_first) + abs_sq(image_second)))
        require(distance_sq >= Fraction(1, 10000), "probe separation d_* >= 1/100")
    for sign in SIGNS:
        A = step(sign, z)
        require(frobenius_sq(A) <= 36 and frobenius_sq(inverse_unit_determinant(A)) <= 36, "L <= 6")

    r, d0, radius = Fraction(1), Fraction(1, 100), Fraction(51200)
    N, k, B = 8, 23, 65
    require(radius >= 16 / (d0 * (r / 32)) and B == 2 * (N + 1) + 2 * k + 1, "K.1 parameters")
    require(3 * 2**2 * 6**(4 * (N + 1) + 1) <= (r / 64) * 5**(2 * k), "K.1 padding inequality")
    scores = []
    for word in words(N, N):
        M = monodromy(word, z)
        require(is_unit_determinant(determinant(M)), f"pointwise word determinant {word}")
        score = frobenius_sq(M)
        require(score > radius**2 + radius**(-2), f"strict norm threshold {word}")
        scores.append(score)
    require(len(scores) == 256, "pointwise prefix and suffix coverage")

    # A continuant ratio x starts at z, then updates to z-sign/x.
    # The reverse triangle inequality preserves |x| >= 4 in either path order.
    floor_z, floor_ratio = Fraction(5), Fraction(4)
    require(abs_sq(z) >= floor_z**2, "continuant base |z| >= 5")
    require(floor_z >= floor_ratio and floor_z - 1 / floor_ratio >= floor_ratio,
            "continuant ratio invariant and nonvanishing")
    lower_trace_ratio = floor_z - 2 / floor_ratio
    require(lower_trace_ratio == Fraction(9, 2) and lower_trace_ratio >= r, "K.2 at every length")
    print(f"POINTWISE: K.1 passed at B={B}; all {len(scores)} full length-{N} products serve as "
          f"both prefix and suffix; min Frobenius norm squared={min(scores)} > R^2+R^-2", flush=True)
    print(f"POINTWISE TRACE: |D_j/D_(j-1)| >= {floor_ratio} inductively in either path order; "
          f"|t/beta| >= {lower_trace_ratio} for all lengths >= 2, including through B={B}", flush=True)


if __name__ == "__main__":
    check_local_algebra()
    check_packing_constants()
    check_paths_and_tails()
    check_padding_and_corollary()
    check_pointwise_certificate()
    print("ALL CHECKS PASSED")

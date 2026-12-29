from fractions import Fraction

import sympy as sp


ZERO = Fraction(0)
ONE = Fraction(1)


def require(condition, message):
    if not condition:
        print(f"FAIL {message}")
        raise SystemExit(1)


def solve_and_det(matrix, rhs=None):
    """Exact elimination with row pivoting, also for a 0-by-0 determinant."""
    size = len(matrix)
    rows = [row[:] for row in matrix]
    if rhs is not None:
        for row, entry in zip(rows, rhs):
            row.append(entry)
    determinant = ONE
    for col in range(size):
        pivot_row = next((i for i in range(col, size) if rows[i][col]), None)
        if pivot_row is None:
            require(rhs is None, f"singular matrix in solve at dimension {size}")
            return ZERO, None
        if pivot_row != col:
            rows[col], rows[pivot_row] = rows[pivot_row], rows[col]
            determinant = -determinant
        pivot = rows[col][col]
        determinant *= pivot
        for i in range(col + 1, size):
            if rows[i][col]:
                ratio = rows[i][col] / pivot
                for j in range(col + 1, len(rows[i])):
                    rows[i][j] -= ratio * rows[col][j]
                rows[i][col] = ZERO
    if rhs is None:
        return determinant, None
    solution = [ZERO] * size
    for i in range(size - 1, -1, -1):
        remainder = sum((rows[i][j] * solution[j] for j in range(i + 1, size)), ZERO)
        solution[i] = (rows[i][-1] - remainder) / rows[i][i]
    return determinant, solution


def toeplitz(coefficients, size):
    return [[coefficients.get(i - j, ZERO) for j in range(size)] for i in range(size)]


def multiply(left, right):
    product = {}
    for i, a in left.items():
        for j, b in right.items():
            product[i + j] = product.get(i + j, ZERO) + a * b
    return product


def factor(rates, direction):
    coefficients = {0: ONE}
    for rate in rates:
        coefficients = multiply(coefficients, {0: ONE, direction: -rate})
    return coefficients


def mode_weights(rates, numerator_rates):
    """Modes on the nonnegative side of a Laurent quotient."""
    weights = []
    for rate in rates:
        weight = ONE
        for other in rates:
            if other != rate:
                weight /= 1 - other / rate
        for other in numerator_rates:
            weight *= 1 - other * rate
        weights.append(weight)
    return weights


def check_modes(rates, numerator_rates, weights):
    if not rates:
        return
    denominator = factor(rates, 1)
    numerator = factor(numerator_rates, -1)
    inverse = [ONE]
    for k in range(1, 9 + len(numerator_rates)):
        inverse.append(-sum((value * inverse[k-j] for j, value in denominator.items()
                             if 0 < j <= k), ZERO))
    for k in range(9):
        by_convolution = sum((value * inverse[k-j] for j, value in numerator.items()), ZERO)
        by_modes = sum((value * rate**k for value, rate in zip(weights, rates)), ZERO)
        require(by_convolution == by_modes, f"quotient modes at k={k}, rates={rates}")


def corner_from_tail(n, plus_rates, minus_rates, u_weights, v_weights):
    if not plus_rates:
        return ONE if n == 0 else ZERO

    # The two infinite sums are geometric. Contract over the Hankel column first,
    # then over the coordinates i >= m using the basis with entries rate**i.
    coupling = [[u * v * r * s / (1 - r*s) for s, v in zip(minus_rates, v_weights)]
                for r, u in zip(plus_rates, u_weights)]
    m = n + 1
    tail = [[sum((entry * (s*r)**m / (1 - s*r)
                  for entry, s in zip(row, minus_rates)), ZERO) for r in plus_rates]
            for row in coupling]
    system = [[Fraction(i == j) - value for j, value in enumerate(row)]
              for i, row in enumerate(tail)]
    _, tail_solution = solve_and_det(system, u_weights)
    # The reconstructed tail vector has coefficients tail_solution. Equation
    # (4) adds its K contribution to U_n, which is their sum evaluated at n.
    return sum((value * rate**n for value, rate in zip(tail_solution, plus_rates)), ZERO)


def check_corner():
    listed = [(Fraction(1, 2), Fraction(2, 3)), (Fraction(-1, 3), Fraction(2, 5)),
              (Fraction(-3, 4), Fraction(-4, 5)), (Fraction(1, 7), ZERO)]
    cases = [((-a,), (-b,) if b else (), range(24)) for a, b in listed]
    cases += [
        ((Fraction(1, 2), Fraction(-1, 3)), (Fraction(-2, 3), Fraction(1, 4)), range(13)),
        ((Fraction(3, 5), Fraction(1, 7), Fraction(-1, 2)),
         (Fraction(3, 4), Fraction(-2, 5)), range(13)),
        ((Fraction(9, 10), Fraction(-4, 5)),
         (Fraction(7, 8), Fraction(-8, 9), Fraction(1, 5)), range(13)),
        ((), (Fraction(2, 3), Fraction(-1, 4)), range(13)),
    ]
    count = 0
    for plus_rates, minus_rates, ns in cases:
        u_weights = mode_weights(plus_rates, minus_rates)
        v_weights = mode_weights(minus_rates, plus_rates)
        check_modes(plus_rates, minus_rates, u_weights)
        check_modes(minus_rates, plus_rates, v_weights)
        f = multiply(factor(plus_rates, 1), factor(minus_rates, -1))
        shifted = {k-1: value for k, value in f.items()}
        for n in ns:
            determinant, column = solve_and_det(toeplitz(f, n+1), [ONE] + [ZERO]*n)
            corner = corner_from_tail(n, plus_rates, minus_rates, u_weights, v_weights)
            require(column[-1] == corner, f"inverse corner at n={n}, {plus_rates}, {minus_rates}")
            minor_det, _ = solve_and_det(toeplitz(shifted, n))
            require(minor_det == (-1)**n * determinant * corner,
                    f"shifted determinant at n={n}, {plus_rates}, {minus_rates}")
            count += 1
    print(f"PASS inverse corner and cofactor {count} exact cases (96 listed and 52 additional)")


def check_hessenberg():
    # For v=1, a(z)=-(1-z)**q/z. Choose t=1-base**denominator(q) so that
    # the exterior point and a(t) are both exactly rational.
    count = 0
    for q, base in [(Fraction(1, 2), Fraction(71, 50)),
                    (Fraction(1, 3), Fraction(127, 100)),
                    (Fraction(2, 3), Fraction(127, 100))]:
        t = 1 - base**q.denominator
        require(t < -1, f"Hessenberg parameter t={t} is exterior")
        value = -base**q.numerator / t
        binomial = [ONE]
        for k in range(1, 19):
            binomial.append(binomial[-1] * (k - 1 - q) / k)
        f = {k: (coefficient + (value if k == 1 else ZERO)) / t
             for k, coefficient in enumerate(binomial)}
        original = {k-1: -coefficient for k, coefficient in enumerate(binomial)}
        original[0] -= value
        reciprocal = [1 / f[0]]
        for n in range(1, 19):
            reciprocal.append(-sum((f[k] * reciprocal[n-k] for k in range(1, n+1)), ZERO) / f[0])
            determinant, column = solve_and_det(toeplitz(f, n+1), [ONE] + [ZERO]*n)
            characteristic, _ = solve_and_det(toeplitz(original, n))
            require(column[-1] == reciprocal[n], f"analytic reciprocal at q={q}, n={n}")
            require(characteristic == t**n * determinant * reciprocal[n],
                    f"Fisher–Hartwig determinant scaling at q={q}, n={n}")
            count += 1
    print(f"PASS Fisher-Hartwig v=1 reciprocal and determinant scaling {count} exact cases")


def check_symbolic():
    gamma, beta, cot = sp.symbols("gamma beta cot", real=True)
    b = sp.symbols("b", positive=True)
    z, t, a, a_prime, b_pole, b_cut, gamma_p, sine = sp.symbols(
        "z t a a_prime b_pole b_cut gamma_p sine", nonzero=True)
    k = sp.symbols("k", integer=True, positive=True)
    u, v = gamma + beta, gamma - beta
    x = gamma * cot
    w = (cot + sp.I) / (cot - sp.I)
    derivative = (u*z + v) / (z - 1)
    require(sp.cancel(derivative.subs(z, w) - (beta - sp.I*x)) == 0,
            "circle logarithmic derivative")
    radial_rate = (beta + x*x/beta).subs(beta, -b)
    require(sp.cancel(radial_rate + (b*b+x*x)/b) == 0 and radial_rate.is_negative is True,
            "strict outward radial displacement into the eigenvalue curve")

    # Linearization of f_t at its zero and the weighted contour residue.
    f_linearized = -z * (a + a_prime*(z-t) - a) / t
    f_slope = sp.diff(f_linearized, z).subs(z, t)
    residue = b_pole**2 / f_slope
    amplitude_a = b_pole**2 / (t * a_prime)
    require(sp.simplify(-residue * t**(-k-1) - amplitude_a * t**(-k)) == 0,
            "positive pole term after deforming outward")
    cosine = sp.symbols("cosine")
    jump = (cosine - sp.I*sine) - (cosine + sp.I*sine)
    amplitude_d = jump * t * b_cut**2 * gamma_p / (2*sp.pi*sp.I*a**2)
    require(sp.cancel(amplitude_d + t*b_cut**2*gamma_p*sine / (sp.pi*a**2)) == 0,
            "signed cut amplitude")
    circle_ratio = beta - sp.I*x
    exp_phase = (-sp.pi / (gamma_p*sine)) * a/t * (b_pole/b_cut)**2 / (-circle_ratio)
    ratio = (-amplitude_a/amplitude_d).subs(a_prime, a*circle_ratio/t)
    require(sp.cancel(exp_phase - ratio) == 0, "exponentiated phase")
    print("PASS symbolic derivative, radial sign, pole and cut amplitudes, and phase identity")

    eta, q_minus_eta, one_minus_eta, xi_minus_eta = sp.symbols(
        "eta q_minus_eta one_minus_eta xi_minus_eta", positive=True)
    q, xi = eta + q_minus_eta, eta + xi_minus_eta
    p = 1 + q
    require((2-2*p).is_negative is True, "Hankel tail tends to zero")
    require(sp.expand((2-3*p) - (-p-eta)).is_negative is True,
            "inverse-corner correction decays faster than required")
    require((eta-xi).is_negative is True, "amplitude variation absorbs logarithmic factor")
    require((-one_minus_eta).is_negative is True, "Taylor error absorbs logarithmic factors")
    print("PASS symbolic exponent margins for Hankel, inverse-corner, amplitude and Taylor errors")


if __name__ == "__main__":
    check_corner()
    check_hessenberg()
    check_symbolic()
    print("ALL CHECKS PASSED")

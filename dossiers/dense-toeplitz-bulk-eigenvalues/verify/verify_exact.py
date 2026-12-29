from fractions import Fraction
from math import prod


def require(condition, detail):
    if not condition:
        print(f"FAIL {detail}")
        raise SystemExit(1)


def eliminate(matrix, rhs=None):
    """Return the determinant and, for a supplied right side, the solution."""
    rows = [list(row) for row in matrix]
    size = len(rows)
    if rhs is not None:
        for row, value in zip(rows, rhs):
            row.append(value)
    det = Fraction(1)
    for index in range(size):
        pivot = next((j for j in range(index, size) if rows[j][index]), None)
        if pivot is None:
            return Fraction(0), None
        if pivot != index:
            rows[pivot], rows[index] = rows[index], rows[pivot]
            det = -det
        divisor = rows[index][index]
        det *= divisor
        rows[index] = [value / divisor for value in rows[index]]
        for j, row in enumerate(rows):
            if j != index and row[index]:
                multiple = row[index]
                rows[j] = [x - multiple * y for x, y in zip(row, rows[index])]
    return det, None if rhs is None else [row[-1] for row in rows]


def toeplitz(size, coefficient):
    return [[coefficient(i - j) for j in range(size)] for i in range(size)]


def first_unit(size):
    return [Fraction(i == 0) for i in range(size)]


def normalized_fourier(gamma, beta, width):
    # Integration by parts in (z-1)(1/i) d_theta a=(u*z+v)*a gives
    # (k-1-u)*a[k-1]=(k+v)*a[k]. Use a[0] as the common scale.
    u, v = gamma + beta, gamma - beta
    values = {0: Fraction(1)}
    for k in range(1, width + 1):
        values[k] = (k - 1 - u) * values[k - 1] / (k + v)
        values[-k] = (k - 1 - v) * values[1 - k] / (k + u)
    return values


def check_cofactor():
    parameters = [
        (Fraction(1, 6), Fraction(-1, 2)),
        (Fraction(2, 5), Fraction(-4, 5)),
        (Fraction(7, 10), Fraction(-17, 20)),
        (Fraction(1, 4), Fraction(-3, 4)),
    ]
    count = 0
    for gamma, beta in parameters:
        a = normalized_fourier(gamma, beta, 10)
        for t in (Fraction(-3), Fraction(5, 3)):
            for n in range(1, 10):
                # The eigenvalue shift is a free scalar in the cofactor identity.
                # Both determinant expressions have degree at most n in this shift.
                for shift in map(Fraction, range(n + 1)):
                    def shifted(k):
                        return a[k] - (shift if k == 0 else Fraction(0))

                    f = toeplitz(n + 1, lambda k: -shifted(k - 1) / t)
                    minor = [row[:-1] for row in f[1:]]
                    target, _ = eliminate(toeplitz(n, shifted))
                    minor_det, _ = eliminate(minor)
                    require(target == (-t) ** n * minor_det,
                            ('cofactor polynomial', gamma, beta, t, n, shift))
                    det, solution = eliminate(f, first_unit(n + 1))
                    if solution is not None:
                        require(target == t ** n * det * solution[-1],
                                ('inverse cofactor', gamma, beta, t, n, shift))
                    count += 1
    print(f"COFACTOR cases={count} sizes=1..9 parameter_pairs={len(parameters)}")


def factor_polynomial(poles):
    coefficients = [Fraction(1)]
    for pole in poles:
        coefficients = [x - pole * y for x, y in zip(
            coefficients + [Fraction(0)], [Fraction(0)] + coefficients)]
    return coefficients


def polynomial_value(coefficients, point):
    return sum((value * point ** j for j, value in enumerate(coefficients)), Fraction(0))


def pole_amplitudes(poles, numerator):
    return [polynomial_value(numerator, pole) / prod(
        (1 - other / pole for other in poles if other != pole), start=Fraction(1))
        for pole in poles]


def ratio_tail(pole_polynomial, numerator, width):
    reciprocal = [Fraction(1)]
    degree = len(pole_polynomial) - 1
    for k in range(1, width + len(numerator)):
        reciprocal.append(-sum((pole_polynomial[j] * reciprocal[k - j]
                                for j in range(1, min(k, degree) + 1)), Fraction(0)))
    return [sum((value * reciprocal[k + j] for j, value in enumerate(numerator)),
                Fraction(0)) for k in range(width)]


def check_hankel():
    samples = [
        ((Fraction(-1, 2),), (Fraction(-2, 3),)),
        ((Fraction(1, 3),), (Fraction(-2, 5),)),
        ((Fraction(3, 4),), (Fraction(4, 5),)),
        ((Fraction(-1, 7),), ()),
        ((Fraction(2, 3), Fraction(-3, 5)), (Fraction(1, 2), Fraction(-4, 7))),
        ((Fraction(-4, 5), Fraction(5, 7), Fraction(1, 11)),
         (Fraction(-3, 4), Fraction(2, 3))),
        ((Fraction(1, 3), Fraction(5, 6)),
         (Fraction(2, 7), Fraction(-1, 5), Fraction(3, 4))),
    ]
    cases = 0
    higher_rank_cases = 0
    nonzero_corrections = 0
    for positive, negative in samples:
        plus = factor_polynomial(positive)
        minus = factor_polynomial(negative)
        u_weights = pole_amplitudes(positive, minus)
        v_weights = pole_amplitudes(negative, plus)
        for k, coefficient in enumerate(ratio_tail(plus, minus, 27)):
            require(coefficient == sum((weight * a ** k for a, weight in
                                        zip(positive, u_weights)), Fraction(0)),
                    ('positive ratio coefficient', positive, negative, k))
        for k, coefficient in enumerate(ratio_tail(minus, plus, 27)):
            if not negative and k == 0:
                # A constant has no strictly negative coefficients.
                continue
            require(coefficient == sum((weight * b ** k for b, weight in
                                        zip(negative, v_weights)), Fraction(0)),
                    ('negative ratio coefficient', positive, negative, k))

        f = {k: sum((x * y for i, x in enumerate(plus) for j, y in enumerate(minus)
                     if i - j == k), Fraction(0))
             for k in range(1 - len(minus), len(plus))}
        for n in range(24):
            m = n + 1
            # The geometric vectors (a**(j-m)) indexed by positive poles span
            # the range of the infinite QKQ. Their pairings are geometric sums.
            pairings = [[sum((weight * b ** (m + 1) / ((1 - a * b) * (1 - c * b))
                              for b, weight in zip(negative, v_weights)), Fraction(0))
                         for c in positive] for a in positive]
            reduced = [[Fraction(i == j) - u_weights[i] * a ** (m + 1) * pairings[i][j]
                        for j in range(len(positive))] for i, a in enumerate(positive)]
            tail = [weight * a ** m for a, weight in zip(positive, u_weights)]
            reduced_det, solution = eliminate(reduced, tail)
            require(reduced_det != 0, ('tail inverse', positive, negative, n))
            correction = sum((weight * a ** (n + 1) * pairings[i][j] * value
                              for i, (a, weight) in enumerate(zip(positive, u_weights))
                              for j, value in enumerate(solution)), Fraction(0))
            base = sum((weight * a ** n for a, weight in zip(positive, u_weights)),
                       Fraction(0))
            direct_det, direct = eliminate(toeplitz(m, lambda k: f.get(k, Fraction(0))),
                                           first_unit(m))
            require(direct_det != 0 and direct[-1] == base + correction,
                    ('Hankel correction', positive, negative, n))
            cases += 1
            higher_rank_cases += len(positive) > 1 and len(negative) > 1
            nonzero_corrections += correction != 0
    print(f"HANKEL cases={cases} n=0..23 multipole_cases={higher_rank_cases} "
          f"nonzero_corrections={nonzero_corrections}")


def check_hessenberg():
    # q=1/2, v=1. For t=1-r^2 the square root at t is the rational r.
    # Squaring sqrt(1-z)=-lambda*z gives the two candidate zeros below.
    # The positive candidate has the wrong sign and the other is outside.
    # Hence the normalized exterior factor is 1 in this model.
    width = 24
    sqrt_series = [Fraction(1)]
    for k in range(1, width):
        sqrt_series.append((k - Fraction(3, 2)) * sqrt_series[k - 1] / k)
    for r in map(Fraction, (2, 3, 4, 5)):
        t = 1 - r * r
        lam = -r / t
        false_zero = 1 - 1 / (r * r)
        require(1 - false_zero == (lam * false_zero) ** 2 and 0 < false_zero < 1
                and -lam * false_zero < 0 and -lam * t == r,
                ('squared candidate zeros', r))
        derivative_a = 1 / (2 * r * t) + r / t ** 2
        derivative_denominator = -1 / (2 * r) + lam
        # U=t/(sqrt(1-z)+lambda*z), with residue t/denominator'(t).
        require(-1 / derivative_denominator == 1 / (t * derivative_a),
                ('weighted pole sign', r))
        for y in (Fraction(1, 1024), Fraction(1, 19), Fraction(1, 3), Fraction(1)):
            z = 1 + y * y
            # The upper value of a has imaginary part +y/z. Invert the two
            # bank denominators using conjugacy in Q(i).
            upper_imag = -(t * (-y)) / ((lam * z) ** 2 + y ** 2)
            lower_imag = -(t * y) / ((lam * z) ** 2 + y ** 2)
            jump_over_2iy = (upper_imag - lower_imag) / (2 * y)
            require(jump_over_2iy < 0 and jump_over_2iy * ((lam * z) ** 2 + y ** 2) == t,
                    ('outer cut sign', r, y))
            leading = t / lam ** 2  # D divided by Gamma(3/2)/pi.
            relative_error = y ** 2 * (2 + y ** 2 + 1 / lam ** 2)
            require(abs(jump_over_2iy - leading) <= abs(leading) * relative_error,
                    ('normalized cut error', r, y))

        # Rationalize U=t/(sqrt(1-z)+lambda*z) and expand its quadratic
        # denominator via the two known roots. Independently solve the
        # triangular Toeplitz system built directly from f.
        reciprocal = [sum((t ** (-j) * false_zero ** (j - k) for j in range(k + 1)),
                          Fraction(0)) for k in range(width)]
        conjugate_series = sqrt_series.copy()
        conjugate_series[1] -= lam
        f = sqrt_series.copy()
        f[1] += lam
        for n in range(width):
            u_n = t * sum((value * reciprocal[n - k]
                           for k, value in enumerate(conjugate_series[:n + 1])), Fraction(0))
            matrix = toeplitz(n + 1, lambda k: f[k] / t if k >= 0 else Fraction(0))
            determinant, solution = eliminate(matrix, first_unit(n + 1))
            require(determinant != 0 and solution[-1] == u_n,
                    ('Fisher–Hartwig inverse corner', r, n))
    print("HESSENBERG q=1/2 exterior_points=4 inverse_corners=96 pole_sign=verified cut_sign=verified")


if __name__ == '__main__':
    check_cofactor()
    check_hankel()
    check_hessenberg()
    print('ALL CHECKS PASSED')

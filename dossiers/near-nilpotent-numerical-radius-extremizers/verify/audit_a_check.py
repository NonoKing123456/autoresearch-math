"""Standalone cold audit. Exact two-sided bounds use only the standard library.

NumPy and SciPy add an independent matrix realization and reducing-space
test. CVXPY with Clarabel adds an independently optimized orbit bound.
"""
from fractions import Fraction
from importlib.util import find_spec
from math import cos, pi

has_scipy = all(find_spec(name) is not None for name in ("numpy", "scipy"))
has_sdp = has_scipy and all(find_spec(name) is not None for name in ("cvxpy", "clarabel"))
if has_scipy:
    import numpy as np
    from numpy.linalg import eigvalsh, matrix_power, norm
    from scipy.linalg import block_diag, cholesky, solve_discrete_lyapunov, solve_triangular
    from scipy.optimize import least_squares
    from scipy.special import eval_legendre
if has_sdp:
    import cvxpy as cp


def divide_monic(poly, divisor):
    work = poly[:]
    degree = len(divisor) - 1
    quotient = [0.] * (len(poly) - degree)
    for i in reversed(range(len(quotient))):
        quotient[i] = work[i + degree]
        for j in range(degree):
            work[i+j] -= quotient[i] * divisor[j]
    return quotient, work[:degree]


def linear_solve(matrix, rhs):
    """Pivoting works for both float guesses and exact Fraction matrices."""
    rows = [list(row) + [entry] for row, entry in zip(matrix, rhs)]
    for j in range(len(rows)):
        k = max(range(j, len(rows)), key=lambda i: abs(rows[i][j]))
        rows[j], rows[k] = rows[k], rows[j]
        pivot = rows[j][j]
        assert pivot != 0
        rows[j] = [v / pivot for v in rows[j]]
        for i, row in enumerate(rows):
            if i != j:
                multiple = row[j]
                rows[i] = [a - multiple*b for a, b in zip(row, rows[j])]
    return [row[-1] for row in rows]


def polynomial_guess(n, t):
    """Newton solve in just p and q. Eliminate R and X by monic division."""
    theta = pi / (n+1)
    c = cos(theta)
    legendre = [1., c]
    for j in range(1, n-1):
        legendre.append(((2*j+1)*c*legendre[j]-j*legendre[j-1])/(j+1))

    def evaluate(params):
        p, q = params[:n] + [1.], params[n:]
        r, first = divide_monic([-t*v for v in reversed(q)] + q, p)
        w = [a+b for a,b in zip(p[::-1]+[0.], [0.]+p)]
        left, right = theta/2, 1.5*theta
        def circle(alpha):
            return sum(a*cos((j-(n+1)/2)*alpha) for j,a in enumerate(w))
        assert circle(left) > 0 > circle(right)
        for _ in range(53):
            mid = (left+right)/2
            if circle(mid) > 0:
                left = mid
            else:
                right = mid
        value = cos((left+right)/2)
        x, tail = divide_monic(w, [1., -2*value, 1.])
        assert max(map(abs, tail)) < 1e-12
        product = [0.] * (2*n-1)
        for i, a in enumerate(r):
            for j, b in enumerate(q):
                product[i+j] += a*b
        _, second = divide_monic(product, p)
        return first + [a-b for a,b in zip(second, x)], (p, r, x, value)

    params = [0.]*n + legendre
    step = 1e-6
    for _ in range(12):
        errors, result = evaluate(params)
        if max(map(abs, errors)) < 2e-14:
            return result
        columns = []
        for j in range(len(params)):
            shifted = params[:]
            shifted[j] += step
            perturbed, _ = evaluate(shifted)
            columns.append([(a-b)/step for a,b in zip(perturbed, errors)])
        correction = linear_solve(zip(*columns), errors)
        params = [v-d for v,d in zip(params, correction)]
    raise AssertionError(("Newton residual", n, t, errors))


def require_positive(matrix):
    """Sylvester's criterion via exact symmetric Schur complements."""
    assert all(matrix[i][j] == matrix[j][i] for i in range(len(matrix))
               for j in range(i))
    while matrix:
        pivot = matrix[0][0]
        assert isinstance(pivot, Fraction) and pivot > 0, pivot
        column = [row[0] / pivot for row in matrix[1:]]
        matrix = [[a-k*b for a,b in zip(row[1:], matrix[0][1:])]
                  for row,k in zip(matrix[1:], column)]


def rational_orbit_bound(n, t, r, value):
    """Certify an upper bound for rational t using a finite orbit.

    For u_i = T^i v and K their Gram matrix, K_ij - K_(i+1,j+1)
    is positive semidefinite by contractivity. Choose A so its pairing
    with this difference telescopes to
        2 nu - 2 Re K_01 + ||T^n P(T)v||^2/t - t ||P(T)v||^2
    minus terms involving u_m. The power constraint makes the two
    P terms together nonpositive. Only the choice of P and nu uses
    floating point. Their validity is checked by rational elimination.
    """
    m = 6*n
    # Guess P from the first m-n coefficients of 1/R. Thus z^n P
    # still has degree below m, so the boundary only comes from A.
    scale = 10**12
    nu = Fraction(round(value * scale) + 100, scale)
    reciprocal = [1/r[0]]
    for k in range(1, m-n):
        reciprocal.append(-sum(r[j]*reciprocal[k-j]
                               for j in range(1, min(k+1,len(r))))/r[0])
    p = [Fraction(round(x * scale), scale) for x in reciprocal]
    zeros = [Fraction(0)]*n
    shifted = zeros + p
    p = p + zeros
    a = [[Fraction(0)]*m for _ in range(m)]
    a[0][0] = 2*nu
    a[0][1] = a[1][0] = Fraction(-1)
    for i in range(m):
        for j in range(m):
            a[i][j] += shifted[i]*shifted[j]/t - t*p[i]*p[j]
            if i and j:
                a[i][j] += a[i-1][j-1]
    require_positive(a)
    # Bound half the absolute boundary by counting the last row and
    # column, allowing the corner twice. ||u_i|| <= t^floor(i/n).
    return nu + t**(m//n) * sum(abs(x)*t**((j+1)//n)
                                for j, x in enumerate(a[-1]))


def rational_lower_bound(n, t):
    """Exhibit a rational operator C in a rational Hilbert metric H.

    The coefficient kernel (DD* - pp*)/(1-zw) supplies a guess for H.
    Feasibility and the test vector's Rayleigh quotient are verified directly.
    """
    # Leave room to round p and still satisfy the power constraint.
    p, _, x, _ = polynomial_guess(n, float(t)-1e-10)
    scale = 10**16
    p = [Fraction(round(v*scale), scale) for v in p]
    d = p[::-1]
    metric = [[Fraction(0)]*n for _ in range(n)]
    for i in range(n):
        for j in range(n):
            metric[i][j] = d[i]*d[j]-p[i]*p[j]
            if i and j:
                metric[i][j] += metric[i-1][j-1]
    require_positive(metric)
    # C is the transpose of the backward shift in the numerator basis.
    operator = [[-a for a in d[1:]]]
    operator.extend([[Fraction(j == i-1) for j in range(n)] for i in range(1,n)])

    def multiply(left, right):
        columns = list(zip(*right))
        return [[sum(a*b for a,b in zip(row,col)) for col in columns] for row in left]

    def defect(power, bound):
        gram = multiply(zip(*power), multiply(metric, power))
        return [[bound**2*a-b for a,b in zip(row, other)] for row,other in zip(metric, gram)]

    single = defect(operator, 1)
    # Exact rank-one PSD test, including the sign of the pivot.
    k = max(range(n), key=lambda i: single[i][i])
    assert single[k][k] > 0
    assert all(single[i][j]*single[k][k] == single[i][k]*single[k][j]
               for i in range(n) for j in range(n))
    power = operator
    for _ in range(1, n):
        power = multiply(power, operator)
    require_positive(defect(power, t))
    dual = [Fraction(round(v*scale), scale) for v in x]
    vector = linear_solve(metric, dual)
    image = [sum(a*b for a,b in zip(row,vector)) for row in operator]
    return sum(a*b for a,b in zip(dual,image))/sum(a*b for a,b in zip(dual,vector))


def candidate(n, t):
    """Solve all three identities simultaneously, then realize the recurrence."""
    theta = np.pi / (n + 1)
    c = np.cos(theta)
    q0 = eval_legendre(np.arange(n), c)
    x0 = np.sin(np.arange(1, n + 1) * theta) / np.sin(theta)
    initial = np.r_[np.zeros(n), q0, q0, x0, c]

    def residual(parameters):
        low, r, q, x = np.split(parameters[:-1], 4)
        p = np.r_[low, 1.]
        remainder = np.convolve(r, q)
        for j in range(len(remainder) - n - 1, -1, -1):
            remainder[j:j+n+1] -= remainder[j+n] * p
        return np.r_[
            np.convolve(p, r) - np.r_[-t*q[::-1], q],
            np.convolve([1., -2*parameters[-1], 1.], x)
            - np.r_[p[::-1], 0.] - np.r_[0., p],
            remainder[:n] - x,
        ]

    fit = least_squares(residual, initial, jac="cs", gtol=1e-14,
                        ftol=1e-14, xtol=1e-14)
    assert norm(residual(fit.x), np.inf) < 3e-13, (n, t, fit.message)
    # C advances the window of the first n Taylor coefficients of N/D.
    # Summing the squares of its scalar outputs gives the exact Hardy metric.
    companion = np.diag(np.ones(n-1), 1)
    companion[-1] = -fit.x[:n]
    observation = np.zeros((n, n))
    observation[0, 0] = 1.
    metric = solve_discrete_lyapunov(companion.T, observation)
    factor = cholesky(metric)
    a = solve_triangular(factor.T, (factor @ companion).T, lower=True).T
    defect = eigvalsh(np.eye(n) - a.T @ a)
    assert norm(defect[:-1], np.inf) < 1e-12 and defect[-1] > .9
    assert abs(norm(matrix_power(a, n), 2) - abs(t)) < 1e-12
    value = fit.x[-1]
    assert abs(eigvalsh((a + a.T) / 2)[-1] - value) < 2e-13
    return a, value


def orbit_upper_bound(n, t, size):
    """Dimension-free upper bound, using only contraction of T and T^n.

    K is the real Gram matrix of T^j v / t^floor(j/n) for a unit vector
    with real numerical value. The real part of any complex Gram matrix
    satisfies the real LMIs. Every diagonal entry is at most one.
    """
    k = cp.Variable((size, size), symmetric=True)
    step = np.ones(size-1)
    step[n-1::n] = t
    weights = np.outer(step, step)
    constraints = [
        k[0, 0] == 1, k >> 0,
        k[:-1, :-1] - cp.multiply(weights, k[1:, 1:]) >> 0,
        k[:-n, :-n] - k[n:, n:] >> 0,
    ]
    problem = cp.Problem(cp.Maximize(k[0, 1]), constraints)
    problem.solve(solver="CLARABEL", max_threads=1, tol_gap_abs=1e-9,
                  tol_gap_rel=1e-9, tol_feas=1e-9)
    assert all(c.dual_value is not None for c in constraints), problem.status

    def positive_part(matrix):
        values, vectors = np.linalg.eigh((matrix + matrix.T) / 2)
        return (vectors * np.maximum(values, 0)) @ vectors.T

    # Check the dual independently of the optimizer's termination status.
    # For every true orbit K the objective is at most nu + <error,K>.
    # Positivity of K and tr(K) <= size bound this residual from above.
    nu = float(constraints[0].dual_value)
    error, single, power = [positive_part(c.dual_value) for c in constraints[1:]]
    error[0, 1] += .5
    error[1, 0] += .5
    error[0, 0] -= nu
    error[:-1, :-1] += single
    error[1:, 1:] -= weights * single
    error[:-n, :-n] += power
    error[n:, n:] -= power
    return nu + size * max(0., eigvalsh(error)[-1])


def check_reducing_example(a, value, rng):
    """Recover the summand using a phased, complex, unitarily mixed example."""
    n = len(a)
    raw = rng.normal(size=(n+2, n+2)) + 1j*rng.normal(size=(n+2, n+2))
    unitary, _ = np.linalg.qr(raw)
    phase = np.exp(.927j)
    t_matrix = phase * unitary @ block_diag(a, [[0., .3], [0., 0.]]) @ unitary.conj().T
    aligned = phase.conjugate() * t_matrix
    values, vectors = np.linalg.eigh((aligned + aligned.conj().T) / 2)
    assert abs(values[-1] - value) < 2e-12
    orbit = [vectors[:, -1]]
    for _ in range(1, n):
        orbit.append(aligned @ orbit[-1])
    basis, triangular = np.linalg.qr(np.column_stack(orbit))
    assert min(abs(triangular.diagonal())) > 1e-8
    projection = basis @ basis.conj().T
    assert norm(aligned @ projection - projection @ aligned) < 1e-11


def check_rational_bounds():
    for n in (2, 3, 4, 6):
        for t in (Fraction(1, 1000), Fraction(1, 100)):
            _, r, _, value = polynomial_guess(n, float(t))
            upper = rational_orbit_bound(n, t, r, value)
            lower = rational_lower_bound(n, t)
            assert 0 < upper-lower < Fraction(1, 10**9), (n, t, lower, upper)
            gap = float(upper) - value
            assert float(lower) <= value <= float(upper), (n, t, value)
            print(f"n={n} t={float(t):g} candidate={value:.12f} "
                  f"upper-candidate={gap:.3g} certified width={float(upper-lower):.3g}")


def check_matrices():
    rng = np.random.default_rng(413275)
    for n in (2, 3, 4, 6):
        endpoint, c = candidate(n, 0.)
        check_reducing_example(endpoint, c, rng)
        for t in (.001, .01):
            a, value = candidate(n, t)
            check_reducing_example(a, value, rng)
            assert abs(value - polynomial_guess(n, t)[-1]) < 1e-12
            if has_sdp:
                upper = orbit_upper_bound(n, t, 3*n+1)
                assert -1e-10 < upper-value < 5e-8, (n, t, upper, value)
                print(f"n={n} t={t:g} candidate={value:.12f} dual gap={upper-value:.3g}")
            if n == 2:
                root = np.sqrt(1+t)
                assert abs(value - (root-1/(1+root))) < 1e-13
                singular = np.linalg.svd(a, compute_uv=False)
                assert norm(singular - [1., t/(root+1)], np.inf) < 1e-13
        step = 1e-5
        slope = (candidate(n, step)[1] - candidate(n, -step)[1]) / (2*step)
        legendre = eval_legendre(np.arange(n), c)
        expected = 2*(1-c*c)*(legendre @ legendre)/(n+1)
        assert abs(slope - expected) < 3e-9, (n, slope, expected)


if __name__ == "__main__":
    check_rational_bounds()
    if has_scipy:
        check_matrices()
        print("Independent matrix, reduction and derivative checks passed.")
    else:
        print("Optional NumPy/SciPy matrix checks unavailable.")
    if not has_sdp:
        print("Optional CVXPY/Clarabel optimization unavailable. Rational bounds passed.")

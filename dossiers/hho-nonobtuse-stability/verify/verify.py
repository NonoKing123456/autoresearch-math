"""Independent Gate 2A verifier. Run from any directory.

In the regular cover each leaf fixes a lift u and a test w in the scaled
form 4(s,w) - 2(grad w, K^-1 grad w) - (u, Ku), where K=M/c. In the
original Dirichlet functional the test is c*w and the displayed form is
the original one divided by c. The scaled form is concave in (1/c,a/c)
since K is affine there and the inverse quadratic form is the supremum
of affine functions. For barycentric coordinates lambda_i in (a,c),
the image point uses barycentric coordinates lambda_i*c_i/c in
(1/c,a/c). Thus the scaled vertex tests suffice on the entire leaf.

In the thin check the same K^-1 increases with c at fixed k=a/c because
increasing c decreases K. Along k at fixed c, its quadratic forms are
convex. The worst energy is therefore bounded by the two endpoint forms.
"""

import os

# The process pool parallelizes independent degrees.
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["OMP_NUM_THREADS"] = "1"

import argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
from dataclasses import dataclass
from fractions import Fraction as F
from functools import cache
from math import comb, factorial, lcm

import numpy as np
from scipy.linalg import LinAlgError, solve


ZERO = (F(0),)
ONE = (F(1),)
X = (F(0), F(1))
REVERSE = (F(1), F(-1))
PARAMETERS = ((8, 4), (32, 8), (64, 12), (100, 20),
              (160, 28), (240, 36), (340, 48), (480, 60))


def require(condition, message):
    if not condition:
        print("FAIL", message, flush=True)
        raise SystemExit(1)


def add(a, b):
    result = [F(0)] * max(len(a), len(b))
    for i, value in enumerate(a):
        result[i] += value
    for i, value in enumerate(b):
        result[i] += value
    return tuple(result)


def scale(a, scalar):
    return tuple(scalar * value for value in a)


def mul(a, b):
    result = [F(0)] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            result[i + j] += x * y
    return tuple(result)


def derivative(a):
    return tuple(i * a[i] for i in range(1, len(a))) or ZERO


def primitive(a):
    return (F(0),) + tuple(value / (i + 1) for i, value in enumerate(a))


def eval_poly(a, x):
    value = F(0)
    for coefficient in reversed(a):
        value = value * x + coefficient
    return value


@cache
def power(a, degree):
    if degree == 0:
        return ONE
    return mul(a, power(a, degree - 1))


@cache
def jacobi(degree, alpha, beta):
    result = ZERO
    for m in range(degree + 1):
        k = degree - m
        coefficient = (-1)**k * comb(degree + alpha, m) * comb(degree + beta, k)
        result = add(result, scale(mul(power(REVERSE, k), power(X, m)), coefficient))
    return result


def dilate(a, width):
    return tuple(value / width**i for i, value in enumerate(a))


@cache
def integral_weights(n, end):
    moments = [end**(i + 1) / (i + 1) for i in range(n)]
    denominator = lcm(*(v.denominator for v in moments))
    return denominator, tuple(v.numerator * (denominator // v.denominator) for v in moments)


@cache
def integer_poly(a):
    denominator = lcm(*(v.denominator for v in a))
    return denominator, tuple(v.numerator * (denominator // v.denominator) for v in a)


@cache
def product_integral(a, b, end=F(1)):
    # Compute all polynomial moments using one integer numerator.
    left_den, left = integer_poly(a)
    right_den, right = integer_poly(b)
    moment_den, moments = integral_weights(len(a) + len(b) - 1, end)
    numerator = 0
    for i, value in enumerate(left):
        if value:
            numerator += value * sum((v * m for v, m in zip(right, moments[i:])), 0)
    return F(numerator, left_den * right_den * moment_den)


@dataclass(frozen=True)
class Separable:
    # (1-x)^exponent times xpart(x) times tpart(y/(1-x)).
    exponent: int
    xpart: tuple
    tpart: tuple
    stop: F = F(1)

    def gradient(self):
        horizontal = [Separable(self.exponent, derivative(self.xpart), self.tpart, self.stop)]
        if self.exponent:
            horizontal.append(Separable(self.exponent - 1,
                                        scale(self.xpart, -self.exponent), self.tpart, self.stop))
        inner = derivative(self.tpart)
        if inner == ZERO:
            return tuple(horizontal), ()
        require(self.exponent > 0, "singular collapsed-coordinate gradient")
        vertical = Separable(self.exponent - 1, self.xpart, inner, self.stop)
        horizontal.append(Separable(self.exponent - 1, self.xpart, mul(X, inner), self.stop))
        return tuple(horizontal), (vertical,)


@cache
def weight_x(a, exponent):
    return mul(a, power(REVERSE, exponent))


def term_pair(a, b, start, stop):
    end = min(a.stop, b.stop, stop)
    if end <= start:
        return F(0)
    t_integral = product_integral(a.tpart, b.tpart)
    if not t_integral:
        return F(0)
    # dx dy = (1-x) dx dt, so keep the Jacobian in the x moment.
    xpart = weight_x(a.xpart, a.exponent + b.exponent + 1)
    x_integral = product_integral(xpart, b.xpart, end)
    if start:
        x_integral -= product_integral(xpart, b.xpart, start)
    return t_integral * x_integral


def pair(a, b, start=F(0), stop=F(1)):
    return sum((term_pair(left, right, start, stop) for left in a for right in b), F(0))


def gram(left, right, start=F(0), stop=F(1), symmetric=False):
    if not symmetric:
        return [[pair(a, b, start, stop) for b in right] for a in left]
    result = [[F(0) for _ in right] for _ in left]
    for i, a in enumerate(left):
        for j in range(i + 1):
            result[i][j] = result[j][i] = pair(a, right[j], start, stop)
    return result


def energy_grams(horizontal, vertical, start=F(0), stop=F(1)):
    first = gram(horizontal, horizontal, start, stop, symmetric=True)
    third = gram(vertical, vertical, start, stop, symmetric=True)
    cross = gram(horizontal, vertical, start, stop)
    second = [[entry + cross[j][i] for j, entry in enumerate(row)]
              for i, row in enumerate(cross)]
    return first, second, third


def degree_pairs(degree):
    return [(total - j, j) for total in range(degree + 1) for j in range(total + 1)]


def polynomial_basis(degree):
    return [Separable(j, jacobi(i, 2*j + 1, 0), jacobi(j, 0, 0))
            for i, j in degree_pairs(degree)]


def lift(load):
    integral = primitive(load.tpart)
    centered = add(integral, scale(ONE, -eval_poly(primitive(integral), F(1))))
    require(eval_poly(primitive(centered), F(1)) == 0, "vertical lift mean")
    require(derivative(centered) == load.tpart, "vertical lift derivative")
    return Separable(load.exponent + 1, load.xpart, centered)


@cache
def dirichlet_factor(j):
    value = primitive(jacobi(j + 1, 0, 0))
    require(eval_poly(value, F(0)) == 0 and eval_poly(value, F(1)) == 0,
            "Dirichlet factor at endpoints")
    return value


def positive_integer(matrix):
    # Fraction-free symmetric elimination. Each denominator is the preceding
    # leading principal minor, which divides every Bareiss numerator exactly.
    entries = [list(row) for row in matrix]
    previous = 1
    for k in range(len(entries)):
        pivot = entries[k][k]
        if pivot <= 0:
            return False
        for i in range(k + 1, len(entries)):
            factor = entries[i][k]
            for j in range(k + 1, i + 1):
                numerator = pivot * entries[i][j] - factor * entries[j][k]
                entries[i][j], remainder = divmod(numerator, previous)
                require(remainder == 0, "nonexact Bareiss division")
        previous = pivot
    return True


def positive_rational(terms):
    order = len(terms[0][1])
    result = [[sum((coefficient * matrix[i][j] for coefficient, matrix in terms), F(0))
               for j in range(order)] for i in range(order)]
    denominator = lcm(*(v.denominator for row in result for v in row))
    return positive_integer([[v.numerator * (denominator // v.denominator) for v in row]
                             for row in result])


def thin(p, loads, h, ramp):
    lifts = [lift(s) for s in loads]
    full_energy = gram([(w,) for w in lifts], [(w,) for w in lifts], symmetric=True)
    strips = []
    for start, stop, cutoff in ((F(0), ramp, scale(X, 1/ramp)), (ramp, F(1), ONE)):
        tests = []
        for w in lifts:
            factor = scale(primitive(w.tpart), -1)
            require(eval_poly(factor, F(0)) == 0 and eval_poly(factor, F(1)) == 0,
                    "thin test boundary in the vertical coordinate")
            tests.append(Separable(w.exponent + 1, mul(w.xpart, cutoff), factor))
        horizontal, vertical = zip(*(test.gradient() for test in tests))
        # Integration by parts in y gives the load pairing as ramp times w_s w_r.
        weighted = [(Separable(w.exponent, mul(w.xpart, cutoff), w.tpart),) for w in lifts]
        load_gram = gram(weighted, [(w,) for w in lifts], start, stop, symmetric=True)
        direct = gram([(s,) for s in loads], [(v,) for v in tests], start, stop)
        require(load_gram == direct, f"p={p} thin strip load integration by parts")
        strips.append((load_gram, energy_grams(horizontal, vertical, start, stop)))
    for k in (F(0), F(1, 2)):
        c = h*h
        a = c*k
        determinant = 1 - a*a/c
        terms = [(F(-1), full_energy)]
        for load_gram, (xx, xy, yy) in strips:
            terms.extend(((F(4), load_gram), (-2*c/determinant, xx),
                          (2*a/determinant, xy), (-2/determinant, yy)))
        require(positive_rational(terms), f"p={p} thin at c={c}, k={k}")
    print(f"PASS p={p} thin c<={h*h}, k in [0,1/2], two endpoint forms PD", flush=True)


def power_two(exponent):
    return F(2**exponent) if exponent >= 0 else F(1, 2**(-exponent))


def floor_log2(value):
    require(value > 0, "logarithm of nonpositive rational")
    trial = value.numerator.bit_length() - value.denominator.bit_length()
    return trial if value >= power_two(trial) else trial - 1


def magnitude(matrix):
    # All integer centers are strictly inside the signed int64 range.
    return max(int(matrix.max()), -int(matrix.min()))


@dataclass(frozen=True)
class Ball:
    center: np.ndarray
    exponent: int
    error: F

    @classmethod
    def exact(cls, matrix):
        largest = max(abs(entry) for row in matrix for entry in row)
        exponent = floor_log2(largest) - 50 if largest else 0
        unit = power_two(exponent)
        center = np.array([[round(entry / unit) for entry in row] for row in matrix],
                          dtype=np.int64)
        return cls(center, exponent, unit/2 if largest else F(0))

    @classmethod
    def proposal(cls, matrix):
        # Convert IEEE proposals to exact rationals before rounding to dyadics.
        result = cls.exact([[F(float(entry)) for entry in row] for row in matrix])
        return cls(result.center, result.exponent, F(0))

    @property
    def transpose(self):
        return Ball(self.center.T, self.exponent, self.error)

    def floats(self):
        # Used exclusively to propose trial functions.
        return np.ldexp(self.center.astype(np.float64), self.exponent)

    def product(self, other):
        left = self.center
        right = other.center
        inner = left.shape[1]
        x, y = magnitude(left), magnitude(right)
        if x == 0 or y == 0:
            xy_center = np.zeros((left.shape[0], right.shape[1]), dtype=np.int64)
            shift = 0
            rounding = F(0)
        else:
            bits = 26
            base = 1 << bits
            require(x < base**2 and y < base**2 and 2*inner*base**2 < 2**63,
                    "integer product digit bound")
            left_hi, right_hi = left >> bits, right >> bits
            left_lo, right_lo = left & (base - 1), right & (base - 1)
            groups = (left_lo @ right_lo,
                      left_lo @ right_hi + left_hi @ right_lo,
                      left_hi @ right_hi)
            # Bound each shifted group separately, even under cancellation.
            bound = inner * (x + 2*(base - 1)) * (y + 2*(base - 1))
            shift = max(0, bound.bit_length() - 50)
            require((bound >> shift) + 3 < 2**63, "integer product sum bound")
            xy_center = np.zeros_like(groups[0])
            for index, group in enumerate(groups):
                offset = index * bits - shift
                if offset < 0:
                    xy_center += group >> (-offset)
                else:
                    require((magnitude(group) << offset) < 2**61, "left shift overflow")
                    xy_center += group << offset
            rounding = 3 * power_two(self.exponent + other.exponent + shift)
        exponent = self.exponent + other.exponent + shift
        error = inner * (x * power_two(self.exponent) * other.error
                         + y * power_two(other.exponent) * self.error
                         + self.error * other.error) + rounding
        require(magnitude(xy_center) < 2**52, "integer product center bound")
        return Ball(xy_center, exponent, error)

    def congruence(self, proposal):
        return proposal.transpose.product(self.product(proposal))


def certify_combination(terms):
    # Pad the diagonal by a uniform bound on the operator norm of the
    # symmetric entry errors. Keep all scalar multipliers rational.
    order = terms[0][1].center.shape[0]
    coefficients = [weight * power_two(ball.exponent) / 2 for weight, ball in terms]
    error = order * sum((abs(weight)*ball.error for weight, ball in terms), F(0))
    denominator = lcm(error.denominator, *(w.denominator for w in coefficients))
    weights = [w.numerator * (denominator // w.denominator) for w in coefficients]
    diagonal = error.numerator * (denominator // error.denominator)
    centers = [(ball.center + ball.center.T).tolist() for _, ball in terms]
    result = []
    for i in range(order):
        row = [sum((weight * matrix[i][j] for weight, matrix in zip(weights, centers)), 0)
               for j in range(i + 1)]
        row[-1] -= diagonal
        result.append(row)
    return positive_integer(result)


def rescale(matrix, left, right, factor=F(1)):
    return Ball.exact([[left[i] * entry * right[j] * factor
                        for j, entry in enumerate(row)] for i, row in enumerate(matrix)])


def normalize(grams, component_scales):
    xx, xy, yy = grams
    a, b, c = component_scales
    factors = [power_two(-(floor_log2(a*xx[i][i] + c*yy[i][i]) // 2))
               for i in range(len(xx))]
    return tuple(rescale(matrix, factors, factors, factor)
                 for matrix, factor in zip((xx, xy, yy), (a, b, c))), factors


def test_basis(p, width):
    n = 16 if p == 8 else max(7, p + 6)
    primaries = [Separable(j + 2, mul(X, jacobi(i, 2*j + 3, 2)), dirichlet_factor(j))
                 for i, j in degree_pairs(n - 3)]
    if width is None:
        return primaries
    for i in range(5):
        local = mul(mul(X, REVERSE), jacobi(i, 1, 1))
        xpart = dilate(local, width)
        require(eval_poly(xpart, F(0)) == 0 and eval_poly(xpart, width) == 0,
                "strip enrichment continuity")
        primaries.extend(Separable(j + 2, xpart, dirichlet_factor(j), width)
                         for j in range(p + 1))
    return primaries


def weights(a, c, upper, sqrt_upper):
    require(0 <= 2*a <= c <= 1 and c > 0, "invalid triangle metric")
    denominator = 1 - a*a/c
    lift_weights = (upper/c, a*sqrt_upper/c, F(1))
    test_weights = (c/(upper*denominator), -a/(sqrt_upper*denominator), 1/denominator)
    return lift_weights, test_weights


def assemble(p, upper, sqrt_upper, loads, lift_grams):
    width = min(F(1, 4), 3*sqrt_upper) if upper < 1 else None
    tests = test_basis(p, width)
    horizontal, vertical = zip(*(test.gradient() for test in tests))
    test_grams = energy_grams(horizontal, vertical)
    lift_balls, lift_scaling = normalize(lift_grams, (1/upper, 1/sqrt_upper, F(1)))
    test_balls, test_scaling = normalize(test_grams, (upper, sqrt_upper, F(1)))
    load_scaling = lift_scaling[-len(loads):]
    exact_rhs = gram([(test,) for test in tests], [(s,) for s in loads])
    rhs = rescale(exact_rhs, test_scaling, load_scaling)
    return lift_balls, test_balls, rhs


def matrix_sum(balls, coefficients):
    result = np.zeros_like(balls[0])
    for ball, weight in zip(balls, coefficients):
        result += float(weight) * ball
    return (result + result.T) / 2


def certify_triangle(vertices, upper, sqrt_upper, balls, proposals_data):
    lift_balls, test_balls, rhs = balls
    float_lift, float_tests, float_rhs = proposals_data
    a, c = tuple(sum((point[i] for point in vertices), F(0))/3 for i in range(2))
    lift_weights, test_weights = weights(a, c, upper, sqrt_upper)
    numeric_lift = matrix_sum(float_lift, lift_weights)
    numeric_test = matrix_sum(float_tests, test_weights)
    load_count = float_rhs.shape[1]
    shift_count = numeric_lift.shape[0] - load_count
    try:
        lifts = -solve(numeric_lift[:shift_count, :shift_count],
                       numeric_lift[:shift_count, shift_count:], assume_a="pos")
        tests = solve(numeric_test, float_rhs, assume_a="pos")
    except LinAlgError:
        return False
    if not np.all(np.isfinite(lifts)) or not np.all(np.isfinite(tests)):
        return False
    # Freeze the proposals at the centroid. The appended identity applies the
    # original vertical lift to the same scaled load coordinates as the test.
    lift = Ball.proposal(np.vstack((lifts, np.eye(load_count))))
    require(lift.exponent <= 0 and np.array_equal(
        lift.center[shift_count:], np.eye(load_count, dtype=np.int64) << (-lift.exponent)),
        "rounding preserved the lift's divergence")
    test = Ball.proposal(tests)
    # A failed floating-point screen can request subdivision. All accepted
    # leaves still go through the integer certificate at every vertex.
    trial_load = tests.T @ float_rhs
    trial_lift = np.vstack((lifts, np.eye(load_count)))
    energies = [(trial_lift.T @ gram @ trial_lift) for gram in float_lift]
    stiffnesses = [(tests.T @ gram @ tests) for gram in float_tests]
    for a, c in vertices:
        lift_weights, test_weights = weights(a, c, upper, sqrt_upper)
        screen = 2*(trial_load + trial_load.T) - matrix_sum(energies, lift_weights)
        screen -= 2 * matrix_sum(stiffnesses, test_weights)
        try:
            np.linalg.cholesky(screen)
        except np.linalg.LinAlgError:
            return False
    rhs_product = test.transpose.product(rhs)
    lift_energy = [matrix.congruence(lift) for matrix in lift_balls]
    test_energy = [matrix.congruence(test) for matrix in test_balls]
    for a, c in vertices:
        lift_weights, test_weights = weights(a, c, upper, sqrt_upper)
        terms = [(F(4), rhs_product)]
        terms.extend((-weight, matrix) for weight, matrix in zip(lift_weights, lift_energy))
        terms.extend((-2*weight, matrix) for weight, matrix in zip(test_weights, test_energy))
        if not certify_combination(terms):
            return False
    return True


def split(vertices):
    a, b, c = vertices
    ab, bc, ca = (tuple((v + w)/2 for v, w in zip(first, second))
                  for first, second in ((a, b), (b, c), (c, a)))
    return (a, ab, ca), (ab, b, bc), (ca, bc, c), (ab, bc, ca)


def area2(vertices):
    (a, b), (c, d), (e, f) = vertices
    return abs((c-a)*(f-b) - (e-a)*(d-b))


def coverage(p, h, loads):
    shifts = [potential.gradient() for potential in polynomial_basis(p + 1)[1:]]
    horizontal = [vertical for _, vertical in shifts] + [() for _ in loads]
    vertical = [tuple(Separable(term.exponent, scale(term.xpart, -1), term.tpart)
                      for term in dx) for dx, _ in shifts] + [(lift(s),) for s in loads]
    lift_grams = energy_grams(horizontal, vertical)
    sqrt_upper = F(1)
    bottom = F(1)
    leaves = 0
    maximum_depth = 0
    bands = 0
    while sqrt_upper >= h:
        upper = sqrt_upper**2
        require(upper == bottom, f"p={p} cover bands meet")
        bottom = upper/4
        bands += 1
        v = [(F(0), bottom), (bottom/2, bottom), (upper/2, upper), (F(0), upper)]
        roots = ((v[0], v[1], v[3]), (v[1], v[2], v[3]))
        require(sum((area2(root) for root in roots), F(0)) == (upper**2-bottom**2)/2,
                f"p={p} band area")
        balls = assemble(p, upper, sqrt_upper, loads, lift_grams)
        a_balls, b_balls, rhs = balls
        float_data = ([b.floats() for b in a_balls], [b.floats() for b in b_balls], rhs.floats())
        band_leaves = 0
        for root in roots:
            pending = [(child, 1) for child in split(root)]
            weight = F(0)
            covered_area = F(0)
            while pending:
                vertices, depth = pending.pop()
                require(area2(vertices) == area2(root)/4**depth, f"p={p} subdivision area")
                if certify_triangle(vertices, upper, sqrt_upper, balls, float_data):
                    weight += F(1, 4**depth)
                    covered_area += area2(vertices)
                    band_leaves += 1
                    maximum_depth = max(maximum_depth, depth)
                else:
                    require(depth < 10, f"p={p} no certificate at depth {depth}: {vertices}")
                    pending.extend((child, depth+1) for child in split(vertices))
            require(weight == 1 and covered_area == area2(root), f"p={p} complete root coverage")
        leaves += band_leaves
        print(f"p={p} band [{bottom},{upper}] certified leaves={band_leaves}", flush=True)
        sqrt_upper /= 2
    require(0 < bottom < h*h, f"p={p} positive thin/cover overlap")
    print(f"PASS p={p} cover [{bottom},1], bands={bands}, leaves={leaves}, "
          f"vertex tests={3*leaves}, max depth={maximum_depth}", flush=True)


def triangle_monomial(i, j):
    return F(factorial(i)*factorial(j), factorial(i + j + 2))


def low_degree():
    for i in range(9):
        for j in range(9-i):
            vector = Separable(j, power(X, i), power(X, j))
            require(pair((vector,), (Separable(0, ONE, ONE),)) == triangle_monomial(i, j),
                    "collapsed-coordinate moment vs Cartesian moment")
    dofs = (lambda p: (p+1)*(p+2)//2)
    require(2*dofs(0) == dofs(1)-1, "degree zero equal gradient and vector spaces")
    covariance = [[triangle_monomial(2, 0)-F(1, 18), triangle_monomial(1, 1)-F(1, 18)],
                  [triangle_monomial(1, 1)-F(1, 18), triangle_monomial(0, 2)-F(1, 18)]]
    require(covariance == [[F(1, 36), F(-1, 72)], [F(-1, 72), F(1, 36)]],
            "affine lift covariance")
    determinant = covariance[0][0]*covariance[1][1] - covariance[0][1]**2
    inverse = [[covariance[1][1]/determinant, -covariance[0][1]/determinant],
               [-covariance[0][1]/determinant, covariance[0][0]/determinant]]
    bubble = Separable(2, X, mul(X, REVERSE))
    horizontal, vertical = bubble.gradient()
    bubble_mass = pair((bubble,), (Separable(0, ONE, ONE),))
    bubble_gram = gram((horizontal, vertical), (horizontal, vertical), symmetric=True)
    require(bubble_mass == F(1, 120) and
            [[8640*entry for entry in row] for row in bubble_gram] == inverse
            and 8640*bubble_mass**2 == F(3, 5), "sharp degree-one bubble ratio")
    # Hessian coefficient rows are obtained directly from rho=xy-x^2 y-xy^2.
    rho = {(1, 1): F(1), (2, 1): F(-1), (1, 2): F(-1)}
    def hessian_coefficient(i, j):
        return (-rho.get((i+2, j), F(0))*(i+2)*(i+1),
                -2*rho.get((i+1, j+1), F(0))*(i+1)*(j+1),
                -rho.get((i, j+2), F(0))*(j+2)*(j+1))
    rows = [hessian_coefficient(1, 0), hessian_coefficient(0, 1)]
    kernel = (F(2), F(-1), F(2))
    require(rows[0][2]*rows[1][0] != 0 and rows[0][0] == rows[1][2] == 0 and
            all(sum((r*k for r, k in zip(row, kernel)), F(0)) == 0 for row in rows) and
            sum((r*k for r, k in zip(hessian_coefficient(0, 0), kernel)), F(0)) == 2,
            "bubble stationarity occurs exactly for the equilateral metric")
    print("PASS Cartesian moments, degree zero, sharp 5/3 bubble ratio and equality metric",
          flush=True)


def arithmetic_check():
    # Non-dyadic entries, negative digits, cancellation, and exact dyadic centers.
    left = [[F(1, 13), F(-2, 7), F(5, 3)],
            [F(-500), F(2, 17), F(0)]]
    right = [[F(-1, 11), F(2, 3)],
             [F(3, 13), F(2, 3)],
             [F(1, 70), F(2, 3)]]
    a, b = Ball.exact(left), Ball.exact(right)
    products = ((a, b, left, right), (b.transpose, a.transpose,
                                     list(zip(*right)), list(zip(*left))))
    for first, second, exact_left, exact_right in products:
        product = first.product(second)
        for i, row in enumerate(exact_left):
            for j, column in enumerate(zip(*exact_right)):
                exact = sum((x*y for x, y in zip(row, column)), F(0))
                center = int(product.center[i, j]) * power_two(product.exponent)
                require(abs(exact-center) <= product.error, "integer interval enclosure")
    require(positive_integer([[4], [2, 2]]) and not positive_integer([[4], [2, 1]])
            and not positive_integer([[4], [2, 0]]), "Bareiss sign regression")
    print("PASS integer interval enclosure and Bareiss sign regression", flush=True)


def run_degree(p, section):
    h_den, t_den = PARAMETERS[p-1]
    h, ramp = F(1, h_den), F(1, t_den)
    loads = polynomial_basis(p - 1)
    require(len(loads) == p*(p+1)//2, f"p={p} load basis size")
    for degree in (p-1, p+1):
        basis = polynomial_basis(degree)
        require(all(len(s.xpart) == i+1 and s.xpart[-1] != 0 and
                    len(s.tpart) == j+1 and s.tpart[-1] != 0 and s.exponent == j
                    for s, (i, j) in zip(basis, degree_pairs(degree))),
                f"p={p} triangular basis by highest y-power")
    if section in ("all", "thin"):
        thin(p, loads, h, ramp)
    if section in ("all", "cover"):
        coverage(p, h, loads)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--jobs", type=int, default=1)
    parser.add_argument("--degrees", type=int, nargs="+", default=list(range(1, 9)),
                        choices=range(1, 9))
    parser.add_argument("--section", choices=("all", "thin", "cover"), default="all")
    args = parser.parse_args()
    arithmetic_check()
    low_degree()
    if args.jobs == 1:
        for p in args.degrees:
            run_degree(p, args.section)
    else:
        with ProcessPoolExecutor(max_workers=args.jobs) as pool:
            futures = [pool.submit(run_degree, p, args.section) for p in args.degrees]
            for future in as_completed(futures):
                future.result()
    if args.section == "all" and set(args.degrees) == set(range(1, 9)):
        print("ALL CHECKS PASSED", flush=True)


if __name__ == "__main__":
    main()

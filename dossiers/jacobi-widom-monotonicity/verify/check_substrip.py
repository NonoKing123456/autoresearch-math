"""Exact checks for the Jacobi-weighted Chebyshev sub-strip."""

from dataclasses import dataclass
from fractions import Fraction
from math import factorial, isqrt


DYADIC_SCALE = 2**64
MIDPOINT_COUNT = 2**16


def require(condition, explanation):
    if not condition:
        print(f"FAILED: {explanation}")
        raise SystemExit(1)


@dataclass(frozen=True)
class Interval:
    lo: Fraction
    hi: Fraction

    def __add__(self, other):
        return enclose(self.lo + other.lo, self.hi + other.hi)

    def __neg__(self):
        return Interval(-self.hi, -self.lo)

    def __sub__(self, other):
        return self + (-other)

    def __mul__(self, other):
        products = (self.lo * other.lo, self.lo * other.hi,
                    self.hi * other.lo, self.hi * other.hi)
        return enclose(min(products), max(products))

    def __truediv__(self, other):
        require(other.lo > 0, "division by a nonpositive interval")
        return self * enclose(1 / other.hi, 1 / other.lo)


def point(value):
    value = Fraction(value)
    return Interval(value, value)


def enclose(lo, hi):
    return Interval(Fraction(lo * DYADIC_SCALE // 1, DYADIC_SCALE),
                    Fraction(-(-hi * DYADIC_SCALE // 1), DYADIC_SCALE))


def sqrt_interval(value):
    require(value.lo > 0, "square root argument must be positive")
    lower = isqrt(int(value.lo * DYADIC_SCALE**2))
    upper = isqrt(int(value.hi * DYADIC_SCALE**2)) + 1
    return Interval(Fraction(lower, DYADIC_SCALE), Fraction(upper, DYADIC_SCALE))


def log_between_one_and_two(value):
    require(1 <= value <= 2, "log series argument outside [1, 2]")
    y = (value - 1) / (value + 1)
    terms = 32
    partial = 2 * sum((y**k / k for k in range(1, 2 * terms, 2)), Fraction(0))
    tail = 2 * y**(2 * terms + 1) / ((2 * terms + 1) * (1 - y*y))
    return enclose(partial, partial + tail)


def log_point(value, log_two):
    require(value > 0, "log argument must be positive")
    power = 0
    while value < 1:
        value *= 2
        power -= 1
    while value > 2:
        value /= 2
        power += 1
    return log_between_one_and_two(value) + point(power) * log_two


def log_interval(value, log_two):
    return Interval(log_point(value.lo, log_two).lo, log_point(value.hi, log_two).hi)


def chebyshev_coefficients(degree):
    previous, current = [1], [0, 1]
    for _ in range(1, degree):
        following = [0] + [2 * coefficient for coefficient in current]
        for index, coefficient in enumerate(previous):
            following[index] -= coefficient
        previous, current = current, following
    return current


def evaluate(coefficients, x):
    result = Fraction(0)
    for coefficient in reversed(coefficients):
        result = result * x + coefficient
    return result


def isolate_roots(coefficients):
    degree = len(coefficients) - 1
    grid = [Fraction(index, 64) for index in range(-64, 65)]
    values = [evaluate(coefficients, x) for x in grid]
    roots = []
    for lo, hi, left, right in zip(grid, grid[1:], values, values[1:]):
        if left == 0:
            roots.append(point(lo))
        if left * right < 0:
            for _ in range(60):
                mid = (lo + hi) / 2
                value = evaluate(coefficients, mid)
                if value == 0:
                    lo = hi = mid
                    break
                if left * value > 0:
                    lo, left = mid, value
                else:
                    hi = mid
            roots.append(enclose(lo, hi))
    require(len(roots) == degree and all(a.hi < b.lo for a, b in zip(roots, roots[1:])),
            f"could not isolate all {degree} Chebyshev roots")
    return roots[::-1]


def quotient_coefficients(coefficients, root):
    # Synthetic division, returned with the highest coefficient first.
    quotient = [point(coefficients[-1])]
    for coefficient in coefficients[-2:0:-1]:
        quotient.append(point(coefficient) + root * quotient[-1])
    return quotient


def evaluate_with_derivative(coefficients, x):
    value, derivative = point(0), point(0)
    for coefficient in coefficients:
        derivative = derivative * x + value
        value = value * x + coefficient
    return value, derivative


def bound_from_interpolation(m, log_two):
    # A = R/sin(theta) is the Lagrange interpolant
    # -sum_i h(x_i) T_m(x)/(m (x-x_i)). Its top coefficient is zero by reflection.
    coefficients = chebyshev_coefficients(m)
    roots = isolate_roots(coefficients)
    one = point(1)
    h = [log_interval(one + x, log_two) - log_interval(one - x, log_two) for x in roots]
    interpolant = [point(0) for _ in range(m)]
    for x, sample in zip(roots, h):
        factor = -sample / point(m)
        for index, coefficient in enumerate(quotient_coefficients(coefficients, x)):
            interpolant[index] = interpolant[index] + factor * coefficient
    require(interpolant[0].lo <= 0 <= interpolant[0].hi,
            f"leading interpolation coefficient for m={m} must enclose zero")
    interpolant[0] = point(0)  # Exact by the symmetry of h and the nodes.

    result = point(0)
    for j, (x, sample) in enumerate(zip(roots, h)):
        sine_squared = one - x*x
        sine = sqrt_interval(sine_squared)
        value, derivative = evaluate_with_derivative(interpolant, x)
        normalized_slope = (point(-2) / sine + point((-1)**j) * (
            x * value - sine_squared * derivative)) / point(m)
        result = result + normalized_slope * normalized_slope - sample * sample
    return result / point(2)


def bound_integral(m, odd_frequency):
    # u = t**m makes the integrand m*(t**p+t**q)/(1+t**r) rational.
    r = 2*m
    p, q = r - odd_frequency - 1, r + odd_frequency - 1
    n = MIDPOINT_COUNT
    denominator = 2*n
    denominator_r = denominator**r
    numerator_multiplier = denominator**(q-p)
    denominator_multiplier = denominator**(q-r)
    total = 0
    for numerator in range(1, denominator, 2):
        top = m * (numerator**p * numerator_multiplier + numerator**q)
        bottom = denominator_multiplier * (denominator_r + numerator**r)
        total += DYADIC_SCALE * top // bottom

    # Bound the second derivative by differentiating the numerator and the reciprocal.
    second_derivative = (m * (p*(p-1) + q*(q-1)) + 2*m*(p+q)*r
                         + 2*m * (2*r*r + r*(r-1)))
    midpoint_error = Fraction(second_derivative, 24*n*n)
    return enclose(Fraction(total, n * DYADIC_SCALE) - midpoint_error,
                   Fraction(total + n, n * DYADIC_SCALE) + midpoint_error)


def bound_from_integral(m):
    result = point(0)
    for ell in range(1, m, 2):
        g = bound_integral(m, ell)
        s = point(Fraction(ell, m))
        result = result + point(2)*g - s*(point(2)-s)*g*g
    return (point(4)*result + point(1-(-1)**m)) / point(m)


def decimal_interval(value, digits=12):
    scale = 10**digits
    lo = value.lo * scale // 1
    hi = -(-value.hi * scale // 1)

    def format_integer(integer):
        sign = "-" if integer < 0 else ""
        whole, fractional = divmod(abs(integer), scale)
        return f"{sign}{whole}.{fractional:0{digits}d}"

    return f"[{format_integer(lo)}, {format_integer(hi)}]"


def check_quadratic_margins(bounds, source):
    threshold, tail_threshold = Fraction(441, 200), Fraction(89, 40)
    for m in range(2, 6):
        cross_difference = point(m+1)*bounds[m] - point(m)*bounds[m+1]
        require(cross_difference.hi < threshold,
                f"{source} m={m} enclosure {decimal_interval(cross_difference)} exceeds {threshold}")
        print(f"{source} m={m}: {decimal_interval(cross_difference)} < {threshold}")
    require(bounds[6].lo > tail_threshold,
            f"{source} m=6 enclosure {decimal_interval(bounds[6])} falls below {tail_threshold}")
    print(f"{source} B_6: {decimal_interval(bounds[6])} > {tail_threshold}")


def check_remainder_constants():
    epsilon = Fraction(1, 10**12)
    require(sum((Fraction(6**k, factorial(k)) for k in range(9)), Fraction(0)) > 288,
            "endpoint logarithm bound")
    h, h1, h2, k, k1 = 12, 48, 576, 30, 120
    r, r1, r2 = (2*h*5*6**order for order in range(3))
    slope = h1 + r1
    c = k + Fraction(h*h, 2) + Fraction(slope*slope, 2*2**2)
    require(c < 75000, "second-order interpolation data bound")
    s, s1 = 2*10**6, 10**7
    require(4*c*5 < s and 4*c*5*6 < s1, "second-order interpolation bounds")

    q_perturbation = epsilon*r + epsilon**2*s
    require(q_perturbation < Fraction(1, 2), "trial sign and magnitude on windows")
    require(r1 + epsilon*s1 + 2*(h1 + epsilon*k1) < 1000,
            "stationary equation perturbation bound")
    require(1000*epsilon < 1 and epsilon*Fraction(1000, 2) < Fraction(1, 24),
            "stationary point radius fits all windows")
    require(epsilon*Fraction(slope, 2**2) < Fraction(1, 24), "sample shifts fit all windows")

    require(h + epsilon*k <= 13 and 13*epsilon <= Fraction(1, 2), "exponential bounds")
    exponential_remainder = Fraction(13**3, 3) + h*k + epsilon*Fraction(k*k, 2)
    require(exponential_remainder < 2000, "exponential expansion remainder")
    quadratic_weight = k + Fraction(h*h, 2)
    product_remainder = 2*2000 + h*s + quadratic_weight*r + epsilon*quadratic_weight*s
    require(product_remainder < 10**8, "trial expansion remainder")
    require(h2 + 2*h1*6 + h*6**2 + r2 < 6000, "first-order term second derivative")
    require(k1 + h*h1 + 6*quadratic_weight + h1*r + h*r1 + s1 < 2*10**7,
            "second-order term first derivative")

    taylor_remainder = 36*500**3 + 3000*500**2 + 2*10**7*500 + 10**8
    require(taylor_remainder < 2*10**10, "two-sided norm remainder")
    print(f"Two-sided remainder: {taylor_remainder} < {2*10**10} times epsilon^3")


def check_uniform_signs(log_two):
    eps_max = Fraction(1, 10**16)
    eta_min, eta_max = Fraction(221, 100), Fraction(111, 50)
    require(log_two.lo > Fraction(1, 2) and 2*eta_max < 5 and 5*eps_max < 1
            and eps_max < Fraction(1, 2), "mixed endpoint exponents")
    first_margin = (eta_min - Fraction(441, 200)) / (5*6) - 4*10**10*eps_max
    require(first_margin > 0, "uniform positivity of the four successive gaps")

    require(eta_max*eps_max**2 < Fraction(1, 2) and eta_max**2 < 6,
            "comparison exponential remainder bound")
    tail_margin = (Fraction(89, 40) - eta_max) / 6 - 2*10**10*eps_max - 6*eps_max**2
    require(tail_margin > 0, "uniform positivity of the gap to the limit bound")
    print(f"Uniform gap coefficient after error budget: > {first_margin} for W_1 through W_5")
    print(f"Uniform gap coefficient after error budget: > {tail_margin} for W_5 - L")


def main():
    log_two = log_between_one_and_two(Fraction(2))
    interpolated = {m: bound_from_interpolation(m, log_two) for m in range(2, 7)}
    integrated = {m: bound_from_integral(m) for m in range(2, 7)}
    check_quadratic_margins(interpolated, "Interpolation")
    check_quadratic_margins(integrated, "Integral")
    for m in range(2, 7):
        require(max(interpolated[m].lo, integrated[m].lo) <= min(interpolated[m].hi, integrated[m].hi),
                f"inconsistent B_{m} enclosures")
    print("Interpolation and integral enclosures overlap for all five B_m")
    check_remainder_constants()
    check_uniform_signs(log_two)
    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    main()

"""Harmonic correction of exact Poisson polynomials on the ellipse.

For the real-order argument, writing beta_j = integral_E psi_j gives
<U_1, psi_j> = beta_j/lambda_j. The diagonal Dirichlet heat kernel at
time t is at most exp(-lambda_1*t/2) times the same kernel at t/2, which
is bounded by 1/(2*pi*t). Integrating t times the resulting bound
gives sum_j psi_j(0)^2/lambda_j^2 <= 1/(pi*lambda_1). Cauchy-Schwarz
then gives the weighted absolute mass bound at p=2 tested below.
This bound permits integration of the survival series for p>=2 and
termwise differentiation locally for p>2. The two derivatives contribute
(log r_j)^2, with sup_{0<r<=1} r^s*(log r)^2 = 4/(s*e)^2 for s>0.
A uniform second derivative bound M yields interpolation error <= M*h^2/8
on an interval of length h.
"""

from fractions import Fraction
from math import comb, factorial

from exact_tools import (
    certify_box, combine, decimal_bound, endpoint_substitution, laplacian,
    multiply, pi_interval, require,
)

F = Fraction
A = F(3)
ONE = {(0, 0): F(1)}
U = {(1, 0): 1}
H = {(0, 0): 1, (1, 0): -1}
BOUNDARY = {(0, 0): 1, (1, 0): -1, (0, 1): -1}


def trace(poly, degree):
    """Coefficient list in u after v=1-u."""
    coefficients = [F(0)] * (degree+1)
    for (i, j), value in poly.items():
        for k in range(j+1):
            coefficients[i+k] += value * (-1)**k * comb(j, k)
    return coefficients


def harmonic_basis(maximum):
    # Re((x+iy)^(2k))/3^(2k), with u=x^2/9 and v=y^2.
    basis = [
        {(k-j, j): F((-1)**j * comb(2*k, 2*j), 9**j)
         for j in range(k+1)}
        for k in range(maximum+1)
    ]
    traces = [trace(poly, k) for k, poly in enumerate(basis)]
    for k, (poly, boundary_values) in enumerate(zip(basis, traces)):
        require(not laplacian(poly, A) and boundary_values[k] > 0,
                f"harmonic basis and triangular trace at degree {k}")
    return basis, traces


def particular_solution(source, degree):
    """Build the v-layers by solving -Delta P=source with P(u,0)=0."""
    previous = {}
    result = {}
    for j in range(degree):
        layer_source = {(i, 0): value for (i, height), value in source.items() if height == j}
        numerator = combine((-1, layer_source), (-1, laplacian(previous, A)))
        previous = {
            (i, 0): value / F((2*j+2)*(2*j+1))
            for (i, _), value in numerator.items()
        }
        result.update({(i, j+1): value for (i, _), value in previous.items()})
    return result


def boundary_quotient(poly, degree):
    """Divide by 1-u-v, whose coefficient of v is -1."""
    quotient = {}
    previous = {}
    for height in range(degree, 0, -1):
        source = {(i, 0): value for (i, j), value in poly.items() if j == height}
        previous = combine((1, multiply(H, previous)), (-1, source))
        quotient.update({(i, height-1): value for (i, _), value in previous.items()})
    require(multiply(BOUNDARY, quotient) == poly, f"boundary division for U_{degree}")
    return quotient


def solve(maximum, quotient_orders):
    basis, traces = harmonic_basis(maximum)
    moments = {0: F(1)}
    quotients = {}
    previous = ONE
    for degree in range(1, maximum+1):
        particular = particular_solution(previous, degree)
        mismatch = trace(particular, degree)
        correction = []
        for k in range(degree, -1, -1):
            coefficient = -mismatch[k] / traces[k][k]
            correction.append((coefficient, basis[k]))
            for i, value in enumerate(traces[k]):
                mismatch[i] += coefficient * value
        solution = combine((1, particular), *correction)
        require(not any(trace(solution, degree)), f"zero boundary trace for U_{degree}")
        require(combine((-1, laplacian(solution, A)), (-1, previous)) == {},
                f"Poisson equation for U_{degree}")
        moments[degree] = solution.get((0, 0), F(0))
        if degree in quotient_orders:
            quotients[degree] = boundary_quotient(solution, degree)
        previous = solution
    print(f"Poisson equations and zero boundary traces verified for U_1 through U_{maximum}")
    return moments, quotients


def positive_on_triangle(poly, label):
    # The rectangle pullback (z,w) -> (z, (1-z)w) covers the simplex.
    # Tensor control values then bound the pullback, including on the boundary.
    minimum, _, leaves = certify_box(
        endpoint_substitution(poly, U, H), F(1,10**24), None, label
    )
    print(f"{label}: >= {decimal_bound(minimum, 15)} ({leaves} boxes)")


def fourth_moment(moments, q):
    expected = F(53682309415809, 3059106412544000)
    require(moments[4] == expected, "fourth moment exact value")
    print(f"U_4(0) = {moments[4]}")
    lower = F(388, 125)
    positive_on_triangle(q[8], "P_8")
    positive_on_triangle(combine((1, q[7]), (-lower, q[8])), "P_7 - (388/125) P_8")
    # Integrate the inequalities against the positive first eigenfunction,
    # using self-adjointness of -Delta and the checked Poisson equation.
    bound = lower**4 * moments[4]
    require(bound > F("1.627"), "fourth moment normalized lower bound")
    print(f"lambda_1 >= {lower}; B_4(E) >= {decimal_bound(bound)} > 1.627")


def real_orders(moments, q, pi_lower):
    a, b = F("3.108"), F("3.109")
    positive_on_triangle(q[13], "P_13")
    positive_on_triangle(combine((1, q[12]), (-a, q[13])), "P_12 - 3.108 P_13")
    positive_on_triangle(combine((b, q[13]), (-1, q[12])), "3.109 P_13 - P_12")
    print("3.108 < lambda_1 < 3.109")
    require(q[1] == {(0, 0): F(9, 20)}, "torsion polynomial")
    # Under x=3r cos(theta), y=r sin(theta), the Jacobian is 3r.
    # After s=r^2, the integral divided by pi is 3*c^2*int_0^1 (1-s)^2 ds.
    torsion = q[1][0, 0]
    radial_integral = sum((F((-1)**k * comb(2, k), k+1) for k in range(3)), F(0))
    squared_norm_over_pi = 3 * torsion**2 * radial_integral
    require(squared_norm_over_pi == F(81, 400), "ellipse torsion squared L2 norm")
    # The diagonal heat kernel bound gives sum psi_j(0)^2/lambda_j^2
    # <= 1/(pi*lambda_1). Cauchy-Schwarz then yields this squared mass.
    absolute_mass_bound = F("2.47")
    require(squared_norm_over_pi * b**3 < absolute_mass_bound**2,
            "absolute mass < 2.47 from (9/20)*lambda_1^(3/2)")
    print("||U_1||_2^2 = 81*pi/400; weighted absolute mass < 2.47")
    # The next even-even mode on the rectangle is the cheaper of the
    # two first one-axis excitations.
    gap_lower = pi_lower**2/4 * min(F(9, 9)+1, F(1, 9)+9)
    rho = F("0.631")
    require(gap_lower == pi_lower**2/2 and b < rho * gap_lower, "nonground ratio bound")
    require(a**20 * moments[20] > F("1.665"), "B(20) lower bound")
    c1_lower = F("1.664")
    tail_mass = F("0.806")
    require(F("1.665") - absolute_mass_bound * rho**18 > c1_lower
            and absolute_mass_bound - c1_lower == tail_mass,
            "ground coefficient and nonground mass")
    print(f"r_j < 0.631 for nonground even-even modes; B(20) >= "
          f"{decimal_bound(a**20 * moments[20])} > 1.665; c_1 > 1.664")

    late_bound = c1_lower - tail_mass * rho**7
    require(late_bound > F("1.623"), "tail bound for p >= 9")
    endpoint = F("1.6373")
    integer_bounds = [a**n * moments[n] for n in range(4, 10)]
    require(min(integer_bounds) > endpoint, "all integer bounds from p=4 to p=9")
    # e is strictly greater than this rational Taylor partial sum.
    e_lower = sum((F(1, factorial(k)) for k in range(8)), F(0))
    interpolation_bound = endpoint - tail_mass/(8*e_lower**2)
    require(interpolation_bound > F("1.623"), "curvature interpolation for 4 <= p <= 9")
    print(f"min integer lower bound (4 through 9) >= {decimal_bound(min(integer_bounds))}; "
          f"B(p) > {decimal_bound(interpolation_bound)} for 4 <= p <= 9; "
          f"B(p) > {decimal_bound(late_bound)} for p >= 9")
    require(16/pi_lower**2 < F("1.623"), "all positive real orders square cap")


def crossing_extension(moments, pi_upper):
    # The document also makes ancillary comparisons below order 4.
    a, b = F("3.108"), F("3.109")
    for n in (1, 2, 3):
        square = 16/pi_upper**2 * (1-F(2, 3*5**n)+F(1, 9*9**n))
        require(square > b**n * moments[n], f"square > ellipse at integer order {n}")
    print("Square exceeds the ellipse at orders 1, 2, 3")
    coefficients = [F(1)]
    for k in range(1, 33):
        coefficients.append(coefficients[-1] * (F(k-1)-F(3, 2))/k)
    require(all(value > 0 for value in coefficients[2:]), "positive binomial remainder terms")
    remainder = -sum(coefficients, F(0))
    require(remainder > 0, "positive binomial remainder bound")
    power_moments = [a**n * moments[n] for n in range(2, 35)]
    polynomial_value = sum(
        (coefficient * sum(
            ((-1)**h * comb(k, h) * power_moments[h] for h in range(k+1)), F(0))
         for k, coefficient in enumerate(coefficients)), F(0)
    )
    half_bound = polynomial_value-F("0.806")*remainder
    require(half_bound > F("1.623"), "half-integer lower bound")
    e_lower = sum((F(1, factorial(k)) for k in range(8)), F(0))
    curvature_cap = F("0.196")
    require(F("0.806") * 4 / (F(3, 2)**2 * e_lower**2) < curvature_cap,
            "curvature between 7/2 and 4")
    # Express the interpolation bound as C+L*x+K*x^2 with x=2*(p-7/2).
    k = curvature_cap/8
    l = F("1.6373")-F("1.623")-k
    minimum = F("1.623")-l**2/(4*k)
    require(minimum > 16/F("3.1415")**2, "quadratic minimum exceeds square cap")
    print(f"B(7/2) > {decimal_bound(half_bound)}; interpolation minimum >= "
          f"{decimal_bound(minimum)} > 16/(3.1415)^2")


def main():
    pi_lower, pi_upper = pi_interval()
    moments, q = solve(34, {1, 7, 8, 12, 13})
    fourth_moment(moments, q)
    real_orders(moments, q, pi_lower)
    crossing_extension(moments, pi_upper)
    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    main()

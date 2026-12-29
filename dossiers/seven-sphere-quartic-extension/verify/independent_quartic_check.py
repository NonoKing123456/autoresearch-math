"""Exact algebra and normalization checks for the S^7 quartic inequality."""

from collections import Counter
from fractions import Fraction
from itertools import combinations, permutations, product
from math import factorial, prod


DIMENSION = 8
ZERO = Fraction(0)


def require(condition, message):
    if not condition:
        print(f"FAIL: {message}")
        raise SystemExit(1)


def add(*polynomials):
    length = max(map(len, polynomials))
    return tuple(
        sum((p[i] for p in polynomials if i < len(p)), ZERO)
        for i in range(length)
    )


def scale(polynomial, multiplier):
    return tuple(multiplier * coefficient for coefficient in polynomial)


def multiply(left, right):
    coefficients = [ZERO] * (len(left) + len(right) - 1)
    for i, a in enumerate(left):
        for j, b in enumerate(right):
            coefficients[i + j] += a * b
    return tuple(coefficients)


def compose(polynomial, inner):
    result = (polynomial[-1],)
    for coefficient in reversed(polynomial[:-1]):
        result = add(multiply(result, inner), (coefficient,))
    return result


def check_pairing_symmetries():
    vertices = tuple(range(4))
    edges = set(combinations(vertices, 2))
    representatives = tuple((0, i) for i in range(1, 4))

    def pairing(edge):
        complement = tuple(vertex for vertex in vertices if vertex not in edge)
        return frozenset((edge, complement))

    weight_indices = {edge: pairing(edge) for edge in edges}
    require(
        set().union(*(pairing(edge) for edge in representatives)) == edges
        and len(set(weight_indices.values())) == 3,
        "the three complementary pairings do not cover the six pair terms",
    )
    for permutation in permutations(vertices):
        permuted = {
            edge: tuple(sorted(permutation[i] for i in edge)) for edge in edges
        }
        for edge in edges:
            require(
                frozenset(permuted[p] for p in weight_indices[edge])
                == weight_indices[permuted[edge]],
                f"pairing weight index changes under {permutation} at {edge}",
            )
    orbit = {
        tuple(sorted((permutation[0], permutation[1])))
        for permutation in permutations(vertices)
    }
    require(orbit == edges, "the six weighted terms are not in one orbit")
    swapped = (0, 3, 2, 1)
    require(
        tuple(sorted(swapped[i] for i in (2, 3))) == (1, 2),
        "coordinate swap does not exchange the antipodal masks",
    )
    print("Pairing symmetries: all 24 permutations, six weighted terms, antipodal swap")


def check_kernel():
    weight_parameter = Fraction(4, 7)
    tangent_second_moment = Fraction(1, DIMENSION - 1)
    conditional_factor = (1 + tangent_second_moment) / 2
    require(conditional_factor == Fraction(4, 7), "conditional sum-of-squares factor")

    # Write r = 1-s and q = sr. Then s²+r² = 1-2q and
    # s⁴+r⁴ = (s²+r²)²-2q². The conditional weight before symmetrizing
    # contains r²[1 + weight_parameter*(sr - conditional_factor*r²)].
    sum_of_squares = (1, -2)
    sum_of_fourths = add(multiply(sum_of_squares, sum_of_squares), (0, 0, -2))
    even_part_in_q = scale(
        add(
            multiply(sum_of_squares, (1, weight_parameter)),
            scale(sum_of_fourths, -weight_parameter * conditional_factor),
        ),
        Fraction(1, 2),
    )
    # Substitute q = (1-t²)/4 to obtain every coefficient in the variable t².
    even_part = compose(even_part_in_q, (Fraction(1, 4), Fraction(-1, 4)))
    kernel = scale(even_part, 196)
    require(kernel == (52, 25, -11), f"even kernel numerator is {kernel}")
    baseline = compose(scale(sum_of_squares, Fraction(1, 2)),
                       (Fraction(1, 4), Fraction(-1, 4)))
    require(baseline == (Fraction(1, 4), Fraction(1, 4)), "baseline even kernel")
    print("Kernel: conditional factor 4/7, even numerator in t^2 = (52, 25, -11) over 196")
    return kernel, baseline


def check_coefficient_signs(kernel):
    # Solve R(u)^2=1-u with R(0)=1 for the low coefficients.
    root = [Fraction(1)]
    for n in range(1, 4):
        cross = sum((root[i] * root[n - i] for i in range(1, n)), ZERO)
        root.append((Fraction(-int(n == 1)) - cross) / 2)
    low = multiply(kernel, root)[:4]
    require(low == (52, -1, -30, Fraction(-7, 8)), f"low kernel coefficients {low}")

    # For k=j-3 >= 0, the two consecutive b ratios are the rational functions
    # (2k+1)/(2k+4) and (2k+3)/(2k+6). Clear positive denominators in
    # -c_j/b_(j-2) - 7/4. Coefficient signs prove the bound over the entire tail.
    first_num, first_den = (1, 2), (4, 2)
    second_num, second_den = (3, 2), (6, 2)
    denominator = multiply(first_den, second_den)
    numerator = add(
        scale(multiply(first_num, second_num), kernel[0]),
        scale(multiply(first_num, second_den), kernel[1]),
        scale(denominator, kernel[2] - Fraction(7, 4)),
    )
    require(
        all(p[0] > 0 and p[1] > 0 for p in (first_num, second_num, first_den, second_den)),
        "binomial ratios or tail denominators can be nonpositive",
    )
    require(root[1] < 0, "initial b coefficient must be positive")
    require(
        numerator == (0, 511, 257) and all(c >= 0 for c in numerator),
        f"tail lower bound polynomial is {numerator}",
    )
    print("Signs: c0,c1,c2,c3 = 52,-1,-30,-7/8; all j>=3 certified by 511k+257k^2 >= 0 (k=j-3)")


def area_factor(dimension):
    """Return the rational coefficient and pi exponent for the area of S^dimension."""
    coefficient = Fraction(2)
    pi_exponent = dimension % 2
    for j in range(pi_exponent + 2, dimension + 1, 2):
        coefficient *= Fraction(2, j - 1)
        pi_exponent += 1
    return coefficient, pi_exponent


def beta_with_integer_second_argument(a, b):
    denominator = prod((a + j for j in range(b)), start=Fraction(1))
    return Fraction(factorial(b - 1)) / denominator


def check_normalization(kernel, baseline):
    area6, exponent6 = area_factor(6)
    area7, exponent7 = area_factor(7)
    require(
        (area6, exponent6, area7, exponent7) == (Fraction(16, 15), 3, Fraction(1, 3), 4),
        "sphere area factors",
    )
    # t=cos(theta) reduces the latitude normalization to integral sin^6(theta).
    sine_integral_over_pi = prod((Fraction(j - 1, j) for j in (2, 4, 6)), start=Fraction(1))
    require(
        (area6 / area7) * sine_integral_over_pi == 1 and exponent6 - exponent7 + 1 == 0,
        "latitude probability does not integrate to one",
    )
    moments = tuple(beta_with_integer_second_argument(Fraction(2 * j + 1, 2), 4)
                    for j in range(4))
    normalized_moments = tuple(i / moments[0] for i in moments)
    require(
        normalized_moments == (1, Fraction(1, 9), Fraction(1, 33), Fraction(5, 429))
        and moments[0] == Fraction(32, 35),
        "even latitude moments for the kernel",
    )
    baseline_mass = sum((value * moments[j] for j, value in enumerate(baseline)), ZERO)
    baseline_degree_two = sum(
        (value * (8 * moments[j + 1] - moments[j]) / 7 for j, value in enumerate(baseline)),
        ZERO,
    )
    require(baseline_degree_two / baseline_mass == Fraction(1, 385), "baseline eigenvalue ratio")
    lambda_factor = area6 / area7 * sum((value * moments[j] for j, value in enumerate(kernel)), ZERO)
    require(lambda_factor == Fraction(7168, 45), "lambda_0 times pi")

    # For s=r²/4, r^7 dr=128 s³ ds. The square of the pair density
    # removes one power of s and contributes (1-s)^5.
    gamma_factor = area6 / (2 * area7**2)
    radial_integral = beta_with_integer_second_argument(Fraction(3), 6)
    require(radial_integral == Fraction(1, 168), "radial beta integral")
    q1_radial_factor = 2**7 * area7 * gamma_factor**2 * radial_integral
    q1_kernel_factor = 3 * gamma_factor * lambda_factor / 392
    gamma_exponent = exponent6 - 2 * exponent7
    require(
        q1_radial_factor == q1_kernel_factor
        and exponent7 + 2 * gamma_exponent == gamma_exponent + exponent6 - exponent7 == -6,
        "radial and pairing evaluations of Q(1) differ",
    )
    surface_factor = area7**2 * q1_radial_factor
    require(surface_factor == Fraction(1024, 1575), "a_7^2 Q(1) divided by pi^2")
    sharp_coefficient = 2**DIMENSION * surface_factor
    require(
        sharp_coefficient == Fraction(2**18, 1575) and DIMENSION + 2 * exponent7 - 6 == 10,
        "sharp extension constant",
    )
    print("Normalizations: pi*lambda_0 = 7168/45; baseline ratio = 1/385; radial B(3,6) = 1/168")
    print("Sharp constant: radial and kernel Q(1) agree; coefficient is 262144*pi^10/1575")
    return lambda_factor


def fourth_moment(indices):
    # Normalize independent standard normal coordinates by their common radius.
    powers = Counter(indices).values()
    if any(power % 2 for power in powers):
        return ZERO
    gaussian_moment = prod((prod(range(1, power, 2)) for power in powers))
    return Fraction(gaussian_moment, DIMENSION * (DIMENSION + 2))


def check_deficit(lambda_factor):
    rows = [
        {(i, j, l, l) for l in range(DIMENSION)}
        for i, j in product(range(DIMENSION), repeat=2)
    ]
    require(
        all(len(row) == DIMENSION for row in rows)
        and len(set().union(*rows)) == len(rows) * DIMENSION,
        "tensor contraction does not have disjoint rows of length eight",
    )
    # Each basis element is a sparse matrix mapping an entry to its coefficient.
    basis = [
        {(i, i): 1, (DIMENSION - 1, DIMENSION - 1): -1}
        for i in range(DIMENSION - 1)
    ]
    basis.extend({(i, j): 1, (j, i): 1} for i, j in combinations(range(DIMENSION), 2))
    require(len(basis) == 35, "trace-free symmetric basis size")
    for a, b in product(basis, repeat=2):
        moment = sum(
            (v * w * fourth_moment(ij + kl) for ij, v in a.items() for kl, w in b.items()),
            ZERO,
        )
        frobenius = sum((v * b.get(ij, 0) for ij, v in a.items()), ZERO)
        require(40 * moment == frobenius, f"quadratic moment failed for {a}, {b}")
    coefficient_over_pi = (1 + Fraction(30, DIMENSION)) / lambda_factor
    require(coefficient_over_pi == Fraction(855, 28672), "first deficit coefficient")
    lower_bound_margin = 3 * coefficient_over_pi - Fraction(40, 455)
    require(lower_bound_margin > 0, "second deficit inequality fails the pi > 3 bound")
    print("Deficit: contraction factor 8; all 35x35 quadratic pairings; coefficient 855*pi/28672")
    print(f"Deficit comparison: replacing pi by 3 leaves positive margin {lower_bound_margin}")


def main():
    check_pairing_symmetries()
    kernel, baseline = check_kernel()
    check_coefficient_signs(kernel)
    check_deficit(check_normalization(kernel, baseline))
    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    main()

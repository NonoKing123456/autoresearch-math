from fractions import Fraction


WEIGHT_LIMIT = 4167
MIN_K = 30


def require(condition, detail):
    if not condition:
        print(f"FAIL {detail}", flush=True)
        raise SystemExit(1)


def check_uniform_constants():
    t_max = Fraction(1, 50)
    zeta2_partial = sum((Fraction(1, m**2) for m in range(1, 6)), Fraction(0))
    zeta2_lower = Fraction(13, 8)
    zeta2_upper = Fraction(5, 3)
    zeta4_upper = Fraction(9, 8)
    require(zeta2_lower < zeta2_partial + Fraction(1, 6), "zeta(2) lower")
    require(zeta2_partial + Fraction(1, 5) < zeta2_upper, "zeta(2) upper")
    require(1 + Fraction(1, 16) + Fraction(1, 24) < zeta4_upper, "zeta(4) upper")
    require(WEIGHT_LIMIT * t_max**2 > zeta2_upper, "saddle threshold")

    variance_lower = Fraction(MIN_K - 1, MIN_K) * 2 * zeta2_lower - t_max
    require(variance_lower > Fraction(31, 10), "variance lower")
    require(2 * zeta2_upper == Fraction(10, 3), "variance upper")
    require(6 * zeta2_upper == 10, "third cumulant upper")
    require(24 * zeta4_upper + 16 * t_max + 12 * zeta2_upper < 48,
            "fourth cumulant upper")

    require(Fraction(31, 20) - Fraction(48, 24) / 4 > 1, "short-angle damping")
    require(Fraction(10, 6)**2 * t_max / 2 == Fraction(1, 36), "phase coefficient")
    require(1 - Fraction(9, 5)**6 / 36 > 0, "phase stays nonnegative")
    require(Fraction(9, 5)**2 * t_max < Fraction(1, 4), "short-angle split")
    require(Fraction(7, 2)**2 * t_max < Fraction(1, 4), "middle-tail endpoint")
    cos_lower = Fraction(499, 1000)
    cosh_upper = Fraction(501, 1000)
    require(Fraction(1, 2) - t_max**2 / 24 > cos_lower > Fraction(49, 100),
            "cosine weight")
    require(1 / (2 * (1 - t_max**2)) < cosh_upper, "hyperbolic cosine bound")
    damping = Fraction(23, 50)
    require(cos_lower / (cosh_upper + Fraction(1, 2)) - Fraction(1, MIN_K) > damping,
            "long-angle damping")
    require(damping - Fraction(9, 2) * t_max > 0, "last-tail monotonicity")
    require(50 < 8**2, "square root upper")
    print("UNIFORM CONSTANTS OK | saddle n>=4167 gives t<1/50 | A1 and B1 constants")


def exponential_partial(argument, degree):
    term = Fraction(1)
    total = Fraction(0) + term
    for index in range(1, degree + 1):
        term *= argument / index
        total += term
    return total, term


def decay_interval(argument):
    """Reduce to [0, 1] and use adjacent alternating Taylor sums."""
    require(0 <= argument <= 32, f"decay argument {argument} outside [0, 32]")
    low, last = exponential_partial(-argument / 32, 15)
    high = low - last * argument / (32 * 16)
    require(low > 0, f"decay enclosure at {argument}")
    return low**32, high**32


def central_integral_lower():
    """Integrate the degree-19 Taylor lower bound for exp(-5*u**2/3)."""
    end = Fraction(3, 2)
    coefficient = Fraction(1)
    lower = Fraction(0)
    for index in range(20):
        power = 2 * index + 3
        moment = end**power / power - end**(power + 6) / (36 * (power + 6))
        lower += coefficient * moment
        coefficient *= Fraction(-5, 3 * (index + 1))
    return Fraction(49, 100) * lower


def check_integral_constants():
    # Check the stated certificates and independently bound the same integrals.
    rectangle_lower = Fraction(0)
    left = Fraction(0)
    numerators = (900, 659, 391, 188, 73, 23)
    for index, numerator in enumerate(numerators, start=1):
        right = Fraction(index, 4)
        argument = Fraction(5, 3) * right**2
        floor = Fraction(numerator, 1000)
        series, last = exponential_partial(argument, 20)
        upper = series + last * argument / (21 * (1 - argument / 22))
        require(argument < 22 and floor * upper < 1, f"stated exponential bound {index}")
        decay_low, _ = decay_interval(argument)
        require(floor < decay_low, f"independent exponential bound {index}")
        rectangle_lower += floor * (1 - right**6 / 36) * (right**3 - left**3) / 3
        left = right
    print("EXPONENTIAL FLOORS OK | all 6 supplied floors certified by two bounds")

    central_target = Fraction(3, 50)
    require(Fraction(49, 100) * rectangle_lower > central_target, "stated central integral")
    independent_lower = central_integral_lower()
    require(independent_lower > Fraction(7, 100) > central_target,
            "independently integrated lower polynomial")
    print("CENTRAL INTEGRAL OK | rectangles > 3/50 | integrated polynomial > 7/100")

    first_target = Fraction(21, 1000)
    second_target = Fraction(8, 1000)
    for index, (start, damping, target) in enumerate(
        ((Fraction(9, 5), Fraction(1), first_target),
         (Fraction(7, 2), Fraction(23, 50), second_target)), start=1
    ):
        argument = damping * start**2
        prefactor = (start / (2 * damping) + 1 / (4 * damping**2 * start)) / 2
        positive_series, _ = exponential_partial(argument, 40)
        require(prefactor < target * positive_series, f"stated Gaussian tail {index}")
        _, decay_high = decay_interval(argument)
        require(prefactor * decay_high < target, f"independent Gaussian tail {index}")
    print("GAUSSIAN TAILS OK | first < 21/1000 | second < 8/1000")

    prefactor = 4 * 50**4 * 8
    positive_series, _ = exponential_partial(Fraction(23), 40)
    require(prefactor < first_target * positive_series, "stated last tail")
    _, decay_high = decay_interval(Fraction(23))
    require(prefactor * decay_high < first_target, "independent last tail")
    print("LAST TAIL OK | < 21/1000")
    require(central_target - first_target - second_target - first_target == Fraction(1, 100),
            "combined normalized integral margin")
    print("FOURIER MARGIN OK | I / t^(9/2) > 1/100 throughout 0<t<=1/50")


def ordinary_counts(limit):
    # Marking the weight of a part gives n*p(n) = sum sigma(s)*p(n-s).
    divisor_sums = [0] * (limit + 1)
    for part in range(1, limit + 1):
        for multiple in range(part, limit + 1, part):
            divisor_sums[multiple] += part
    counts = [1]
    weight_terms = tuple(enumerate(divisor_sums))[1:]
    for weight in range(1, limit + 1):
        total = 0
        for index, divisor_sum in weight_terms[:weight]:
            total += divisor_sum * counts[weight - index]
        quotient, remainder = divmod(total, weight)
        require(remainder == 0, f"integer partition count at n={weight}")
        counts.append(quotient)
    return counts


def reciprocal_coefficients(counts, limit):
    # Compute the series inverse by making each positive-degree product term zero.
    inverse = [1]
    for degree in range(1, limit + 1):
        coefficient = 0
        for index in range(degree):
            coefficient -= inverse[index] * counts[degree - index]
        inverse.append(coefficient)
    return [(index, coefficient) for index, coefficient in enumerate(inverse)
            if index > 0 and coefficient != 0]


def regular_counts(counts, inverse_terms, k, limit):
    # For k-regular partitions, expand each multiplicity in base k and assign
    # its digits to the corresponding k-power multiples of the part. This is a
    # bijection with partitions counted by the bounded-multiplicity series P(q)/P(q^k).
    row = counts[:limit + 1]
    for index, coefficient in inverse_terms:
        offset = k * index
        if offset > limit:
            break
        for weight in range(offset, limit + 1):
            row[weight] += coefficient * counts[weight - offset]
    return row


def enumerate_partitions(remaining, minimum_part, excluded_multiple):
    if remaining == 0:
        return 1
    total = 0
    for part in range(minimum_part, remaining + 1):
        if excluded_multiple is None or part % excluded_multiple != 0:
            total += enumerate_partitions(remaining - part, part, excluded_multiple)
    return total


def determinant(counts, n):
    return counts[n] ** 2 - counts[n - 1] * counts[n + 1]


def check_partitions():
    counts = ordinary_counts(WEIGHT_LIMIT)
    inverse_terms = reciprocal_coefficients(counts, WEIGHT_LIMIT // (MIN_K - 1))
    row_29 = regular_counts(counts, inverse_terms, 29, 30)
    row_30 = regular_counts(counts, inverse_terms, 30, 30)
    for k, row in ((None, counts), (29, row_29), (30, row_30)):
        for weight in range(31):
            require(row[weight] == enumerate_partitions(weight, 1, k),
                    f"direct count disagrees at k={k}, n={weight}")
    print("DIRECT COUNTS OK | 93 counts at 0<=n<=30 for ordinary, k=29, and k=30")

    least_ordinary = None
    for n in range(1, WEIGHT_LIMIT):
        value = determinant(counts, n)
        if n <= 25 and n % 2 != 0:
            require(value < 0, f"ordinary determinant at n={n} is {value}, expected negative")
        else:
            require(value > 0, f"ordinary determinant at n={n} is {value}, expected positive")
        if n >= 26 and (least_ordinary is None or value < least_ordinary[0]):
            least_ordinary = value, n
    at_25 = determinant(counts, 25)
    at_29 = determinant(row_29, 29)
    require(at_25 == -2936, f"ordinary determinant at n=25 is {at_25}")
    require(at_29 == -1858, f"k=29 determinant at n=29 is {at_29}")
    print(f"ORDINARY SIGNS OK | 1<=n<=4166 | min for n>=26 is {least_ordinary[0]}"
          f" at n={least_ordinary[1]} | D(25)={at_25}")
    print(f"SHARPNESS OK | D_29(29)={at_29}")

    checked = 0
    least_regular = None
    for k in range(MIN_K, WEIGHT_LIMIT + 1):
        row = regular_counts(counts, inverse_terms, k, WEIGHT_LIMIT)
        for n in range(k - 1, WEIGHT_LIMIT):
            value = determinant(row, n)
            require(value > 0, (k, n, value))
            if least_regular is None or value < least_regular[0]:
                least_regular = value, k, n
            checked += 1
    row_count = WEIGHT_LIMIT - MIN_K + 1
    require(checked == row_count * (row_count + 1) // 2 == 8_563_591,
            f"regular determinant case count is {checked}")
    value, k, n = least_regular
    print(f"REGULAR SIGNS OK | {checked} determinants | min={value} at k={k}, n={n}")


if __name__ == "__main__":
    check_uniform_constants()
    check_integral_constants()
    check_partitions()
    print("ALL CHECKS PASSED")

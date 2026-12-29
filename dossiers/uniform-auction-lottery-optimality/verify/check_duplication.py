"""Expand the prose multipliers using volumes integrated in the total cap."""

from fractions import Fraction
from functools import cache
from itertools import combinations_with_replacement, product
from math import comb

from sympy import QQ
from sympy.polys.rings import ring


MULTIPLIERS = """\
3 1 28 3 0 0
3 2 1 1 1 0
3 2 36 2 0 0
4 1 154 3 1 0 0
4 1 187 4 0 0 0
4 2 534 3 0 0 0
4 3 103 0 2 0 0
4 3 18 1 0 0 1
4 3 346 2 0 0 0
5 1 5555 5 1 0 0 0
5 1 747 6 0 0 0 0
5 2 6129 5 0 0 0 0
5 3 5480 4 0 0 0 0
5 4 76 0 1 2 0 0
5 4 247 0 3 0 0 0
5 4 170 1 0 0 0 2
5 4 696 1 0 0 1 1
5 4 331 1 0 0 2 0
5 4 821 1 0 1 0 1
5 4 635 1 0 1 1 0
5 4 339 1 0 2 0 0
5 4 944 1 1 0 0 1
5 4 618 1 1 0 1 0
5 4 491 1 1 1 0 0
5 4 790 1 2 0 0 0
5 4 348 2 0 0 0 1
5 4 125 2 0 0 1 0
5 4 1436 2 1 0 0 0
5 4 2552 3 0 0 0 0
6 1 43016 3 4 0 0 0 0
6 1 30589 4 3 0 0 0 0
6 1 62282 5 1 1 0 0 0
6 1 99215 5 2 0 0 0 0
6 1 18044 6 0 0 1 0 0
6 1 51420 6 0 1 0 0 0
6 1 20359 6 1 0 0 0 0
6 1 1544 7 0 0 0 0 0
6 2 47978 4 2 0 0 0 0
6 2 217127 5 1 0 0 0 0
6 2 25504 6 0 0 0 0 0
6 3 133655 4 1 0 0 0 0
6 3 59437 5 0 0 0 0 0
6 4 18 0 0 0 0 1 3
6 4 142 1 0 0 0 0 3
6 4 667 1 0 0 0 1 2
6 4 1598 2 0 0 0 0 2
6 4 35140 4 0 0 0 0 0
6 5 41 0 0 0 0 0 3
6 5 132 0 0 0 0 2 1
6 5 11 0 0 0 0 3 0
6 5 63 0 0 0 1 0 2
6 5 527 0 0 0 1 1 1
6 5 51 0 0 0 2 0 1
6 5 123 0 0 1 0 0 2
6 5 361 0 0 1 0 1 1
6 5 393 0 0 1 1 0 1
6 5 250 0 0 3 0 0 0
6 5 9 0 1 0 0 0 2
6 5 349 0 1 0 0 1 1
6 5 199 0 1 0 0 2 0
6 5 667 0 1 0 1 0 1
6 5 84 0 1 0 1 1 0
6 5 120 0 1 0 2 0 0
6 5 850 0 1 1 0 0 1
6 5 521 0 1 1 0 1 0
6 5 66 0 1 1 1 0 0
6 5 490 0 2 0 0 0 1
6 5 361 0 2 0 0 1 0
6 5 247 0 2 0 1 0 0
6 5 496 0 2 1 0 0 0
6 5 601 0 3 0 0 0 0
6 5 478 1 0 0 0 0 2
6 5 839 1 0 0 0 1 1
6 5 498 1 0 0 0 2 0
6 5 860 1 0 0 1 0 1
6 5 975 1 0 0 1 1 0
6 5 446 1 0 0 2 0 0
6 5 1073 1 0 1 0 0 1
6 5 1401 1 0 1 0 1 0
6 5 1798 1 0 1 1 0 0
6 5 396 1 0 2 0 0 0
6 5 1351 1 1 0 0 0 1
6 5 1543 1 1 0 0 1 0
6 5 2129 1 1 0 1 0 0
6 5 1759 1 1 1 0 0 0
6 5 3020 1 2 0 0 0 0
6 5 1157 2 0 0 0 0 1
6 5 1181 2 0 0 0 1 0
6 5 1261 2 0 0 1 0 0
6 5 1240 2 0 1 0 0 0
6 5 7653 2 1 0 0 0 0
6 5 6204 3 0 0 0 0 0
"""


def demand(condition, message):
    if not condition:
        print(f"FAILED {message}")
        raise SystemExit(1)


def volume_by_square_sections(a, b, c):
    """Integrate raw three-coordinate subset bounds via clipped squares."""
    side_caps = [(a, 0), (a + b, -1)]
    sum_caps = [(a + b, 0), (a + b + c, -1)]
    lines = [
        tuple(left - right for left, right in zip(caps[0], caps[1]))
        for caps in (side_caps, sum_caps)
    ]
    for (total, total_slope), (side, side_slope), multiplier in product(
        sum_caps, side_caps, range(3)
    ):
        lines.append((total - multiplier * side, total_slope - multiplier * side_slope))
    points = {Fraction(0), a}
    for intercept, slope in lines:
        if slope:
            root = -intercept / slope
            if 0 < root < a:
                points.add(root)

    def area(x):
        side = min(intercept + slope * x for intercept, slope in side_caps)
        total = min(intercept + slope * x for intercept, slope in sum_caps)
        zero = Fraction(0)
        return (
            max(zero, total) ** 2 / 2
            - max(zero, total - side) ** 2
            + max(zero, total - 2 * side) ** 2 / 2
        )

    points = sorted(points)
    return sum(
        ((right - left) * (area(left) + 4 * area((left + right) / 2) + area(right)) / 6
         for left, right in zip(points, points[1:])),
        Fraction(0),
    )


def check_dimension(n):
    polynomial_ring, *symbols = ring(
        [*(f"x{i}" for i in range(1, n + 1)), "t"], QQ
    )
    variables = symbols[:-1]
    one = polynomial_ring.one
    zero = polynomial_ring.zero
    # Labels 0..n-1 refer to the original entries, n to zero, n+1 to t.
    forms = [sum(variables[i:], Fraction(0)) for i in range(n)] + [zero, symbols[-1]]
    zero_label, trial_label = n, n + 1

    @cache
    def facet(labels):
        """Return (k-1)! times the volume in sum-hyperplane lattice units."""
        size = len(labels)
        if size == 1:
            return one
        if len(set(labels)) == 1:
            return zero
        values = [forms[label] for label in labels]
        total = sum(values, Fraction(0))
        partial = zero
        result = zero
        for split in range(1, size):
            partial += values[split - 1]
            offset = partial * size - total * split
            if offset:
                factor = Fraction(comb(size, split) * comb(size - 2, split - 1), size)
                result += (
                    offset * facet(labels[:split]) * facet(labels[split:]) * factor
                )
        return result

    @cache
    def body(labels):
        """Return k! times the body volume by integrating normalized sections."""
        size = len(labels)
        if size == 0:
            return one
        result = zero
        for position, label in enumerate(labels):
            if label == zero_label:
                continue
            # At total cap S_position + t, all subsequent caps are redundant.
            capped = labels[:position] + (trial_label,) + (
                zero_label,
            ) * (size - position - 1)
            powers = [forms[label] ** degree for degree in range(size + 1)]
            for exponents, coefficient in facet(capped).items():
                degree = exponents[-1] + 1
                monomial = polynomial_ring.from_dict({(*exponents[:-1], 0): coefficient})
                result += monomial * powers[degree] * Fraction(size, degree)
        demand(all(c.denominator == 1 for c in result.values()),
               f"n={n}, nonintegral factorial-scaled volume {labels}")
        return result

    equal_cube = (n - 1,) * n
    simplex = (n - 1,) + (zero_label,) * (n - 1)
    factorial = 1
    for factor in range(2, n + 1):
        factorial *= factor
    demand(body(equal_cube) == factorial * variables[-1] ** n, f"n={n}, cube")
    demand(body(simplex) == variables[-1] ** n, f"n={n}, simplex")
    a, b = forms[0], forms[1]
    demand(body((0, 1)) == 2 * a ** 2 - (a - b) ** 2, f"n={n}, square clip")

    original = tuple(range(n))
    if n == 3:
        count = 0
        for c, b, a in combinations_with_replacement(
            map(Fraction, ("0", "1/3", "2/3", "1", "3/2", "2", "3")), 3
        ):
            coordinates = (a - b, b - c, c)
            computed = Fraction(0)
            for exponents, coefficient in body(original).items():
                term = Fraction(coefficient.numerator, coefficient.denominator)
                for coordinate, exponent in zip(coordinates, exponents[:-1]):
                    term *= coordinate ** exponent
                computed += term
            demand(computed == 6 * volume_by_square_sections(a, b, c),
                   f"clipped square cross-check at {(a, b, c)}")
            count += 1
        print(f"raw 3D subset constraints: {count} exact clipped-square cross-checks", flush=True)

    duplicated = (0,) + original
    difference = (
        (n + 1) ** 2 * body(duplicated[:-1]) * body(original)
        - n ** 2 * body(original[:-1]) * body(duplicated)
    )
    extra_degree = int(n >= 5)
    residual = forms[0] ** extra_degree * difference
    for row in MULTIPLIERS.splitlines():
        order, length, coefficient, *powers = map(int, row.split())
        if order != n:
            continue
        demand(len(powers) == n and min(powers) >= 0 and coefficient > 0,
               f"n={n}, invalid multiplier row")
        suffix = original[-length:]
        inequality = (
            n ** 2 * body(original[:-1]) * body(suffix)
            - length ** 2 * body(original) * body(suffix[:-1])
        )
        multiplier = polynomial_ring.from_dict({(*powers, 0): coefficient})
        residual -= multiplier * inequality

    degree = 2 * n + extra_degree
    for exponents, coefficient in residual.items():
        demand(sum(exponents[:-1]) == degree and exponents[-1] == 0,
               f"n={n}, unexpected exponent {exponents}")
        demand(coefficient >= 0 and coefficient.denominator == 1,
               f"n={n}, coefficient {exponents} = {coefficient}")
    strict_term = residual.get((0,) * (n - 1) + (degree, 0), 0)
    demand(strict_term > 0, f"n={n}, pure x{n} coefficient {strict_term}")
    positive = sum(coefficient > 0 for coefficient in residual.values())
    expected = {3: (26, 144), 4: (165, 2880), 5: (1365, 86400), 6: (8568, 86400)}
    demand((positive, strict_term) == expected[n], f"n={n}, prose summary disagreement")
    print(f"n={n}: {comb(degree+n-1, n-1)} coefficients checked, "
          f"{positive} positive, pure x{n} coefficient {strict_term}", flush=True)


def main():
    for dimension in range(3, 7):
        check_dimension(dimension)
    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    main()

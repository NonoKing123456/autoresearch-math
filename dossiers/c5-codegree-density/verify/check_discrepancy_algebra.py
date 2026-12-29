from fractions import Fraction
from itertools import combinations, product


def check(condition, message):
    if not condition:
        print(f"FAIL: {message}")
        raise SystemExit(1)


def main():
    windows = [{i, (i + 1) % 5, (i + 2) % 5} for i in range(5)]
    check(
        all(any(set(pair) <= window for window in windows) for pair in combinations(range(5), 2)),
        "a pair of positions can be identified by a blow-up projection",
    )
    print("Blow-up projection: all 10 pairs of cycle positions share an edge")

    coefficients = [
        sum((Fraction(1) for subset in product(range(2), repeat=3) if sum(subset) == size), Fraction(0))
        for size in range(4)
    ]
    check(coefficients == [1, 3, 3, 1], "incorrect expansion of the three weight factors")
    variance_coefficient = coefficients[1] - (coefficients[2] + coefficients[3]) / 2
    check(variance_coefficient == 1, "incorrect net variance coefficient")
    print("Weighted-density expansion: 3 linear, 3 quadratic, and 1 cubic term. Net variance coefficient 1")

    ceiling = Fraction(4683, 10000)
    split = Fraction(1, 4)
    bound = ceiling**2 / 4
    small_p_bound = (split**2 + split) / 8
    check(small_p_bound == Fraction(5, 128) < bound, "incorrect bound in the small-p range")
    check(ceiling >= split and 2 * (ceiling + split) - 1 >= 0, "incorrect sign in the large-p range")
    direct_coefficients = (bound - ceiling / 8, Fraction(1, 8), -Fraction(1, 4))
    factored_coefficients = (ceiling * (2 * ceiling - 1) / 8, Fraction(1, 8), -Fraction(1, 4))
    check(direct_coefficients == factored_coefficients, "incorrect large-p factorization")
    check(bound == Fraction(548262225, 10**10), "incorrect final discrepancy constant")
    print(f"Discrepancy algebra: small-p bound {small_p_bound}, final constant {bound}")


if __name__ == "__main__":
    main()

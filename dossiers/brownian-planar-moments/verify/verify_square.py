"""Integrate a rigorous finite upper bound on square survival.

For a start s in [0, 1), couple the processes starting at s and at 0
by reflection at s/2 until they meet, then run them together. Before
meeting, if the process starting at s is in the interval, the process
starting at 0 lies in (s-1, s/2]. Thus survival from s implies survival
from 0. Reflection handles s < 0, and independence applies the
comparison to both square coordinates.
"""

from fractions import Fraction
from itertools import product

from exact_tools import decimal_bound, pi_interval, require


def upper_bound(moment, terms, pi_lower):
    require(terms % 2 == 1, "upper truncation has an odd number of terms")
    modes = [(2*j+1, (-1)**j) for j in range(terms)]
    integral = sum(
        (Fraction(2**moment * sign_n * sign_k,
                  n*k * (n*n+k*k)**moment)
         for (n, sign_n), (k, sign_k) in product(modes, repeat=2)),
        Fraction(0)
    )
    require(integral > 0, "square of the truncation has positive integral")
    return 16 * integral / pi_lower**2


def main():
    pi_lower, pi_upper = pi_interval()
    print(f"Machin bounds: {pi_lower} < pi < {pi_upper}")
    for moment, terms, threshold in (
        (2, 5, Fraction("1.5830")),
        (3, 5, Fraction("1.6140")),
        (4, 1, Fraction("1.623"))
    ):
        bound = upper_bound(moment, terms, pi_lower)
        require(bound < threshold, f"B_{moment}(Q) benchmark")
        print(f"B_{moment}(Q) <= {decimal_bound(bound, upward=True)}"
              f" < {decimal_bound(threshold)} ({terms} survival terms)")
    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    main()

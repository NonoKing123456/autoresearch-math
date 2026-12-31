"""Exact arithmetic checks for the three-claw split in Section 5."""

from collections import defaultdict
from fractions import Fraction
from math import comb, isqrt


def one_star(size):
    return 2 * comb(size - 1, 3)


def two_stars(size):
    if size < 8:
        return 0
    return comb(size - 2, 3) * comb(size - 5, 3)


def count(n, r):
    """Unlabelled count via unordered sets of leaves at fixed centers."""
    assert 0 <= r <= n - 4 and (n - r) % 2 == 0
    a = (n - r) // 2
    b = n - a
    return one_star(a) * two_stars(b) + one_star(b) * two_stars(a)


def shifted_product(shifts):
    # Coefficients in descending order in w of the product of (w - shift).
    coefficients = [1]
    for shift in shifts:
        row = coefficients + [0]
        for j, c in enumerate(coefficients):
            row[j + 1] -= shift * c
        coefficients = row
    return coefficients


def expansion():
    # Q_n(nx)/(2n^9) is a polynomial in 1/n and t=x(1-x). Build it from
    # the shifts and the recurrence for x^j + (1-x)^j.
    powers = [[2], [1]]
    for j in range(2, 7):
        coeff = powers[-1] + [0] * (j // 2 + 1 - len(powers[-1]))
        for i, c in enumerate(powers[-2]):
            coeff[i + 1] -= c
        powers.append(coeff)
    rows = [[0] * 5 for _ in range(10)]
    for i, a in enumerate(shifted_product(range(1, 4))):
        for j, b in enumerate(shifted_product(range(2, 8))):
            u, v = 3 - i, 6 - j
            for l, c in enumerate(powers[abs(u - v)]):
                rows[i + j][min(u, v) + l] += a * b * c
    assert rows[0] == [0, 0, 0, 1, -3]
    assert rows[1] == [0, 0, -6, -3, 42]

    def derivative_at_quarter(row, order):
        for _ in range(order):
            row = [i * c for i, c in enumerate(row) if i]
        return sum(Fraction(c, 4**i) for i, c in enumerate(row))

    assert derivative_at_quarter(rows[0], 1) == 0
    curvature = derivative_at_quarter(rows[0], 2)
    slope = derivative_at_quarter(rows[1], 1)
    assert curvature == Fraction(-3, 4) and slope == Fraction(-15, 16)
    assert -slope / curvature == Fraction(-5, 4)
    # Check the full expansion against direct integer counts.
    for n in range(40, 50):
        for r in range(n % 2, 20, 2):
            t = Fraction(n*n - r*r, 4*n*n)
            scaled = sum(c * n**(9-i) * t**j for i, row in enumerate(rows)
                         for j, c in enumerate(row))
            assert scaled == 108 * count(n, r)


def imbalance_expansion():
    """Derive both slopes directly from the product in n and r."""
    # The even part gives 128 Q_n((n-r)/2). Keys are exponents of n,r.
    product = {(0, 0): 1}
    for sign, shifts in [(-1, range(1, 4)), (1, range(2, 8))]:
        for i in shifts:
            row = defaultdict(int)
            for (p, q), c in product.items():
                row[p+1, q] += c
                row[p, q+1] += sign*c
                row[p, q] -= 2*i*c
            product = row
    B = {(p, q//2): c for (p, q), c in product.items() if q % 2 == 0 and c}
    assert max(q for p, q in B) == 4
    for q, expected in enumerate(([60, -2496, 41520], [-6, 120, 80],
                                  [8, -156], [-3, 42]), start=1):
        degree = max(p for p, j in B if j == q)
        assert degree == [6, 5, 3, 1][q-1]
        assert [B[degree-i, q] for i in range(len(expected))] == expected

    def leading(poly, offset):
        # Substitute the second variable by 5n + w + offset.
        result = defaultdict(int)
        for (p, q), c in poly.items():
            for i in range(q+1):
                for j in range(q-i+1):
                    result[p+i, j] += (c * comb(q, i) * 5**i *
                                       comb(q-i, j) * offset**(q-i-j))
        return {key: c for key, c in result.items() if key[0] >= 4 and c}

    slope = {(p, q-1): q*c for (p, q), c in B.items() if q}
    assert leading(slope, 0) == {(5, 1): -12, (5, 0): -696,
                                 (4, 1): 480, (4, 0): 29120}
    # Expand ((m+1)^(2q) - (m-1)^(2q))/(4m) in m^2 independently.
    secant = defaultdict(int)
    for (p, q), c in B.items():
        for j in range(q):
            term = c * comb(2*q, 2*j+1)
            assert term % 2 == 0
            secant[p, j] += term // 2
    assert leading(secant, -59) == {(5, 1): -12, (4, 1): 480, (4, 0): 1440}
    for n in range(40, 50):
        for r in range(n % 2, 20, 2):
            value = sum(c*n**p*r**(2*q) for (p, q), c in B.items())
            assert value == 128 * 6**3 * count(n, r)


def difference(n, m):
    z = m*m - 5*n + 59
    R = (-n**3*z + n**2*(25*z + 120) + n*(z*z - 222*z - 2280)
         - 14*z*z + 832*z + 10080)
    return 3*m*((n - 5)**2 - m*m)*R


def identity():
    # The factored difference and the direct count difference both have
    # degree at most nine in each variable.
    # All component sizes on this product grid are >= 8, so the binomial
    # counts agree with the corresponding polynomials at every point.
    for n in range(40, 60, 2):
        for m in range(1, 21, 2):
            lhs = 16 * 108 * (count(n, m + 1) - count(n, m - 1))
            assert lhs == difference(n, m), (n, m)


def predicted(n):
    r = isqrt(5*n - 59)
    return r if r % 2 == n % 2 else r + 1


def integer_search():
    exceptions = []
    for n in range(12, 1001):
        values = {r: count(n, r) for r in range(n % 2, n - 3, 2)}
        best = max(values.values())
        winners = [r for r, value in values.items() if value == best]
        if winners != [predicted(n)]:
            exceptions.append(n)
    assert exceptions == [12, 13, 14, 16, 17, 20, 31], exceptions
    print("Exceptions to the rounding rule among splits for 12 <= n <= 1000:", exceptions)
    # At exact distance ties the larger imbalance must strictly win.
    # Test the options on both sides of that midpoint as well.
    for m in (21, 24, 101, 1004, 10**50 + 1, 10**50 + 4):
        n = (m*m + 59) // 5
        assert 5*n - 59 == m*m and predicted(n) == m + 1
        for mid in (m - 2, m, m + 2):
            delta = count(n, mid + 1) - count(n, mid - 1)
            assert 16 * 108 * delta == difference(n, mid)
            assert delta > 0 if mid <= m else delta < 0


if __name__ == "__main__":
    expansion()
    imbalance_expansion()
    identity()
    integer_search()
    print("Expansion, derivatives, adjacent differences and midpoint tests passed.")

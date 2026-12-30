"""Cold audit of the registered conditional theorem. Run with ordinary Python 3."""
from fractions import Fraction
from math import isqrt


def multiply(left, right):
    """Power series product through q^5."""
    return [sum(left[j] * right[n - j] for j in range(n + 1)) for n in range(6)]


def divisors(n):
    return [d for d in range(1, n + 1) if n % d == 0]


def theta_relation():
    # Independent route: four weight-62 cusp forms with leading terms q,...,q^4.
    # E4, E6 generate the level-one modular form ring and 62 - 5*12 = 2.
    e4 = [1] + [240 * sum(d**3 for d in divisors(n)) for n in range(1, 6)]
    e6 = [1] + [-504 * sum(d**5 for d in divisors(n)) for n in range(1, 6)]
    cube = multiply(multiply(e4, e4), e4)
    delta = [Fraction(a - b, 1728) for a, b in zip(cube, multiply(e6, e6))]
    relation = [0, 0, 0, 0, 0, 1]
    for order in range(4, 0, -1):
        series = e6
        for _ in range((62 - 6 - 12 * order) // 4):
            series = multiply(series, e4)
        for _ in range(order):
            series = multiply(series, delta)
        assert series[:order + 1] == [0] * order + [1]
        relation[order] = -sum(a * b for a, b in zip(series, relation))
    assert relation[1:] == [9971610, 309760, 7380, 120, 1]
    return relation


def shell_coefficients(relation):
    # Work backwards from each full norm to every possible height.
    coefficients = {}
    for n in range(1, 6):
        for m in range(-isqrt(4*n), isqrt(4*n) + 1):
            horizontal = 4*n - m*m  # twice the horizontal squared norm
            minimum = 11 if m % 2 else 16
            if horizontal != 0 and horizontal < minimum:
                continue
            weight = 30*m*m - n
            coefficients[horizontal] = coefficients.get(horizontal, 0) + relation[n]*weight
    counts = {0: 1, 11: 2*7140}
    constant = sum(coefficients.pop(norm) * count for norm, count in counts.items())
    assert coefficients == {15: 6240, 16: -250, 19: 50, 20: -5}
    scale = -coefficients.pop(20)
    return [value / scale for value in (constant, *(coefficients[s] for s in (16, 15, 19)))]


def odd_histograms(twice_norm, max_mark):
    """All multiplicities of |2p| = 1,3,... directly from the three moments."""
    solutions = []

    def visit(mark, count, second, fourth, tail):
        if mark == 1:
            if count == second == fourth:
                solutions.append((count, *tail))
            return
        # Every mark consumes at least 1 in the fourth moment.
        upper = min(count, (fourth - count) // (mark**4 - 1))
        for copies in range(upper + 1):
            visit(mark - 2, count - copies, second - mark**2 * copies,
                  fourth - mark**4 * copies, (copies, *tail))

    visit(max_mark, 7140, 660*twice_norm, 180*twice_norm**2, ())
    return solutions


def check_counts(b):
    assert odd_histograms(11, 11) == [(7139, 0, 0, 0, 0, 1)]
    assert odd_histograms(15, 5) == [(6825, 300, 15)]
    rows = odd_histograms(19, 7)
    assert len(rows) == 3 and all(n5 + 5*n7 == 10 for _, _, n5, n7 in rows)
    # Unit coefficient tests in the order (constant, a, c, d). Transfer the
    # marked counts on K8, U(15/2), U(19/2) before subtracting the union bound.
    lower = []
    for i, total in enumerate(b):
        unit, a, c, d = (int(i == j) for j in range(4))
        k8_twos = 20*a - 6*15*c
        threes = 10*d - 5*k8_twos
        fours = 300*c
        # A pair of different indices has two opposed signed-generator sums of norm 10.
        exceptional = 7140*7139*unit
        lower.append(total - threes - fours - exceptional)
    assert lower == [2*781_692_912, 50, 498, 0]
    inside = (45*10**2 - 330*10) // (2**4 - 2**2)
    outside_nonzero = 7140 - inside - 4140
    assert inside == 100
    assert 330*10 - 4*inside == 45*10**2 - 16*inside == outside_nonzero == 2900
    # Enumerate even outside sign sums, including zero and the Cauchy endpoints.
    assert [s for s in range(-100, 101, 2) if (s*s - 40**2)**2 == 0] == [-40, 40]


def cap(size, projection, norm):
    return 2*(projection*size)**2 <= norm*size*(10 + size)


def intersection_candidates():
    # Maximize the possible sum on the symmetric difference for EACH size.
    # Baseline 1, upgrading to 2 costs 1 moment unit, upgrading to 3 costs 6.
    candidates = []
    for t in range(7):
        norm = 20 - 2*t
        budget = (45*norm**2 - 330*norm) // 12
        for k in range(50, 101):
            for minus in range(k + 1):
                plus = k - minus
                if not (cap(plus, 4, 20 + 2*t) and cap(minus, 4, norm)):
                    continue
                if minus and plus > 30:
                    continue
                assert minus == 0  # also tests the degree argument at k = 50
                size = 2*(100 - k)
                max_sum = max(
                    size + 2*threes + min(size - threes, budget - 6*threes)
                    for threes in range(min(size, budget // 6) + 1)
                    if cap(threes, 3, norm)
                )
                if max_sum >= 20*norm:
                    candidates.append((k, t))
    # A survivor is only feasibility for these inequalities.
    assert candidates == [(50, 5)]


if __name__ == "__main__":
    relation = theta_relation()
    check_counts(shell_coefficients(relation))
    intersection_candidates()
    print("Independent weight-62 relation, shell histograms, and support count verified.")
    print("For 50 <= overlap <= 100 only (overlap, inner product) = (50, 5) survives.")

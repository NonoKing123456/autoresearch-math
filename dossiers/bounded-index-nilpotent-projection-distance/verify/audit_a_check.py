"""Cold audit. Run with Python 3, with no third-party packages.

For four projections, optimize the least eigenvalue under a rank budget
using principal angles of pairs, Weyl's inequality, and exact linear
elimination. The computation does not use a projection-sum recursion.
Separately, solve the rank-one flag minimax by rational threshold tests.
Audit the additive/product deformation in dimension two by computing the
entire attainable interval of product angles with exact rational arithmetic.
"""

from fractions import Fraction
from itertools import combinations_with_replacement
from math import cos, gcd, pi
from random import Random


def pair_spectrum(r, h, g, offset):
    """Descending affine eigenvalues, each encoded as (constant, index, slope)."""
    count = min(h, g, r - h, r - g)
    indices = range(offset, offset + count)
    # Each 2D principal-angle block has eigenvalues 1+c and 1-c.
    spectrum = (
        [(2, None, 0)] * max(0, h + g - r)
        + [(1, i, 1) for i in indices]
        + [(1, None, 0)] * abs(h - g)
        + [(1, i, -1) for i in reversed(indices)]
        + [(0, None, 0)] * max(0, r - h - g)
    )
    assert len(spectrum) == r
    return spectrum, indices


def eliminate_first(rows):
    """Project a system of non-strict linear inequalities onto later variables."""
    upper = [row for row in rows if row[0] > 0]
    lower = [row for row in rows if row[0] < 0]
    projected = {row[1:] for row in rows if row[0] == 0}
    for pos in upper:
        for neg in lower:
            row = tuple(pos[0] * n - neg[0] * p for p, n in zip(pos[1:], neg[1:]))
            factor = gcd(*row) or 1
            projected.add(tuple(x // factor for x in row))
    return projected


def optimal_bottom(r, ranks):
    """Exact maximum of lambda_min over four projections of the given ranks."""
    first, left = pair_spectrum(r, *ranks[:2], 0)
    second, right = pair_spectrum(r, *ranks[2:], left.stop)
    variables = right.stop
    # Row (coefficients of cosines, coefficient of b, RHS) means <= RHS.
    rows = set()
    for indices in (left, right):
        if not indices:
            continue
        # 1 >= c_first >= ... >= c_last >= 0.
        upper = [0] * (variables + 2)
        upper[indices[0]] = upper[-1] = 1
        rows.add(tuple(upper))
        lower = [0] * (variables + 2)
        lower[indices[-1]] = -1
        rows.add(tuple(lower))
        for i in indices[1:]:
            order = [0] * (variables + 2)
            order[i - 1], order[i] = -1, 1
            rows.add(tuple(order))

    # Weyl gives b <= first_i + second_(r+1-i) for every i. Aligning the
    # two pair sums in opposite eigenvalue order attains the smallest RHS.
    for a, z in zip(first, reversed(second)):
        row = [0] * (variables + 2)
        row[-2], row[-1] = 1, a[0] + z[0]
        for _, i, slope in (a, z):
            if i is not None:
                row[i] -= slope
        rows.add(tuple(row))
    for _ in range(variables):
        rows = eliminate_first(rows)
    # b=0 is always feasible. Projecting the inequalities leaves an exact
    # rational upper endpoint, including when a cosine equals 0 or 1.
    assert all(rhs >= 0 for _, rhs in rows)
    return min(Fraction(rhs, weight) for weight, rhs in rows if weight > 0)


def expected_four(n, r):
    # Closed four-projection spectrum: {2} union {2 +/- 2/j : j >= 1}.
    # For n/r != 2, the last needed j is at most 2r since |n-2r| >= 1.
    values = {Fraction(2)}
    for j in range(1, 2 * r + 1):
        values.update((2 - Fraction(2, j), 2 + Fraction(2, j)))
    return max(a for a in values if a * r <= n)


def check_four():
    tuples = budgets = 0
    examples = {}
    for r in range(1, 10):
        best = [Fraction(0)] * (4 * r + 1)
        for ranks in combinations_with_replacement(range(r + 1), 4):
            value = optimal_bottom(r, ranks)
            budget = sum(ranks)
            best[budget] = max(best[budget], value)
            tuples += 1
        for n in range(1, len(best)):
            best[n] = max(best[n], best[n - 1])
        for n in range(max(4, r), 4 * r + 3):
            value = best[min(n, 4 * r)]
            assert value == expected_four(n, r), (n, r, value)
            if (n, r) in {(7, 6), (11, 7), (8, 5), (16, 8), (17, 7)}:
                examples[n, r] = str(value)
            budgets += 1
    print(f"Four projections: {tuples} rank tuples, {budgets} rank budgets, all exact.")
    print("Selected (n,r) and optimal minimum eigenvalue:", examples)


def rank_one_feasible(k, error):
    # In a scalar flag, the maximal next cumulative mass is
    # min(1, error^2 / (1 - previous)). This is increasing in previous.
    mass = Fraction(0)
    for _ in range(k):
        mass = error**2 / (1 - mass)
        if mass >= 1:
            return True
    return False


def check_rank_one():
    for k in range(4, 33):
        lo, hi = Fraction(1, 2), Fraction(1)
        for _ in range(40):
            mid = (lo + hi) / 2
            if rank_one_feasible(k, mid):
                hi = mid
            else:
                lo = mid
        predicted = 0.5 / cos(pi / (k + 2))
        assert float(lo) - 2e-15 <= predicted <= float(hi) + 2e-15, k
    print("Rank-one minimax: 29 rational brackets, each of width 2^-41.")


def product_angle_interval(widths, time_over_pi):
    """Possible principal angles divided by pi after removing each scalar phase.

    An SU(2) matrix has the form cos(a) I + i sin(a) u.sigma. Varying
    the next axis v allows u.v to range from -1 to 1. Thus multiplying
    angles a and y (in pi units) gives [|a-y|, 1-|1-a-y|]. The union
    over a in a closed interval is connected by continuity.
    """
    lower = upper = Fraction(0)
    for width in widths:
        angle = time_over_pi * width / 2
        assert 0 <= angle <= 1
        new_lower = max(0, lower - angle, angle - upper)
        new_upper = 1 - max(0, lower - (1 - angle), (1 - angle) - upper)
        lower, upper = new_lower, new_upper
        assert 0 <= lower <= upper <= 1
    return lower, upper


def check_deformation():
    # Each spectrum is given in twentieths. Include scalar lists, a
    # degenerate polygon, strict failures, and traces arbitrarily near
    # the winding cutoff. Random cases use a fixed seed.
    spectra = [
        [(0, 0), (10, 10), (5, 5), (0, 0)],
        [(0, 20), (0, 10), (0, 10), (0, 0)],
        [(0, 20), (0, 10), (0, 9), (0, 0)],
        [(0, 20), (0, 10), (0, 11), (0, 0)],
        [(0, 20)] * 3 + [(0, 0)],
        [(0, 20), (0, 20)] + [(0, 0)] * 3,
        [(20, 20)] * 6,
    ]
    rng = Random(647921)
    for k in range(4, 10):
        for _ in range(75):
            spectra.append([sorted(rng.choices(range(21), k=2)) for _ in range(k)])

    counts = {False: 0, True: 0}
    for eigenvalues in spectra:
        b = Fraction(sum(lo + hi for lo, hi in eigenvalues), 40)
        widths = [Fraction(hi - lo, 20) for lo, hi in eigenvalues]
        # A traceless Hermitian 2-by-2 matrix is a vector in R^3,
        # of length half its spectral width. Closure is exactly the
        # polygon inequality, including the all-scalar case.
        additive = 2 * max(widths) <= sum(widths)
        limit = 2 / max(b, Fraction(1))
        for fraction in (Fraction(1, 10**8), Fraction(2, 3), 1 - Fraction(1, 10**10)):
            time_over_pi = fraction * limit
            assert 0 < time_over_pi < 2 and time_over_pi * b < 2
            lower, upper = product_angle_interval(widths, time_over_pi)
            assert (lower == 0) == additive, (eigenvalues, time_over_pi, lower)
            assert (lower, upper) == product_angle_interval(reversed(widths), time_over_pi)
            counts[additive] += 1
    assert all(counts.values())
    # Negative control outside the hypothesis. Three equal nonzero widths
    # close additively. At s=3*pi/2 the least product angle is pi/4.
    assert product_angle_interval([1, 1, 1, 0], Fraction(3, 2))[0] == Fraction(1, 4)
    print(f"Two-dimensional deformation: {counts[True]} feasible and "
          f"{counts[False]} infeasible exact comparisons; winding control passed.")


if __name__ == "__main__":
    check_four()
    check_rank_one()
    check_deformation()

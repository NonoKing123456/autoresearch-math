from fractions import Fraction as Q
from itertools import product


def check(condition, detail):
    if not condition:
        print(f'FAILED: {detail}')
        raise SystemExit(1)


def polynomial(k, discount, multiplier):
    return multiplier * (k - 1) * discount, -k - multiplier * (k * discount - 1), Q(1)


def evaluate(coefficients, z):
    a, b, c = coefficients
    return (a * z + b) * z + c


def minimum(coefficients, low=Q(0), high=Q(1)):
    a, b, _ = coefficients
    points = [low, high]
    if a > 0 and low <= -b / (2 * a) <= high:
        points.append(-b / (2 * a))
    return min(evaluate(coefficients, point) for point in points)


def overlap_checks(p, q, r):
    mult = Q(21, 2)
    exact2, exact3, exact4 = (polynomial(k, g, mult) for k, g in enumerate((p, q, r), 2))
    check(exact2 == (7, -Q(11, 2), 1) and exact3 == (9, -6, 1), 'exact Q2 and Q3')
    check(exact4 == (Q(126, 13), -Q(167, 26), 1), 'exact Q4 factor and coefficients')
    a, b0, single, m4 = Q(23, 162), Q(43, 312), Q(9, 112), Q(1681, 26208)
    check(minimum(exact2, high=Q(3, 14)) == Q(1, 7) > a, 'first leaf interval')
    lower_y = (Q(1, 3) - r * (1 - Q(3, 14))) / (q - r)
    check(lower_y == Q(25, 33) and 2 < (3 * lower_y)**2 and (3 * Q(11, 14))**2 < 6,
          'leaf triple counts minimize at two')
    leaf_mass_a, leaf_mass_b = r / (q - r), (Q(1, 3) - r) / (q - r)
    leaf_deviation_a, leaf_deviation_b = 3 * leaf_mass_a, 3 * leaf_mass_b - 2
    leaf = (exact2[0] + leaf_deviation_a**2 / 6,
            exact2[1] + leaf_deviation_a * leaf_deviation_b / 3,
            exact2[2] + leaf_deviation_b**2 / 6)
    check(2 * leaf[0] * Q(2, 9) + leaf[1] < 0
          and minimum(leaf, Q(3, 14), Q(2, 9)) == a, 'second leaf interval')
    internal = (exact2[0] / 2, exact2[1], 2 * exact2[2])
    internal_with_triple = (internal[0] + 3, internal[1] - 4, internal[2] + Q(4, 3))
    check(min(minimum(internal, high=Q(2, 3)),
              minimum(internal_with_triple, Q(2, 3))) == -b0, 'two-edge group bound')
    check(minimum(exact2) == -single and minimum(exact4) == -m4, 'single and size-four minima')
    check(2 * mult * r / 16 == Q(21, 52) > 2 * m4, 'overlap cancellation')
    slope = Q(59, 300)
    check(minimum((exact4[0], exact4[1] + slope, exact4[2])) > 0, 'size-four mass bound')
    tree, cycle = 5 * a, 4 * a - b0 - single
    check(a > b0 > single > 0 and tree > cycle > 0, 'component surplus signs')
    check(tree > max(11 * m4, Q(18, 5) * slope)
          and cycle > max(5 * m4, Q(7, 4) * slope), 's4 and fractional matching thresholds')
    print(f'Appendix B: leaf={a}, pair={-b0}, single={-single}, min Q4={-m4}; all overlap and surplus bounds pass')

    # For g4=(16+sqrt(87))/84, expand the discriminant as a polynomial in g4.
    sq_a = (4 * mult)**2
    sq_b = 2 * (4 - mult) * 4 * mult - 12 * mult
    sq_c = (4 - mult)**2
    check((sq_a, sq_b, sq_c) == (Q(84**2, 4), -Q(2 * 84 * 16, 4), Q(16**2 - 87, 4)),
          'symbolic discriminant')
    check(84 * r - 16 > 0 and (84 * r - 16)**2 > 87, 'radical discount below exact')
    reduced_q, mult = Q(39, 100), Q(52, 3)
    two, three, four = (polynomial(k, g, mult) for k, g in enumerate((p, reduced_q, r), 2))
    check(four == (16, -8, 1) and minimum(four) == 0, 'second asymmetric Q4')
    m = Q(289, 936)
    check(minimum(two) == -m, 'second asymmetric Q2')
    check(minimum((three[0], three[1] - Q(7, 5), three[2])) >= 0
          and minimum(three) >= Q(1, 3), 'second asymmetric Q3 bounds')
    upper = 1 - 1 / (3 * reduced_q)
    leaf = (two[0], two[1] + Q(7, 15) * r / (reduced_q - r),
            two[2] + Q(7, 15) * (Q(1, 3) - r) / (reduced_q - r))
    leaf_min = minimum(leaf, high=upper)
    check(upper == Q(17, 117) and 2 * leaf[0] * upper + leaf[1] < 0
          and leaf_min == Q(4859, 9477) > max(m, 2 * m - Q(1, 9)), 'second asymmetric component charges')
    print(f'Appendix B asymmetric profiles: radical discriminant=0; second profile leaf minimum={leaf_min}')


def bridge_checks(p, q, r):
    A, t = (p - q) / (2 * q), (q - r) / (2 * q)
    b2, b3 = (p - r) / (3 * r), (q - r) / (3 * r)
    charge, gamma = 3 * t, Q(297, 832)
    check((2 * (p - q) / p, 2 * (p - r) / p, A, t, b2, b3) ==
          (Q(5, 7), Q(14, 13), Q(5, 18), Q(11, 78), Q(7, 18), Q(11, 84)), 'D1 coefficients')
    check((Q(1, 3) + A * Q(2, 9)) == Q(32, 81) and gamma / t == Q(81, 32) > Q(16, 7),
          'D2 one pair incidence')
    scale = 1 + 3 * A
    check(((A + t) * 6 / 7, scale * 6 / 7, charge) == (Q(14, 39), Q(11, 7), Q(11, 26))
          and charge >= gamma > Q(1, 3) and Q(14, 39) > gamma, 'D2 two or more pair incidences')
    D = b2 - b3
    cap = Q(1, 4) + 4 * b3
    denom = 1 + 4 * b3
    two_mass = (cap + D) / (denom + 14 * D / 13)
    one_mass = (cap + 2 * D / 9) / denom
    check(4 - 3 * Q(14, 13) < 1 and r < p / 2, 'three pair incidences and low-degree vertex bound')
    check(two_mass == Q(130, 227) and Q(59, 39) * two_mass < 1
          and one_mass == Q(1885, 3456) and Q(62, 39) * one_mass < 1, 'D3 large incidence classes')
    triple_intercept, triple_slope = (Q(1, 3) + 2 * A) / (1 + 2 * A), t / (1 + 2 * A)
    check((triple_intercept, triple_slope) == (Q(4, 7), Q(33, 364)), 'neighbor triple bound')
    differences = []
    for b in range(1, 4):
        coeff = 4 - Q(14, 13) - Q(b, 3)
        z = 1 / coeff
        rhs = Q(1, 4) + b3 * (1 - z) + D * (Q(2, 9) - 11 * z / 39)
        rhs += (b - 1) * b3 * (triple_intercept - triple_slope * z)
        differences.append(z - rhs)
        check(rhs < z, f'D3 one pair and {b} triple incidences')

    mass_ratio = charge / (4 * b3)
    zmax = Q(1, 3) / (t + mass_ratio)
    check(mass_ratio == Q(21, 26) and zmax == Q(13, 37)
          and (4 - 1 / zmax) / charge == Q(30, 11) < 3, 'positive outer term incidence cutoff')
    one_triple = (Q(1, 3) - t) / (1 - t)
    check(one_triple == Q(15, 67) < mass_ratio / (4 - charge), 'positive term needs two triple incidences at one vertex')
    low_load = 2 * mass_ratio / (4 - 2 * charge)
    high_load = (Q(2, 3) - 2 * t) / (1 - 2 * t)
    low_mass, high_mass = 1 / (4 - 2 * charge), Q(1, 4) + b3 * high_load
    check((low_load, high_load, low_mass, high_mass) ==
          (Q(21, 41), Q(15, 28), Q(13, 41), Q(251, 784)), 'two-incidence interval')
    check(high_mass - (1 - high_load - high_mass) / 3 < low_mass, 'second outer edge is needed')
    positive = (4 - 2 * charge) * high_mass - 1
    negative = (4 - 2 * charge) * (1 - low_load - low_mass) - 1
    check(positive == Q(99, 10192) and negative == -Q(6, 13)
          and 4 * positive < -negative and 2 * low_mass + low_load > 1, 'auxiliary edge charge capacity')
    bound = cap / denom
    check(bound == Q(65, 128) and (4 - 1 / bound) / gamma < 6, 'D4 outer-edge bounds')
    print(f'Appendix D: three one-pair margins={", ".join(map(str, differences))}; positive charge < {positive}, auxiliary charge < {negative}')


def star_checks(p, q, r):
    check(max(2 * q, p + 3 * q / 4) == Q(83, 84) < 1, 'E1 small subsets')
    denominator = 4 / q + 1 / r
    check(denominator >= max(5 / (1 - q), 12) and 1 / r >= max(1 / (1 - q), 3),
          'E1 endpoint inequalities for all s >= 5')
    check(p - q - r / 5 > 0 and (1 - p - r) / (q - r) == Q(7, 33)
          and r / (q - r) == Q(84, 33), 'E1 incidence mass threshold')
    check(2 * q + (p - 4 * q / 3) * Q(3, 2) == 1 and p - 4 * q / 3 >= 0,
          'forbidden pattern triangle bound')

    t = (q - r) / (2 * q)
    zupper = Q(65, 128)
    check(4 - 1 / zupper < Q(7, 3) and Q(4, 7) < 2 * (Q(37, 81) - t * zupper),
          'forbidden pattern neighbor count and one-leaf charge')
    expected = (Q(881, 1053), Q(8729, 5265), Q(863, 351), Q(6805, 2106), Q(8651, 2457), Q(3733, 1053))
    groups, maxima = 0, []
    for k in range(1, 7):
        z = 1 / (4 - Q(k, 3))
        capacity = 2 * (1 - z)
        incidence = 2 * (Q(37, 81) - t * z)
        rows = [sum((min(j * incidence, capacity) for j in row), Q(0))
                for row in product(range(k + 1), repeat=4) if sum(row) == k]
        groups += len(rows)
        maxima.append(max(rows))
    check(groups == 209 and tuple(maxima) == expected and max(maxima) < Q(119, 33), 'star quadruple enumeration')

    triple_max = Q(1, 3) + Q(5, 18) * Q(2, 3)
    mass_cap = 1 - (1 - p - (q - r) * triple_max) / r
    check(triple_max == Q(14, 27) > Q(2, 5) and mass_cap == Q(13, 108)
          and (p - q) / r == Q(65, 84), 'unique triple leaf cap')
    for leaves in range(5, 9):
        for singles in range(2 * leaves - 8, leaves + 1):
            check(singles * Q(65, 84) + (leaves - singles) * Q(5, 9) >= 1
                  and Q(2 * leaves, 9) - Q(11 * singles, 108) < 1,
                  f'incidence lower bound: leaves={leaves}, unique={singles}')
    print(f'Appendix E: groups={groups}, maximum={max(maxima)} < 119/33; subset and nine-incidence tests pass')


def main():
    p, q, r = Q(2, 3), Q(3, 7), Q(4, 13)
    overlap_checks(p, q, r)
    bridge_checks(p, q, r)
    star_checks(p, q, r)
    print('ALL CHECKS PASSED')


if __name__ == '__main__':
    main()

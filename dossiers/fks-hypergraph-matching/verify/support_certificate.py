from fractions import Fraction as Q
from itertools import product


LEAF, PAIR, SINGLE, FOUR = Q(23, 162), Q(43, 312), Q(9, 112), Q(1681, 26208)


def check(condition, detail):
    if not condition:
        print(f'FAILED: {detail}')
        raise SystemExit(1)


def q2(z):
    return (1 - 2 * z) * (1 - Q(7, 2) * z)


def surviving_counts():
    tree, cycle = 5 * LEAF, 4 * LEAF - PAIR - SINGLE
    check(tree >= cycle and tree + cycle > 16 * FOUR and 2 * cycle > 10 * FOUR,
          'multiple pair components exceed cutoff')
    check((Q(1, 3) + Q(5, 6)) / (1 + Q(5, 6)) == Q(7, 11)
          and (33 * Q(7, 11) - 7) / 84 == Q(1, 6) and q2(Q(1, 6)) == Q(5, 18),
          'single-triple leaf incidence bound')

    rows = 0
    survivors = {}
    for tree, leaves, degree_two, branches in product(range(2), range(4, 26), range(26), range(1, 26)):
        pairs = leaves + degree_two + branches - tree
        singles = branches - tree - degree_two
        excess = leaves - branches - 2 * tree
        if singles < 1 - tree or excess < 2:
            continue
        if not tree and (branches < 2 or pairs < 10):
            continue
        star = tree and branches == 1
        if star and (degree_two or leaves < 5):
            continue
        if tree and not star and leaves < 7:
            continue
        for triples in range(max(4 if star else 2, (leaves + degree_two + 3) // 3), 26 - pairs):
            by_incidence = LEAF * leaves - PAIR * degree_two - SINGLE * singles
            by_incidence += (Q(5, 18) - LEAF) * max(0, 2 * leaves + degree_two + 1 - 3 * triples)
            for degree in ([leaves] if star else range(5, excess + 4)):
                rows += 1
                outside = 0 if star else max(3 if tree else 1, leaves - degree + 1)
                by_degree = degree * q2(Q(1, degree)) - (pairs - degree) * SINGLE + outside * (LEAF + SINGLE)
                minimum_fours = max(1, 1 + max(by_incidence, by_degree) // FOUR)
                for fours in range(minimum_fours, 27 - pairs - triples):
                    counts = (pairs, triples, fours)
                    shape = (tree, leaves, degree_two, branches, degree)
                    survivors.setdefault(counts, set()).add(shape)

    expected = {row: {(1, 5, 0, 1, 5)} for row in
                ((5, 4, 15), (5, 4, 16), (5, 4, 17), (5, 5, 15), (5, 5, 16), (5, 6, 15))}
    expected[(10, 4, 12)] = {(0, 5, 2, 3, 5)}
    check(rows == 6350 and survivors == expected, f'degree rows={rows}, survivors={survivors}')
    print(f'Appendix F: degree rows={rows}, remaining counts={sorted(survivors)}')


def eliminate_stars():
    z_limit = Q(2, 9)
    check(5 * q2(Q(1, 5)) == Q(9, 10) > 14 * FOUR, 'at least 15 negative four-edges')
    lam = (26 - 33 * Q(1, 4)) / 117
    check(lam == Q(71, 468) and 2 * lam + 3 * z_limit == Q(227, 234)
          and 5 * q2((2 * lam + 3 * z_limit) / 5) > 15 * FOUR, '15 negative edges touch at most one leaf')

    def spoke_bound(z):
        return q2(z) + 4 * q2((1 - z) / 4)

    for z in (Q(0), Q(1, 5), z_limit):
        check(spoke_bound(z) == Q(9, 10) + Q(35, 4) * (z - Q(1, 5))**2,
              'fixed-leaf quadratic identity')
    # Complete the square for the spoke bound plus 3z².
    vertex = Q(7, 2) / (2 * (Q(35, 4) + 3))
    check(0 < vertex < z_limit and spoke_bound(vertex) + 3 * vertex**2 == Q(93, 94) > 15 * FOUR,
          'three triples at one leaf')
    check(Q(7, 11) < Q(7, 9) and Q(9, 10) + Q(2, 27) > 15 * FOUR,
          'two distinct triple pairs exclude every 15-four-edge row')

    check(5 * q2(Q(3, 20)) > 17 * FOUR and 5 * q2((3 * lam + 2 * z_limit) / 5) > 17 * FOUR,
          'negative four-edges avoid center and touch at most two leaves')
    check(max(i * (26 - Q(33 * i, 4)) / 117 for i in (1, 2, 3)) == Q(19, 117)
          and max(i * (1 - Q(i, 4)) for i in (1, 2, 3)) == 1, 'touched leaf incidence bounds')
    beta = 2 * (Q(37, 81) - Q(11, 78) / 4)
    check(beta > Q(3, 4), 'outside triple incidence cap')
    heavy_leaf_cap = (26 - 33 * Q(26, 63)) / 117
    check(heavy_leaf_cap < Q(1, 5) and spoke_bound(heavy_leaf_cap) > 15 * FOUR
          and Q(3, 7) * Q(14, 27) + Q(4, 13) / 4 < Q(1, 3), 'five-triple incidence refinement')

    curvature, minimizer = Q(126, 13), Q(167, 504)
    check(curvature * minimizer**2 - FOUR == 1 and 2 * curvature * minimizer == Q(167, 26),
          'size-four square completion')
    compared = direct = 0
    for triples, fours in ((4, 16), (4, 17), (5, 16)):
        for negative in range(15, fours + 1):
            for j in range(3):
                spoke_min = j * q2(lam) + (5 - j) * q2(min(z_limit, (1 - j * lam) / (5 - j)))
                if negative * FOUR <= spoke_min:
                    direct += 1
                    continue
                outside_count = 3 if triples == 4 else min(6, 5 + j)
                upper = Q(negative, 4) + Q(7, 18) * Q(19 * j, 117) + Q(11, 84) * (j + beta * outside_count)
                gap = negative * minimizer - upper
                compared += 1
                check(gap > 0 and curvature * gap**2 > negative * (negative * FOUR - spoke_min),
                      f'negative mass bounds overlap: {(triples, fours, negative, j)}')
    check(compared + direct == 21, 'negative four-edge mass row count')
    print(f'Appendix F: 3 fifteen-four-edge count cases excluded; {compared} squared mass comparisons and {direct} direct exclusions pass')


def eliminate_ten_pairs():
    by_degree = 5 * q2(Q(1, 5)) - 5 * SINGLE + LEAF + SINGLE
    check(by_degree == Q(8171, 11340) and by_degree + SINGLE > 12 * FOUR,
          'ten-pair path improved bound')
    check(Q(11, 45) < Q(2, 7) and q2(Q(11, 45)) > 0, 'ten-pair internal edge contribution positive')
    print(f'Appendix F: ten-pair path lower bound={by_degree + SINGLE} > 12*m4={12 * FOUR}')


if __name__ == '__main__':
    surviving_counts()
    eliminate_stars()
    eliminate_ten_pairs()
    print('ALL CHECKS PASSED')

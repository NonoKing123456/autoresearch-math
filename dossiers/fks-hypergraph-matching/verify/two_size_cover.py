from fractions import Fraction as Q
from itertools import combinations_with_replacement, product


def require(condition, evidence):
    if not condition:
        print(f'FAIL {evidence}')
        raise SystemExit(1)


def discount(k):
    return Q(k, k*k-k+1)


def check_pair(k, ell, multiplier, expected_count, expected_positive, expected_rows):
    small, large = discount(k), discount(ell)
    cross_small = (small-large)/((k-1)*small)
    cross_large = (small-large)/((ell-1)*large)
    maximum = ell//(k*cross_small)
    cap = {j: j*(Q(1, k)-cross_small)/(1-j*cross_small)
           for j in range(1, maximum+1) if j*cross_small < 1}
    records = {}
    count = 0
    for length in range(1, ell+1):
        for pattern in combinations_with_replacement(range(1, maximum+1), length):
            degree_sum = sum(pattern, Q(0))
            if degree_sum > maximum:
                continue
            count += 1
            coefficient = ell+multiplier*length-(1+multiplier)*k*cross_small*degree_sum
            if coefficient <= 0:
                continue
            # Intersect all linear upper bounds on the large edge's own mass.
            per_vertex = []
            for degree in pattern:
                bounds = [(Q(degree, k), -degree*cross_small), (Q(1), Q(-1))]
                if degree in cap:
                    bounds.append((cap[degree], Q(0)))
                per_vertex.append(bounds)
            ceilings = []
            for choices in product(*per_vertex):
                intercept = sum((a for a, _ in choices), Q(0))
                slope = sum((b for _, b in choices), Q(0))
                ceilings.append((Q(1, ell)+cross_large*intercept)/(1-cross_large*slope))
            upper = min(ceilings)
            records[pattern] = coefficient, upper, coefficient*upper-1

    positive = [pattern for pattern, (_, _, value) in records.items() if value > 0]
    require(count == expected_count and set(positive) == set(expected_positive),
            ((k, ell), count, positive))
    eligible = set().union(*map(set, positive))
    largest_row = Q(0)
    rows = 0
    for degree in sorted(eligible):
        containing = [pattern for pattern in records if degree in pattern]
        contributing = [pattern for pattern in positive if degree in pattern]
        require(all(j in cap for pattern in contributing for j in pattern), ((k, ell), 'constant caps'))
        # For each possible positive term, record the mass threshold and remaining slack.
        excesses = {pattern: Q(1, ell)+cross_large*sum((cap[j] for j in pattern), Q(0))
                    - 1/records[pattern][0] for pattern in contributing}
        slack = (ell-1)*max(excesses.values())
        lower_load = max(Q(0), cap[degree]-max(excesses.values())/cross_large)
        lower_mass = min(1/records[pat][0] for pat in contributing)
        upper_mass = max(records[pat][1] for pat in contributing)
        loss_per_edge = max(records[pat][2] for pat in contributing)
        for number in range(1, (1-lower_load)//lower_mass+1):
            rows += 1
            charge = number*loss_per_edge
            require(ell*charge < 1, ((k, ell), degree, number, 'charge'))
            survivors = []
            for pattern in containing:
                coeff, upper, bound = records[pattern]
                share = sum((1 for j in pattern if j in eligible), Q(0))*charge
                if bound > -share:
                    survivors.append(((1-share)/coeff, upper))
            remainder = Q(0)
            if survivors:
                least = min(mass for mass, _ in survivors)
                require(least > 0, ((k, ell), degree, number, 'least mass'))
                remainder = ((1-lower_load-number*lower_mass)//least)*max(upper for _, upper in survivors)
            row = cap[degree]+slack+number*upper_mass+remainder
            largest_row = max(largest_row, row)
            require(row < 1, ((k, ell), degree, number, 'capacity row', row))
    require(rows == expected_rows, ((k, ell), 'row count', rows))
    print(f'sizes={(k, ell)} patterns={count} positive={sorted(positive)} rows={rows} max_row={largest_row}')


def run():
    for k, ell in [(2, 4), (2, 5)]:
        require(discount(ell) <= discount(k)/k, ((k, ell), 'size gap'))
    for args in [(2, 3, Q(0), 10, [], 0), (3, 4, Q(0), 70, [(2,)], 1),
                 (3, 5, Q(1, 8), 41, [(2,)], 2),
                 (4, 5, Q(0), 508, [(1,), (1, 1), (2,), (3,)], 6)]:
        check_pair(*args)
    print('ALL CHECKS PASSED')


if __name__ == '__main__':
    run()

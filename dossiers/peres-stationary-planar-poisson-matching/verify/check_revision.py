"""Finite checks for the thinning identity, scale choice and stationary swap."""
from fractions import Fraction
from itertools import combinations, permutations, product
from math import ceil, cos, dist, log, pi, sin, sqrt


def check_deletions():
    # Three red and three blue test values, including zero outside the window.
    r = (-2, 0, 3)
    b = (0, 4, -1)
    ids = range(3)
    count = 0
    for k in range(4):
        for rs, bs in product(combinations(ids, k), permutations(ids, k)):
            matched = sum(r[i] - b[j] for i, j in zip(rs, bs))
            free_r = sum(r[i] for i in ids if i not in rs)
            free_b = sum(b[j] for j in ids if j not in bs)
            for deleted in product((False, True), repeat=3):
                lhs = sum(r) - sum(b[j] for j in ids if not deleted[j])
                removed = sum(b[j] for j in ids if deleted[j])
                assert lhs == matched + free_r - free_b + removed
                count += 1
    return count


def turn(a, b, c):
    return (b[0]-a[0])*(c[1]-a[1]) - (c[0]-a[0])*(b[1]-a[1])


def l1(a, b):
    return sum(abs(x-y) for x, y in zip(a, b))


def check_swaps():
    count = ties = 0
    for a, b, c, d in permutations(product(range(4), repeat=2), 4):
        if turn(a, b, c) * turn(a, b, d) >= 0:
            continue
        if turn(c, d, a) * turn(c, d, b) >= 0:
            continue
        assert dist(a, d) + dist(c, b) < dist(a, b) + dist(c, d)
        delta = l1(a, b) + l1(c, d) - l1(a, d) - l1(c, b)
        assert delta >= 0
        ties += delta == 0
        count += 1
    assert 0 < ties < count
    return count, ties


def check_scales():
    count = 0
    for j in range(40):
        for factor in (Fraction(999, 1000), 1, Fraction(1001, 1000)):
            s = factor / (1000 * 4**j)
            if s > Fraction(1, 1000):
                continue
            length = 1
            while 4000*s*length <= 1:
                length *= 4
            assert 1000*s*length <= 1 < 4000*s*length
            for frac in (0, Fraction(1, 4), Fraction(1, 2), 1):
                delta, u = frac*s, (1-frac)*s
                assert u + (delta+u) + delta == 2*s
                if delta >= u:
                    side = 1
                    while side*delta < 1:
                        side *= 2
                    assert 1 <= side*delta < 2
                else:
                    # Smallest integer m with 2 m^2 u^2 >= 1.
                    lo, hi = 0, 1
                    while 2*(hi*u)**2 < 1:
                        hi *= 2
                    while lo+1 < hi:
                        mid = (lo+hi)//2
                        if 2*(mid*u)**2 < 1:
                            lo = mid
                        else:
                            hi = mid
                    assert 2*(lo*u)**2 < 1 <= 2*(hi*u)**2
                    assert hi*s <= 2
                count += 1
    return count


def check_disk_bound():
    # Normalize rho to one. Check the smaller rectangle even at maximal
    # rounding error. Then test the two directional extremes of a long edge.
    assert 193**2 * 203 <= 10**7
    assert (log(2)-1)/2 <= -1/8
    count = 0
    for t in (1, 1.25, 2, 8, 1024, 10**7):
        assert ceil(64*pi*t) <= 203*t
        eps = 1/(16*t)
        for leg in (1, (t+1)/2, t):
            for sx, sy, side in product((-1, 1), repeat=3):
                angle = side/(32*t)
                x, y = sx*leg/4, sy/8
                assert abs(x*cos(angle)-y*sin(angle)) + 1/32 < leg/2
                assert abs(x*sin(angle)+y*cos(angle)) + 1/32 < 1/4
                travel = 2*t/sqrt(1-eps**2)
                assert travel <= 4*t
                assert abs(sy/4+side*eps*travel) <= 1/2
                count += 1
    return count


if __name__ == "__main__":
    print("Matching and deletion patterns:", check_deletions())
    print("Ordered transverse crossings and L1 ties:", check_swaps())
    print("Scale and parameter cases:", check_scales())
    print("Rectangle and drift cases:", check_disk_bound())

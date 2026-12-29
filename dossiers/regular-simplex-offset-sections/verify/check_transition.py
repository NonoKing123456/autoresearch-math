"""Certify the tangent exclusions in the two ranges above the facet."""
from fractions import Fraction as Q
from dyadic import Interval as I, SCALE, bounds, cover, require


def tangent(p, r, tau, positive_sum):
    gap = p-r
    if gap.lo <= 0 or positive_sum.lo <= 0:
        return False
    a, b = r*(tau-p), p*(tau-r)
    g = p*r*gap.square()
    return ((positive_sum*(a*r.square()+b*p.square())-g*tau).lo > 0
            and (2*positive_sum*(a*r+b*p)-g).lo > 0 and (a+b).lo > 0)


def point_lower(bounds_to_compare):
    lo = max(x.lo for x in bounds_to_compare)
    return I(lo, lo)


def clip(x, lo, hi):
    return I(max(x.lo, lo), min(x.hi, hi))


def first_range(box):
    p, q, r = box
    p, q, r = (clip(p, max(q.lo, r.lo), SCALE), clip(q, r.lo, p.hi),
               clip(r, 0, min(p.hi, q.hi)))
    if any(v.lo > v.hi for v in (p, q, r)):
        return None
    pp, qq, rr = p.square(), q.square(), r.square()
    if (pp+qq+rr).lo > SCALE:
        return None
    kb = I.of(Q(7, 6))
    remainder = (1-pp).nonnegative_part()
    cube_bound = min(p.hi, (pp*p+remainder*remainder.sqrt()).hi,
                     (pp*p+qq*q+r*(1-pp-qq).nonnegative_part()).hi)
    B = I(cube_bound, cube_bound)

    def h(t):
        return (I.of(Q(23, 36))+t*(kb-2*t))/(3*(kb-t))

    tests = [h(q), (I.of(Q(413, 216))-2*B)/I.of(Q(13, 12))]
    if 7*p.hi < 6*SCALE:
        tests.append(h(p))
    tau = point_lower(tests)
    if tau.lo > 0:
        if tau.lo > p.hi:
            return None
        if tau.lo > q.hi and p.lo > q.hi and 4*p.lo >= 5*q.hi:
            return None
        pure = ((q-r).square()*q*r*(tau-p)+(p-r).square()*p*r*(tau-q)
                +(p-q).square()*p*q*(tau-r))
        if pure.lo > 0 or tangent(p, r, tau, p+q+r-kb):
            return None
    return p, q, r


def second_range(box):
    p, r = box
    p, r = I(max(p.lo, r.lo), p.hi), I(r.lo, min(r.hi, p.hi))
    if p.lo > p.hi or r.lo > r.hi:
        return None
    pp = p.square()
    if (2*pp+r.square()).lo > SCALE:
        return None
    limit = Q(119, 100)
    k = I.of(limit)
    upper = min(p.hi, (2*pp*p+r*(1-2*pp).nonnegative_part()).hi)
    B = I(upper, upper)
    h = (I.of(2-limit**2)+p*(k-2*p))/(3*(k-p))
    tilt = (I.of(limit*(3-limit**2))-2*B)/I.of(3*(limit**2-1))
    tau = point_lower((h, tilt))
    if tau.lo > 0 and (tau.lo > p.hi or tangent(p, r, tau, 2*p+r-k)):
        return None
    return p, r


def main():
    for name, box, classify in (
        ("1 < K <= 7/6", (bounds(0, 1),)*3, first_range),
        ("7/6 < K <= 119/100", (bounds(0, Q(71, 100)), bounds(0, Q(3, 5))), second_range),
    ):
        visits, depth = cover(name, box, classify, (1,)*len(box))
        print(f"PASS third-negative exclusion for {name}, {visits} visits, depth {depth}")
    require(3*Q(3, 5)**2 > 1 and 2*Q(71, 100)**2 > 1, "extension box contains domain")
    L = Q(119, 100)
    f = lambda x: (2-4*x)**2/(2+4*x*x)
    comparisons = [
        Q(113569, 81323)>Q(49, 36), f(Q(3, 40))>L*L, f(Q(9, 100))<Q(49, 36),
        Q(13, 6)>Q(7, 5)**2, Q(109, 100)**5<Q(31, 20), Q(42, 155)>Q(15, 56),
        Q(15, 32)+Q(13, 2)*Q(35, 512)+Q(169, 16)*Q(7, 1024) < 1,
        # The strict comparison in the proof uses z < 5/12 and y >= 1.
        Q(4, 9)/Q(5, 12) == Q(16, 15),
        Q(3, 8)**3-9*Q(3, 4)*Q(3, 8)**2+18*Q(3, 8)-6 < 0,
        -9*Q(1, 2)**2+18*Q(1, 2)-6 > 0,
        Q(9, 4)>2+Q(1, 16), Q(13, 8)**2/2<Q(7, 6)**2,
    ]
    for i, comparison in enumerate(comparisons, 1):
        require(comparison, f"transition rational comparison {i}")
    print(f"PASS {len(comparisons)} transition and extension rational comparisons")
    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    main()

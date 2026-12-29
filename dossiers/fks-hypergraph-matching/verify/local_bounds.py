from fractions import Fraction as Q
from itertools import product


def require(condition, evidence):
    if not condition:
        print(f'FAIL {evidence}')
        raise SystemExit(1)


P, Q3, R = Q(2, 3), Q(3, 7), Q(4, 13)
A, T, B2, B3 = Q(5, 18), Q(11, 78), Q(7, 18), Q(11, 84)


def polynomial(fn):
    y0, y1, ym = (fn(Q(x)) for x in (0, 1, -1))
    return (y1+ym)/2-y0, (y1-ym)/2, y0


def minimum(fn, lo=Q(0), hi=Q(1)):
    a, b, _ = polynomial(fn)
    points = [lo, hi]
    if a > 0 and lo < -b/(2*a) < hi:
        points.append(-b/(2*a))
    return min((fn(x), x) for x in points)


def cost(k, g, c, z):
    return 1-(k+c*(k*g-1))*z+c*(k-1)*g*z*z


def check_quadratics():
    c = Q(21, 2)
    p2 = lambda x: cost(2, P, c, x)
    p3 = lambda x: cost(3, Q3, c, x)
    p4 = lambda x: cost(4, R, c, x)
    require(polynomial(p2) == (7, -Q(11, 2), 1) and polynomial(p3) == (9, -6, 1),
            'exact pair and triple quadratics')
    require(minimum(p2, hi=Q(3, 14))[0] == Q(1, 7), 'short leaf interval')
    lo, hi = Q(3, 14), Q(2, 9)
    lo_y, hi_y = (Q(7)+84*lo)/33, 1-lo
    require(2 < (3*lo_y)**2 <= (3*hi_y)**2 < 6 and 3*lo_y > 2, 'triple count minimizer')
    a = minimum(lambda x: p2(x)+(3*(7+84*x)/33-2)**2/6, lo, hi)[0]
    pair_lo = minimum(lambda x: 2*p2(x/2), hi=Q(2, 3))
    pair_hi = minimum(lambda x: 2*p2(x/2)+(3*x-2)**2/3, lo=Q(2, 3))
    pair_min, pair_where = min(pair_lo, pair_hi)
    b, single, fourth = -pair_min, -minimum(p2)[0], -minimum(p4)[0]
    require((a, b, pair_where, single, fourth) ==
            (Q(23, 162), Q(43, 312), Q(19, 26), Q(9, 112), Q(1681, 26208)), 'component extrema')
    require(polynomial(p4) == (Q(126, 13), -Q(167, 26), 1), 'repeated-intersection roots')
    require(c*2*R/16 == Q(21, 52) > 2*fourth, 'overlap surplus')
    require(minimum(lambda z: p4(z)+Q(59, 300)*z)[0] >= 0, 'mass deficit slope')
    tree, odd = 5*a, 4*a-b-single
    require(a>b>single > 0 and 2*(a-b)+b-single > 0, 'component share order')
    require(tree > max(11*fourth, Q(59, 300)*Q(18, 5)) and
            odd > max(5*fourth, Q(59, 300)*Q(7, 4)), 'component and overlap surpluses')

    # Work in Q[s]/(s^2-87) for the irrational discount and discriminant.
    def times(left, right):
        a0, a1 = left
        b0, b1 = right
        return a0*b0+87*a1*b1, a0*b1+a1*b0

    g0, g1 = Q(16, 84), Q(1, 84)
    a0, a1 = 3*c*g0, 3*c*g1
    b0, b1 = 4+c*(4*g0-1), c*4*g1
    d0, d1 = times((b0, b1), (b0, b1))
    require((d0-4*a0, d1-4*a1) == (0, 0), 'irrational discriminant')
    require(a0 > 0 and a1 > 0 and 84*R-16 > 0 and (84*R-16)**2 > 87,
            'irrational leading coefficient and discount order')

    c, g = Q(52, 3), Q(39, 100)
    pp = lambda z: cost(2, P, c, z)
    tt = lambda z: cost(3, g, c, z)
    require(polynomial(lambda z: cost(4, R, c, z)) == (16, -8, 1), 'second asymmetric Q4')
    m = -minimum(pp)[0]
    require(m == Q(289, 936) and minimum(lambda z:tt(z)-Q(7, 5)*z)[0] >= 0 and
            minimum(tt)[0] >= Q(1, 3), 'second asymmetric triple bounds')
    u = 1-1/(3*g)
    leaf = lambda z: pp(z)+Q(7, 15)*(Q(1, 3)-R+R*z)/(g-R)
    leaf_min, at = minimum(leaf, hi=u)
    require((u, leaf_min, at) == (Q(17, 117), Q(4859, 9477), Q(17, 117)) and
            leaf_min > 2*m-Q(1, 9) == Q(79, 156) > m, 'second asymmetric shares')
    print(f'B leaf={a} pair={-b} single={-single} fourth={-fourth} tree={tree} odd={odd} asymmetric_leaf={leaf_min}')


def check_bridge_and_stars():
    require((A, T, B2, B3) == ((P-Q3)/(2*Q3), (Q3-R)/(2*Q3),
                              (P-R)/(3*R), (Q3-R)/(3*R)), 'own-mass coefficients')
    gamma = Q(297, 832)
    require(3*T == Q(11, 26) and gamma/T == Q(81, 32) > Q(16, 7) and
            Q(14, 39) > gamma > Q(1, 3), 'triple charge coefficients')
    delta = B2-B3
    cap2 = (Q(1, 4)+4*B3+delta)/(1+4*B3+Q(14, 13)*delta)
    cap1 = (Q(1, 4)+4*B3+2*delta/9)/(1+4*B3)
    require(cap2 == Q(130, 227) and cap2*Q(59, 39) < 1 and cap1 == Q(1885, 3456) and
            cap1*Q(62, 39) < 1 and 4-Q(42, 13) == Q(10, 13) < 1, '4-edge caps with pair incidences')
    for b in (1, 2, 3):
        c = 4-Q(14, 13)-Q(b, 3)
        z = 1/c
        rhs = Q(1, 4)+B3*(1-z)+delta*(Q(2, 9)-Q(11, 39)*z)+(b-1)*B3*(Q(4, 7)-Q(33, 364)*z)
        require(rhs < z, ('bridge pair/triple count', b, z-rhs))
    a = 3*T
    ratio = a/(4*B3)
    require(ratio == Q(21, 26) and Q(1, 3)/(ratio+T) == Q(13, 37) and
            (4-Q(37, 13))/a == Q(30, 11), 'pair-free witness sizes')
    require((Q(1, 3)-T)/(1-T) == Q(15, 67) < ratio/(4-a), 'isolated triple incidence')
    lower_z = 1/(4-2*a)
    lower_y = ratio*2*lower_z
    upper_y = (Q(2, 3)-2*T)/(1-2*T)
    upper_z = Q(1, 4)+B3*upper_y
    require((lower_y, lower_z, upper_y, upper_z) == (Q(21, 41), Q(13, 41), Q(15, 28), Q(251, 784)),
            'two incidences at one vertex')
    excess = (4-2*a)*upper_z-1
    require(excess == Q(99, 10192) and upper_z-(1-upper_y-upper_z)/3 < lower_z and
            1-lower_y-lower_z == Q(7, 41) and (4-2*a)*Q(7, 41)-1 == -Q(6, 13) and
            2*lower_z+lower_y > 1 and 4*excess < Q(6, 13), 'auxiliary edge transfers')
    max_z = (Q(1, 4)+4*B3)/(1+4*B3)
    require(max_z == Q(65, 128) and (4-1/max_z)/gamma < 6 and
            6 <= 3*(4-1/max_z) < 7, 'global witness cap')

    require(max(2*Q3, P+3*Q3/4) == Q(83, 84) < 1, 'four-spoke endpoints')
    five_denominator = 4/Q3+1/R
    require(five_denominator >= max(5/(1-Q3), 12) and 1/R >= max(1/(1-Q3), 3), 'four-leaf cost slope')
    require(P-Q3-R/5 > 0 and (1-P-R)/(Q3-R) == Q(7, 33) and R/(Q3-R) == Q(84, 33),
            'leaf incidence threshold')
    require(2*Q3+(P-4*Q3/3)*Q(3, 2) == 1, 'triangle closed load')
    maxima, groups = [], 0
    require(Q(4, 7) < 2*(Q(37, 81)-T*max_z), 'one-leaf triple cost')
    for k in range(1, 7):
        z = 1/(4-Q(k, 3))
        best = Q(0)
        for counts in product(range(k+1), repeat=4):
            if sum(counts, Q(0)) != k:
                continue
            groups += 1
            amount = sum((min(2*j*(Q(37, 81)-T*z), 2*(1-z)) for j in counts), Q(0))
            best = max(amount, best)
        maxima.append(best)
    require(groups == 209 and maxima == [Q(881, 1053), Q(8729, 5265), Q(863, 351),
                                        Q(6805, 2106), Q(8651, 2457), Q(3733, 1053)] and
            max(maxima) < Q(119, 33), 'triple leaf group maxima')
    require((P+R+(Q3-R)*Q(14, 27)-1)/R == Q(13, 108) and (P-Q3)/R == Q(65, 84),
            'single-triple leaf bound')
    for leaves in range(5, 9):
        for single in range(2*leaves-8, leaves+1):
            require(single*Q(65, 84)+(leaves-single)*Q(5, 9) >= 1 and
                    Q(2*leaves, 9)-Q(11*single, 108) < 1, ('at most eight incidences', leaves, single))
    print(f'D pair-free 4-edge cap={max_z} auxiliary transfer={4*excess} < {Q(6, 13)}')
    print(f'E grouped triple counts={groups} maxima={",".join(map(str, maxima))} < {Q(119, 33)}; three-triple bounds verified')


def check_support_bounds():
    max_z = Q(65, 128)
    cap3 = (Q(1, 3)+3*A)/(1+3*A)
    cap4 = (Q(1, 4)+4*B2)/(1+4*B2)
    require((cap3, cap4) == (Q(7, 11), Q(65, 92)) and max(Q3*cap3, R*cap4) == Q(3, 11) and
            R*max_z+Q(9, 11) < 1, 'at most three neighbors')
    u3 = lambda z: min(1-z, (Q(1, 3)+2*A-T*z)/(1+2*A))
    u4 = lambda z: min(1-z, (Q(1, 4)+B3+3*B2-B3*z)/(1+B3+3*B2))
    switch3 = (1+2*A-(Q(1, 3)+2*A))/(1+2*A-T)
    switch4 = (1+B3+3*B2-(Q(1, 4)+B3+3*B2))/(1+3*B2)
    end = [Q(0), switch4, switch3, max_z]
    require(end == [0, Q(9, 26), Q(156, 331), Q(65, 128)], 'affine breakpoints')
    for k in range(5):
        closed, individual, aggregate = [], [], []
        for z in end:
            from_four = (4-k)*R*u4(z)
            closed.append(R*z+k*Q3*u3(z)+from_four)
            individual.append((1-R*z-(k-1)*Q3*u3(z)-from_four)/Q3)
            aggregate.append(((1-R*z-from_four)/Q3-Q(k, 3)+k*T*z)/A)
        if k <= 2:
            require(max(closed) <= 1, ('four neighbors ruled out', k, max(closed)))
        else:
            bound_x, bound_h = (Q(1, 2), Q(27, 10)) if k == 3 else (Q(49, 120), Q(33, 10))
            require(min(individual) >= bound_x and min(aggregate) >= bound_h,
                    ('neighbor lower bounds', k, min(individual), min(aggregate)))
            print(f'F k={k} min_mass={min(individual)} min_pair_load={min(aggregate)}')
    require(4*Q(1, 2)+2*Q(2, 9) < Q(27, 10) and 4*Q(71, 120)+4*Q(2, 9) < Q(33, 10),
            'neighbor incidence contradictions')
    f = lambda z: P*z/(Q(2, 5)+Q(6, 5)*z)
    require((1-2*Q3)+Q3*Q(3, 5) == Q(2, 5) and Q3*Q(14, 5) == Q(6, 5), 'pair availability')
    require(max(m*f(Q(1, m)) for m in range(1, 5)) == Q(20, 21) and
            2*f(Q(1, 2)) == Q(2, 3), 'degree-four and cycle rows')

    def row(j, c, z):
        base = 1-Q3
        return P*(z/(base+Q3*c)+(1-z)/(base+Q3*(1-z)/j))

    require(all(Q(2, j)+Q(3, 4*j*j) <= Q(3, 5) for j in (4, 5, 6)), 'row monotonicity')
    cases = [(4, Q(0), Q(56, 57)), (5, Q(5, 18), Q(14635, 14877)),
             (6, Q(5, 18), Q(122479, 122931)), (5, Q(1, 5), Q(173, 174))]
    for j, z, expected in cases:
        require(row(j, Q(3, 5), z) == expected < 1, ('triangle row', j, z, expected))
    a = 1-Q3+Q3*Q(16, 45)
    denom = lambda z: 1-Q3+Q3*(1-z)/4
    cleared = lambda z: 84*(a*denom(z)-P*(z*denom(z)+a*(1-z)))
    require(polynomial(cleared) == (6, 47*a-38, a) and a == Q(76, 105) and
            (47*a-38)**2-24*a < 0, 'two-neighbor row discriminant')
    require((27-Q(9, 2)-Q(20, 2))/45 == Q(5, 18) and 45*Q(1, 2)+Q(9, 2) == 27 and
            Q(5, 9)-Q(1, 5) == Q(16, 45), 'triangle attachment mass reductions')
    print(f'F degree-four row={Q(20, 21)} cycle row={Q(2, 3)} triangle rows={",".join(str(x[2]) for x in cases)}')


if __name__ == '__main__':
    check_quadratics()
    check_bridge_and_stars()
    check_support_bounds()
    print('ALL CHECKS PASSED')

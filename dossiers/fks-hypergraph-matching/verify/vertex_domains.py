from fractions import Fraction as Q
from itertools import combinations, product


def require(condition, evidence):
    if not condition:
        print(f'FAIL {evidence}')
        raise SystemExit(1)


p, q, r = Q(2, 3), Q(3, 7) * Q(198789, 200000), Q(4, 13) * Q(198789, 200000)
u, c3, c4, lam, theta, xi, eta = map(Q, (
    '1.76157556', '11.8254964', '12.1194763', '.335619623',
    '-.042376416', '.0914535775', '1.91757933',
))
c = Q(1, 10)
limit = 1 - (1-p)/q
d = 1 - c/limit


def inequalities(function):
    constant = function(Q(0), Q(0))
    return function(Q(1), Q(0))-constant, function(Q(0), Q(1))-constant, constant


def solve(row1, row2):
    a, b, c0 = row1
    e, f, g = row2
    det = a*f-b*e
    if det:
        return (b*g-c0*f)/det, (c0*e-a*g)/det
    return None


def candidates(rows, objective):
    def inside(point):
        return point is not None and all(a*point[0]+b*point[1]+c0 >= 0 for a, b, c0 in rows)

    vertices = {pt for pair in combinations(rows, 2) if inside(pt := solve(*pair))}
    feasible = set(vertices)
    for start, end in combinations(sorted(vertices), 2):
        middle = tuple((a+b)/2 for a, b in zip(start, end))
        f0, fhalf, f1 = (objective(*point) for point in (start, middle, end))
        quad = 2*(f0+f1-2*fhalf)
        if quad > 0:
            at = (quad+f0-f1)/(2*quad)
            if 0 < at < 1:
                feasible.add(tuple(a+at*(b-a) for a, b in zip(start, end)))
    origin = objective(Q(0), Q(0))
    a = (objective(Q(1), Q(0)) + objective(Q(-1), Q(0)) - 2*origin)/2
    b = (objective(Q(0), Q(1)) + objective(Q(0), Q(-1)) - 2*origin)/2
    e = (objective(Q(1), Q(0)) - objective(Q(-1), Q(0)))/2
    f = (objective(Q(0), Q(1)) - objective(Q(0), Q(-1)))/2
    cross = objective(Q(1), Q(1)) - origin - a - b - e - f
    point = solve((2*a, cross, e), (cross, 2*b, f))
    if inside(point):
        feasible.add(point)
    return feasible


def discount(t, y):
    return p*t + q*y + r*(1-t-y)


def key(t, y):
    return (discount(t, y)-1+q)/q-c


def branches(m):
    zero = lambda t, y: Q(0)
    if m == 1:
        return [([lambda t, y: c-t], zero), ([lambda t, y: t-c], lambda t, y: t-c)]
    if m in (3, 4):
        b = 1 if m == 3 else 3
        return [([lambda t, y: -key(t, y)], zero),
                ([key, lambda t, y: d*t-b*key(t, y)], lambda t, y: -b*key(t, y)),
                ([lambda t, y: b*key(t, y)-d*t], lambda t, y: -d*t)]
    return [([], (lambda t, y: -d*t) if m >= 5 else zero)]


def run():
    require(0 < c < limit and min(u, c3, c4, lam, eta) > 0, 'multiplier signs')
    require(xi >= max(0, theta/2) and 0 < r < q < p, 'discount and correction signs')
    require(1-2*q*c3/12 >= 0 and 1-3*r*c4/12 >= 0, 'large triple/quadruple counts')
    require(Q(1, 2)-u/6+lam-xi > 0, 'large pair counts')
    domains = pieces = 0
    minima = []
    for m, n, l in product(range(6), range(4), range(4)):
        mass = [lambda t, y: t, lambda t, y: y, lambda t, y: 1-t-y]
        restrictions = list(mass)
        for count, coordinate in zip((m, n, l), mass):
            if not count:
                restrictions.append(lambda t, y, coord=coordinate: -coord(t, y))
        if 1 <= m <= 4:
            restrictions.append(lambda t, y: discount(t, y) - (1-p+p*t/m))
        seen = False
        for branch, correction in branches(m):
            def excess(t, y):
                z = 1-t-y
                pv = discount(t, y)
                sign = 1 if m >= 3 else -1
                out = Q(m, 2)+Q(n, 3)+Q(l, 4)-1
                out += u*(m*(Q(1, 2)-pv)+p*t/2)
                if n:
                    out += c3*y*((1+2*q*y/n)/3-pv)
                if l:
                    out += c4*z*((1+3*r*z/l)/4-pv)
                return out + (lam*(m-2) if m else 0) + sign*(theta*t-xi*m) + eta*correction(t, y)

            points = candidates([inequalities(fn) for fn in restrictions+branch], excess)
            if points:
                seen = True
                pieces += 1
                minima.append((*min((excess(*point), point) for point in points), (m, n, l)))
        domains += seen
    minimum, point, degrees = min(minima)
    print(f'degree domains={domains} closed pieces={pieces} minimum={minimum} at degrees={degrees} masses={(point[0], point[1], 1-sum(point, Q(0)))}')
    require((domains, pieces) == (91, 133), 'degree and piece counts')
    require(minimum == Q(202104780363491468297083, 135996951278657381250000000000), 'reported minimum')
    require(minimum > Q(1, 10**6), 'strict vertex excess')
    print('ALL CHECKS PASSED')


if __name__ == '__main__':
    run()

"""Rebuild the stationary and curvature polynomials from the density."""
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction as Q
from math import comb
import sys

from sympy import Poly, QQ, symbols
from dyadic import Interval as I, bounds, cover, require

x_sym, y_sym = symbols("x y")


def poly(expr):
    return Poly(expr, x_sym, y_sym, domain=QQ)


x, y = poly(x_sym), poly(y_sym)


def derive(k, l):
    n = k+l
    D = k*(1+x)+x*y+y*y
    V = k*(1-y)+l*x*(x+y)

    def tangent(R):
        return V*R.diff(x_sym)+l*D*R.diff(y_sym)

    B = sum((QQ(comb(l-1, i), comb(n-2, i))*((1+x)*y)**i*(x+y)**(l-1-i)
             for i in range(l)), poly(0))
    T = (1+x)*(x+y)
    log_denominator = (n-1)*V*(x+y)+l*(V+l*D)*(1+x)
    U = 2*(T*(k*V*B+x*tangent(B))-x*B*log_denominator+l*x*B*T*(x+y))
    quotient, remainder = U.div(y-1)
    require(remainder.is_zero, f"(n,k)={(n,k)}: dF/dy numerator vanishes at y=1")
    _, integer_form = quotient.clear_denoms(convert=True)
    _, P = integer_form.primitive()
    P = poly(P)
    W = tangent(P)
    if k == 1:
        W, remainder = (W-2*l*l*(x+1)*P).div(1-y)
        require(remainder.is_zero, f"(n,k)={(n,k)}: repeated curvature factor")
    return P, W, quotient, tangent


def polynomial_terms(R, mode):
    terms = [(i, j, int(v)) for (i, j), v in R.terms() if v]
    require(all(v.denominator == 1 for v in R.coeffs()), "integer coefficients")
    if mode in ("x-axis", "y-axis"):
        order = min(i+j for i, j, _ in terms)
        return {(i+j-order, j if mode == "x-axis" else i): v for i, j, v in terms}
    if mode == "reciprocal":
        degree = max(i for i, _, _ in terms)
        return {(degree-i, j): v for i, j, v in terms}
    return {(i, j): v for i, j, v in terms}


def horner(terms):
    max_i = max(i for i, _ in terms)
    rows = []
    for i in range(max_i+1):
        js = [j for h, j in terms if h == i]
        row = [terms.get((i, j), 0) << 48 for j in range(max(js, default=0), -1, -1)]
        rows.append(row)

    def evaluate(u, v):
        # All transformed coordinates are nonnegative. This reduces each interval
        # product to two endpoint products without changing the Horner enclosure.
        lower = upper = 0
        ul, uh, vl, vh = u.lo, u.hi, v.lo, v.hi
        for row in reversed(rows):
            cl = ch = row[0]
            for c in row[1:]:
                cl = ((cl*(vh if cl < 0 else vl)) >> 48)+c
                ch = -((-ch*(vh if ch > 0 else vl)) >> 48)+c
            lower = ((lower*(uh if lower < 0 else ul)) >> 48)+cl
            upper = -((-upper*(uh if upper > 0 else ul)) >> 48)+ch
        return I(lower, upper)

    return evaluate


def classifier(n, k, l, reflected, mode, P, W, sign=-1, *, upper_offset=True):
    alpha = I.of(2 if reflected else Q(119, 100)**2)
    F = polynomial_terms(P, mode)
    G = polynomial_terms(W, mode)
    limit = None
    if mode == "x-axis" and k == 2 and n >= 6:
        J = {(i, j+1): c for (i, j), c in G.items()}
        for key, c in F.items():
            J[key] = J.get(key, 0)-l*l*c
        constant = {(i, j): c for (i, j), c in J.items() if i == 0 and c}
        require(len(constant) == 1 and constant.get((0, l), 0) < 0,
                f"(n,k)={(n,k)}: boundary monomial")
        limit = horner({(i-1, j): c for (i, j), c in J.items() if i > 0 and c})
    stationary, curvature = horner(F), horner(G)

    def classify(box):
        u, v = box
        if mode == "reciprocal":
            A = u*(k+v)-l
            H = u.square()*(k+v.square())+l
        else:
            X, Y = (u, u*v) if mode == "x-axis" else (u*v, u) if mode == "y-axis" else (u, v)
            A = k+Y-l*X
            H = k+Y.square()+l*X.square()
        if (reflected and A.lo > 0) or (not reflected and A.hi < 0):
            return None
        A2 = A.square()
        if A2.hi < (alpha*H).lo:
            return None
        if upper_offset and A2.lo > ((n-2)*H).hi:
            return None
        P_value = stationary(u, v)
        if P_value.lo > 0 or P_value.hi < 0:
            return None
        W_value = curvature(u, v)
        if (W_value.hi < 0 if sign < 0 else W_value.lo > 0):
            return None
        if limit is not None and limit(u, v).hi < 0:
            return None
        return box

    return classify


def dimension_five():
    given = {
        1: ((2*x**7*(y+1)-3*x**6*y*y+4*x**6*y-3*x**6-18*x**5*(y*y+y)
             -45*x**4*y*y+24*x*x*y**3+4*x*(y**4+y**3)-y**4), 8),
        2: (x**6-3*x**5*y-6*x**5-18*x**4*y+3*x**4+15*x**3*y+30*x*x*y*y
            +6*x*y**3-4*y**3, 4),
        3: (3*x**4-6*x**3-16*x*x*y+x*x-4*x*y*y+4*x*y+6*y*y, -4),
    }
    derived = {}
    for k, (given_P, c) in given.items():
        _, _, quotient, tangent = derive(k, 5-k)
        require(quotient == c*given_P, f"dimension five derivative identity k={k}")
        W = tangent(given_P)
        if k == 1:
            W, remainder = (W-32*(x+1)*given_P).div(1-y)
            require(remainder.is_zero, "dimension five W14 division")
        derived[k] = (given_P, W)
    print("PASS dimension five three derivative identities and W14 division")
    for k, reflected, mode, lo, hi, sign in (
        (2, False, "direct", Q(1, 400), 1, -1),
        (3, False, "direct", Q(1, 16), 2, 1),
        (1, True, "direct", Q(1, 4), 1, -1),
        (1, True, "reciprocal", 0, 1, -1),
        (2, True, "direct", Q(2, 3), 1, -1),
        (2, True, "reciprocal", 0, 1, -1),
    ):
        check = classifier(5, k, 5-k, reflected, mode, *derived[k], sign)
        visits, depth = cover(f"n=5, k={k}, reflected={reflected}, {mode}",
                              (bounds(lo, hi), bounds(0, 1)), check, (1, 1))
        print(f"PASS n=5 k={k} reflected={reflected} {mode}, {visits} visits, depth {depth}")
    small = Q(1, 400)
    comparisons = [
        1-6*Q(1, 16)>0, 1-4*Q(1, 16)>0, 6-4*Q(1, 16)>0,
        3-6*small>0, 15-18*small-3*small**2>12, small/3<Q(1, 30)**2,
        2*small**2+4+Q(45, 30)+60*small+6<12,
        5+Q(60, 30)+18*small-12<-Q(49, 10),
        2+3*small*(small+1)<Q(21, 10), Q(21, 10)*12-6*Q(49, 10)<0,
    ]
    for j, comparison in enumerate(comparisons, 1):
        require(comparison, f"small-x curvature comparison {j}")
    print(f"PASS {len(comparisons)} rational bounds for small-x cases")


def dimension_four():
    P, W = derive(1, 3)[:2]
    for mode, lower, expected in (
        ("direct", Q(1, 3), (5, 2)),
        ("reciprocal", 0, (27, 7)),
    ):
        label = f"dimension four outer {mode}"
        check = classifier(4, 1, 3, True, mode, P, W, upper_offset=False)
        visits, depth = cover(label, (bounds(lower, 1), bounds(0, 1)),
                              check, (1, 1), depth_cap=12, visit_cap=100)
        require((visits, depth) == expected, f"{label}: box visit and depth counts")
        print(f"PASS {label}: {visits} visits, depth {depth}")


def middle_dimension(n):
    deepest = 0
    count = visits_for_n = 0
    polys = {k: derive(k, n-k)[:2] for k in range(1, n-1)}
    for reflected in (False, True):
        ks = range(1, n-2) if reflected else range(2, n-1)
        for k in ks:
            l = n-k
            if reflected:
                cases = [("reciprocal", 0, min(1, Q(l, k)))]
                if k < l:
                    cases.append(("direct", Q(k, l), 1))
            else:
                cases = [("x-axis", 0, 1), ("y-axis", 0, 1)]
                if k+1 > l:
                    cases.append(("direct", 1, Q(k+1, l)))
            for mode, lo, hi in cases:
                check = classifier(n, k, l, reflected, mode, *polys[k])
                label = f"n={n}, k={k}, reflected={reflected}, {mode}"
                visits, depth = cover(label, (bounds(lo, hi), bounds(0, 1)),
                                      check, (1, 1), depth_cap=44, visit_cap=300_000)
                count += 1
                visits_for_n += visits
                deepest = max(deepest, depth)
    require(count == 4*n-11, f"n={n} rectangle count")
    print(f"PASS n={n}, {count} curvature rectangles, {visits_for_n} visits", flush=True)
    return count, visits_for_n, deepest


def middle_range():
    with ProcessPoolExecutor(max_workers=4) as executor:
        results = list(executor.map(middle_dimension, range(16, 5, -1)))
    total_rectangles = sum(row[0] for row in results)
    total_visits = sum(row[1] for row in results)
    deepest = max(row[2] for row in results)
    require(total_rectangles == 363, "middle range rectangle total")
    print(f"PASS {total_rectangles} curvature rectangles, {total_visits} visits, maximum depth {deepest}")


if __name__ == "__main__":
    checks = {"four": dimension_four, "five": dimension_five, "middle": middle_range}
    require(len(sys.argv) == 2 and sys.argv[1] in checks, "expected four, five or middle")
    checks[sys.argv[1]]()
    print("ALL CHECKS PASSED")

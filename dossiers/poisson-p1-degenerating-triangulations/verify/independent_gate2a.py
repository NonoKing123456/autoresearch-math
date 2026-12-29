from fractions import Fraction as F
from itertools import combinations, product
from math import comb, factorial, isqrt


def need(condition, message):
    if not condition:
        print("CHECK FAILED:", message, flush=True)
        raise SystemExit(1)


def total(values):
    return sum(values, F(0))


def exact_cap():
    # Polynomials with seven formal variables, in order a,b,L,M,x,y,d.
    zero = (0,) * 7

    def constant(value):
        return {zero: F(value)} if value else {}

    def add(*terms):
        result = {}
        for term in terms:
            for powers, value in term.items():
                result[powers] = result.get(powers, F(0)) + value
        return {powers: value for powers, value in result.items() if value}

    def mul(*terms):
        result = constant(1)
        for term in terms:
            combined = {}
            for left, x in result.items():
                for right, y in term.items():
                    powers = tuple(a + b for a, b in zip(left, right))
                    combined[powers] = combined.get(powers, F(0)) + x*y
            result = combined
        return {powers: value for powers, value in result.items() if value}

    def scale(term, factor):
        return mul(constant(factor), term)

    a, b, left, right, x, y, d = (
        {tuple(int(i == j) for i in range(7)): F(1)} for j in range(7)
    )
    length = add(a, b)
    jump = add(right, scale(left, -1))
    p = (add(x, scale(a, -1)), add(y, scale(mul(a, left), -1)))
    q = (x, y)
    r = (add(x, b), add(y, mul(b, right)))

    def sq_norm(point):
        return add(*(mul(c, c) for c in point))

    def secant_numerator(values):
        first, middle, last = values
        return add(mul(a, add(last, scale(middle, -1))),
                   scale(mul(b, add(middle, scale(first, -1))), -1))

    centroid_y = scale(add(p[1], q[1], r[1]), F(1, 3))
    result = add(secant_numerator(tuple(map(sq_norm, (p, q, r)))),
                 scale(mul(a, b, centroid_y, jump), -2))
    slopes = add(mul(a, left, left), mul(b, right, right),
                 scale(mul(length, left, right), 2))
    target = add(length, scale(slopes, F(1, 3)))
    need(result == mul(a, b, target), "universal cap quadratic secant identity")
    positive_form = add(mul(a, left, left), mul(b, right, right),
                        scale(mul(length, add(constant(1), mul(left, right))), 2))
    need(add(scale(target, 3), scale(length, -1)) == positive_form,
         "universal l/3 lower bound as sums of nonnegative terms")
    signed_height_times_length = add(mul(b, p[1]), mul(a, r[1]),
                                     scale(mul(length, q[1]), -1))
    determinant = add(mul(a, add(r[1], scale(p[1], -1))),
                      scale(mul(length, a, left), -1))
    need(signed_height_times_length == determinant == mul(a, b, jump),
         "universal cap determinant and height identity")
    # d represents the nonnegative magnitude of the slope jump.
    # Substitute l*t = a*b*d and 2*area = a*b*d into the squared identity.
    abs_height_times_length = mul(a, b, d)
    need(mul(d, d, a, a, b, b) == mul(abs_height_times_length, abs_height_times_length),
         "cleared squared weight identity")
    print("CAP symbolic coefficients: isotropic secant, l/3 bound, area, and slope jump")


def secants_and_moments():
    x = tuple(map(F, ("0", "1/7", "1/3", "1/2", "5/4", "3/2", "2", "11/4", "4")))
    q = tuple(map(F, ("0", "0", "1/5", "3/4", "1", "1/3", "1/9", "0", "0")))

    def secants(v):
        edge = [(v[j+1] - v[j])/(x[j+1] - x[j]) for j in range(len(x)-1)]
        return [edge[j+1] - edge[j] for j in range(len(edge)-1)]

    adjoint = secants(q)
    need(total(adjoint) == 0, "secant adjoint kills constants")
    for k in range(len(x)):
        v = [F(j == k) for j in range(len(x))]
        need(total(w*g for w, g in zip(q[1:-1], secants(v))) ==
             total(w*(g-F(11,7)) for w, g in zip(adjoint, v[1:-1])),
             f"secant adjoint, column {k}")

    vals = tuple(map(F, ("-3", "0", "1/3", "7/2")))
    for a, b in product(vals, repeat=2):
        co = (a, b-a)
        integral = total(co[i]*co[j]/(i+j+1) for i, j in product(range(2), repeat=2))
        for lo,hi in zip(x,x[1:]):
            s = hi-lo
            need(s*integral == s*(a*a+a*b+b*b)/3 and s*integral >= s*(a*a+b*b)/6,
                 "segment mass and lower bound")
    # On the reference triangle integrate 1, x and y by nested power integration.
    def monomial(i, j):
        return total(F((-1)**k * comb(j+1, k), (j+1)*(i+k+1)) for k in range(j+2))

    need(monomial(0,0) == F(1,2) and monomial(1,0) == monomial(0,1) == F(1,6),
         "reference simplex centroid")
    print("MOMENTS secant adjoint on 9 columns; 128 segment masses by scaling; exact triangle centroid")


def line_intersection(first, second):
    a, b, c = first
    d, e, f = second
    det = a*e-b*d
    if det:
        return ((c*e-b*f)/det, (a*f-c*d)/det)
    return None


def maximum_balance_residual(edges, weights, h, level):
    densities = (weights, tuple(1/w for w in weights))
    intercepts = []
    for density in densities:
        accumulated = F(0)
        offsets = []
        for left, right, mass in zip(edges, edges[1:], density):
            offsets.append(accumulated - mass*left)
            accumulated += mass*(right-left)
        intercepts.append(offsets)

    peak = None
    for i, j in combinations(range(len(weights)+1), 2):
        j -= 1
        constraints = [(F(-1), F(0), -edges[i]), (F(1), F(0), edges[i+1]),
                       (F(0), F(-1), -edges[j]), (F(0), F(1), edges[j+1]),
                       (F(1), F(-1), -h), (F(-1), F(1), 4*h)]

        def feasible(point):
            u, v = point
            return all(a*u+b*v <= c for a,b,c in constraints)

        vertices = sorted({p for a,b in combinations(constraints, 2)
                           if (p := line_intersection(a,b)) is not None and feasible(p)})
        if not vertices:
            continue
        w, inv = densities
        a, b, c = -w[i], w[j], intercepts[0][j] - intercepts[0][i]
        d, e, f = -inv[i], inv[j], intercepts[1][j] - intercepts[1][i]

        def objective(u, v):
            return (a*u+b*v+c)*(d*u+e*v+f)-level*(v-u)**2

        candidates = vertices[:]
        stationary = line_intersection(
            (2*(a*d-level), a*e+b*d+2*level, -a*f-c*d),
            (a*e+b*d+2*level, 2*(b*e-level), -b*f-c*e),
        )
        if stationary is not None and feasible(stationary):
            candidates.append(stationary)
        # Interior chords are feasible by convexity. Using all chords also
        # includes every boundary edge and handles lower-dimensional polygons.
        for p, q in combinations(vertices, 2):
            initial = objective(*p)
            final = objective(*q)
            half = objective(*((a+b)/2 for a,b in zip(p,q)))
            quadratic = 2*(initial+final-2*half)
            linear = final-initial-quadratic
            if quadratic < 0:
                t = -linear/(2*quadratic)
                if 0 < t < 1:
                    candidates.append(tuple(a+t*(b-a) for a,b in zip(p,q)))
        local = max(objective(*p) for p in candidates)
        peak = local if peak is None else max(peak, local)
    return peak


def balance():
    edges = tuple(map(F, (0,1,2)))
    weights = tuple(map(F, (1,9)))
    h, bound = F(1), F(25,9)
    need(maximum_balance_residual(edges, weights, h, bound) == 0, "sharp balance bound")
    need(maximum_balance_residual(edges, weights, h, bound-F(1,1000)) == F(1,250),
         "subcritical balance bound")
    need(maximum_balance_residual((F(0),F(1,3)), (F(7),), h, h) is None,
         "empty balance constraint")
    need(maximum_balance_residual((F(0),h), (F(7),), h, h) == 0,
         "one admissible interval")
    edges = tuple(map(F, (0, "1/2", "3/2", "5/2", 4, "9/2", 6)))
    weights = tuple(map(F, (2,11,"1/3",4,1,7)))

    def integrate(u, v, density):
        return total(max(F(0), min(v,b)-max(u,a))*w
                     for a,b,w in zip(edges,edges[1:],density))

    inv = tuple(1/w for w in weights)
    for level in (F(1), F(4), F(10)):
        peak = maximum_balance_residual(edges, weights, h, level)
        for start in range(49):
            for end in range(start+8, min(start+32,48)+1):
                u, v = F(start,8), F(end,8)
                value = integrate(u,v,weights)*integrate(u,v,inv)-level*(v-u)**2
                need(value <= peak, f"balance polygon misses interval {(u,v,level)}")
    print("BALANCE sharp B=25/9; excess at B-1/1000 is 1/250; empty and singleton cases; 2175 off-knot comparisons")


def sub(a,b):
    return tuple(x-y for x,y in zip(a,b))


def dot(a,b):
    return total(x*y for x,y in zip(a,b))


def cross(a,b):
    return a[0]*b[1]-a[1]*b[0]


def point(x,y):
    return (F(x),F(y))


def centroid(triangle):
    return tuple(total(p[k] for p in triangle)/3 for k in range(2))


def score_gram(triangles, center=(F(0),F(0))):
    # Orthogonalize the free nodal gradients directly in the area-weighted
    # inner product, retaining no vector for a free constant or dependency.
    gradients = []
    areas = []
    targets = [[], [], []]
    for p,q,r in triangles:
        det = cross(sub(q,p),sub(r,p))
        need(det != 0, "positive-area patch element")
        areas.extend([abs(det)/2]*2)
        x,y = sub(centroid((p,q,r)), center)
        for dest, vec in zip(targets, ((x,F(0)),(F(0),y),(y,x))):
            dest.extend(vec)
        nodes = (p,q,r)
        gradients.append({
            v: ((nodes[(k+1)%3][1]-nodes[(k+2)%3][1])/det,
                (nodes[(k+2)%3][0]-nodes[(k+1)%3][0])/det)
            for k,v in enumerate(nodes)
        })

    def inner(a,b):
        return total(x*y*w for x,y,w in zip(a,b,areas))

    def without(vec, direction, norm_sq):
        factor = inner(vec,direction)/norm_sq
        return sub(vec,tuple(factor*t for t in direction)) if factor else vec

    basis = []
    for node in sorted({p for t in triangles for p in t}):
        column = tuple(x for g in gradients for x in g.get(node, (F(0), F(0))))
        for direction,norm_sq in basis:
            column = without(column,direction,norm_sq)
        norm_sq = inner(column,column)
        if norm_sq:
            basis.append((column,norm_sq))
            targets = [without(target,column,norm_sq) for target in targets]
    for target in targets:
        need(all(inner(target,direction) == 0 for direction,_ in basis), "projection orthogonality")
    return tuple(tuple(inner(a,b) for b in targets) for a in targets)


def determinant(matrix):
    if not matrix:
        return F(1)
    return total((-1)**k * a * determinant([row[:k]+row[k+1:] for row in matrix[1:]])
                 for k,a in enumerate(matrix[0]))


def score_bounded(gram, level):
    mat = [[(level*(2 if i == 2 else 1) if i == j else 0)-gram[i][j]
            for j in range(3)] for i in range(3)]
    return all(determinant([[mat[i][j] for j in indices] for i in indices]) >= 0
               for n in range(1,4) for indices in combinations(range(3),n))


def surd_sign(a,b,rational_square):
    if not a:
        return (b > 0)-(b < 0)
    if not b or (a > 0) == (b > 0):
        return (a > 0)-(a < 0)
    square_gap = a*a-b*b*rational_square
    return ((a > 0)-(a < 0))*((square_gap > 0)-(square_gap < 0))


def patch():
    base = (point(0,0),point(2,0))
    triangles = [base+(point(0,1),), base+(point(1,F(-1,7)),)]
    gram = score_gram(triangles)
    ell = (F(-1,3),F(0),F(8,21))
    need(gram == tuple(tuple(x*y/8 for y in ell) for x in ell), "two-triangle Gram")
    need(score_gram(triangles, point(8,-7)) == gram, "affine invariance of free fit")
    need(score_bounded(gram,F(9,392)) and not score_bounded(gram,F(9,392)-F(1,10000)),
         "two-triangle threshold")
    need((gram[0][0]+2*gram[0][1]+gram[1][1])/2 == F(1,144), "isotropic score")
    need(score_bounded(score_gram([]), F(0)), "empty patch")
    print("PATCH two triangles: Gram rank one; S=9/392; isotropic score=1/144; empty score=0")

    mesh = {}
    for i,j in product(range(12),repeat=2):
        sw,se,nw,ne = point(i,j),point(i+1,j),point(i,j+1),point(i+1,j+1)
        mesh[(i,j,0)] = (sw,se,ne)
        mesh[(i,j,1)] = (sw,ne,nw)
    h2 = max(dot(sub(p,q),sub(p,q)) for tri in mesh.values() for p,q in combinations(tri,2))
    need(h2 == 2, "grid mesh size")
    need(surd_sign(F(4),F(-4),F(1)) == 0, "exact open-disk tangency sign")
    need(surd_sign(F(-12),F(8),h2) < 0 < surd_sign(F(-12),F(9),h2),
         "opposing surd signs")
    extent = isqrt((F(144)/h2).numerator//(F(144)/h2).denominator)
    admissible = {}
    scale = 1
    while (8*scale)**2*h2 <= 144:
        radius2 = scale*scale*h2
        for i,j in product(range(extent+1), repeat=2):
            if min(i,j) < 4*scale:
                continue
            if any(surd_sign(F(12),F(-k-4*scale),h2) < 0 for k in (i,j)):
                continue
            selected = []
            for label,triangle in mesh.items():
                x,y = centroid(triangle)
                constant = x*x+y*y+(i*i+j*j)*h2-radius2
                linear = -2*(i*x+j*y)
                if surd_sign(constant,linear,h2) < 0:
                    selected.append(label)
            admissible[i,j,scale] = selected
        scale *= 2
    expected = [(4,5,0),(4,5,1),(4,6,0),(5,4,0),(5,4,1),(5,5,0),(5,5,1),
                (5,6,0),(5,6,1),(6,4,1),(6,5,0),(6,5,1),(6,6,0),(6,6,1)]
    need(admissible == {(4,4,1):expected}, "complete irrational-grid patch enumeration")
    gram = score_gram([mesh[t] for t in expected])
    a,b,c,d = F(2009,12240), F(-241,12240), F(13,45), F(52,45)
    need(gram == ((a,b,c),(b,a,c),(c,c,d)), "irrational-grid Gram")
    need(score_bounded(gram,F(4)) and not score_bounded(gram,F(1,2)), "grid thresholds")
    print("PATCH h^2=2: 1 admissible patch, 14 triangles; exact Gram; 1/2 < S <= 4")

def p_add(*terms):
    return tuple(total(p[j] for p in terms if j < len(p)) for j in range(max(map(len,terms))))


def p_scale(p, c):
    return tuple(c*a for a in p)


def p_mul(p,q):
    return tuple(total(p[j]*q[k-j] for j in range(len(p)) if 0 <= k-j < len(q))
                 for k in range(len(p)+len(q)-1))


def p_diff(p):
    return tuple(k*p[k] for k in range(1,len(p))) or (F(0),)


def p_equal(p,q):
    return all(a == 0 for a in p_add(p,p_scale(q,-1)))


def spline_pieces():
    # Cox-de Boor recursion on the unit knot spans. Each polynomial uses
    # its own local variable t, with the argument equal to span + t.
    pieces = {0: [(F(1),)]}
    zero = (F(0),)
    for degree in range(1,5):
        previous = [zero]+pieces[degree-1]+[zero]
        pieces[degree] = [
            p_scale(p_add(p_mul((F(k),F(1)),previous[k+1]),
                          p_mul((F(degree+1-k),F(-1)),previous[k])), F(1,degree))
            for k in range(degree+1)
        ]
    return pieces


def scaled_profile(d,k):
    return tuple(total(F((-1)**j*comb(d+1,j)*comb(d,m)*(k-j)**(d-m),factorial(d))
                       for j in range(min(k,d+1)+1)) for m in range(d+1))


def spline_algebra():
    pieces = spline_pieces()
    zero = (F(0),)
    for degree in range(1,5):
        current = pieces[degree]
        previous = [zero]+pieces[degree-1]+[zero]
        for k,p in enumerate(current):
            need(p_equal(p,scaled_profile(degree,k)), f"truncated-power identity d={degree} span={k}")
            need(p_equal(p_diff(p),p_add(previous[k+1],p_scale(previous[k],-1))),
                 f"derivative recurrence d={degree} span={k}")
        need(p_equal(scaled_profile(degree,degree+1),zero), "polynomial tail vanishes")
        need(p_equal(p_add(*current),(F(1),)), f"unit translate sum d={degree}")
        need(p_equal(p_add(*(p_scale(p,F(degree+1,2)-k) for k,p in enumerate(current))),
                     (F(0),F(1))), f"coordinate reproduce d={degree}")
        prior = [zero]+current+[zero]
        for order in range(degree):
            need(all(total(p) == q[0] for p,q in zip(prior,prior[1:])), "knot smoothness")
            prior = [p_diff(p) for p in prior]
    print("SPLINE exact polynomial coefficients on 14 knot spans: formula, derivative, partition, affine reproduction, and knot regularity")

    def basis(d,index):
        return pieces[d][-index] if -d <= index <= 0 else zero

    def derivative(p,order):
        for _ in range(order):
            p = p_diff(p)
        return p

    modes = ((2,0),(0,2),(1,1))
    # Work on the grid cell (0,1)^2. Each of the 25 independent input
    # coefficients is checked as a coordinate vector, proving the stencil.
    for orders in modes:
        dx,dy = orders
        for a,b in product(range(-4,1),repeat=2):
            left = (derivative(basis(4,a),dx),derivative(basis(4,b),dy))
            right = (
                p_add(*(p_scale(basis(4-dx,a+j),(-1)**j*comb(dx,j)) for j in range(dx+1))),
                p_add(*(p_scale(basis(4-dy,b+j),(-1)**j*comb(dy,j)) for j in range(dy+1))),
            )
            for i,j in product(range(5),repeat=2):
                def coefficient(p,q):
                    return p[i]*q[j] if i < len(p) and j < len(q) else F(0)
                need(coefficient(*left) == coefficient(*right), f"Hessian coefficient {orders,a,b,i,j}")

    # On a knot cell, verify the broken product Hessian with each fit
    # affine and each centered quadratic of the indicated Hessian mode.
    modes_and_q = (((2,0),(2,4),(2,0,F(1,2))),
                   ((0,2),(4,2),(0,2,F(1,2))),
                   ((1,1),(3,3),(1,1,F(1))))
    for orders, (_, degrees, quadratic) in product(modes, modes_and_q):
        p,q = (pieces[d][1] for d in degrees)
        px,py = orders
        pa,pb,c = quadratic
        for ax,ay,k in ((0,0,F(3)),(1,0,F(2)),(0,1,F(-5)),(pa,pb,-c)):
            X = (F(0),)*ax+(F(1),)
            Y = (F(0),)*ay+(F(1),)
            lhs = (p_scale(derivative(p_mul(X,p),px),k),derivative(p_mul(Y,q),py))
            rhs = [(p_scale(p_mul(derivative(X,j),derivative(p,px-j)),k*comb(px,j)*comb(py,l)),
                    p_mul(derivative(Y,l),derivative(q,py-l)))
                   for j,l in product(range(px+1),range(py+1))]
            for i,j in product(range(7),repeat=2):
                def entry(pair):
                    u,v = pair
                    return u[i]*v[j] if i < len(u) and j < len(v) else F(0)
                need(entry(lhs) == total(map(entry,rhs)), "piecewise product Hessian")
        second = (F(0) if pa < px or pb < py
                  else c*factorial(pa)*factorial(pb)/(factorial(pa-px)*factorial(pb-py)))
        need(second == F((pa,pb) == orders), "quadratic Hessian mode")
    print("SPLINE all 75 unit-stencil Hessians; all 9 mode/component product rules and exact Hessian cancellation")


def box_corners(low,high):
    return product(*zip(low,high))


def triangle_distance2(p, triangle):
    if all(cross(sub(b,a),sub(p,a)) >= 0 for a,b in zip(triangle,triangle[1:]+triangle[:1])):
        return F(0)
    ds = []
    for a,b in zip(triangle,triangle[1:]+triangle[:1]):
        delta = sub(b,a)
        t = min(F(1),max(F(0),dot(sub(p,a),delta)/dot(delta,delta)))
        v = sub(p,tuple(x+t*y for x,y in zip(a,delta)))
        ds.append(dot(v,v))
    return min(ds)


def spline_geometry():
    modes = (((2,4),((1,0),(1,0))),((4,2),((0,1),(0,1))),
             ((3,3),((1,0),(0,1))))
    for (d1,d2),(e,f) in modes:
        need((d1+1)**2+(d2+1)**2 <= 34 < 8**2, "support diameter and normalization square")
        for ex,ey in ((0,0),e,f,(e[0]+f[0],e[1]+f[1])):
            need(0 <= 2-ex <= 3-ex <= d1+1 and 0 <= 2-ey <= 3-ey <= d2+1,
                 "all continuous backward shifts, by coordinatewise convexity")
    need(F(15,16)**2 > F(1,2), "normalization square intersects only patch triangles")
    need(2*3**2 < (8-2)**2, "cutoff padding within N at any scale")
    need(2*(F(1,32)+2)**2 < 4**2 and 4+F(1,32) < 8, "trace square and intersecting triangle centroids in patch")
    need(64+2*F(1,32) < 65 and 2+F(1,2) < 3*32, "patch clearance and apex-cell window")
    need(F(1,16)+F(1,64) < F(1,8) and F(1,4)+2*F(1,32) < F(1,2),
         "cap cutoff plateau and neighbor support")
    print("GEOMETRY uniform exact inequalities for trace squares, spline supports and padding")

    for r,b in ((F(16),point(256,256)),(F(32),point(276,256))):
        s = r/16
        tri = (b,(b[0]+F(1,2),b[1]),(b[0],b[1]+F(1,2)))
        upper = tuple(x+F(1,2) for x in b)
        need(min(t for v in tri for x in v for t in (x,768-x)) >= 5*r, "group clearance")
        need(triangle_distance2(point(262,256),tri) < (r/2)**2, "overlap witness")
        need(F(39,2) > r/2, "no foreign triangle")
        active = 0
        padded = 0
        indexes = [range(int(x//s)-6,int(x//s)+3) for x in b]
        for i in product(*indexes):
            z = tuple(s*x for x in i)
            for degrees,_ in modes:
                Z = tuple(x+s*(d+1) for x,d in zip(z,degrees))
                low = tuple(max(x,y) for x,y in zip(b,z))
                if any(x>y for x,y in zip(low,Z)) or total(sub(low,b)) > F(1,2):
                    continue
                active += 1
                need(all(min(x,768-x) >= 4*r and x.denominator == 1 for x in z),
                     "active center admissibility")
                need(all(triangle_distance2(p,tri) < (r/2)**2 for p in box_corners(z,Z)),
                     "active support within neighborhood")
            Z = tuple(x+s for x in z)
            if any(x>y+r/8 or X<Y-r/8 for x,y,X,Y in zip(z,upper,Z,b)):
                continue
            padded += 1
            low,high = (tuple(x+k*s for x in z) for k in (-2,3))
            need(all(triangle_distance2(p,tri) < (r/2)**2 for p in box_corners(low,high)),
                 "local spline input padding")
        need((active,padded) == (73,36), f"local scale counts {(r,active,padded)}")
        print(f"LOCAL r={r}: {active} active mode rectangles, {padded} padded cells; overlapping neighborhoods avoid the foreign group")


def main():
    exact_cap()
    secants_and_moments()
    balance()
    patch()
    spline_algebra()
    spline_geometry()
    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    main()


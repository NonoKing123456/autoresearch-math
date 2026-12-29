from itertools import combinations, product

from exact_common import Q, affine_gradient, area, determinant, dot, require, total


def secants(nodes, values):
    slopes = [(v-u)/(b-a) for a, b, u, v in
              zip(nodes, nodes[1:], values, values[1:])]
    return [v-u for u, v in zip(slopes, slopes[1:])]


def cap_checks():
    lengths = list(map(Q, ('1/8', '1/3', '1', '3', '8')))
    slopes = list(map(Q, ('-1', '-1/3', '0', '1/3', '1')))
    cases = 0
    for a, b, left, right, y, center in product(lengths, lengths, slopes, slopes,
                                                map(Q, (-2, 0, 3)), ((0, 0), (2, -1))):
        if left == right:
            continue
        xs = (-a, Q(0), b)
        ys = (y-a*left, y, y+b*right)
        cap = tuple(zip(xs, ys))
        length = a+b
        height = abs(y - ((b*ys[0]+a*ys[2])/length))
        w = (a*b)**2 / height
        dy = secants(xs, ys)[0]
        values = tuple((x-center[0])**2+(v-center[1])**2 for x, v in cap)
        gradient = affine_gradient(cap, values)
        gy = 2*(total(ys)/3-center[1])
        forcing = dy*(gradient[1]-gy)
        formula = length+(a*left**2+b*right**2+2*length*left*right)/3
        require(area(cap) == length*height/2 and abs(dy) == length*height/(a*b)
                and dy**2/area(cap) == 2*length/w and forcing == formula
                and forcing >= length/3, ('B4', cap, center, forcing, formula))
        cases += 1
    xs = list(map(Q, ('0','1/7','1/3','1/2','5/4','3/2','2','11/4','4')))
    cutoff = list(map(Q, ('0','0','1/5','3/4','1','1/3','1/9','0','0')))
    adjoint = secants(xs, cutoff)
    for j in range(len(xs)):
        g = [Q(i == j) for i in range(len(xs))]
        require(dot(cutoff[1:-1], secants(xs, g)) == dot(g[1:-1], adjoint),
                ('secant adjoint basis', j))
    require(total(adjoint) == 0, ('secant adjoint zero sum', adjoint))
    # Simpson integration is exact for the square of an affine function.
    values = list(map(Q, ('-3','0','1/3','7/2')))
    for a, b in zip(xs, xs[1:]):
        for u, v in product(values, repeat=2):
            integral = (b-a)*(u*u+4*((u+v)/2)**2+v*v)/6
            require(integral == (b-a)*(u*u+u*v+v*v)/3
                    and integral >= (b-a)*(u*u+v*v)/6, ('affine square', a, b, u, v))
    print(f"Cap forcing and reciprocal factor B4: {cases} cases; secant adjoint: 9 basis vectors; affine mass: 128 cases")


def interval_integral(edges, values, left, right):
    return total(max(Q(0), min(right,b)-max(left,a))*w
                 for a,b,w in zip(edges,edges[1:],values))


def balance_maximum(edges, weights, h, bound):
    inverse = [1/w for w in weights]
    best = None
    for i, j in combinations(range(len(weights)+1), 2):
        # The pair of endpoint cells is (i, j-1), including i == j-1.
        j -= 1
        constraints = [
            (Q(-1), Q(0), -edges[i]), (Q(1), Q(0), edges[i+1]),
            (Q(0), Q(-1), -edges[j]), (Q(0), Q(1), edges[j+1]),
            (Q(1), Q(-1), -h), (Q(-1), Q(1), 4*h),
        ]

        def feasible(p):
            return all(a*p[0]+b*p[1] <= c for a,b,c in constraints)

        vertices = set()
        for (a,b,c), (d,e,f) in combinations(constraints, 2):
            det = a*e-b*d
            if det:
                p = ((c*e-b*f)/det, (a*f-c*d)/det)
                if feasible(p):
                    vertices.add(p)
        if not vertices:
            continue
        def primitive(k, values):
            return total((edges[m+1]-edges[m])*values[m] for m in range(k))-edges[k]*values[k]
        a,b,c = -weights[i], weights[j], primitive(j,weights)-primitive(i,weights)
        d,e,f = -inverse[i], inverse[j], primitive(j,inverse)-primitive(i,inverse)
        xx, xy, yy = a*d-bound, a*e+b*d+2*bound, b*e-bound
        x, y, constant = a*f+c*d, b*f+c*e, c*f

        def value(point):
            u,v = point
            return xx*u*u+xy*u*v+yy*v*v+x*u+y*v+constant

        candidates = set(vertices)
        for p, q in combinations(sorted(vertices), 2):
            du,dv = (q[0]-p[0], q[1]-p[1])
            curvature = xx*du*du+xy*du*dv+yy*dv*dv
            linear = (2*xx*p[0]+xy*p[1]+x)*du+(xy*p[0]+2*yy*p[1]+y)*dv
            if curvature:
                t = -linear/(2*curvature)
                if 0 < t < 1:
                    candidates.add((p[0]+t*du,p[1]+t*dv))
        det = 4*xx*yy-xy*xy
        if det:
            p = ((-2*yy*x+xy*y)/det, (xy*x-2*xx*y)/det)
            if feasible(p):
                candidates.add(p)
        # A non-isolated stationary set has a point on the polygon boundary.
        for p in candidates:
            exact = interval_integral(edges,weights,*p)*interval_integral(edges,inverse,*p)-bound*(p[1]-p[0])**2
            require(value(p) == exact, ('balance objective independently integrated', p, value(p), exact))
            if best is None or exact > best:
                best = exact
    return best


def balance_checks():
    h = Q(1)
    edges = list(map(Q, (0,1,2)))
    weights = list(map(Q, (1,9)))
    at_limit = balance_maximum(edges,weights,h,Q(25,9))
    below_limit = balance_maximum(edges,weights,h,Q(25,9)-Q(1,1000))
    require(at_limit == 0 and below_limit == Q(1,250),
            ('two-cell balance thresholds', at_limit, below_limit))
    for endpoint, expected in ((Q(1,3),None),(Q(1),Q(0))):
        result = balance_maximum([Q(0),endpoint],[Q(7)],h,Q(1))
        require(result == expected, ('degenerate balance region', endpoint, result))
    edges = [Q(i,2) for i in range(17)]
    weights = [Q(n) for n in (2,5,1,7,3,6,4,3,2,5,2,1,6,3,7,2)]
    inv = [1/w for w in weights]
    bound = Q(5,2)
    exact = balance_maximum(edges,weights,h,bound)
    require(exact <= 0, ('nonuniform balance fixture', exact))
    sample = [Q(i,16) for i in range(129)]
    dense = max(interval_integral(edges,weights,u,v)*interval_integral(edges,inv,u,v)
                -bound*(v-u)**2 for u,v in combinations(sample,2) if h <= v-u <= 4*h)
    require(dense <= exact, ('dense intervals exceed exact maximum', dense,exact))
    interval_left,interval_right = Q(1,8),Q(63,8)
    count = (interval_right-interval_left)//h
    step = (interval_right-interval_left)/count
    blocks = [interval_left+i*step for i in range(count+1)]
    w = [interval_integral(edges,weights,a,b) for a,b in zip(blocks,blocks[1:])]
    invw = [interval_integral(edges,inv,a,b) for a,b in zip(blocks,blocks[1:])]
    require(all(w[i]*invw[i] >= h*h and w[i]*invw[i] <= 4*bound*h*h for i in range(count)),
            ('C1 individual blocks', w,invw))
    require(all(w[i] <= 16*bound*w[i+1] and w[i+1] <= 16*bound*w[i]
                for i in range(count-1)), ('C1 adjacent ratios', w))
    require(total(w)*total(invw) <= 4*bound*(16*bound)**8*(interval_right-interval_left)**2,
            'C1 extended interval')
    print(f"Balance: threshold 25/9 attained; short and singleton domains covered; dense maximum {dense}, exact maximum {exact}; {count} adjacent blocks")


def patch_checks():
    vertices = [(Q(x), Q(y)) for x,y in ((0,0),(2,0),(0,1),(1,Q(-1,7)))]
    triangles = [(vertices[0],vertices[1],vertices[k]) for k in (2,3)]
    weights = [area(tri) for tri in triangles for _ in range(2)]

    def inner(x,y):
        return total(w*a*b for w,a,b in zip(weights,x,y))

    basis = []
    for vertex in vertices:
        column = [c for tri in triangles
                  for c in affine_gradient(tri, [Q(p == vertex) for p in tri])]
        for direction in basis:
            coefficient = inner(column,direction)/inner(direction,direction)
            column = [a-coefficient*b for a,b in zip(column,direction)]
        if any(column):
            basis.append(column)
    require(len(basis) == 3, ('gradient space rank', len(basis)))
    residuals = []
    for mode in range(3):
        values = []
        for tri in triangles:
            x,y = [total(p[d] for p in tri)/3 for d in range(2)]
            values.extend([(x,Q(0)),(Q(0),y),(y,x)][mode])
        for direction in basis:
            coefficient = inner(values,direction)/inner(direction,direction)
            values = [a-coefficient*b for a,b in zip(values,direction)]
        residuals.append(values)
    gram = [[inner(a,b) for b in residuals] for a in residuals]
    ell = [Q(-1,3),Q(0),Q(8,21)]
    require(gram == [[a*b/8 for b in ell] for a in ell], ('patch Gram',gram))

    def minors(g, level):
        metric = [1,1,2]
        matrix = [[level*metric[i]*(i==j)-g[i][j] for j in range(3)] for i in range(3)]
        return [determinant([[matrix[i][j] for j in indices] for i in indices])
                for size in (1,2,3) for indices in combinations(range(3),size)]

    limit = Q(9,392)
    s0 = total(gram[i][j] for i,j in product((0,1),repeat=2))/2
    require(min(minors(gram,limit)) == 0 and min(minors(gram,limit-Q(1,10000))) < 0
            and s0 == Q(1,144) and min(minors([[Q(0)]*3 for _ in range(3)],Q(0))) == 0,
            ('patch score thresholds', gram, s0))
    print(f"Two-triangle patch: exact S={limit}, isotropic S0={s0}; lower threshold rejected; empty score zero")


def moment_checks():
    x = list(map(Q, ('0','1/8','7/8','1','9/8','11/8','2','17/8','9/4')))
    indices = range(1,8)
    lengths = [x[j+1]-x[j-1] for j in indices]
    masses = [length/(j*j+1) for j,length in zip(indices,lengths)]
    windows = ({1,2},{5,6})
    probabilities = [[m if j in window else Q(0) for j,m in zip(indices,masses)]
                     for window in windows]
    capacities = [total(p) for p in probabilities]
    probabilities = [[v/c for v in p] for p,c in zip(probabilities,capacities)]
    means = [dot(x[1:-1],p) for p in probabilities]

    def correct(forcing):
        zeroth, first = total(forcing), dot(x[1:-1],forcing)
        alpha2 = (first-means[0]*zeroth)/(means[1]-means[0])
        alpha1 = zeroth-alpha2
        r = [alpha1*u+alpha2*v for u,v in zip(*probabilities)]
        changes = [a-b for a,b in zip(r,forcing)]
        d = [total(v*max(Q(0),q-x[j]) for j,v in zip(indices,changes)) for q in x]
        energy = total(value**2/m for value,m in zip(r,masses))
        expected = alpha1**2/capacities[0]+alpha2**2/capacities[1]
        require(total(changes) == dot(x[1:-1],changes) == 0 and d[:2] == d[-2:] == [0,0]
                and secants(x,d) == changes and energy == expected,
                ('two-window correction', forcing, d, energy, expected))
        return d, energy

    _, energy = correct([(-1)**j*l/(j+1) for j,l in zip(indices,lengths)])
    y = [Q((-1)**j,64) for j in range(9)]
    dy = secants(x,y)

    def data(a, derivative=False):
        translated = [v+a for v in y]
        def uy(u,v):
            return u*u+2*u*v+3*v*v
        if derivative:
            nodal = [uy(u,v) for u,v in zip(x,translated)]
            targets = [2*u+6*v for u,v in zip(x,translated)]
        else:
            nodal = [u*u*v+u*v*v+v**3 for u,v in zip(x,translated)]
            targets = [uy(u,v) for u,v in zip(x,translated)]
        return [f-g*d for f,g,d in zip(secants(x,nodal),targets[1:-1],dy)]

    a, step = Q(1,7), Q(1,19)
    lower,_ = correct(data(a-step))
    upper,_ = correct(data(a+step))
    derivative,_ = correct(data(a, derivative=True))
    require(any(derivative) and derivative == [(u-l)/(2*step) for l,u in zip(lower,upper)],
            ('translation derivative', derivative, lower, upper))
    print(f"Window correction: both moments and four endpoint values zero; weighted cost {energy}; 9 exact translated derivatives with nonzero interior")

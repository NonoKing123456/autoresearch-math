from fractions import Fraction as F
from itertools import combinations, product


def total(values):
    return sum(values, F(0))


def require(condition, message):
    if not condition:
        print(f'FAIL {message}', flush=True)
        raise SystemExit(1)


def determinant(p, q, r):
    return (q[0]-p[0])*(r[1]-p[1]) - (q[1]-p[1])*(r[0]-p[0])


def length_squared(p, q):
    return total((a-b)**2 for a, b in zip(p, q))


def secant(grid, data, j):
    return ((data[j+1]-data[j])/(grid[j+1]-grid[j])
            - (data[j]-data[j-1])/(grid[j]-grid[j-1]))


def caps():
    steps = tuple(map(F, ('1/8', '1/3', '1', '3', '8')))
    slopes = tuple(map(F, ('-1', '-1/3', '0', '1/3', '1')))
    count = 0
    for a, b, left, right, y in product(steps, steps, slopes, slopes, (-2, 0, 3)):
        if left == right:
            continue
        points = ((-a, y-a*left), (F(0), F(y)), (b, y+b*right))
        grid, heights = zip(*points)
        area = abs(determinant(*points))/2
        height = abs(y - (b*heights[0]+a*heights[2])/(a+b))
        weight = (a*b)**2/height
        dy = secant(grid, heights, 1)
        require(area == (a+b)*height/2 and abs(dy) == (a+b)*height/(a*b)
                and dy**2/area == 2*(a+b)/weight, f'cap geometry {points}')
        for z in ((0, 0), (2, -1)):
            q = [length_squared(p, z) for p in points]
            corrected = secant(grid, q, 1) - 2*(total(heights)/3-z[1])*dy
            expected = a+b + (a*left**2+b*right**2+2*(a+b)*left*right)/3
            require(corrected == expected and corrected >= (a+b)/3,
                    f'cap witness {points}, {z}')
            count += 1
    x = tuple(map(F, ('0','1/7','1/3','1/2','5/4','3/2','2','11/4','4')))
    q = tuple(map(F, ('0','0','1/5','3/4','1','1/3','1/9','0','0')))
    interior = range(1, len(x)-1)
    dq = {j: secant(x, q, j) for j in interior}
    require(total(dq.values()) == 0, 'adjoint annihilates constants')
    for k in range(len(x)):
        node = [F(j == k) for j in range(len(x))]
        require(total(q[j]*secant(x, node, j) for j in interior)
                == total(dq[j]*node[j] for j in interior), f'adjoint basis {k}')
    for j, (a, b) in enumerate(zip(x, x[1:])):
        for u, v in product(map(F, ('-3','0','1/3','7/2')), repeat=2):
            slope = (v-u)/(b-a)
            c = u-slope*a
            integral = c*c*(b-a)+c*slope*(b*b-a*a)+slope*slope*(b**3-a**3)/3
            require(integral == (b-a)*(u*u+u*v+v*v)/3, f'edge mass {j}, {u}, {v}')
    print(f'PASS cap geometry and witness cases={count}, adjoint basis=9, affine edge integrals=128')


def intersections(left, right, cuts, weights):
    return total(w * max(F(0), min(right, b)-max(left, a))
                 for a,b,w in zip(cuts, cuts[1:], weights))


def balance_maximum(cuts, weights, h, bound):
    """Enumerate active constraints for a quadratic on each endpoint rectangle."""
    inv = [1/w for w in weights]
    best = None
    for i in range(len(weights)):
        for j in range(i, len(weights)):
            # Affine integral from u to v in this rectangle, in local coordinates.
            width = cuts[j] - cuts[i]
            def coefficients(values):
                return (intersections(cuts[i], cuts[j], cuts, values), -values[i], values[j])
            a, b, c = coefficients(weights)
            d, e, f = coefficients(inv)
            const, gx, gy = a*d-bound*width**2, a*e+b*d+2*bound*width, a*f+c*d-2*bound*width
            xx, xy, yy = b*e-bound, b*f+c*e+2*bound, c*f-bound
            def value(p):
                x,y = p
                return const+gx*x+gy*y+xx*x*x+xy*x*y+yy*y*y
            halfplanes = [(1,0,cuts[i+1]-cuts[i]), (-1,0,F(0)),
                          (0,1,cuts[j+1]-cuts[j]), (0,-1,F(0)),
                          (1,-1,width-h), (-1,1,4*h-width)]
            def feasible(p):
                return all(a*p[0]+b*p[1] <= c for a,b,c in halfplanes)
            candidates = set()
            for (a,b,c), (d,e,f) in combinations(halfplanes, 2):
                det = a*e-b*d
                if det:
                    p = ((c*e-b*f)/det, (a*f-c*d)/det)
                    if feasible(p):
                        candidates.add(p)
            for p,q in combinations(tuple(candidates), 2):
                if not any(a*p[0]+b*p[1] == c == a*q[0]+b*q[1] for a,b,c in halfplanes):
                    continue
                x,y = p
                u,v = q[0]-x,q[1]-y
                tangent = u*(gx+2*xx*x+xy*y)+v*(gy+xy*x+2*yy*y)
                curve = xx*u*u+xy*u*v+yy*v*v
                if curve:
                    t = -tangent/(2*curve)
                    if 0 < t < 1:
                        candidates.add((x+t*u,y+t*v))
            det = 4*xx*yy-xy**2
            if det:
                p = ((xy*gy-2*yy*gx)/det, (xy*gx-2*xx*gy)/det)
                if feasible(p):
                    candidates.add(p)
            for p in candidates:
                u,v = cuts[i]+p[0], cuts[j]+p[1]
                direct = intersections(u,v,cuts,weights)*intersections(u,v,cuts,inv)-bound*(v-u)**2
                require(value(p) == direct, f'primitive/intersections {u}, {v}')
                best = direct if best is None else max(best, direct)
    return best


def balance():
    unit = tuple(map(F, range(3)))
    weights = [F(1),F(9)]
    require(balance_maximum(unit,weights,F(1),F(25,9)) == 0, 'sharp balance 25/9')
    require(balance_maximum(unit,weights,F(1),F(25,9)-F(1,100)) > 0, 'balance below sharp level')
    cuts = tuple(map(F, ('0','2/3','5/4','3','4','13/2')))
    weights = tuple(map(F, ('2','1/3','5','7/2','2/3')))
    bound = F(8)
    best = balance_maximum(cuts,weights,F(1),bound)
    grid = [F(k,24) for k in range(157)]
    samples = 0
    for u,v in combinations(grid, 2):
        if 1 <= v-u <= 4:
            w = intersections(u,v,cuts,weights)
            inv = intersections(u,v,cuts,[1/x for x in weights])
            require(w*inv-bound*(v-u)**2 <= best, f'balance sampled interval {u}, {v}')
            samples += 1
    require(best <= 0, 'nonuniform fixture must satisfy balance')
    for cells in range(1,7):
        step = cuts[-1]/cells
        masses = [intersections(j*step,(j+1)*step,cuts,weights) for j in range(cells)]
        for a,b in zip(masses,masses[1:]):
            require(max(a/b,b/a) <= 16*bound, f'adjacent masses, partition {cells}')
    print(f'PASS interval balance sharp B=25/9, nonuniform maximum={best}, sample intervals={samples}')


def moments():
    x = tuple(map(F, ('0','1/8','7/8','1','9/8','11/8','2','17/8','9/4')))
    y = [F((-1)**j,64) for j in range(len(x))]
    indices = tuple(range(1,8))
    windows = ((1,2), (5,6))
    lengths = {j:x[j+1]-x[j-1] for j in indices}
    capacity = {j:lengths[j]/(j*j+1) for j in indices}
    def correction(residual):
        # Solve the two moment equations directly for the window multipliers.
        matrix = [[total(x[j]**m*capacity[j] for j in win) for win in windows]
                  for m in (0,1)]
        (a,b), (c,d) = matrix
        rhs0,rhs1 = [total(x[j]**m*residual[j] for j in indices) for m in (0,1)]
        det = a*d-b*c
        require(det != 0, 'moment matrix invertible')
        factors = ((d*rhs0-b*rhs1)/det,(a*rhs1-c*rhs0)/det)
        r = {j:total(k*capacity[j] for win,k in zip(windows,factors) if j in win)
             for j in indices}
        diff = {j:r[j]-residual[j] for j in indices}
        require(all(total(x[j]**m*diff[j] for j in indices)==0 for m in (0,1)), 'two moments')
        weights = [total(capacity[j] for j in win) for win in windows]
        require(total(r[j]**2/capacity[j] for j in indices)
                == total(k*k*w for k,w in zip(factors,weights)), 'window energy')
        hinge = [total(diff[j]*max(F(0),p-x[j]) for j in indices) for p in x]
        require(hinge[:2]==hinge[-2:]==[0,0], 'endpoint pairs')
        require(all(secant(x,hinge,j)==diff[j] for j in indices), 'hinge/recurrence')
        return hinge
    correction({j:F((-1)**j,j+1)*lengths[j] for j in indices})
    def translated(a, derivative=False):
        points = list(zip(x, (w+a for w in y)))
        if derivative:
            nodal = [p*p+2*p*q+3*q*q for p,q in points]
            vertical = [2*p+6*q for p,q in points]
        else:
            nodal = [p*p*q+p*q*q+q**3 for p,q in points]
            vertical = [p*p+2*p*q+3*q*q for p,q in points]
        return correction({j:secant(x,nodal,j)-vertical[j]*secant(x,y,j) for j in indices})
    t, dt = F(1,7), F(1,19)
    require([(u-v)/(2*dt) for u,v in zip(translated(t+dt),translated(t-dt))]
            == translated(t,True), 'translated derivative')
    print('PASS two-moment lift, endpoint slopes and translated derivative on all 9 nodes')

from collections import Counter, defaultdict

from exact_common import Q, area, dot, require, sub, total


def mesh_fixture(n, periodic):
    # Work in units of the longitudinal spacing.
    units = (12 if periodic else 8)*n
    a,b,y0 = units//4,3*units//4,units//2
    m = b-a
    eps = Q(1,units**2)
    special = 2*n+1
    nodes = []
    for j in range(m+1):
        k = j%6
        if periodic:
            height = Q(min(k,6-k),2)+2*eps*(j%2)
        else:
            height = (eps if j == special else Q(j%2))
        nodes.append((Q(a+j),y0+height))
    caps = [tuple(nodes[j-1:j+2]) for j in range(1,m)]
    lower = nodes[::2]
    upper = [nodes[0],*nodes[1:-1:2],nodes[-1]]
    below,above = (y0-2,y0+3) if periodic else (y0,y0+2)
    omitted = {y0-1,y0+1,y0+2} if periodic else {y0+1}
    background = []

    def point(x,y):
        return (Q(x),Q(y))

    def split(ll,lr,ul,ur):
        background.extend([(ll,lr,ur),(ll,ur,ul)])

    def fill(xs,ys):
        for l,r in zip(xs,xs[1:]):
            for d,u in zip(ys,ys[1:]):
                split(point(l,d),point(r,d),point(l,u),point(r,u))

    fill([p[0] for p in lower],range(below+1))
    fill([p[0] for p in upper],range(above,units+1))
    for l,r in zip(lower,lower[1:]):
        if periodic:
            split(point(l[0],below),point(r[0],below),l,r)
    for l,r in zip(upper,upper[1:]):
        split(l,r,point(l[0],above),point(r[0],above))
    y_grid = [y for y in range(units+1) if y not in omitted]
    fill(range(a+1),y_grid)
    fill(range(b,units+1),y_grid)
    return units,nodes,caps,background,special,eps


def validate_cover(triangles,units):
    counts = Counter()
    slabs = defaultdict(list)
    max_diameter2 = Q(0)
    aggregate_area = Q(0)
    for tri in triangles:
        measure = area(tri)
        require(measure > 0, ('zero-area face',tri))
        aggregate_area += measure
        edges = [(a,b) for a,b in zip(tri,tri[1:]+tri[:1])]
        for a,b in edges:
            counts[tuple(sorted((a,b)))] += 1
            max_diameter2 = max(max_diameter2,dot(sub(a,b),sub(a,b)))
        left = int(min(p[0] for p in tri))
        right = int(max(p[0] for p in tri))
        require(0 <= left < right <= units, ('triangle outside mesh width',tri))
        for k in range(left,right):
            sides = []
            for a,b in edges:
                if min(a[0],b[0]) <= k and max(a[0],b[0]) >= k+1:
                    slope = (b[1]-a[1])/(b[0]-a[0])
                    sides.append(tuple(a[1]+slope*(x-a[0]) for x in (k,k+1)))
            require(len(sides) == 2, ('invalid slab trace', k,tri,sides))
            low,high = sorted(sides,key=total)
            slabs[k].append((low,high))
    require(aggregate_area == units**2, ('mesh total area',aggregate_area,units))
    for (a,b),count in counts.items():
        boundary = any(a[d] == b[d] and a[d] in (0,units) for d in (0,1))
        require(count == (1 if boundary else 2), ('edge incidence',a,b,count))
    for k in range(units):
        traces = sorted(slabs[k],key=lambda pair: total(pair[0]))
        previous = (0,0)
        for low,high in traces:
            require(low == previous and all(a <= b for a,b in zip(low,high))
                    and total(low) < total(high), ('slab overlap or gap',k,low,high,previous))
            previous = high
        require(previous == (units,units), ('slab top',k,previous))
    return max_diameter2


def mesh_checks():
    for periodic in (False,True):
        label = 'Periodic path' if periodic else 'Single repaired cap'
        outcomes = []
        for n in (4,8,16):
            units,nodes,caps,background,special,eps = mesh_fixture(n,periodic)
            h2 = validate_cover(caps+background,units)
            require(4 <= h2 <= (16 if periodic else 9), ('diameter bound',label,n,h2))
            require(all(area(t) >= Q(1,2) for t in background),
                    ('background area bound',label,n))
            require(all(abs(q[1]-p[1]) <= 1 for p,q in zip(nodes,nodes[1:])),
                    ('path slope',label,n))
            stiff = []
            for j,tri in enumerate(caps,1):
                height = area(tri) # base has projected length 2
                if periodic:
                    exp = Q(1,2)+2*eps if j%3 == 0 else 2*eps
                    if j%3:
                        stiff.append(set(tri))
                else:
                    exp = eps if j == special else (1+eps)/2 if abs(j-special) == 1 else Q(1)
                    modified = Q(1) if j == special else 1/height
                    require(1 <= modified <= 2, ('modified weight contrast',n,j,modified))
                require(height == exp, ('cap height',label,n,j,height,exp))
            if periodic:
                require(nodes[0] in stiff[0] and nodes[-1] in stiff[-1]
                        and all(a & b for a,b in zip(stiff,stiff[1:])),
                        ('stiff cluster connectivity',n))
            outcomes.append(f"n={n}, {len(caps)+len(background)} triangles, h^2/s^2={h2}")
        print(label + ': ' + ' | '.join(outcomes))

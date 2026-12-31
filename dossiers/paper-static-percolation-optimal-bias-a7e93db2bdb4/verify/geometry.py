"""Finite tests for box cuts and which edges have been seen at a candidate."""
from itertools import product
from fractions import Fraction

def require(test, detail):
    if not test:
        print("FAILED",detail)
        raise SystemExit(1)

def reachable(seed, vertices, graph):
    seen = {seed}
    stack = [seed]
    while stack:
        x = stack.pop()
        for y in graph[x]:
            if y in vertices and y not in seen:
                stack.append(y)
                seen.add(y)
    return seen

def box(shape, rising):
    d = len(shape)
    pts = list(product(*(range(n) for n in shape)))
    allpts = set(pts)
    graph = {x:set() for x in pts}
    edges = set()
    for x in pts:
        for i in range(d):
            y = tuple(t+int(j==i) for j,t in enumerate(x))
            if y in graph:
                graph[x].add(y)
                graph[y].add(x)
                edges.add((x,y))
    squares = {e:set() for e in edges}
    for x in pts:
        for y in graph[x]:
            for z in graph[x]:
                if y>=z:
                    continue
                for w in (graph[y]&graph[z])-{x}:
                    sq = {tuple(sorted(pair)) for pair in ((x,y),(y,w),(w,z),(z,x))}
                    for e in sq:
                        squares[e].update(sq-{e})
    if rising:
        origin = (1,)*d
        face = {x for x in pts if x[0]==shape[0]-1}
        free = sorted(allpts-face-{origin})
    else:
        origin = pts[0]
        free = pts[1:]
    total = 0
    shortest = len(edges)+1
    for bits in range(1<<len(free)):
        a = {origin}|{x for i,x in enumerate(free) if (bits>>i)&1}
        if a==allpts or reachable(origin,a,graph)!=a:
            continue
        if rising:
            if not any(any(t in (0,shape[j]-1) for j,t in enumerate(x)) for x in a):
                continue
            other = reachable(min(face),allpts-a,graph)
        else:
            other = allpts-a
            if reachable(min(other),other,graph)!=other:
                continue
        cut = {(x,y) for x,y in edges if (x in other)!=(y in other)}
        require(bool(cut) and reachable(min(cut),cut,squares)==cut,(shape,a,cut))
        require(all(x in a or y in a for x,y in cut),(shape,'endpoint',a))
        if rising:
            require(len(cut)>=2,('R=1',a,cut))
        total += 1
        shortest = min(shortest,len(cut))
    require(total>0,shape)
    print('box=%s rising=%s cases=%d minimum cut=%d all square-connected' % (shape,rising,total,shortest))

def record(heights, length):
    d = len(heights)
    zero = (0,)*d
    steps = list(product(range(d),(-1,1)))
    def height(x):
        return sum((t*h for t,h in zip(x,heights)), Fraction(0))
    def go(x,s):
        i,v = s
        return tuple(t+v*int(j==i) for j,t in enumerate(x))
    def bond(x,s):
        return tuple(sorted((x,go(x,s))))
    maxima = [s for s in steps if height(go(zero,s))==max(map(abs,heights))]
    chosen = maxima[0]
    back = go(zero,(chosen[0],-chosen[1]))
    preset = {bond(back,s) for s in maxima}
    counts = [0]*length
    def visit(x, high, seen, r):
        star = {bond(x,s) for s in steps}
        if height(x)>high:
            counts[r-1]+=1
            terminal = go(x,chosen)
            expected = {bond(x,s) for s in maxima}
            actual = {b for b in seen|star if max(map(height,b))>=height(terminal)}
            require(not (expected&seen) and actual==expected,(heights,x,actual))
            rel = {tuple(tuple(a-b for a,b in zip(pt,terminal)) for pt in edge) for edge in actual}
            require(rel==preset,(heights,rel,preset))
        if r<length:
            new = seen|star
            for s in steps:
                visit(go(x,s), max(high,height(x)), new, r+1)
    visit(zero,0,preset,0)
    require(min(counts)>0,heights)
    print('height=%s strict records by length=%s fresh and translated correctly' % (heights,counts))

box((3,3),False)
box((2,2,2),False)
box((6,3),True)
for direction in ((1,1),(3,-2),(2,0,-2),(1,1,1)):
    record(direction,5)
print('ALL CHECKS PASSED')

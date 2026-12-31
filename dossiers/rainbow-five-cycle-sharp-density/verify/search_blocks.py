"""Search candidate rooted blocks by splitting the constraints on rainbow cycles.

Use a separate color palette in each copy. A block is repeatable if two
copies glued at x satisfy (R) and one copy has no rainbow five-cycle.
This search is restricted to the specified templates and necessary color
equalities from the proof. Only the Python standard library is required.
"""
from itertools import combinations, product
from check_main import make_graph, paths


def template(attachments, links):
    # Each core is a three-vertex path. Each attachment adds a path in D
    # sending both its ordinary neighbors to one vertex of the core.
    g = {}
    equal = []
    def add(u, v):
        g.setdefault(u, set()).add(v)
        g.setdefault(v, set()).add(u)
        return tuple(sorted((u, v)))

    def fan(prefix):
        v,a,w = (prefix+i for i in 'vaw')
        for u in (v,a,w):
            add(u,'x')
        add(v,a)
        add(w,a)
        return v,a,w

    for j, locs in enumerate(attachments):
        core = fan(str(j))
        for i in locs:
            t = core[i]
            p = 'd'+t
            v,a,w = fan(p)
            b,c = p+'b',p+'c'
            add(b,t)
            add(c,t)
            add(b,v)
            add(c,w)
            equal.append((add(a,'x'),add(t,'x')))
            if i != 1:
                # The two leaves of the attached D path are interchangeable.
                equal.extend([(add(core[1],'x'),add(b,v)),(add(core[1],t),add(w,c))])
    for i,(u,v) in enumerate(links):
        add('b'+str(i),u)
        add('b'+str(i),v)
    return g,equal


def search(g, equal):
    edges = [e for e in combinations(sorted(g),2) if e[1] in g[e[0]]]
    index = {e:i for i,e in enumerate(edges)}
    m = len(edges)
    cycles = set()
    demands = []

    def routes(u,v,k):
        return [tuple(index[tuple(sorted(e))] for e in zip(p,p[1:]))
                for p in paths(g,u,v,k)]

    for u,v in combinations(sorted(g),2):
        ps = routes(u,v,4)
        if v in g[u]:
            cycles.update(tuple(sorted(p+(index[u,v],))) for p in ps)
        else:
            demands.append(ps)

    # Demand all cross-copy pairs, reducing by symmetry of copies.
    to_x = {u:[[]]+[routes(u,'x',k) for k in (1,2,3)] for u in g if u!='x'}
    for u in to_x:
        for v in to_x:
            if v < u:
                continue
            demands.append([p+tuple(e+m for e in q)
                            for k in (1,2,3) for p in to_x[u][k] for q in to_x[v][4-k]])
    demands.sort(key=len)
    def merge(colors, i, j):
        a,b = sorted((colors[i],colors[j]))
        return tuple(a if c == b else c for c in colors)

    def visit(colors, tests, remaining):
        palette = colors + tuple(c+m for c in colors)
        valid = []
        for ps in tests:
            good = []
            common = None
            for p in ps:
                cols = {palette[i] for i in p}
                if len(cols)==4:
                    good.append(p)
                    common = cols if common is None else common & cols
            if common is None or common:
                return None
            valid.append(good)
        alive = [p for p in remaining if len({colors[i] for i in p})==5]
        if not alive:
            return dict(zip(edges,colors))
        for i,j in combinations(alive[0],2):
            sol = visit(merge(colors,i,j), valid, alive)
            if sol:
                return sol
        return None

    colors = tuple(range(m))
    for e,f in equal:
        colors = merge(colors,index[e],index[f])
    return visit(colors,demands,sorted(cycles))


def check_leaf_routes():
    # S=X on sx and bv. The other repeated color occurs on ax and tx.
    # Permit parallel connections and an external endpoint p.
    base = "va aw vx ax wx vb bt wc ct tx sx zx st sz xp".split()
    for counts in product(range(3), repeat=6):
        g = {}
        def add(u, v):
            g.setdefault(u, set()).add(v)
            g.setdefault(v, set()).add(u)
        for u,v in base:
            add(u,v)
        for pair,count in zip(('ts','sz','tz','tp','sp','zp'),counts):
            for i in range(count):
                d = pair + str(i)
                for u in pair:
                    add(u,d)

        def eligible(targets):
            for path in paths(g,*targets,4):
                es = {frozenset(e) for e in zip(path,path[1:])}
                if frozenset('sx') in es or frozenset('bv') in es:
                    continue
                if {frozenset('ax'),frozenset('tx')} <= es:
                    continue
                yield path

        bz = list(eligible('bz'))
        za = list(eligible('za'))
        assert len(bz) == counts[0]+counts[1]
        assert all(p[1]=='t' and 's' in p for p in bz)
        assert len(za) == counts[5]
        assert all(p[2:] == ('p','x','a') for p in za)
    print("Leaf route configurations checked:", 3**6)


if __name__ == '__main__':
    check_leaf_routes()
    # Positive control from the known saturation construction.
    original = make_graph(4)
    label = lambda u: 'x' if not u else str(u)
    graph = {label(u): {label(v) for v in ns} for u,ns in original.items()}
    assert search(graph, []) is not None
    for core,extra in [([0,2],[]),([0],[('a','w')]),([1],[('v','w')])]:
        for links in [[('0a','1a')], [('0a','1a')]*2, [('0a','1a'),('0a','0v'),('1a','1v')]]:
            g,equal = template([core, core],links+[(j+u,j+v) for u,v in extra for j in '01'])
            m = sum(map(len,g.values()))//2
            if 5*m >= 9*(len(g)-1):
                continue
            print(core,links,len(g)-1,m,search(g,equal),flush=True)

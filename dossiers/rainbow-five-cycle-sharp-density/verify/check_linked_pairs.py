"""Search rooted candidate graphs having pairs of T paths sharing a link.

Each pair connects the two singly incident leaves. Two further matchings
join the double leaves directly by links and via attached paths. Test
all colorings consistent with the forced equalities, branching on each
remaining rainbow cycle. Python standard library only.
"""
from itertools import combinations
from collections import Counter
import itertools

def pair(i, j):
    return (i, j) if i < j else (j, i)


def solve(edges, merges, stats):
    n = max(max(e) for e in edges)+1
    adj = [set() for _ in range(n)]
    index = {e:i for i,e in enumerate(edges)}
    for i,j in edges:
        adj[i].add(j)
        adj[j].add(i)

    def paths(u,v,length):
        def extend(a, visited, trace):
            if a == v or len(trace) == length:
                if a == v and len(trace) == length:
                    yield trace
                return
            for b in adj[a]-visited:
                yield from extend(b, visited | {b}, trace+(index[pair(a,b)],))
        return list(extend(u, {u}, ()))

    # A test consists of paths and an avoidance rule. None means avoid
    # every color, -1 means existence, a nonnegative index means avoid
    # that edge's color. Every test is monotone under splitting colors.
    tests = []
    cycles = set()
    for i,j in combinations(range(n),2):
        ps = paths(i,j,4)
        if j in adj[i]:
            cycles.update(tuple(sorted(p+(index[i,j],))) for p in ps)
        else:
            tests.append((ps,None))
    for u in range(1,n):
        two, three = paths(u,0,2), paths(u,0,3)
        if 0 in adj[u]:
            tests.extend([(two,index[0,u]), (two+three,None)])
        else:
            tests.extend([(two,None), (three,-1)])

    def merge(colors,a,b):
        low,high = sorted((colors[a], colors[b]))
        return tuple(low if c==high else c for c in colors)

    def explore(colors, pending):
        stats['nodes'] += 1
        for ps, avoid in tests:
            common = None
            for p in ps:
                seen = {colors[e] for e in p}
                if len(seen) != len(p):
                    continue
                if avoid is not None:
                    if avoid == -1 or colors[avoid] not in seen:
                        break
                else:
                    common = seen if common is None else common & seen
                    if not common:
                        break
            else:
                return None
        alive = [p for p in pending if len({colors[e] for e in p}) == 5]
        if not alive:
            return dict(zip(edges, colors))
        for a,b in combinations(alive[0],2):
            found = explore(merge(colors,a,b),alive[1:])
            if found:
                return found
        return None

    tests.sort(key=lambda t:len(t[0]))
    colors = tuple(range(1,len(edges)+1))
    for e,f in merges:
        colors = merge(colors,index[e],index[f])
    return explore(colors, sorted(cycles))


def representatives(n):
    # Relabel pairs and independently swap the two members of each pair.
    matchings = list(involutions(range(2*n)))
    seen = set()
    for f, g in itertools.product(matchings, repeat=2):
        key = tuple(m[i] for m in (f,g) for i in range(2*n))
        if key in seen:
            continue
        yield f,g
        for perm in itertools.permutations(range(n)):
            for bits in itertools.product(range(2),repeat=n):
                lab = [2*perm[i//2]+((i%2)^bits[i//2]) for i in range(2*n)]
                inverse = [lab.index(i) for i in range(2*n)]
                seen.add(tuple(lab[m[i]] for m in (f,g) for i in inverse))
    assert len(seen) == len(matchings)**2


def build(n,perm,perm2,shape="four"):
    edges=[]
    merges=[]
    def add(a,b):
        edges.append(pair(a,b))
        return pair(a,b)
    def link(a,b):
        nonlocal top
        top+=1
        add(a,top)
        add(b,top)
    k=4 if shape=="four" else 3
    top=n*(6+k)
    for i in range(1,top+1):
        add(0,i)
    for i in range(2*n):
        v=3*i+1
        add(v,v+1)
        add(v+1,v+2)
        merges.append(((0,v+1),(0,3*(i^1)+1)))
        if i%2==0:
            link(v,v+3)
        if i<perm[i]:
            link(v+2,3*perm[i]+3)
        t=6*n+k*(perm2[i]//2)+1+(k-1)*(perm2[i]%2)
        link(v+2,t)
        merges.append(((0,t),(0,v+1)))
    for i in range(n):
        t=6*n+k*i+1
        for j in range(k-1):
            add(t+j,t+j+1)
        if k==3:
            link(t,t+2)
    return edges,merges

def involutions(todo):
    if not todo:
        yield {}
        return
    a,*rest=todo
    for b in rest:
        for ps in involutions([v for v in rest if v!=b]):
            yield {a:b,b:a,**ps}
if __name__=="__main__":
    for shape in ['four','three']:
        for n in range(1,4):
            stats=Counter()
            for f,g in representatives(n):
                stats["representatives"] += 1
                h=[i for i in range(2*n) if i<g[i]]
                inv=[i for j in h for i in (j,g[j])]
                edges,merges=build(n,f,list(map(inv.index,range(2*n))),shape)
                sol=solve(edges,merges,stats)
                if sol:
                    raise AssertionError(sol)
            print(shape,n,stats,flush=True)

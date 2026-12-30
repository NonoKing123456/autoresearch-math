"""Construct word sets from forbidden substrings without assuming a cycle graph."""
from collections import Counter
from itertools import combinations
from math import gcd


def require(cond, *data):
    if not cond:
        print("FAILED", *data)
        raise SystemExit(1)


def words_until(banned, top):
    layers = [{""}]
    for _ in range(top):
        layers.append({w+c for w in layers[-1] for c in "AT"
                       if not (w+c).endswith(banned)})
    return layers


def cycles(vertices, edges):
    out = {v: [] for v in vertices}
    indeg = Counter()
    for edge in edges:
        out[edge[:-1]].append(edge)
        indeg[edge[1:]] += 1
    forks = [v for v in vertices if len(out[v]) == 2]
    require(len(forks) == 1, "fork", forks)
    u = forks[0]
    for v in vertices:
        require(indeg[v] == len(out[v]) == 1 + (v == u), "degree", v)
    visited = set()
    loops = {}
    for first in out[u]:
        path = [first]
        while path[-1][1:] != u:
            v = path[-1][1:]
            require(v not in visited, "repeated interior", v)
            visited.add(v)
            path.append(out[v][0])
        require(len(path) not in loops, "equal lengths")
        loops[len(path)] = path
    require(visited == vertices - {u}, "missed vertex")
    return u, loops


def check_stage(a, b, banned, limit, stats):
    a, b = sorted((a, b))
    j = a+b
    m = j-2
    require(gcd(a,b) == 1 and max(map(len, banned)) <= m+1, a,b,banned)
    layers = words_until(banned, j+1)
    vertices, edges, pairs, triples = layers[m:]
    require(list(map(len, layers[m:])) == [j-1,j,j+2,j+4], a,b,banned)
    u, loops = cycles(vertices, edges)
    require(sorted(loops) == [a,b], a,b,loops)
    trans = {(s,t): loops[s][-1] + loops[t][0][-1] for s in loops for t in loops}
    require(set(trans.values()) == {w for w in pairs if w[1:-1] == u}
            and len(set(trans.values())) == 4, "transitions", a,b)
    pre = {w: "".join(c for c in "AT" if c+w in triples) for w in pairs}
    post = {w: "".join(c for c in "AT" if w+c in triples) for w in pairs}
    require(all(pre[w] and post[w] for w in pairs), "extension")
    require({pre[w] + post[w] for w in trans.values()} == {"AA","AT","TA","TT"},
            "exterior", a,b)
    stats["stages"] += 1
    if j <= 12:
        ordered = sorted(pairs)
        for size in range(1,len(ordered)+1):
            for support in combinations(ordered,size):
                stats["supports"] += 1
                if support[0][1:-1] != u or support[-1][1:-1] != u:
                    continue
                if len(set("".join(pre[w] for w in support))) != 1:
                    continue
                if len(set("".join(post[w] for w in support))) != 1:
                    continue
                require(size == 1, "candidate support", support)
                stats["survivors"] += 1
    for x,y in [(a,b),(b,a)]:
        if j+y <= limit:
            check_stage(y,j,banned+(trans[x,x],),limit,stats)


if __name__ == "__main__":
    stats = Counter()
    limit = 42
    for d in range(2,(limit-1)//2+1):
        banned = tuple("T"+"A"*h+"T" for h in range(d-1)) + ("A"*(d+1),)
        check_stage(d,d+1,banned,limit,stats)
    print("cycle sum <= 42, stages checked:",stats["stages"])
    print("cycle sum <= 12, nonempty supports:",stats["supports"],
          "qualifying supports (all singleton):",stats["survivors"])
    print("ALL CHECKS PASSED")

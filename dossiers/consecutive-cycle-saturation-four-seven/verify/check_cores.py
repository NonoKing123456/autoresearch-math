"""Exhaustive core bound for cycle ranks 2 through 6. Standard library only."""
from itertools import combinations
from collections import Counter, defaultdict
from functools import lru_cache


def isomorphic(A,B):
    n = len(A)
    order = sorted(range(n),key=lambda i:-sum(A[i]))
    mapping = {}
    def go(t):
        if t==n:
            return True
        i = order[t]
        for j in range(n):
            if j in mapping.values() or sum(A[i]) != sum(B[j]):
                continue
            if all(A[i][x]==B[j][y] for x,y in mapping.items()):
                mapping[i]=j
                if go(t+1):
                    return True
                del mapping[i]
        return False
    return go(0)


@lru_cache(None)
def kernels(k):
    if k==2:
        return [(2,[(0,1)]*3)]
    result=[]
    classes=defaultdict(list)
    for n,old in kernels(k-1):
        for i,j in list(combinations(range(n+len(old)),2))+[(x,x) for x in range(n,n+len(old))]:
            b=n
            add=[]
            ends=[]
            for x in (i,j):
                if x<n:
                    ends.append(x)
                else:
                    ends.append(b)
                    u,v=old[x-n]
                    add.extend([(u,b),(v,b)])
                    b+=1
            if i==j:
                u,v=old[i-n]
                add=[(u,n),(n,n+1),(v,n+1)]
            add.append(tuple(ends))
            edges=sorted(add+[e for t,e in enumerate(old) if n+t not in (i,j)])
            M=[[0]*b for _ in range(b)]
            for u,v in edges:
                M[u][v]+=1
                M[v][u]+=1
            key=tuple(sorted(tuple(sorted(row)) for row in M))
            if not any(isomorphic(M,N) for N in classes[key]):
                classes[key].append(M)
                result.append((b,edges))
    return sorted(result)


def diameter_ok(b, edges, w):
    adj = [set() for _ in range(b)]
    for (u,v), l in zip(edges, w):
        for _ in range(l-1):
            z = len(adj)
            adj.append({u})
            adj[u].add(z)
            u = z
        adj[u].add(v)
        adj[v].add(u)
    for s in range(len(adj)):
        ball = {s}
        for _ in range(6):
            ball |= {y for x in ball for y in adj[x]}
        if len(ball) < len(adj):
            return False
    return True


def search(b, edges, k, counts):
    m = len(edges)
    cycles = []
    for size in range(2, b+1):
        for c in combinations(range(m), size):
            deg = Counter(x for i in c for x in edges[i])
            if set(deg.values()) != {2}:
                continue
            reach = {edges[c[0]][0]}
            for _ in c:
                for i in c:
                    u,v = edges[i]
                    if u in reach or v in reach:
                        reach.update((u,v))
            if len(reach) == len(deg):
                cycles.append(c)
    # A clause is a list of (cycle index, required length) alternatives.
    incident = [[h for h,c in enumerate(cycles) if i in c] for i in range(m)]
    clauses = []
    for i,j in combinations(range(m), 2):
        if set(edges[i]).intersection(edges[j]):
            clause = [(h,3) for h,c in enumerate(cycles)
                      if len(c)<=3 and (i in c or j in c)]
            clause += [(h,8) for h in incident[i] if j in cycles[h]]
            clauses.append(clause)
    if any(not c for c in clauses):
        return
    clauses.sort(key=len)
    lo = [len(c) for c in cycles]
    hi = [7*len(c) for c in cycles]
    w = [0]*m

    def visit(i):
        if i == m:
            counts['weights'] += 1
            tri = {a for h,c in enumerate(cycles) if lo[h]==3 for a in c}
            q = sum(w[a]-1 for a in tri)
            q += sum(all(a in tri for a in range(m) if x in edges[a])
                     for x in range(b))
            score = sum(w)-k+1+q
            counts['max_score'] = max(counts['max_score'],score)
            if score >= 4*k+4:
                counts['at_or_above'] += 1
                if diameter_ok(b, edges, w):
                    counts['diam_at_or_above'] += 1
                    if score > 4*k+4:
                        raise AssertionError((k,b,edges,w,score))
            return
        start = w[i-1] if i and edges[i]==edges[i-1] else 1
        for val in range(start,8):
            w[i] = val
            for h in incident[i]:
                lo[h] += val-1
                hi[h] -= 7-val
            ok = True
            for h in incident[i]:
                if hi[h]<8 and not lo[h]<=3<=hi[h]:
                    ok = False
                    break
            if ok:
                for a in range(i+1):
                    if w[a]>1 and not any(lo[h]<=8<=hi[h] or lo[h]<=3<=hi[h]
                                          for h in incident[a]):
                        ok = False
                        break
            if ok:
                for clause in clauses:
                    if not any(lo[h]<=s<=hi[h] for h,s in clause):
                        ok = False
                        break
            if ok:
                visit(i+1)
            for h in incident[i]:
                lo[h] -= val-1
                hi[h] += 7-val
        w[i] = 0

    visit(0)


if __name__ == '__main__':
    for k in range(2,7):
        for b in range(2,2*k-1):
            counts = Counter()
            for n,edges in kernels(k):
                if n != b:
                    continue
                counts['kernels'] += 1
                search(b,edges,k,counts)
            print(k,b,dict(counts),flush=True)

"""Direct path tests for constructions. Uses only Python's standard library."""
from itertools import combinations


class Graph:
    def __init__(self):
        self.adj = []

    def vertex(self):
        self.adj.append(set())
        return len(self.adj)-1

    def path(self,u,v,length):
        for i in range(length):
            x = self.vertex() if i+1 < length else v
            assert x != u and x not in self.adj[u]
            self.adj[u].add(x)
            self.adj[x].add(u)
            u = x

    def attach(self,t,h):
        for _ in range(t):
            a,b = self.vertex(),self.vertex()
            self.path(0,a,1)
            self.path(a,b,1)
            self.path(b,0,1)
            for x in (a,b):
                if h:
                    h -= 1
                else:
                    self.path(x,self.vertex(),1)
        assert h == 0

    def check(self,n,m):
        assert len(self.adj)==n and sum(map(len,self.adj))==2*m
        for u in range(n):
            seen = set()
            def walk(x,used):
                if len(used)>=4:
                    seen.add(x)
                if len(used)<7:
                    for y in self.adj[x]-used:
                        walk(y,used|{y})
            walk(u,{u})
            assert seen == set(range(n))-{u}-self.adj[u],(u,n,m)


def theta(p):
    g=Graph()
    u,v=g.vertex(),g.vertex()
    for _ in range(p):
        g.path(u,v,4)
    return g


def subdivided(q,r):
    g=Graph()
    for _ in range(3+q):
        g.vertex()
    for u in range(3):
        for v in range(3,3+q):
            g.path(u,v,2)
    for _ in range(r):
        g.path(0,1,4)
    return g


for n in range(8,81):
    g=theta(2)
    if n==9:
        g.path(0,2,2)
    else:
        t=(n-8+3)//4
        g.attach(t,8+4*t-n)
    g.check(n,(5*n-8+3)//4)
for t in range(6):
    for p in range(2,11):
        for h in range(2*t+1):
            g=theta(p)
            g.attach(t,h)
            n=3*p+2+4*t-h
            m=4*p+5*t-h
            general=(5*n-8+3)//4
            dependent=(4*n-8-t+2)//3
            g.check(n,m)
            assert m >= max(general,dependent)
            assert 4*(4*n-8-t)-3*(5*n-8) == n-8-4*t
            if h <= 2:
                assert m == dependent
            if (p,t,h) == (2,3,6):
                assert (n,m,general,dependent) == (14,17,16,15)
for p in range(2,16):
    theta(p).check(3*p+2,4*p)
for q in (3,4):
    for r in range(10):
        n=3+4*q+3*r
        subdivided(q,r).check(n,2*((2*n-2)//3))
g=Graph()
for _ in range(4):
    g.vertex()
for a,b in combinations(range(4),2):
    g.path(a,b,2 if a//2==b//2 else 3)
g.check(14,16)
print("All construction checks passed.")


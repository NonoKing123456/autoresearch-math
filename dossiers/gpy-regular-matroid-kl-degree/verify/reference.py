from itertools import product
from functools import cache
import sys

def span(B):
    U={0}
    for x in B:
        U|={x^y for y in U}
    return U

def rows(r):
    I=tuple(1<<i for i in range(r))
    V=[v for v in product((0,1,-1),repeat=r) if next(filter(bool,v),0)==1]
    b={v:sum(i for i,a in zip(I,v) if a) for v in V}
    Z={v:{w for w in V if sum(i*j for i,j in zip(v,w))%3==0} for v in V}
    def iso(A,B,U=[0]):
        if len(U)==1<<r:
            return True
        return any(iso(A,B,U+[x^y for y in U]) for x in B if x not in U
                   and all((len(U)+i in A)==(x^y in B) for i,y in enumerate(U)))
    L=[tuple(v for v in V if b[v] in I)]
    while L:
        D={}
        for C in L:
            A={b[v] for v in C}
            yield A
            H=[y for y in V if len(span(b[v] for v in C if v in Z[y]))==1<<(r-1)]
            seen=A.copy()
            for v in V:
                x=b[v]
                if x in seen or any((v in Z[y])!=((x&b[y]).bit_count()%2==0) for y in H):
                    continue
                seen.add(x)
                B=A|{x}
                key=tuple(sorted(sum((a^c) in B for c in B) for a in B))
                group=D.setdefault(key,[])
                if not any(iso(B,Q) for Q,T in group):
                    group.append((B,C+(v,)))
        L=[T for group in D.values() for Q,T in group]

def subsets(A):
    for bits in product((0,1),repeat=len(A)):
        yield frozenset(x for x,k in zip(A,bits) if k)

def tests(E,r):
    R={frozenset():0}
    L=list(R)
    for F in L:
        for x in E-F:
            G=frozenset(E&span(F|{x}))
            if G not in R:
                R[G]=R[F]+1
                L.append(G)
    @cache
    def H(F,S):
        d=r-R[F]+len(S)
        if not d:
            return [1]
        z=[0]*(d+1)
        for G in L:
            if F<=G and not G&S:
                for T in subsets(S):
                    if G!=F or S!=T:
                        for i,c in enumerate(H(G,T)):
                            z[R[G]-R[F]+len(S)-len(T)+i]+=c
        return [z[d-i]-z[i] for i in range((d+1)//2)]
    for S in subsets(E if r<7 else set()):
        if (r+len(S))%2:
            a=H(L[0],S)[-1]
            assert a>0
            yield a
    H.cache_clear()

for arg in sys.argv[1:]:
    r=int(arg)
    n=m=0
    a=[]
    for E in rows(r):
        n+=1
        if all(any(x&p and x&~p for x in E) for p in range(1,(1<<r)-1,2)):
            m+=1
            a.extend(tests(E,r))
    print(r,n,m,len(a),min(a),sum(a),flush=True)

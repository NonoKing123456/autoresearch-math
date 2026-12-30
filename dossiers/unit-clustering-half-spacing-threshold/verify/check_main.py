"""Check the component certificate in PROOF_NOTE.md with standard Python."""
from functools import cache
from itertools import product
from math import inf

TABLE = """
122 1bxbxxxxx
211 11b1bxbxx
300 000000000
300 1aa1aa1aa
300 1111bb1bb
300 2000bb0bb
301 00c00c00c
301 11baadaad
302 0cc0cc0cc
302 1bbaddadd
303 0aa0aa0aa 00a00a00a
303 1bb1bb1bb 11b11b11b
303 100abbabb 110aabaab
303 2aaaaaaaa 22aaaaaaa
303 2aa0cc0cc 22a00c00c
304 11b11b11b 111111111
304 22a00c00c 222000000
311 00c00cccf
312 0cc0cccff
313 0aa0aacdd 00a00accd
313 1bb1bbbee 11b11bbbe
314 11b11bbbe 111111bbb
322 0cccffcff
323 0aacddcdd 00accdccd
323 1bbbeebee 11bbbebbe
324 11bbbebbe 111bbbbbb
333 0aaabbabb 00aaabaab 0aa0aaabb 00a00aaab
333 0000cc0cc 00000c00c 0000000cc 00000000c
333 1bb0cc0cc 11b00c00c 1bb1bb0cc 11b11b00c
333 2aaaddadd 22aaadaad 2aa2aaadd 22a22aaad
334 11b00c00c 111000000 11b11b00c 111111000
334 22aaadaad 222aaaaaa 22a22aaad 222222aaa
344 22a22aaad 222222aaa 22a22a22a 222222222
"""

def parse(line):
    head, *words = line.split()
    k, l, r = map(int, head)
    values = dict(zip("012abcdefx", (0,1,2,-1,-2,-3,-4,-5,-6,inf)))
    assert all(len(w)==9 for w in words)
    assert len(words)==(1+(l>=3))*(1+(r>=3))
    return k,l,r,tuple(tuple(values[c] for c in w) for w in words)


def flags(t):
    return range(1+(t>=3))


def at(z,i,j):
    return z[3][i*len(flags(z[2]))+j]


def reflect(z):
    k,l,r,_=z
    return k,r,l,tuple(tuple(at(z,i,j)[3*b+a] for a in range(3) for b in range(3))
                       for j in flags(r) for i in flags(l))


base = [parse(line) for line in TABLE.strip().splitlines()]
states = sorted(set(base + [reflect(z) for z in base]))
unit = (1,-2,inf,-2,inf,inf,inf,inf,inf)
empty = (0,0,0,())
bits = (0,1)


@cache
def concatenate(A,B,tight,singleA,singleB):
    """Minimize over the single possible crossing group, including no crossing."""
    result=[]
    for i,j in product(range(3),repeat=2):
        terms=[A[3*i]+B[j]]
        for u,v in [(1,1),(1,2),(2,1)]:
            if tight or u+v==2:
                terms.append(A[3*i+u]+3+B[3*v+j])
        if tight and singleA and i==2:
            terms.append(A[3]+B[3+j])
        if tight and singleB and j==2:
            terms.append(A[3*i+1]+B[1])
        result.append(min(terms))
    return tuple(result)


@cache
def extend(A,k,g,m):
    """Append a point to A across gap g. m indicates an inserted midpoint."""
    if k==0:
        return unit
    if m:
        A=concatenate(A,unit,True,k==1,True)
    return concatenate(A,unit,g==1 or m,k==1 and not m,True)


@cache
def profile(A,k,g,m,B,n,h,w):
    # Midpoints temporarily cost one new cluster each.
    U=extend(A,k,g,m)
    if n==0:
        return U
    if w:
        U=concatenate(U,unit,True,k==0,True)
    return concatenate(U,B,h==1 or w,k==0 and not w,n==1)


def add_cost(T,c):
    return tuple(x-2*c for x in T)


def fill(z,side):
    """The pending midpoint arrives and is accepted by the exposed cluster."""
    k,l,r,_=z
    L,R=(int(l==3),r) if side==0 else (l,int(r==3))
    T=tuple(at(z,1,j) if side==0 else at(z,i,1)
            for i,j in product(flags(L),flags(R)))
    return k,L,R,T


def permits(t,u):
    # Retain t, or commit a pending reservation and weaken the remaining end.
    return t==u or u<=(t if t<3 else int(t==3))


@cache
def targets(k,l,r):
    return [w for w in states if w[0]==k and permits(l,w[1]) and permits(r,w[2])]


@cache
def accept(z):
    for w in targets(*z[:3]):
        if all(x>=y for i,j in product(flags(w[1]),flags(w[2]))
                    for x,y in zip(at(z,i,j),at(w,i,j))):
            return w
    return None


def moves(A,B,g,h):
    # The inward clusters are numbered 0,1. Cluster 2 contains the arrival.
    groups=(A,B)
    gap=(g,h)
    inner=(A[2],B[1])
    outer=(A[1],B[2])
    for attach in (0,1,2):
        # 2 means open a cluster, 0 or 1 absorbs the arrival in that cluster.
        kind=[(0,1,2,2,1)[t] for t in inner]+[2]
        if attach!=2:
            t=kind[attach]
            if t==0 or t==1 and gap[attach]!=1:
                continue
            kind[2]=int(t==2 and gap[attach]==1)
            kind[attach]=0
        # A new cavity may go to the old cluster or the arrival cluster.
        # A spanned cavity always goes into its spanning pair.
        def destinations(i):
            if gap[i]!=2 or attach==i:
                return (-1,)
            return tuple(j for j in (i,2) if kind[j]) or (-1,)
        for dest in product(destinations(0),destinations(1)):
            # Use indices 0,1 for old inward cavities and 2,3 for new ones.
            bins=[[],[],[]]
            for i in bits:
                if inner[i]>=3:
                    bins[2 if attach==i else i].append(i)
                if dest[i]>=0:
                    bins[dest[i]].append(i+2)
            assert all(len(group)<=2 for group in bins)
            # Old outer ends of split components persist. Shared ends follow
            # their cluster, including an old singleton joined to the arrival.
            def endpoint(i):
                k=groups[i][0]
                if k==3:
                    return outer[i],None
                j=2 if k==0 or k==1 and attach==i else i
                if kind[j]==0:
                    return 0,None
                if not bins[j]:
                    return kind[j],None
                assert len(bins[j])==1
                return 5-kind[j],bins[j][0]
            L,a=endpoint(0)
            R,b=endpoint(1)
            k=3
            if not g and not h:
                k=1
            elif (attach!=2 and groups[attach][0]==1 and gap[attach]==1
                  and not gap[1-attach]):
                k=2
            # Enumerate presence bits for each inward and new cavity.
            choices=[flags(t) for t in inner]+[bits if d==2 else (0,) for d in gap]
            def matrix(i,j):
                rows=[]
                for p in product(*choices):
                    if (a is not None and i and not p[a]) or (b is not None and j and not p[b]):
                        continue
                    U=at(A,i if A[0]==3 else 0,p[0]) if g else ()
                    V=at(B,p[1],j if B[0]==3 else 0) if h else ()
                    raw=profile(U,A[0],g,p[2],V,B[0],h,p[3])
                    cost=sum(max(0,sum(p[t] for t in bins[c])-kind[c]) for c in range(3))
                    cost+=sum(p[2+d] for d in bits if dest[d]==-1 and attach!=d)
                    rows.append(add_cost(raw,cost-p[2]-p[3]-(attach!=2)))
                return tuple(min(col) for col in zip(*rows))
            T=tuple(matrix(i,j) for i,j in product(flags(L),flags(R)))
            yield (k,L,R,T),(attach,dest)


def check():
    if not __debug__:
        raise RuntimeError("Run without -O to enable all checks")
    assert base[0]==(1,2,2,(unit,)) and len(base)==33
    count=mid=0
    for z in states:
        assert at(z,0,0)[0]>=0
        for i in bits:
            if z[i+1]>=3:
                assert accept(fill(z,i)),('fill',z,i)
                mid+=1
    sides=[(empty,0)]+list(product(states,(1,2)))
    for (A,g),(B,h) in product(sides,repeat=2):
        if g==h==1:
            continue
        if not any(accept(z) for z,_ in moves(A,B,g,h)):
            raise AssertionError((A,g,B,h))
        count+=1
    assert (len(states),mid,count)==(55,46,9296)
    print(len(states),'oriented states,',mid,'pending fills,',count,'external insertions verified')


if __name__=='__main__':
    check()

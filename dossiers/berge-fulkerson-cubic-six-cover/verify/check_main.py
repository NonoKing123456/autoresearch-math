from itertools import combinations as pairs_of_size, permutations, product
from functools import lru_cache as cache0
cache = cache0(None)
def pairs(a): return pairs_of_size(a,2)

@cache
def boundaries(n):
    S = {(0,)*6}
    for i in range(n):
        S = {tuple(sorted(t+(1<<i if j in ab else 0) for j,t in enumerate(s)))
             for s in S for ab in pairs(range(6))}
    return sorted(s for s in S if all((t.bit_count()-n)%2==0 for t in s))

def pairings(m):
    if not m:
        yield ()
    else:
        a=m&-m
        rest=m^a
        while rest:
            b=rest&-rest
            rest-=b
            for tail in pairings(m^a^b):
                yield (a+b,)+tail

@cache
def switches(n):
    S=boundaries(n)
    idx={s:i for i,s in enumerate(S)}
    rules=[]
    for i,s in enumerate(S):
        block=set()
        for a,b in set(pairs(s)):
            if (a^b).bit_count()<4: continue
            r=list(s)
            r.remove(a)
            r.remove(b)
            opts=set()
            for p in pairings(a^b):
                masks=[0]
                for x in p[:-1]: masks += [v+x for v in masks]
                opts.add(frozenset(idx[tuple(sorted(r+[a^v,b^v]))] for v in masks)-{i})
            if frozenset() not in opts: block.add(frozenset(opts))
        if block: rules.append((i,tuple(block)))
    return rules

def prune(n,allowed):
    S=set(allowed)
    while True:
        bad={i for i,rs in switches(n) if i in S and any(not any(o<=S for o in r) for r in rs)}
        if not bad: return S
        S-=bad

def labels(s,n):
    return [sum(1<<j for j,t in enumerate(s) if (t>>i)&1) for i in range(n)]

def mask(indices): return sum(1<<i for i in set(indices))

def caps(n):
    out=[]
    for p in permutations(range(n)):
        a,b,c,d,*tail=p
        if a>b or c>d or a>c: continue
        def tree(t):
            if t[a]&t[b] or t[c]&t[d]: return False
            if n==4: return t[a]|t[b]==t[c]|t[d]
            return (t[a]|t[b]) & (t[c]|t[d])==t[tail[0]]
        out.append(mask(i for i,s in enumerate(boundaries(n)) if tree(labels(s,n))))
    for a,b in pairs(range(n)):
        out.append(mask(i for i,s in enumerate(boundaries(n)) if (lambda t:t[a]==t[b])(labels(s,n))))
    return set(out)

K=set(pairs(range(5)))
A={e for e in K if (e[1]-e[0]) in (1,4)}
B=K-A
def kind(s):
    return tuple(sorted(tuple(i for i in range(5) if not (x>>i)&1) for x in s if x.bit_count()==3))
types=list(map(kind,boundaries(5)))
def pent(C):
    return mask(i for i,k in enumerate(types) if set(k)<=C)



@cache
def multi(n):
    S=boundaries(n)
    idx={s:i for i,s in enumerate(S)}
    def sets(x):
        a,b=[j for j in range(6) if x>>j&1]
        a,b=s[a],s[b]
        for p in pairings(a^b):
            ms=[0]
            for v in p[:-1]:ms += [w+v for w in ms]
            yield [(a^w,b^w) for w in ms]
    rules=[]
    for i,s in enumerate(S):
        block=set()
        for P in pairings(63):
            opts=set()
            for L in product(*(sets(x) for x in P)):
                opts.add(mask(idx[tuple(sorted(sum(u,())))] for u in product(*L)))
            block.add(frozenset(opts))
        rules.append(tuple(block))
    return rules


from collections import Counter

def cycles():
    return {pent({tuple(sorted((p[i-1],p[i]))) for i in range(5)}) for p in permutations(range(5))}

def search2(n,cs,twice=True,omit=0):
    full=(1<<len(boundaries(n)))-1
    rules=[]
    for i,rs in enumerate(multi(n)):
        for r in rs:
            b=1<<i
            if b in r:continue
            R=tuple(sorted(t^b for t in r if not any(w!=t and w&t==w for w in r)))
            rules.append((b,R))
    print('rules',len(rules),Counter(len(r) for b,r in rules),flush=True)
    assert len(rules)=={4:22,5:350}[n]
    stats=Counter()
    def rec(A,B,C,D):
        stats['calls']+=1
        if stats['calls']%100000==0:print(stats,flush=True)
        while True:
            old=A,B,C,D
            pick=None
            size=1000
            for j in range(1+twice):
                X,Y=(C,D) if j else (A,B)
                Y|=A if j else C
                if X&Y:return
                for c in cs:
                    if c&X:continue
                    w=c&~Y
                    if not w:return
                    if w&(w-1)==0:X|=w
                    elif w.bit_count()<size:
                        size=w.bit_count()
                        pick=j,w
                for b,R in rules:
                    if Y&b:continue
                    if not X&b:
                        if all(o&Y for o in R):Y|=b
                        continue
                    if any(o&X==o for o in R):continue
                    r=[o&~X for o in R if not o&Y]
                    if not r:return
                    common=r[0]
                    for o in r[1:]:common&=o
                    if common:X|=common
                    elif len(r)<size:
                        size=len(r)
                        pick=j,sum({o&-o for o in r})
                if X&Y:return
                if j:C,D=X,Y
                else:A,B=X,Y
            if old==(A,B,C,D):break
        if pick is None:
            w=full&~(A|B)
            j=0
            if not w and twice:
                w=full&~(C|D)
                j=1
            if not w:
                stats['leaves']+=1
                yield A,C
                return
            b=w&-w
            if j:
                yield from rec(A,B,C|b,D)
                yield from rec(A,B,C,D|b)
            else:
                yield from rec(A|b,B,C,D)
                yield from rec(A,B|b,C,D)
        else:
            j,w=pick
            while w:
                b=w&-w
                w-=b
                if j:
                    yield from rec(A,B,C|b,D)
                    D|=b
                else:
                    yield from rec(A|b,B,C,D)
                    B|=b
    if twice and n==5 and not omit and set(cs)==caps(5)|cycles():
        # Split on membership of the ten repeated missing-pair states.
        # All caps used here and all support rules are permuted as families.
        loops=[i for i,k in enumerate(types) if k and k[0]==k[1]]
        assert len(loops)==10
        moves=[]
        for p in permutations(range(5)):
            def image(k):
                return types.index(tuple(sorted(tuple(sorted(p[j] for j in e)) for e in k)))
            moves.append(list(map(image,types)))
        action=[[loops.index(f[i]) for i in loops] for f in moves]
        seen=set()
        answers=set()
        for pat in product(range(3),repeat=10):
            if pat in seen:continue
            seen.update(tuple(pat[i] for i in f) for f in action)
            a,b=[mask(i for i,v in zip(loops,pat) if v==j) for j in (1,2)]
            for x,y in rec(a,mask(loops)^a,b,mask(loops)^b):
                for f in moves:
                    answers.add(tuple(mask(f[i] for i in range(56) if r>>i&1) for r in (x,y)))
        assert len(seen)==3**10
        yield from sorted(answers)
    else:
        yield from rec(0,omit,0,0)
    print(stats)



@cache
def flips(a,b):
    for_return=[]
    for p in pairings(a^b):
        ms=[0]
        for x in p[:-1]:ms += [w+x for w in ms]
        for_return.append((p,tuple(tuple(sorted((a^w,b^w))) for w in ms[1:])))
    return tuple(for_return)


@cache
def system(n,depth=3):
    def canonical(a,b,p):
        return min([(a,b,p)]+[(c,d,p) for c,d in dict(flips(a,b))[p]])
    nodes={}
    def var(w,r):
        return nodes.setdefault((tuple(sorted(w)),tuple(sorted(r))),len(nodes))
    eq=set()
    def visit(w,r):
        k=var(w,r)
        if k in visited or len(w)==depth:return k
        visited.add(k)
        for a,b in sorted(set(pairs(r))):
            if (a^b).bit_count()<4:continue
            t=list(r)
            t.remove(a)
            t.remove(b)
            L=tuple(sorted(visit(w+(canonical(a,b,p),),t) for p,l in flips(a,b)))
            eq.add((k,L))
        return k
    visited=set()
    for s in boundaries(n):var((),s)
    for s in boundaries(n):visit((),s)
    return sorted(eq),len(nodes)

def simplify(n,X,verbose=False):
    eq,N=system(n,2)
    assert n==5 and (N,len(eq))==(851,820)
    v=list(range(N))
    z=N
    v.append(z)
    for i in range(len(boundaries(n))):
        if not (X>>i&1):v[i]=z
    while True:
        old=v.copy()
        def find(i):
            while v[i]!=i:i=v[i]
            return i
        def join(i,j):
            a,b=sorted((find(i),find(j)))
            v[a]=b
        bag={}
        for i,L in eq:
            j=find(i)
            R=[find(k) for k in L if find(k)!=z]
            if j==z or j in R:
                if j in R:R.remove(j)
                for k in R:join(k,z)
            elif not R:join(j,z)
            elif len(R)==1:join(j,R[0])
            else:
                r=tuple(sorted(R))
                join(j,bag.setdefault(r,j))
        for i in range(N):v[i]=find(i)
        if v==old:
            # eliminate using sparsity
            rows=set()
            for i,L in eq:
                if v[i]!=z:
                    row=[v[i]]+[v[k] for k in L if v[k]!=z]
                    if len(row)>2:rows.add((row[0],tuple(sorted(row[1:]))))
            piv={}
            for i,R in sorted(rows):
                r={i:1}
                for k in R:r[k]=r.get(k,0)-1
                while r:
                    a=max(r)
                    if a not in piv:
                        piv[a]=r
                        break
                    u=piv[a]
                    h,g=r[a],u[a]
                    r={j:m for j in r.keys()|u.keys() if (m:=g*r.get(j,0)-h*u.get(j,0))}
            for a,r in sorted(piv.items()):
                for b in sorted(tuple(r),reverse=True):
                    if b==a or b not in piv or b not in r:continue
                    u=piv[b]
                    h,g=r[b],u[b]
                    r={j:m for j in r.keys()|u.keys() if (m:=g*r.get(j,0)-h*u.get(j,0))}
                piv[a]=r
                if min(r.values())>0 or max(r.values())<0:
                    for k in r:join(k,z)
                elif len(r)==2 and not sum(r.values()):join(*r)
            if old==v:break
    if verbose:print('vars',N,len(eq),len(set(v)))
    return mask(i for i in range(len(boundaries(n))) if v[i]!=z)



def reduce_eq(n,allowed,depth=1,verbose=False):
    E,N=system(n,depth)
    v=list(range(N+1))
    z=N
    for i in set(range(len(boundaries(n))))-set(allowed):v[i]=z
    while True:
        def find(i):
            while v[i]!=i:i=v[i]
            return i
        def join(i,j):
            a,b=sorted((find(i),find(j)))
            v[a]=b
        bag={}
        rows={}
        for i,L in E:
            j=find(i)
            R=[find(k) for k in L if find(k)!=z]
            if j==z or j in R:
                if j in R:R.remove(j)
                for k in R:join(k,z)
            elif not R:join(j,z)
            elif len(R)==1:join(j,R[0])
            else:
                r=tuple(sorted(R))
                join(j,bag.setdefault(r,j))
                rows.setdefault(j,set()).add(r)
        for group in rows.values():
            if len(group)>40:continue
            for a,b in pairs(group):
                if a[0]>b[-1] or b[0]>a[-1]:continue
                l=list(b)
                r=[]
                for k in a:
                    if k in l:l.remove(k)
                    else:r.append(k)
                if not l or not r:
                    for k in l+r:join(k,z)
                elif len(l)==len(r)==1:join(l[0],r[0])
        for i in range(N):v[i]=find(i)
        new={(v[i],tuple(sorted(v[k] for k in L if v[k]!=z))) for i,L in E }
        new={e for e in new if e[1]!=(e[0],) and e!=(z,())}
        if verbose:print(len(new),len(set(v)))
        if new==E:break
        E=new
    return {i for i in allowed if v[i]!=z}

def cases():
    for F in ([],[(2,4)],[(0,3),(1,3)],[(1,3),(2,3),(2,4)]):
        yield mask(i for i,k in enumerate(types) if k and any(a in B and b not in F for a,b in (k,k[::-1])))



@cache
def projection(positions,d):
    # Restore a path of d edges
    n=5-len(positions)+d+1
    rest=[j for j in range(5) if j not in positions]
    idx={s:i for i,s in enumerate(boundaries(5))}
    out=[]
    for s in boundaries(n):
        L=labels(s,n)
        t=[0]*5
        for j,l in zip(rest,L):t[j]=l
        X=L[len(rest):]
        T=set()
        for ab in map(mask,pairs(range(6))):
            a=ab
            for b in X:
                if a&b:break
                a=63^a^b
            else:
                t[positions[0]],t[positions[1]]=ab,a
                T.add(idx[tuple(sorted(mask(k for k in range(5) if 1<<j&t[k]) for j in range(6)))])
        out.append(mask(T))
    return out


def state(t):
    return tuple(sorted(sum(1<<j for j,b in enumerate(t) if b>>i&1) for i in range(6)))
def ok(*t):return idx7[state(t)] in R
@cache
def arm(a,b):
    return [(x,63^(63^a^x)^b) for x in map(mask,pairs(range(6))) if not a&x and not (63^a^x)&b]
def same(r,s,t,a,b,c,d):
    return all(ok(r,s,t,x,a,b,y) for x,y in arm(c,d)) and all(ok(r,s,t,x,c,d,y) for x,y in arm(a,b))
def shared(r,s,t,a,b,c,d):
    # t2 r, t3 s, t0 t, v a,t1 b,w c,t4 d
    return all(ok(r,s,y,t,x,a,b) for x,y in arm(c,d)) and all(ok(s,r,y,t,x,c,d) for x,y in arm(a,b)) # reflection maps t3,t2,t1 -> (2,3,4) 

from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess

def orbit(x):
    for a in range(5):
        for d in (1,-1):
            def move(k):
                return tuple(sorted(tuple(sorted((a+d*j)%5 for j in e)) for e in k))
            yield mask(types.index(move(k)) for i,k in enumerate(types) if x>>i&1)

def classify():
    assert (len(caps(4)),len(caps(5)),len(cycles()))==(6,25,12)
    assert [len(boundaries(i)) for i in range(4,8)]==[10,56,701,8421]
    assert len(set(types))==56
    assert not list(search2(4,sorted(caps(4))))
    L=[x for x,y in search2(5,sorted(caps(5)),False,pent(A))]
    assert len(L)==len(set(L))==71
    assert Counter(x.bit_count() for x in L)=={25:5,28:5,32:15,33:20,34:5,36:5,37:5,38:5,39:5,40:1}
    Q={x for x in L if simplify(5,x)==x}
    assert Counter(x.bit_count() for x in Q)=={28:2,32:5,34:2,37:5,39:5,40:1}
    print('count test',Counter(x.bit_count() for x in Q))
    Z={x for x in Q if set(orbit(x))<=Q}
    assert Z=={y for x in cases() for y in orbit(x)} and len(Z)==16
    print('dihedral test',Counter(x.bit_count() for x in Z))

def both():
    L=list(search2(5,sorted(caps(5)|cycles())))
    full=(1<<56)-1
    expect=set()
    for c in cycles():
        d=next(q for q in cycles() if (q&c).bit_count()==1)
        x=(c|d)^(1<<types.index(()))
        expect.update([(x,full^x),(full^x,x)])
    assert len(L)==12 and set(L)==expect

def path_case(x,e,d,depth):
    p=projection(e,d)
    allowed={i for i,y in enumerate(p) if not y&~x}
    S=reduce_eq(d+4,allowed,depth) if depth else prune(d+4,allowed)
    z=0
    for i in S:z|=p[i]
    print('path',x.bit_count(),e,d,depth,len(allowed),len(S),z.bit_count(),flush=True)
    return S,z.bit_count()

def double_small():
    p=projection((0,1),3)
    for f in [same,shared]:
        S={i for i,s in enumerate(boundaries(7)) if f(*labels(s,7))}
        T=prune(7,S)
        z=0
        for i in T:
            r,s,t,a,b,c,d=labels(boundaries(7)[i],7)
            for x,y in arm(c,d):
                u=(r,s,t,x,a,b,y) if f==same else (r,s,y,t,x,a,b)
                z|=p[idx7[state(u)]]
        print(f.__name__,len(S),len(T),z.bit_count())
        assert (len(S),len(T),z.bit_count())==((4011,1276,0) if f==same else (3573,156,0))

def build(tmp,name):
    exe=str(Path(tmp)/(name+'.exe'))
    subprocess.run(['g++','-std=c++17','-O3',str(Path(__file__).with_name(name+'.cpp')),'-o',exe],check=True)
    return exe

def trace(name):
    import sys
    if '--full' in sys.argv:return []
    return ['write' if '--generate' in sys.argv else 'read',str(Path(__file__).with_name(name+'.bin'))]

def count_seven(exe,depth,jobs):
    B7=boundaries(7)
    data=[f'{len(B7)} {depth}']+[' '.join(map(str,s)) for s in B7]
    for u,e,expected in jobs:
        data.append(''.join('0' if t&~u else '1' for t in projection(e,3)))
    output=subprocess.check_output([exe],input=chr(10).join(data)+chr(10),text=True).splitlines()
    assert len(output)==len(jobs)+1
    assert output[0]=={1:'175371 85092',2:'831516 762972'}[depth]
    results=[]
    for i,(u,e,expected) in enumerate(jobs):
        bits=output[i+1]
        assert len(bits)==len(B7) and set(bits)<={'0','1'}
        S={j for j,t in enumerate(bits) if t=='1'}
        p=projection(e,3)
        z=0
        for j in S:z|=p[j]
        actual=(data[len(B7)+1+i].count('1'),len(S),z.bit_count())
        print('count',depth,u.bit_count(),e,actual,flush=True)
        assert actual==expected and not z&~u
        results.append(S)
    return results

def joint_input(exe):
    x=next(cases())
    return count_seven(exe,2,[(x,(0,1),(7654,6141,40))])[0]

if __name__=='__main__':
    if not __debug__:raise RuntimeError('Run without -O')
    classify()
    print('unmarked state counts',[len(boundaries(i)) for i in range(4,8)])
    both()
    print('Classification passed')

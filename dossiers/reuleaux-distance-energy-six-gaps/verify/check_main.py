"""Run with Python 3.10+ and no dependencies. All checks use integers or fractions."""
from fractions import Fraction
from math import comb, isqrt

if not __debug__:
    raise RuntimeError("Run without -O")

# [a,b] is represented by (a*S,b*S). Only multiply nonnegative intervals.
S = 10**40
ONE = (S,S)
ZERO = (0,0)
def rat(x):
    return int(x*S//1), -int((-x*S)//1)
def add(a,b):
    return a[0]+b[0], a[1]+b[1]
def sub(a,b):
    return a[0]-b[1], a[1]-b[0]
def times(a,k):
    assert k >= 0
    return a[0]*k,a[1]*k
def divint(a,k):
    assert k>0
    return a[0]//k,-(-a[1]//k)
def mul(a,b):
    assert min(a[0],b[0])>=0
    return a[0]*b[0]//S,-(-a[1]*b[1]//S)
def div(a,b):
    assert a[0]>=0 and b[0]>0
    return a[0]*S//b[1],-(-a[1]*S//b[0])
def sqrt(a):
    return isqrt(a[0]*S),isqrt(a[1]*S)+1
def square(a):
    return mul(a,a)
def sum_all(seq):
    lo=hi=0
    for a,b in seq:
        lo+=a
        hi+=b
    return lo,hi

def atan_inv(n):
    v=sum(Fraction((-1)**i,(2*i+1)*n**(2*i+1)) for i in range(40))
    return rat(v)[0],rat(v+Fraction(1,81*n**81))[1]
L=divint(sub(times(atan_inv(5),16),times(atan_inv(239),4)),3)
b=divint(L,2)
g0=rat(Fraction(412,10**6))
g1=rat(Fraction(414,10**6))
eighth=divint(ONE,8)

def trig(x,odd):
    # alternating series through term i=19, then bound by next partial sum
    assert 0<=x[0]<=x[1]<=11*S//10
    xx=square(x)
    a=v=x if odd else ONE
    for i in range(1,21):
        j=2*i+odd
        a=divint(mul(a,xx),j*(j-1))
        if i==20:
            return v[0],v[1]+a[1]
        v=sub(v,a) if i%2 else add(v,a)
def sincos(x):
    return trig(x,1),trig(x,0)

N=24
def poly(n):
    # coefficients of 2^n P_n
    return [(n-2*j,(-1)**j*comb(n,j)*comb(2*n-2*j,n))
            for j in range(n//2+1)]
def value(c,x):
    n=c[0][0]
    return sum(k*x**j*S**(n-j) for j,k in c)
def gauss():
    c=poly(N)
    roots=[]
    a=0
    for i in range(1,101):
        z=i*S//100
        if value(c,a)*value(c,z)<0:
            lo,hi=a,z
            while hi-lo>1:
                m=(lo+hi)//2
                if value(c,lo)*value(c,m)<0:
                    hi=m
                else:
                    lo=m
            assert value(c,lo)*value(c,hi)<0
            lower=upper=0
            for j,k in poly(N-1):
                u=k*lo**j*S**(N-1-j)
                v=k*hi**j*S**(N-1-j)
                lower+=min(u,v)
                upper+=max(u,v)
            assert lower*upper>0
            den=(2*S)**(N-1)
            p=(min(abs(lower),abs(upper))*S//den,
               max(abs(lower),abs(upper))*S//den+1)
            w=div(times(sub(ONE,square((lo,hi))),2),times(square(p),N*N))
            roots.extend([((-hi,-lo),w),((lo,hi),w)])
        a=z
    assert len(roots)==N
    return sorted(roots)
rule=gauss()

def panels(g):
    a=g
    while times(a,4)[0]<times(b,3)[1]:
        assert times(a,4)[1]<times(b,3)[0]
        z=divint(times(a,4),3)
        yield a,z
        a=z
    assert a[1]<b[0]
    yield a,b

def nodes(items):
    for a,z in items:
        h=divint(sub(z,a),2)
        for x,w in rule:
            yield add(a,mul(h,add(ONE,x))),mul(w,h)

# Prepare both source points t,L-t. Split F(s,t)=A(s,t)+A(L-s,t).
def source(u):
    r=times(trig(divint(sub(L,u),2),1),2)
    return (sincos(divint(u,2)),times(r,2),square(sub(ONE,r)),
            divint(square(sub(ONE,square(r))),8))
def kernel(sc,data):
    (su,cu),r2,base,num=data
    cos_angle=sub(mul(sc[1],cu),mul(sc[0],su))
    D=add(base,mul(r2,sub(ONE,cos_angle)))
    return div(num,mul(D,sqrt(D)))
def row(s,src):
    sc=sincos(s)
    return [mul(w,add(kernel(sc,u),kernel(sc,v))) for u,v,w in src]
def combined(s,z,src):
    return list(map(add,row(s,src),row(sub(L,z),src)))
def dot(a,v):
    return sum_all(mul(x,y) for x,y in zip(a,v,strict=True))

def proposal(matrix):
    # This iteration is only a way to generate integers for the residual test.
    B=10**16
    assert all(l//(S//B)==h//(S//B) for line in matrix for l,h in line)
    A=[[x[0]//(S//B) for x in line] for line in matrix]
    v=[B//8]*len(A)
    for _ in range(45):
        v=[B//8-sum(a*y for a,y in zip(line,v))//B for line in A]
    return [(x*(S//B),)*2 for x in v]

def report(label,x):
    print(label, x, "/ 10^40", flush=True)

def check(g):
    mesh=list(panels(g))
    tw=list(nodes(mesh))
    assert len(mesh)==25 and len(tw)==600
    src=[(source(t),source(sub(L,t)),w) for t,w in tw]
    print('panels',len(mesh),'nodes',len(tw),flush=True)
    matrix=[combined(t,t,src) for t,w in tw]
    v=proposal(matrix)
    assert all(0<x[0]<=x[1]<S//8 for x in v)
    residual=max(max(map(abs,sub(add(x,dot(line,v)),eighth)))
                 for x,line in zip(v,matrix,strict=True))
    report('residual',residual)
    assert residual*10**15<2*S
    weights=[div(ONE,sqrt(t)) for t,w in tw]
    norm=mass=0
    pmin=S
    for a,z in [(ZERO,g0)]+list(panels(g0)):
        line=combined(a,z,src)
        mass=max(mass,sum_all(line)[1])
        if a!=ZERO:
            norm=max(norm,mul(sqrt(z),dot(line,weights))[1])
            pmin=min(pmin,sub(eighth,dot(line,v))[0])
    report('mass',mass)
    report('weighted norm',norm)
    report('lower bound',pmin)
    assert mass<3*S and 100*norm<58*S
    assert pmin*100000>125*S
    pmax=sub(eighth,dot(combined(g1,g0,src),v))[1]
    report('upper bound near edge',pmax)
    assert pmax*10000<13*S

    # Integrate the extension of the finite sum in four equal panels.
    gap=[(divint(times(g,j),4),divint(times(g,j+1),4)) for j in range(4)]
    q=ZERO
    for s,w in nodes(gap):
        f=sub(eighth,dot(combined(s,s,src),v))
        k=mul(w,trig(divint(s,2),1))
        prod=[a*c for a in f for c in k]
        q=add(q,(min(prod)//S,-(-max(prod)//S)))
    report('Q low',q[0])
    report('Q high',q[1])
    if g==g0:
        assert -304*S < q[0]*10**15 <= q[1]*10**15 < -302*S
    else:
        assert 250*S < q[0]*10**15 <= q[1]*10**15 < 252*S

if __name__=='__main__':
    check(g0)
    check(g1)
    print("All checks passed.")

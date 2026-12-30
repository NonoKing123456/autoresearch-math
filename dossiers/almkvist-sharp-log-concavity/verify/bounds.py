"""Fixed-point bounds for g, the fourth moments, and (10) of PROOF_NOTE.md."""
from math import isqrt, factorial
from functools import lru_cache
from fractions import Fraction as Fr
Q=10**9
def up(a,b):
    return -(-a//b)
def root(a):
    return isqrt(a*Q)

# g(u) at u=i/1000
@lru_cache(None)
def g(i):
    if i==0:return 0
    if i>=40000:return Q-1
    # S=2(cosh u -1)/u^2
    P=10**20
    s=v=P
    for j in range(2,81):
        v=v*i*i//(10**6*(2*j)*(2*j-1))
        s+=v
        if not v:break
    return Q-up(Q*P,s)
def gminus(a,b):
    return g(1000*a//b)
def gplus(a,b):
    return min(Q,g(up(1000*a,b))+2)

def kurt():
    # Bound central fourth moment / variance^2, coefficients after subtraction
    for end,C in [(2,250),(3,325),(4,425),(5,540),(6,640),(8,800),(40,900)]:
        def coeff(k):
            a=2**(2*k-1)-2
            b=2*k*(2*k-1)
            return 600*a-50*b*(2*k-2)*(2*k-3)-(C-300)*(a-b)
        if C==900:
            # 12 <= (2k-2)(2k-3)
            continue
        total=Fr(0)
        for k in range(40,3,-1):
            # if value at end and one sign change, all smaller u pass
            if k>=10: assert coeff(k)>0
            total+=Fr(coeff(k)*end**(2*k),factorial(2*k))
        assert sorted(coeff(k)>0 for k in range(4,41))==[coeff(k)>0 for k in range(4,41)]
        assert total+Fr(1200*(2*end)**82,factorial(82))<0
def C4(x): # x is upper bound on u in thousandths
    for z,b in [(2,250),(3,325),(4,425),(5,540),(6,640),(8,800)]:
        if x<=1000*z:return b
    return 900

def short(n,N,H,alpha,exact):
    # Here n is the lower endpoint, and alpha is in hundredths.
    # N is used only for the bound on a. The last row has no upper endpoint.
    m=n if exact else 200
    xx=[(k*Q//m,up(k*Q,m)) if exact else ((k-1)*Q//m,min(Q,up(k*Q,m)+up(Q,n))) for k in range(1,m+1)]
    A0=min(2*Q,up(N*Q,60))
    # Diagnostics only. The pass criterion below uses integer comparisons.
    stats=[0.,0.,0.,0.]
    def box(lo,hi,small): # c in hundredths, d in hundredths
        b1,b2=(4*lo,4*hi) if small else (lo,hi)
        c1,c2=(lo,hi) if small else (100,100)
        A=min(A0,up((400 if small else hi)*Q,900)) if N<300 and hi<200000 else A0
        vs=[]
        for l,h in xx:
            F=gminus(l*b2,100*Q)*10000//(c2*c2) if small else gminus(l*b1,100*Q)

            U=(up(4*h*h,3*Q) if not c1 else up(gplus(h*b1,100*Q)*10000,c1*c1)) if small else gplus(h*b2,100*Q)
            U=min(U,up(4*h*h,3*Q)) if small else U
            if hi==200000:U=Q
            L=max(0,F-up((A*h)**2,12*Q**3))
            vs.append((L,U,900 if hi==200000 else C4(up(h*b2, Q//10))))
        W=sum(l for l,u,c in vs)//m
        V=n*W
        phase=0
        for l,u,c in vs:
            denom=Q-up(529*u*Q,200*V)
            assert denom>0
            z=up(u*(root(up(c*u,100))+1),denom)
            phase+=min(z,up(2*Q*100**3,c1**3)) if c1 else z
        phase=up(phase*n,m)
        ratio=up(phase*23**3*Q**2,6000*V*root(V))
        HH=V*V*m/(n*sum(u*u for l,u,c in vs))
        hh=V/max(u for l,u,c in vs)
        flag=ratio<=157*Q//100 and V>=5*Q and V>=6*max(u for l,u,c in vs) and 100*A<=alpha*root(V) and V*V*m>=H*n*sum(u*u for l,u,c in vs)
        # hi == 200000 always represents an infinite upper endpoint.
        if not flag and hi-lo>1:
            mid=(hi+lo)//2
            box(lo,mid,small)
            box(mid,hi,small)
        else:
            if not flag:raise ValueError(n,lo,hi,small,ratio/Q,V/Q,hh,A/root(V),HH)
            stats[:]=map(max,stats,[ratio/Q,6/hh,100*A/root(V)/alpha,H/HH])
    box(0,100,True)
    box(400,200000,False)
    print(n,stats,flush=True)
if __name__=='__main__':
    kurt()
    for n in range(21,32):short(n,n,11,17,True)
    short(32,42,12,21,False)
    short(43,61,15,25,False)
    short(62,82,20,27,False)
    short(83,99,23,28,False)
    short(100,299,36,30,False)
    short(300,300,40,32,False)  # A0=2, all n >= 300

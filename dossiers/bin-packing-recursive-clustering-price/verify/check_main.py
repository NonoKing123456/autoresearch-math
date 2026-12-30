"""Run with python verify/check_main.py. Exact univariate polynomial and rational checks."""
from fractions import Fraction as F
from collections import namedtuple

# Polynomials stored constant coefficient first.
def add(x, y):
    z = [0]*max(len(x), len(y))
    for a in (x,y):
        for i,v in enumerate(a):
            z[i] += v
    return z

def mul(x, y):
    z = [0]*(len(x)+len(y)-1)
    for i,u in enumerate(x):
        for j,v in enumerate(y):
            z[i+j] += u*v
    return z

class Rat:
    def __init__(self, p, q=None):
        self.p = p
        self.q = [1] if q is None else q
    def __add__(self, other):
        y = rat(other)
        return Rat(add(mul(self.p,y.q),mul(self.q,y.p)), mul(self.q,y.q))
    __radd__ = __add__
    def __neg__(self):
        return Rat([-x for x in self.p], self.q)
    def __sub__(self, other):
        return self + (-other)
    def __rsub__(self, other):
        return other + (-self)
    def __mul__(self, other):
        y = rat(other)
        return Rat(mul(self.p,y.p),mul(self.q,y.q))
    __rmul__ = __mul__
    def __truediv__(self, other):
        y = rat(other)
        return Rat(mul(self.p,y.q),mul(self.q,y.p))
    def __rtruediv__(self, other):
        return rat(other) / self

def rat(x):
    return x if isinstance(x,Rat) else Rat([x])

L = F(3,2)
def upper(x):
    return L/(2*x*x)
def step(x, tail):
    a=x+1
    b=x*a
    return L*(b+1)/(x*a*a*(2*x+1)) + (x+2)*tail/(a*(2*x+1))

Row = namedtuple("Row", "H D R Q E")
def row(m,h):
    d=m*h
    q=(L/m-(m-1)*h)/m
    return Row(h,d,(m+1)*h,q,m*(q-h))

def local(m,endpoint):
    a=m+1
    b=m*a
    c=b*(b+1)
    v=row(b,step(b,endpoint*upper(c)))
    u=row(m,step(m,v.H))
    p=u.H-v.H
    n=u.H-v.Q
    s=(n-v.Q)/(1/a-1/b)
    return a,b,u,v,p,n,s

def general(m,endpoint):
    a,b,u,v,p,n,s=local(m,endpoint)
    yield 'H majorant',upper(m)-step(m,upper(b))
    yield 'mQ-R',m*u.Q-u.R
    yield 'D-bQ',u.D-b*v.Q
    yield 'S-Rb',s-v.R
    yield 'L-mS',L-m*s
    yield 'D-cutoff',u.D-L/(2*m+3)
    yield 'middle-cutoff',(m+2)*(v.Q+s*(1/(m+2)-1/b))-u.D
    yield 'a identity',a*p+m*n-L/a

def large(m,endpoint):
    a,b,u,v,p,n,s=local(m,endpoint)
    y=2/(b+2)
    yield 'middle gap', v.Q-v.H+(s-v.D)*(y-1/b)-v.E
    yield 'above gap', (u.D-v.D)*y-v.E

def small(endpoint):
    m=F(2)
    a,b,u,v,p,n,s=local(m,endpoint)
    yield 'Q2-D2',u.Q-u.D
    yield 'Q2+H2-R2',u.Q+u.H-u.R
    yield 'gap 2',u.Q-(1-1/a)*u.D-((L+u.D)/a-2*u.D)
    yield 'gap 6a',p-v.D*F(3,8)-v.E
    yield 'gap 6b',u.H-v.R*F(1,8)-v.D*F(3,8)-v.E
    for d,extra in [(F(1,8),0),(F(2,13),0),(F(1,6),1)]:
        yield 'gap 6c '+str(d), (1+extra)*(v.Q-v.H)+(s-v.D)*(2*d-1/b)-((L+v.D)*d-2*v.D)

def clear(r):
    # Constant term of the denominator is nonzero after shifting.
    # Divide in ascending powers, checking zero remainder.
    p = list(map(F,r.p))
    q = r.q
    assert q[0] > 0 and min(q)>=0 and q[-1]>0
    out=[]
    for i in range(len(p)-len(q)+1):
        a=p[i]/q[0]
        out.append(a)
        for j,t in enumerate(q):
            p[i+j]-=a*t
    assert not any(p)
    while out and not out[-1]:
        out.pop()
    return out

def poly_check(func,start):
    m=Rat([start,1])
    b=m*(m+1)
    c=b*(b+1)
    W=4*c*c*c*(2*b+1)*(m-1)*(2*m+1)*(2*m+3)*(b+2)
    for endpoint in [0,1]:
        for label,r in func(m,endpoint):
            coeffs=clear(W*r)
            if label=='a identity':
                assert not coeffs
                continue
            j=int(label=='middle-cutoff')
            assert all(x==0 for x in coeffs[:j])
            assert min(coeffs[j:])>0
            print(label,endpoint,j,len(coeffs)-1,min(coeffs[j:]))

def bound(m,k,e):
    if not k:
        return upper(m)*e
    return step(m,bound(m*(m+1),k-1,e))

def main():
    poly_check(general,2)
    poly_check(large,6)
    for endpoint in [0,1]:
        for label,value in small(endpoint):
            print(label,endpoint,value)
            assert value>0
        value=L+(L/2+bound(2,4,endpoint))/2
        assert F('1.93558827736190688807') < value < F('1.93558827736190688808')
    print("All checks passed.")
if __name__=="__main__":
    main()

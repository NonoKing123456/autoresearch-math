"""Exact recomputation of the projective four-row identity."""
import itertools
from sympy.polys.rings import ring
from sympy import ZZ, ZZ_I

R,A,B,C,E,v,x = ring("A,B,C,E,v,x", ZZ_I)
S,*_ = ring("A,B,C,E,v,x", ZZ)
ii = R.ground_new(ZZ_I(0,1))
D = 1 + ii*v
def need(test, msg):
    if not test:
        print("failure",msg)
        raise SystemExit(1)

def scaled_row(r):
    # Cramer's numerators for two real equations
    p,q,s,t = 1+r*A, -v-r*B, r+C, -r*v-E
    det = p*t-q*s
    X,Y = t-C*q, C*p-s
    need(p*X+q*Y==det and s*X+t*Y==C*det,"Cramer")
    k = X + ii*Y
    return r*k, det-k

rows = [(D,A+ii*B),scaled_row(1),(C+ii*E,D),scaled_row(x)]
cols = [(1,0),(1,1),(0,1),(1,x)]
mat = [[a*c+b*d for c,d in cols] for a,b in rows]
def score(p):
    e,f,g,h=(mat[j][p[j]] for j in range(4))
    z = ((1-ii*v)*(1+v*v)) * ((e*f)*(g*h))
    return S.from_dict({exp:c.x for exp,c in z.items() if c.x})
table={p:score(p) for p in itertools.permutations(range(4))}
def loss(*cycle):
    p=list(range(4))
    for u,vv in zip(cycle,cycle[1:]+cycle[:1]):
        p[u%4]=vv%4
    return table[tuple(range(4))]-table[tuple(p)]
def stats(name, obj, expected):
    got=(len(obj),min(obj.values(),default=None),max(obj.values(),default=None))
    need(got==expected, (name,got,expected))
    print(name, got)
def vanish(name,obj):
    need(not obj, name)
    print(name,"residual terms",len(obj))
for j in range(4):
    vanish("edge "+str(j+1),loss(j,j+1))
m=loss(0,2)
n=loss(1,3)
b4=loss(0,1,2,3)+loss(3,2,1,0)
stats("m",m,(273,-4,3))
stats("n",n,(87,-10,6))
stats("B4",b4,(252,-8,4))
# Group by chord and orientation directly, with cleared denominators.
total=S.zero
for j,multiplier in enumerate((n,m)):
    for orient in (1,-1):
        u=loss(j,j+orient,j+2*orient)
        w=loss(j+2,j+2+orient,j+2+2*orient)
        expected=(175,-4,3) if j==0 else (102,-5,5)
        stats("triangle "+str((j,orient)),u,expected)
        stats("triangle "+str((j+2,orient)),w,expected)
        total += (u*w)*multiplier
vanish("four-cycle identity",b4*(m*n)-total)
print("ALL CHECKS PASSED")

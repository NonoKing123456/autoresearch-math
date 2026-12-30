"""Independent floating-point checks of the identities. No role in the proof."""
from math import cos, sin, pi, hypot, atan2, dist, isclose
from random import Random

rng = Random(534782)
c = hypot(1,2/pi)
delta = 4/pi-c
def unit(t):
    return cos(t),sin(t)

def dot(u,v):
    return u[0]*v[0]+u[1]*v[1]

def pos(x):
    return max(0,x)

def check(a,b,angles):
    A = (a,b,pi-a-b)
    h = [cos(t/2)/sin(t/2) for t in A]
    P = [(0,0),(h[0]+h[1],0),tuple(x*(h[0]+h[2]) for x in unit(a))]
    v = list(map(unit,angles))
    lam = [1/(2*z) for z in h]
    w = [lam[(i+1)%3]+lam[(i+2)%3] for i in range(3)]
    base = total = extra = 0
    q = [0,0]
    N = 1200
    for k in range(3):
        i,j = (k+1)%3,(k+2)%3
        e = atan2(P[i][1]-P[j][1],P[i][0]-P[j][0])
        m = (angles[i]+angles[j])/2+pi/2-e
        d = (angles[i]-angles[j])/2
        t = abs((m+pi/2)%pi-pi/2)
        bval = 2/pi*(cos(t)+t*sin(t))
        base += (c-sin(d)*cos(m)-abs(cos(d))*bval)*lam[k]*dist(P[i],P[j])
        for z in range(N):
            t = A[k]*(z+.5)/N
            u = unit((pi/2,1.5*pi-b,1.5*pi+a)[k]+t)
            x = [dot(u,p) for p in P]
            y = [dot(u,r) for r in v]
            assert x[i]<=x[k]<=x[j]
            def loss(l,r):
                return abs(x[l]-r)-y[l]*(x[l]-r)
            def full(r):
                return sum(w[l]*loss(l,r) for l in range(3))
            optimum = min(map(full,x))
            pairs = sum(lam[l]*min(sum(loss(n,r) for n in range(3) if n!=l) for r in x)
                        for l in range(3))
            D = (h[i]+h[k])*sin(t)
            E = (h[j]+h[k])*sin(A[k]-t)
            si,sj,sk = y[j]+y[k],y[i]+y[k],y[i]+y[j]
            L = ((2-si)*D+pos(-si)*E)/h[i]+pos(-sj)*D/h[j]+pos(-sk)*(D+E)/h[k]
            R = ((2+sj)*E+pos(sj)*D)/h[j]+pos(si)*E/h[i]+pos(sk)*(D+E)/h[k]
            H = pos(-si)*E/h[i]+pos(sj)*D/h[j]+(pos(sk)*D+pos(-sk)*E)/h[k]
            for p,l in zip((i,j,k),(L,R,H)):
                assert isclose(full(x[p]),pairs+l/2,rel_tol=1e-8,abs_tol=1e-8)
            weight = A[k]/(pi*N)
            total += 2*weight*optimum
            extra += weight*min(L,R,H)
            for l in range(2):
                q[l] += 2*weight*u[l]*x[k]
    q0 = [sum(A[k]*P[k][l]/pi for k in range(3)) for l in range(2)]
    assert dist(q0,q)<2e-6*max(h)
    scale = sum(lam[k]*dist(P[(k+1)%3],P[(k+2)%3]) for k in range(3))
    assert abs(total-delta*scale-base-extra)<3e-6*scale
    assert base+extra>=delta
    return base+extra

if __name__ == '__main__':
    eq = check(pi/3,pi/3,[7*pi/6,-pi/6,pi/2])
    assert abs(eq-3*(c-2/3**.5))<1e-6
    for a,b in [(0.001,0.002),(0.0001,pi/3),(.04,.04),(.08,1.49)]:
        check(a,b,[pi+.567,.567,.567])
    for _ in range(30):
        a,b,_ = sorted([rng.uniform(.01,2) for _ in range(3)])
        b = min(b,1.5)
        a = min(a,b,.99,pi-2*b)
        check(a,b,[rng.uniform(0,2*pi) for _ in range(3)])
    print("35 triangles passed. Equilateral normalized sum",eq)

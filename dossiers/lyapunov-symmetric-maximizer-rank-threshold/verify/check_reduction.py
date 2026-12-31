"""Exact column minimization with optional randomized NumPy checks."""
from fractions import Fraction as Q
from importlib.util import find_spec

if find_spec("numpy") is not None:
    import numpy as np
else:
    np = None


def exact_checks():
    # U consists of the first r coordinate vectors. Take V from a
    # rational orthogonal matrix. Verify the stationary equations and
    # evaluate the original variational form on both completed matrices.
    def tr(a):
        return [list(row) for row in zip(*a)]

    def dot(x, y):
        return sum(a*b for a, b in zip(x, y))

    def mul(a, b):
        return [[dot(x, y) for y in tr(b)] for x in a]

    def add(a, b, scale=1):
        return [[x+scale*y for x, y in zip(u, v)] for u, v in zip(a, b)]

    def inner(a, b):
        return sum(dot(x, y) for x, y in zip(a, b))

    def solve(a, b):
        rows = [row+[value] for row, value in zip(a, b)]
        for i, row in enumerate(rows):
            assert row[i] > 0
            row[:] = [x/row[i] for x in row]
            for j, other in enumerate(rows):
                if i != j:
                    other[:] = [x-other[i]*y for x, y in zip(other, row)]
        return [row[-1] for row in rows]

    def complete(frame, w, p, sign):
        y = mul(w, tr(frame))
        x = add(add(y, tr(y), sign), mul(mul(frame, p), tr(frame)), -1)
        assert mul(x, frame) == w
        assert inner(x, x) == 2*inner(w, w)-inner(p, p)
        return x

    for r in range(1, 5):
        n = 2*r
        eye = [[Q(i == j) for j in range(n)] for i in range(n)]
        u = [row[:r] for row in eye]
        a = list(range(1, n+1))
        h = add(eye, [[x*y for y in a] for x in a], Q(-2, dot(a, a)))
        d = [Q(i+1, 6) for i in range(r)]
        for offset in {0, 1, r}:
            v = [row[offset:offset+r] for row in h]
            assert mul(tr(v), v) == u[:r]
            c = mul(tr(u), v)
            m = [[0]*r+row for row in tr(c)]+[row+[0]*r for row in c]
            matrix = mul([[x*y for x, y in zip(row, d)] for row in u], tr(v))
            for sign in (1, -1):
                raw = [[i*i+2*j+1 for j in range(r)] for i in range(r)]
                p = add(raw, tr(raw), sign)
                raw = [row[::-1] for row in raw]
                b = add(raw, tr(raw), sign)
                reduced = Q(0)
                ws, zs = [], []
                for di, pi, bi in zip(d, tr(p), tr(b)):
                    z = pi+bi
                    t = solve(add(eye, m, di), z)
                    reduced += (1-di*di)*dot(z, t)-Q(1, 2)*dot(z, z)
                    f = [dot(row, t[:r]) for row in v]
                    g = [dot(row, t[r:]) for row in u]
                    w = [x+di*y for x, y in zip(f, g)]
                    zcol = [y+di*x for x, y in zip(f, g)]
                    assert all(x-di*y == (1-di*di)*a0 and y-di*x == (1-di*di)*b0
                               for x, y, a0, b0 in zip(w, zcol, f, g))
                    ws.append(w)
                    zs.append(zcol)
                x = complete(v, tr(ws), p, sign)
                y = complete(u, tr(zs), b, sign)
                image = add(mul(matrix, x), mul(x, tr(matrix)))
                assert reduced == (inner(x, x)+inner(y, y))/2-inner(y, image)
    print("Exact rational column minima and completions passed for both signs.")

def orth(n, rng):
    return np.linalg.qr(rng.normal(size=(n,n)))[0]

def basis(n, sign):
    result=[]
    for i in range(n):
        for j in range(i+(sign==-1), n):
            a=np.zeros((n,n))
            a[i,j]=1
            a[j,i]=sign
            result.append(a/np.linalg.norm(a))
    return np.array(result)

def norms(A,B):
    n=len(A)
    out=[]
    for sign in (1,-1):
        b=basis(n,sign)
        t=A@b@B.T+B@b@A.T
        out.append(np.linalg.norm(t.reshape(len(b),-1),2))
    return out

def check_schur(D,U,V,C,sign,rng):
    n,r=U.shape
    d=np.diag(D)
    P,R=[rng.normal(size=(r,r)) for _ in range(2)]
    P+=sign*P.T.copy()
    R+=sign*R.T.copy()
    M=np.block([[np.zeros_like(C),C.T],[C,np.zeros_like(C)]])
    L=np.block([[V,np.zeros_like(V)],[np.zeros_like(U),U]])
    q=0
    cols=[]
    for i,di in enumerate(d):
        z=np.r_[P[:,i],R[:,i]]
        H=np.eye(2*n)-di*np.kron([[0,1],[1,0]],np.eye(n))
        G=(1-di**2)*np.linalg.inv(np.eye(2*r)+di*M)
        np.testing.assert_allclose(np.linalg.inv(L.T@np.linalg.solve(H,L)),G,atol=1.e-11)
        cols.append(np.linalg.solve(H,L@G@z))
        q+=z@(G-.5*np.eye(2*r))@z
    def complete(V,P,W):
        return W@V.T+sign*V@W.T-V@P@V.T
    W,Z=np.split(np.array(cols).T,2)
    X,Y=complete(V,P,W),complete(U,R,Z)
    A=U@D@V.T
    assert np.isclose(q, .5*np.sum(X**2+Y**2)-np.sum(Y*(A@X+X@A.T)))

def check_cost(alpha,v,rng):
    r=len(v)
    b=basis(r,-1)
    w=rng.normal(size=len(b))
    p=(w@b.reshape(len(b),r*r)).reshape(r,r)
    y=p@v
    h=basis(r,1)
    weights=np.sum((h**2)*alpha[None,:,None],axis=(1,2))
    F=(h@v).T
    G=(F/weights)@F.T
    L=1/(alpha[:,None]+alpha)
    np.testing.assert_allclose(G,np.diag(L@(v*v))+L*np.outer(v,v),atol=1.e-11)
    assert y@np.linalg.solve(G,y) <= np.sum(alpha[:,None]*p**2)+1.e-9

def check_two(r,rng):
    d=np.round(rng.uniform(.1,.65,r),2)
    if r>2:
        d[0]=d[1]
    alpha=.5-d*d
    def directions():
        # Start with disjoint supports. Rotate inside a repeated eigenspace.
        pair=np.zeros((r,2))
        pair[np.arange(r),np.arange(r)%2]=rng.normal(size=r)
        pair/=np.linalg.norm(pair,axis=0)
        if r>2:
            pair[:2]=orth(2,rng)@pair[:2]
        grams=[]
        for sign in (1,-1):
            h=basis(r,sign)
            weights=np.sum((h**2)*alpha[None,:,None],axis=(1,2))
            f=np.vstack(((h@pair[:,0]).T,sign*(h@pair[:,1]).T))
            grams.append((f/weights)@f.T)
        delta=grams[0]-grams[1]
        assert np.linalg.eigvalsh(delta)[0]>-1.e-10
        assert np.max(np.abs(delta[:r,r:]))<1.e-10
        return pair
    u,v=directions(),directions()
    C=(u*np.array([1.,.72]))@v.T
    V=np.vstack((C,np.eye(r)+(v*(np.sqrt(1-np.array([1.,.72])**2)-1))@v.T))
    s,k=norms((np.eye(2*r)[:,:r]*d)@V.T,np.eye(2*r))
    assert s>=k-1.e-10

if __name__=='__main__':
    exact_checks()
    if np is None:
        print("NumPy unavailable. Optional randomized tests skipped.")
        raise SystemExit(0)
    rng=np.random.default_rng(42)
    for r in range(1,7):
        n=2*r
        for trial in range(12):
            if r>=2:
                check_two(r,rng)
            u,v=orth(r,rng)[:,0],orth(r,rng)[:,0]
            rho=[0.,.5,1.][trial%3]
            C=rho*np.outer(u,v)
            U=np.eye(n)[:,:r]
            V=np.vstack((C,np.eye(r)+(np.sqrt(1-rho**2)-1)*np.outer(v,v)))
            D=np.diag(rng.uniform(.1,.69,r))
            if trial==1:D[0,0]=D[-1,-1]
            check_cost(.5-np.diag(D)**2,v,rng)
            s,k=norms(U@D@V.T,np.eye(n))
            assert s>=k-1.e-10
            for sign in (1,-1):
                check_schur(D,U,V,C,sign,rng)
                W=orth(n,rng)[:,:r]
                check_schur(D,U,W,U.T@W,sign,rng)
            if r<=4:
                s,k=norms(U@W.T,rng.normal(size=(n,n)))
                assert s>=k-1.e-10
    print('All Schur, Cauchy, and restricted norm checks passed.')



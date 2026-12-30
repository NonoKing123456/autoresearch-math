"""Exact feasibility check for the finite systems in PROOF_NOTE.md. Python 3.10+."""
from itertools import product
from collections import Counter

class Form(tuple):
    """Integer coefficients of a homogeneous linear form."""
    def __add__(self, other):
        if other == 0:
            return self
        return Form(a+b for a,b in zip(self, other, strict=True))
    __radd__ = __add__
    def __rmul__(self, k):
        return Form(k*a for a in self)
    def __sub__(self, other):
        return self + (-1)*other

# An atom (f,s) means f >= s after common scaling. s=1 encodes strictness.
def ge(f):
    return ((f,0),)
def gt(f):
    return ((f,1),)
def eq(f):
    return ((f,0),((-1)*f,0))

def blocks(counts):
    start = 0
    for k in counts:
        yield range(start, start+k)
        start += k

def system(b,l,small):
    n = sum(b)
    v = [Form(int(i==j) for j in range(3*n)) for i in range(3*n)]
    X,Y,Z = v[:n],v[n:2*n],v[2*n:]
    u = X[-1]
    L,B = list(blocks(l)),list(blocks(b))
    h = len(b)
    p,q = {4:(1432,1000),5:(1459,1000),0:(1474,1000)}[small]
    A = [X[S[0]] for S in L]
    T = [sum(Z[j] for j in S) for S in B]
    rows = list(gt(u))
    clauses = []
    rows.extend(eq(sum(Y)-sum(Z)))
    for x,y,z in zip(X,Y,Z):
        rows.extend(ge(x-y)+ge(y-u)+ge(z-u)+ge(A[0]-x)+ge(A[0]-z))
        if small:
            rows.extend(ge(y-x))
        else:
            clauses.append([ge(y-x),gt(q*u-(p-q)*x)])
    last = 0
    D = 3**(h-1)
    g = 2*D-2**(h-1)
    for i,(S,K) in enumerate(zip(L,B)):
        if i:
            rows.extend(ge(A[i-1]-A[i])+ge(T[i-1]-T[i]))
        for R,V in [(S,X),(K,Z)]:
            for j in R[1:]:
                rows.extend(ge(V[j-1]-V[j]))
        w = sum(X[j] for j in S)
        rows.extend(gt(q*(w+u)-p*T[i]))
        if len(S)>=len(K):
            clauses.append([gt(Z[k]-X[j]) for k,j in zip(K,S)])
        if small:
            continue
        if len(S)==1:
            last = i+1
            rows.extend(gt(D*Y[S[0]]-g*u))
        else:
            c = X[S[-1]]
            low = gt(q*u-(p-q)*w)
            for x,y in zip(X,Y):
                clauses.append([low,gt(c-x),ge(y-c)])
            for j in range(i+1,h):
                clauses.append([low,ge(A[j]-c),gt(c-T[j])])
    if last:
        high = sum(Y[S[0]] for S in L[:last])
        rows.extend(gt((D*q)*high-(q*g+D*(last-1)*(2*p-q))*u))
    # Necessary conditions for the two multisets to coincide.
    for y in Y:
        clauses.append([ge(Z[K[0]]-y) for K in B])
    for z in Z:
        clauses.append([eq(z-y) for y in Y])
    return len(v),rows,clauses

def certificate(dim,rows,weights):
    """Directly check a nonnegative integer combination of the inequalities.

    Indices below dim denote coordinate nonnegativity. Other indices refer
    to the original atoms on this branch, including the root inequalities.
    """
    coeff = [0]*dim
    rhs = 0
    for k,a in weights:
        if k < 0 or a < 0:
            raise ArithmeticError("invalid multiplier")
        if k < dim:
            coeff[k] += a
        else:
            f,s = rows[k-dim]
            rhs += a*s
            for j in range(dim):
                coeff[j] += a*f[j]
    if any(coeff) or rhs <= 0:
        raise ArithmeticError("no contradiction")

def extend(state,atoms,rows):
    """Maintain D * basic = constant + coefficients * nonbasic, D positive."""
    D,N,R = state
    N,R = N.copy(),R.copy()
    d = len(N)
    # N[0] denotes a constant 1. R maps each basic index to its row.
    pos = {k:j for j,k in enumerate(N)}
    for f,s in atoms:
        row = [-s*D]+[0]*(d-1)
        for k,a in enumerate(f):
            if a:
                if k in pos:
                    row[pos[k]] += D*a
                else:
                    row = [x+a*y for x,y in zip(row,R[k])]
        R[d-1+len(R)] = row
    while True:
        i = min((k for k,r in R.items() if r[0]<0),default=None)
        if i is None:
            return D,N,R
        r = R.pop(i)
        j = min((k for k in range(1,d) if r[k]>0),key=N.__getitem__,default=None)
        if j is None:
            weights = [(i,D)] + [(N[k],-r[k]) for k in range(1,d) if r[k]]
            certificate(d-1,rows,weights)
            counts['closed'] += 1
            return None
        a = r[j]
        # Solve for N[j], then substitute in the other rows.
        t = [-x for x in r]
        t[j] = D
        for k,u in R.items():
            b = u[j]
            w = [a*x+b*y for x,y in zip(u,t)]
            w[j] = D*b
            if any(x % D for x in w):
                raise ArithmeticError("nonintegral tableau update")
            w = [x//D for x in w]
            R[k] = w
        R[N[j]] = t
        N[j] = i
        D = a

def refute(state,atoms,clauses,ancestors=()):
    counts['calls'] += 1
    rows = ancestors + tuple(atoms)
    state = extend(state,atoms,rows)
    if state is None:
        return
    D,N,R = state
    point = [R[k][0] if k in R else 0 for k in range(len(N)-1)]
    def holds(atom):
        f,s = atom
        return sum(a*x for a,x in zip(f,point)) >= s*D
    for clause in clauses:
        if not any(all(map(holds,alt)) for alt in clause):
            for alt in clause:
                refute(state,alt,clauses,rows)
            return
    raise ValueError(('feasible',point,D))

def cases(d,h,small):
    for b in product(range(1,d+2),repeat=h):
        if sum(b)!=h+d:
            continue
        for l in product(range(1,d+1),repeat=h):
            if sum(l)!=h+d-1 or (not small and (1,1) in zip(b,l)):
                continue
            yield b,l

if __name__ == '__main__':
    groups = [(4,2,4),(5,2,5)]
    groups += [(0,d,h) for d in (2,3) for h in range(1,2*d) if (d,h)!=(3,1)]
    for small,d,h in groups:
        counts = Counter()
        for b,l in cases(d,h,small):
            counts['patterns'] += 1
            n,rows,clauses = system(b,l,small)
            try:
                refute((1,[-1]+list(range(n)),{}),rows,clauses)
            except ValueError:
                print(b,l)
                raise
        print(small,d,h,dict(counts),flush=True)

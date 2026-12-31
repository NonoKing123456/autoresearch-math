"""Finite-volume q derivative from path probabilities versus a two-source return calculation."""
from fractions import Fraction as Q
from itertools import product
from collections import defaultdict

def require(test, detail):
    if not test:
        print("FAILED", detail)
        raise SystemExit(1)

def add(x, y):
    return tuple(i+j for i,j in zip(x,y))

def edge(x, y):
    return (x,y) if x<y else (y,x)

def check(bias, depth):
    d = len(bias)
    zero = (0,)*d
    directions = [tuple(sign*int(j==i) for j in range(d)) for i in range(d) for sign in (1,-1)]
    weights = [Q(w)**sign for w in bias for sign in (1,-1)]
    normal = sum(weights,Q(0))
    prob = [w/normal for w in weights]
    drift = [prob[2*i]-prob[2*i+1] for i in range(d)]
    terms = [Q(0) for _ in range(depth+1)]
    direct = [[Q(0) for _ in range(d)] for _ in range(depth+1)]
    count = 0

    # For every word P(path), form its likelihood ratios upon deleting one
    # edge, shared between both endpoints and across all repeated visits.
    def visit(x, n, mass, ratios):
        nonlocal count
        at = [add(x,e) for e in directions]
        edges = [edge(x,y) for y in at]
        base = ratios.copy()
        for idx,key in enumerate(edges):
            base[key] = base.get(key,Q(1))*normal/(normal-weights[idx])
        partial = sum(base.values(),Q(0))-len(base)
        for idx,key in enumerate(edges):
            count += 1
            newmass = mass*prob[idx]
            change = newmass*(partial-base[key])
            terms[n] += change
            direct[n][idx//2] += change if idx%2==0 else -change
            if n<depth:
                new = base.copy()
                new[key] = Q(0)
                visit(at[idx],n+1,newmass,new)
    visit(zero,0,Q(1),{})
    require(count==sum(((2*d)**j for j in range(1,depth+2)),Q(0)), 'path count')
    require(all(t==0 for t in terms), ('total probability derivative',terms))

    predicted = [[Q(0) for _ in range(d)] for _ in range(depth+1)]
    for i,e in enumerate(directions):
        # Forward evolution from 0 and e with {0,e} missing.
        def step(law):
            result = defaultdict(Q)
            for x,mass in law.items():
                neighbors = [(add(x,s),w) for s,w in zip(directions,weights)]
                allowed = [(y,w) for y,w in neighbors if {x,y}!={zero,e}]
                den = sum((w for y,w in allowed),Q(0))
                for y,w in allowed:
                    result[y] += mass*w/den
            return result
        left,right = {zero:Q(1)}, {e:Q(1)}
        cum = Q(0)
        r,b = prob[i],prob[i^1]
        for n in range(depth+1):
            p0,pe = left.get(zero,Q(0)),right.get(zero,Q(0))
            column = 1-r+(r-b)*cum+r*p0+b*pe
            for j in range(d):
                predicted[n][j] += column*r*(drift[j]-e[j])/(1-r)
            cum += p0-pe
            if n<depth:
                left,right = step(left),step(right)
    for n,(actual,expected) in enumerate(zip(direct,predicted)):
        require(actual==expected,(bias,n,actual,expected))
    print('exp(lambda*u)=%s n=0..%d words=%d mass derivative=0 B4+B5 match all components' % (bias,depth,count))

for vector,depth in [((2,1),5),((2,2),5),((3,Q(1,2)),5),((2,2,1),4),((Q(1,3),2,3),4)]:
    check(vector,depth)
print('ALL CHECKS PASSED')

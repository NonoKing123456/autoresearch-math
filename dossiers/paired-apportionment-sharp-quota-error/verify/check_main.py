"""Exact arithmetic checks for the proofs in PROOF_NOTE.md. Run with Python 3."""
from fractions import Fraction as F
from itertools import product
from random import Random
from bisect import bisect_left


def check_game(n, d=F(0), w=F(0)):
    h = lambda k: sum((F(1, j) for j in range(1, k+1)), F(0))
    r = lambda k: 4*(k+1)+h(k)
    b = lambda k: sum((1/(4*r(j)) for j in range(k)), F(0))
    assert abs(d) <= n+F(3,2)
    goal = w+F(n, 4)+b(n)+d*d/r(n)
    if abs(d) >= n:
        assert w+abs(d)/2 >= goal
        return 1
    f = F(1, 2)+2*d/(r(n-1)+2)
    assert 0 < f < 1
    paths = 0
    for e in (-f, 1-f):
        new = w+abs(e)/2
        assert new+F(n-1, 4)+b(n-1)+(d+e)**2/r(n-1) >= goal
        paths += check_game(n-1, d+e, new)
    return paths


def virtual(q, t):
    """Time is scaled so q is the vector of integer rates."""
    y = [a*t for a in q]
    base = [int(x) for x in y]
    f = [x-k for x, k in zip(y, base)]
    up = [2*x >= 1 for x in f]
    if len(q) == 3:
        order = sorted(range(3), key=lambda i: (F(2*base[i]+1, 2*q[i]), i))
        if not any(up) and sum(f) > 1:
            up[order[0]] = True
        if all(up) and sum(f) < 2:
            up[order[-1]] = False
    z = [a+b for a, b in zip(base, up)]
    e = [k-x for k, x in zip(z, y)]
    assert max(map(abs,e)) <= 1
    if len(q) == 3:
        for sign in (1, -1):
            assert sum(max(sign*x, 0) for x in e) <= 1
    return z


def check_triple(q):
    points = {F(i, k) for k in [sum(q), *(2*a for a in q)] for i in range(k+1)}
    points = sorted(points)
    times = sorted(points + [(a+b)/2 for a,b in zip(points,points[1:])])
    values = [virtual(q,t) for t in times]
    for j,a in enumerate(q):
        assert all(x[j] <= y[j] for x,y in zip(values, values[1:]))
        for i,t in enumerate(times):
            k = bisect_left(times, t-F(1,4*a))
            assert values[i][j]-values[k][j] <= 1
            if values[i][j]-a*t > F(1,2):
                for s,z in zip(times[:i],values[:i]):
                    if a*s-z[j] > F(1,2):
                        for b in range(3):
                            if b != j:
                                assert q[b]*(t-s) >= a*s-z[j]+values[i][j]-a*t-1


def check_instance(weights, horizon):
    # All times in virtual() are divided by total weight.
    total = sum(p for p,q in weights)
    c = F(4,3)
    m = len(weights)
    slow = sorted((i for i,(p,q) in enumerate(weights) if 4*q <= p),
                  key=lambda i:-weights[i][0])
    groups = [slow[j:j+3] for j in range(0,len(slow),3)]
    group = {i:g for g in groups for i in g}
    def z(i,t):
        g = group[i]
        return virtual([weights[j][1] for j in g],t)[g.index(i)]
    upper, lower = [], []
    for h in range(horizon+1):
        u,l = [],[]
        for i,(p,q) in enumerate(weights):
            x = F(h*p,total)
            if i in group:
                e = z(i,F(h,total))-F(h*q,total)
                hi = x+c+min(0,e)
                lo = x-c+max(0,e)
            else:
                hi,lo = x+1,x-1
            u.append(int(hi) if h else 0)
            l.append(max(0,-((-lo)//1)))
            assert u[-1]>=l[-1]
            if h:
                assert upper[-1][i]<=u[-1] and lower[-1][i]<=l[-1]
        lower.append(l)
        upper.append(u)
        for s,old in enumerate(upper):
            assert sum(max(0,b-a) for a,b in zip(old,l)) <= h-s
    # Earliest deadline first, with horizon+1 meaning no deadline in the test.
    counts = [0]*m
    minor = [0]*m
    columns = list(zip(*lower))
    for h in range(1,horizon+1):
        candidates = [i for i in range(m) if counts[i]<upper[h][i]]
        i = min(candidates,key=lambda j:bisect_left(columns[j],counts[j]+1))
        counts[i] += 1
        p,q = weights[i]
        k = counts[i]
        v = z(i,F(k,p)) if i in group else int(F(k*q,p)+F(1,2))
        assert v-minor[i] in (0,1)
        minor[i] = v
        for j,(p,q) in enumerate(weights):
            assert lower[h][j]<=counts[j]<=upper[h][j]
            assert 3*abs(total*counts[j]-h*p)<=4*total
            assert 3*abs(total*minor[j]-h*q)<=4*total
            assert 3*abs(total*(counts[j]-minor[j])-h*(p-q))<=4*total


if __name__ == '__main__':
    print('Game leaves checked:', check_game(10))
    for q in product(range(1,9),repeat=3):
        check_triple(q)
    print('All 512 ordered triples passed')
    rng = Random(8127)
    cases = [[(4,1)]*m for m in range(2,14)]
    cases += [[(p,1) for p in (4,5,6,40,41,43,401,402,403,404,5000)],
              [(10,5),(1000,1)], [(4,1),(4,1),(10000,2500)]]
    for _ in range(240):
        w = []
        for j in range(rng.randrange(2,17)):
            p = rng.randint(4,100)
            q = rng.randint(1,p//rng.choice([2,4,4,4]))
            w.append((p,q))
        cases.append(w)
    for w in cases:
        check_instance(w,90)
    print('Scheduling instances passed:',len(cases))

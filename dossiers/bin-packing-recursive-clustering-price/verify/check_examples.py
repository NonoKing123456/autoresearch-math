"""Independent finite sanity checks. Run with python verify/check_examples.py."""
from fractions import Fraction as F
from collections import Counter
from itertools import chain
from math import lcm


def check_packing(slots, clusters, capacity):
    assert Counter(chain.from_iterable(slots)) == Counter(chain.from_iterable(clusters))
    assert all(sum(slot) < capacity for slot in slots)
    for group in clusters:
        k = (len(group)+1)//2
        sizes = sorted(group)
        assert len(group) == 2*k-1 and sizes[0] > 0
        assert sum(sizes[:k]) > 1 and sum(sizes[-(k-1):]) <= 1


def construct(m, depth, h):
    if not depth:
        return [[]], []
    a, b = m+1, m*(m+1)
    child, groups = construct(b, depth-1, h)
    t = len(child)
    slack = min(F(1,b)-sum(slot) for slot in child)
    v = min(slack, F(1,b*b)) / (4*a*b)**h
    slots, clusters, waiting = [], [], []
    for layer in range(h):
        u = a*v
        pos, neg = F(1,a)+u, F(1,a)-v
        clusters.extend([[pos]*a+[neg]*(a-1)]*(a*t))
        slots.extend([[neg]+waiting for _ in range(b*t)])
        for _ in range(m+2):
            slots.extend([[pos]+s for s in child])
            clusters.extend(groups)
        if layer+1 < h:
            p, q = F(1,b)+2*u*b, F(1,b)-2*u
            clusters.extend([[p]*b+[q]*(b-1)]*t)
            slots.extend([[pos,q]]*((b-1)*t))
            waiting = [p]
            v = 4*u*b
        else:
            slots.extend([[pos]]*((b-1)*t))
    check_packing(slots, clusters, F(1,m))
    value = F(3*len(clusters), len(slots))
    assert value == ((m+2)*(3+F(3*len(groups),t))-F(3,h))/(a*(2*m+1))
    return slots, clusters


def example(depth, h):
    slots, clusters = construct(2, depth, h)
    n = len(slots)
    delta = min(F(1,2)-sum(slot) for slot in slots)/2
    unit = delta/(2*n+1)
    bins = []
    waiting = []
    for j, slot in enumerate(slots,1):
        p, q = F(1,2)+2*j*unit, F(1,2)-(2*j-1)*unit
        x = F(1,2)+delta
        clusters.append([x,p,q])
        bins.append(slot+[x])
        bins.append(waiting+[q])
        waiting = [p]
    bins.append(waiting)
    assert len(bins) == 2*n+1
    check_packing(bins, clusters, F(1))
    print("depth",depth,"layers",h,"clusters",len(clusters),"bins",len(bins))


def grid(N):
    # Independently start from F and use both endpoints for the tail.
    # All grid sizes here are strictly greater than 1/42.
    assert N < 42
    for extra in [F(0),F(3,4*1806**2)]:
        L = F(3,2)
        f = {1806:L/1806+extra}
        for m in (42,6,2):
            f[m] = F(m+2,(m+1)*(2*m+1))*(3+f[m*(m+1)])
        H = {m:f[m]-L/m for m in f}
        Q = {m:(L/m-(m-1)*H[m])/m for m in f}

        def weight(x):
            if x > F(1,2):
                return L*x+Q[2]
            m = 2 if x > F(1,6) else 6
            a,b = m+1,m*(m+1)
            if x > F(1,a):
                return L*x+H[m]-min(H[b],(b+1)*H[b]*(F(1,m)-x))
            t = (x-F(1,b))/(F(1,a)-F(1,b))
            return L*x+(1-t)*Q[b]+t*(H[m]-Q[b])

        w = [F(0)]+[weight(F(i,N)) for i in range(1,N+1)]
        scale = lcm(*(x.denominator for x in w))
        cost = [int(x*scale) for x in w]
        best = [0]
        for j in range(1,N+1):
            best.append(max(cost[i]+best[j-i] for i in range(1,j+1)))
        assert best[N] <= (L+f[2]/2)*scale

        # Enumerate nondecreasing multisets below weight 3, using a
        # bitset for attainable subset sums. A violating multiset has
        # a minimal violating subset with every item larger than d.
        def visit(remaining, lo, spent, bits):
            if not remaining:
                assert bits & forbidden
                return 1
            count = 0
            for i in range(lo,min(N,remaining)+1):
                if spent+cost[i] < 3*scale:
                    count += visit(remaining-i,i,spent+cost[i],bits | (bits << i))
            return count

        checked = 0
        for d in range(1,(N+1)//2):
            forbidden = ((1 << (d+1))-1) << (N-d)
            checked += visit(2*N-d,d+1,0,1)
        print("grid",N,"tail",extra,"multisets checked",checked)


if __name__ == "__main__":
    example(1,9)
    example(2,3)
    grid(24)
    grid(30)

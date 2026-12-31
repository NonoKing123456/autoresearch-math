"""Reproduce the algebra and trajectory checks with Python's standard library."""

from fractions import Fraction as Q
from itertools import combinations
from math import ceil, fsum, sqrt
from random import Random


def exact_identity():
    # Check every coefficient of the scalar quadratic form by polarization.
    # The variables are g_k, g_{k+1}, e_k. F_k-F_{k+1} cancels identically.
    basis = [(1, 0, 0), (0, 1, 0), (0, 0, 1)]
    probes = basis + [tuple(x + y for x, y in zip(i, j))
                      for i, j in combinations(basis, 2)]
    cases = [(Q(1, 5), Q(3, 5), Q(1, 5)),  # threshold
             (Q(1, 4), Q(4), Q(1, 4))]
    for p in (Q(1, 20), Q(1, 3), Q(7, 8)):
        r = 2*p/(1+p*p)
        t = p*r
        cases.append(((r+t)/2, r, t))
    for delta, r, t in cases:
        h = 2/(1+r)
        beta = r*r-t*(2-t)
        assert beta >= 0 and (t == delta or beta == 0)
        D = h*(1-t/2-delta**2/(2*t))
        A = (1-t)*(t+r)/(2*t*(1+r))
        for g, b, e in probes:
            z, w = Q(g+b, 2), Q(g-b, 2)
            d = g+e-(g-b)/h
            q = e+t*z-r*w
            R = -b*d+(r/t-1)*w*d+(q*q+delta**2*g*g-e*e+beta*w*w)/(2*t)
            assert Q(g*g-b*b, 2) == D*g*g-A*(g*g-b*b)+h*R
    print("Exact one-step coefficients passed for", len(cases), "parameter triples")


def dot(x, y):
    return fsum(a*b for a, b in zip(x, y))


def sq(x):
    return dot(x, x)


def add(x, y, scale=1):
    return [a+scale*b for a, b in zip(x, y)]


def mul(s, x):
    return [s*a for a in x]


def check(a, b, equal=False, scale=1):
    tol = 2e-9*max(scale, abs(a), abs(b))
    assert a-b <= tol and (not equal or b-a <= tol), (a, b, equal, tol)


def huber(x, caps, weights):
    g = [max(-a, min(a, v)) for v, a in zip(x, caps)]
    value = fsum(w*b*(v-b/2) for v, b, w in zip(x, g, weights))
    return value, [w*b for w, b in zip(weights, g)]


def run(delta, r, N, rng, extremal, small_initial=False):
    h = 2/(1+r)
    if r*r < delta*(2-delta):
        t = r*r/(1+sqrt(1-r*r))
        u = (delta**2-t*t)/(r*r-t*t)
        D = (2-t)*(1-(delta/r)**2)/(1+r)
    else:
        t, u, D = delta, 0, h*(1-delta)
    alpha, beta = 1-t, r*r-t*(2-t)
    lam, A = r/t-1, (1-t)*(t+r)/(2*t*(1+r))
    eta = h*(1/(1+delta)-h/2)*(1-delta)**2
    rho = min(eta, D)
    m = max(1, ceil(2*A/rho))
    assert min(alpha, lam, eta, D) > 0
    if extremal:
        for j in range(1001):
            v = (delta/r)**2*j/1000
            check(D, h*(1-v-sqrt((1-v)*max(0, delta**2-r*r*v))))
        a = sqrt(1-u)
        caps, weights = [a, 2], [1, 1]
        x = [a+N*h*alpha*a, sqrt(u)]
    elif small_initial:
        # A first error in the quadratic coordinate raises the gradient
        # norm to one. Subsequent errors maintain a two-cycle for h >= 1.
        assert h >= 1
        a = 1/sqrt(1+(h*delta)**2)
        caps, weights = [a, 2], [1, 1]
        x = [a+N*h*a, 0]
    else:
        dim = rng.choice([2, 5, 13])
        caps = [1]+[rng.uniform(.1, 2) for _ in range(dim-1)]
        weights = [1]+[rng.random() for _ in range(dim-1)]
        # Keep the first coordinate in its linear region for normalization.
        x = [2+N*h*(1+delta*sqrt(sq(caps)))]+[rng.uniform(-4, 4)
                                               for _ in range(dim-1)]
    f, g = huber(x, caps, weights)
    f0, n0 = f, sq(g)
    if small_initial:
        assert n0 < 1
    grads, cs, qs, zs, ds = [g], [], [], [], []
    for k in range(N):
        if extremal:
            e = [-t*a, (-1)**k*r*sqrt(u)]
        elif small_initial:
            e = [0, delta*a if k == 0 else r*g[1]]
        else:
            direction = [rng.gauss(0, 1) for _ in g]
            e = mul(delta*rng.choice([1, rng.random()])*sqrt(sq(g)/sq(direction)),
                    direction)
        xn = add(x, add(g, e), -h)
        fn, gn = huber(xn, caps, weights)
        n, nn = sq(g), sq(gn)
        check(1, nn)
        check(sq(e), delta**2*n)
        check(eta*n, f-fn)
        d = mul(1/h, add(add(x, g, -1), add(xn, gn, -1), -1))
        z, w = mul(.5, add(g, gn)), mul(.5, add(g, gn, -1))
        q = add(add(e, z, t), w, -r)
        c = dot(w, d)
        s = ((f-n/2)-(fn-nn/2))/h-dot(gn, d)
        check(0, s)
        check(s, 2*c)
        R = s+lam*c+(sq(q)+delta**2*n-sq(e)+beta*sq(w))/(2*t)
        check(f-fn, D*n-A*(n-nn)+h*R, True, 1+abs(lam*c)+A*abs(n-nn))
        if extremal or small_initial:
            check(1, nn, True)
        if extremal:
            check(D, f-fn, True)
        grads.append(gn)
        cs.append(c)
        qs.append(sq(q))
        zs.append(sq(z))
        ds.append(d)
        x, f, g = xn, fn, gn
    if extremal:
        check(f0, N*D+.5, True)
        check(f, .5, True)
    check((N-m)*D+rho*n0/2, f0)
    K = max(0, f0-N*D)
    check(lam*fsum(cs)+fsum(qs)/(2*t), (K+D+A*n0)/h)
    total = 0
    for k in range(N-1):
        v = add(grads[k], grads[k+2], -1)
        check(0, 2*cs[k]+dot(v, ds[k+1]))
        check(alpha*sq(v)/8, alpha*(zs[k]-zs[k+1])+2*cs[k]+2*qs[k+1]/alpha)
        total += sq(v)
    L = 2*(1+m*D)/rho
    B = (1+D+A*L)/h
    C = 8*(1+h*(1+delta)/2)**2*L+(16/(alpha*lam)+32*t/alpha**2)*B
    check(total, C*(1+K))
    return N >= m


if __name__ == "__main__":
    exact_identity()
    rng = Random(20261229)
    counts = [0, 0]
    for delta in (.01, .2, .5, .8, .99):
        edge = sqrt(delta*(2-delta))
        for r in (delta+1e-7, (delta+edge)/2, edge-1e-8, edge, edge+1e-8,
                  1, 2, 10):
            for N in (1, 2, 17, 151):
                for extremal in (True, False, False):
                    counts[run(delta, r, N, rng, extremal)] += 1
    for N in (1, 2, 17, 151):
        counts[run(.4, .6, N, rng, False, small_initial=True)] += 1
    assert min(counts) > 0
    print("Trajectory checks passed:", sum(counts), "total,", counts[0],
          "with N < m and", counts[1], "with N >= m")

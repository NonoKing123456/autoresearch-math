"""Independent sanity checks for PROOF_NOTE.md. Run with Python 3, no dependencies."""
from collections import Counter
from fractions import Fraction as Q
from math import fsum, log
from random import Random

p = log(10, 4)
eta = 0.01
tol = 2e-14


def check_blocks(depth):
    delta = Q(1, 20 * (4**depth - 1))
    m = 2 * (10**depth - 1)
    q = [10**j for j in reversed(range(depth))]
    t = delta
    vals = []
    for _ in q:
        vals.append((Q(1, 2)+t, Q(1, 2)-t, Q(1, 5)+t-delta, Q(1, 5)-t-delta))
        t = 4*t + 5*delta
    assert vals[-1][-1] == Q(1, 6)
    peers = [(m//2, (1, 1)), (2*q[0], (vals[0][2],)*6)]
    cert = []
    for j, (a, b, c, e) in enumerate(vals):
        peers.append((6*q[j], (a, b, b)))
        if j:
            peers.append((12*q[j], (c,)+(vals[j-1][3],)*5))
        cert += [(6*q[j], (1, a, e)), (12*q[j], (1, b, c))]
    # Combine seven blocks after omitting all terminal bundles.
    peers = [(7*k, xs) for k, xs in peers] + [(6, (Q(1, 6),)*7), (1, (1,))]
    cert = [(7*k, xs) for k, xs in cert]
    for rows in (peers, cert):
        assert sum(k for k, _ in rows) == 7*m
    assert all(min(xs) > 0 and sum(xs)-min(xs) <= 1 for _, xs in peers)
    assert all(sum(xs) == Q(17, 10)-delta for _, xs in cert)

    def contents(rows):
        goods = Counter()
        for k, xs in rows:
            for x in xs:
                goods[x] += k
        return goods

    assert contents(peers) == contents(cert) + Counter({1: 1})


def reference(x):
    if x <= .5:
        return min(.95*x, x/(1+x))
    return min(.5, x/(2-x))


def make_weight(L, delta):
    a, b = 2*delta/3, 5*delta/3

    def tangent(z, c):
        r = (c/(p*L))**(1/(p-1))
        return L*z**p if z <= r else L*r**p + c*(z-r)

    def weight(x):
        if abs(x-.5) <= eta:
            t = abs(x-.5)
            d = min(t/(1.5*(1.5-t)), L*(t+b)**p/2)
            return 1/3 + (2*d if x > .5 else -d)
        if abs(x-.2) <= eta:
            t = abs(x-.2)
            if x > .2:
                return 1/6 + min(t/(1.2*(1.2+t)), 5*tangent(t/4+a, 2/3))
            return 1/6 - min(t/(1.2*(1.2-t)), tangent(t+a, .75))
        return reference(x)

    return weight


def check_transitions(L, delta):
    w = make_weight(L, delta)
    rng = Random(113)
    loss = L*delta**p
    scales = [delta, 1e-14, eta]
    for slope in (2/3, .75):
        r = (slope/(p*L))**(1/(p-1))
        scales.extend([r, r-2*delta/3, 4*(r-2*delta/3)])
    ts = {0., eta}
    for scale in scales:
        for j in range(-80, 81):
            t = scale*2**(j/10)
            if 0 < t <= eta:
                ts.add(t)
    ts.update(10**rng.uniform(-14, -2) for _ in range(600))
    points = {j/1000 for j in range(1001)}
    for t in sorted(ts):
        for center in (.5, .2):
            points.update([center-t, center+t])
        assert w(.5+t)+2*w(.5-t) <= 1+tol
        for x in (.5-t, .5+t, .5-delta-t, .5-delta+t):
            y = .7-delta-x
            assert w(x)+w(y) >= .5-64*loss-tol, (L, delta, x, y)
        # Tight critical sextuple and random feasible sextuples with total
        # upward deviation equal to the sum of all but the largest loss.
        if 4*t <= eta:
            assert w(.2+4*t)+5*w(.2-t) <= 1+30*loss+tol
            for m in range(2, 6):
                down = [t] + [t*rng.random() for _ in range(m-1)]
                total = fsum(down[1:])
                cuts = sorted([0., total] + [total*rng.random() for _ in range(5-m)])
                xs = [.2-d for d in down] + [.2+y-x for x, y in zip(cuts, cuts[1:])]
                assert len(xs) == 6 and abs(fsum(xs)-min(xs)-1) < tol
                assert fsum(map(w, xs)) <= 1+30*loss+tol, (L, delta, xs)
    last = 0.
    for x in sorted(points):
        assert w(last) <= w(x)+tol and w(x) <= .95*x+tol
        if x <= 2/3:
            assert w(x) >= .6*x-tol
        if .19 <= last <= x <= .21:
            assert w(x)-w(last) <= (5/6)*(x-last)+tol
        last = x


def grid_search(L, delta, N=1000):
    """Unbounded knapsack over integer item sizes, including repeated minima."""
    w = make_weight(L, delta)
    v = [w(i/N) for i in range(N+1)]
    # At iteration m, best[s] allows any number of items of size >= m.
    best = [0.]*(N+1)
    for m in range(N, 0, -1):
        for s in range(m, N+1):
            best[s] = max(best[s], best[s-m]+v[m])
        assert best[N]+v[m] <= 1+30*L*delta**p+tol, (L, delta, m)
    # Minimum cost to reach total value at least s/N.
    cost = [0.]
    for s in range(1, round(1.7*N)-round(delta*N)+1):
        cost.append(min(v[i]+cost[max(0, s-i)] for i in range(1, min(N, s)+1)))
    assert cost[-1] >= 1-64*L*delta**p-tol


if __name__ == "__main__":
    for depth in range(1, 31):
        check_blocks(depth)
    print("Exact seven-block counts, residuals and certificates passed for depths 1..30")
    for L in (100, 1000, 10000, 100000):
        for delta in (0., 1e-12, 1e-9, 1e-7, 1e-5, 1/L):
            check_transitions(L, delta)
    print("Transition, pair, triple and sextuple tests passed for 24 parameter settings")
    for L, delta in [(100, 0.), (100, .001), (1000, 0.)]:
        grid_search(L, delta)
    print("Local and global knapsack checks passed on the 1/1000 grid")

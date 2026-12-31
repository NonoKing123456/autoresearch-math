"""Exact finite check for PROOF_NOTE.md. Run with Python 3.8+."""
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from math import isqrt
import os

N = 1024                         # diameter
W = 32768                        # multiplier for distances
T = 128                          # denominator on a side
I = range(5)
EDGES = [(i, (i+1) % 5) for i in I]


@lru_cache(maxsize=16384)
def direction(x, y):
    """Truncate (4W/13) times a unit vector towards zero."""
    d = 169*(x*x+y*y)
    if d == 0:
        return 0, 0
    def component(a):
        u = isqrt((4*W*a)**2 // d)
        return u if a >= 0 else -u
    return component(x), component(y)


def trial(x, y, i, j):
    """Pick a test parameter m/T by six bisections at the box centre."""
    u, v = x[j]-x[i], y[j]-y[i]
    m = T//2
    for step in (32, 16, 8, 4, 2, 1):
        a, b = T*x[i]+m*u, T*y[i]+m*v
        best = -1
        for k in I:
            dx, dy = a-T*x[k], b-T*y[k]
            d = dx*dx+dy*dy
            if d > best:
                best = d
                slope = dx*u+dy*v
        m += -step if slope > 0 else step
    return m*(W//T)


def short_radii(x, y, r, s, g, h, M, i, j, t):
    """At the trial point, every vertex distance is below 4L/13."""
    a, b = (W-t)*x[i]+t*x[j], (W-t)*y[i]+t*y[j]
    c = [0]*5
    c[i], c[j] = t-W, -t
    for k in I:
        u, v = W*x[k]-a, W*y[k]-b
        margin = M*M-u*u-v*v
        if margin <= 0:
            return False
        c[k] += W
        ex = ey = linear = 0
        for l in I:
            ex += abs(c[l])*r[l]
            ey += abs(c[l])*s[l]
            linear += (abs(u*c[l]-M*g[l])*r[l] +
                       abs(v*c[l]-M*h[l])*s[l])
        c[k] -= W
        if ex*ex+ey*ey+2*linear >= margin:
            return False
    return True


def foot(x, y, r, s, i, j):
    """Certify that a farthest vertex at its foot realizes the width."""
    a, b = y[j]-y[i], x[i]-x[j]       # inward normal
    A, B = s[j]+s[i], r[i]+r[j]
    norm2 = (abs(a)+A)**2+(abs(b)+B)**2
    k = max(I, key=lambda l: a*x[l]+b*y[l])

    def bounds(l):
        u, v = x[k]-x[l], y[k]-y[l]
        R, S = r[k]+r[l], s[k]+s[l]
        U, V = abs(u)+R, abs(v)+S
        return a*u+b*v-abs(a)*R-abs(b)*S-A*U-B*V, U*U+V*V

    H, _ = bounds(i)
    if H <= 0:
        return False
    for l in I:
        if l != k:
            D, E = bounds(l)
            if 2*H*D <= norm2*E:
                return False
    return True


def classify(x, y, r, s, witness=None):
    for i in I:
        for j in range(i):
            u = max(0, abs(x[i]-x[j])-r[i]-r[j])
            v = max(0, abs(y[i]-y[j])-s[i]-s[j])
            if u*u+v*v > N*N:
                return 1
    g, h = [0]*5, [0]*5
    for i, j in EDGES:
        a, b = direction(x[j]-x[i], y[j]-y[i])
        g[i] -= a
        g[j] += a
        h[i] -= b
        h[j] += b
    M = sum(g[i]*x[i]+h[i]*y[i] for i in I)
    lower = M-sum(abs(g[i])*r[i]+abs(h[i])*s[i] for i in I)
    if lower > W*N:
        return 2
    if lower > 0:
        for i, j in EDGES:
            t = trial(x, y, i, j)
            if short_radii(x, y, r, s, g, h, M, i, j, t):
                if witness is not None:
                    witness.append((i, t))
                return 3
    for i, j in EDGES:
        if not foot(x, y, r, s, i, j):
            return 0
    return 4


def subtree(task):
    d, x, y, r, s, start, stop = task
    axes = [axis for i in I if i not in (0, d)
            for axis in ((x, r, i), (y, s, i))]
    counts = [0]*5
    splits = [0]*55
    pending = []

    def visit(depth):
        if depth == stop:
            # Save the entire unvisited box before backtracking.
            pending.append((d, x[:], y[:], r[:], s[:], depth, None))
            return
        result = classify(x, y, r, s)
        counts[result] += 1
        if result:
            return
        a, b, i = axes[depth % 6]
        if b[i] % 2 or b[i] == 0:
            raise RuntimeError(('unresolved', depth, x, y, r, s))
        splits[depth] += 1
        centre, radius = a[i], b[i]
        b[i] = radius//2
        for sign in (-1, 1):
            a[i] = centre+sign*b[i]
            visit(depth+1)
        a[i], b[i] = centre, radius

    visit(start)
    return counts, splits, pending


def check(d, pool):
    x, y, r, s = ([0]*5 for _ in range(4))
    x[d] = N
    for i in I:
        if i not in (0, d):
            x[i] = r[i] = s[i] = N//2
            y[i] = N//2 if i < d else -N//2
    counts, splits, pending = subtree((d, x, y, r, s, 0, 12))
    for row, profile, remaining in pool.map(subtree, pending, chunksize=4):
        if remaining:
            raise RuntimeError('unfinished subtree')
        counts = [a+b for a, b in zip(counts, row)]
        splits = [a+b for a, b in zip(splits, profile)]
    if sum(splits) != counts[0] or sum(counts[1:]) != counts[0]+1:
        raise ArithmeticError('inconsistent counts')
    print('d =', d, 'counts =', counts, 'visited =', sum(counts))
    print('splits by depth =', splits, flush=True)


if __name__ == '__main__':
    with ProcessPoolExecutor(max_workers=min(8, os.cpu_count() or 1)) as workers:
        check(1, workers)
        check(2, workers)

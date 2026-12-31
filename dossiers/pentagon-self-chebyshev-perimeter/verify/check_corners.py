"""Recheck every leaf of the main subdivision using exact corner bounds."""
from concurrent.futures import ProcessPoolExecutor
from itertools import product
from math import prod
import os

from check_main import classify, direction

N, W = 1024, 32768
idx = range(5)
edges = [(i, (i+1) % 5) for i in idx]
expected = {1: [5783, 1596, 5, 4183, 0], 2: [175833, 26034, 2, 137893, 11905]}


def small_distances(xs, ys, fx, fy, i, t):
    """Test 3. Use a single trial for all corners and all vertices."""
    if i not in idx or not 0 <= t <= W:
        return False
    j = (i+1) % 5
    lower = min(fx) + min(fy)
    if lower <= 0:
        return False
    qx = [(W-t)*x[i]+t*x[j] for x in xs]
    qy = [(W-t)*y[i]+t*y[j] for y in ys]
    for k in idx:
        a = [(W*x[k]-q)**2 for x, q in zip(xs, qx)]
        b = [(W*y[k]-q)**2 for y, q in zip(ys, qy)]
        if max(a)+max(b) < lower**2:
            continue
        # Keep each displacement paired with its own edge sum.
        for u, f in zip(a, fx):
            for v, g in zip(b, fy):
                if u+v >= (f+g)**2:
                    return False
    return True


def foot_bounds(xs, ys, i, j, k):
    """Test 4. Take extrema over the product of the two sets of endpoints."""
    dx = [x[j]-x[i] for x in xs]
    dy = [y[j]-y[i] for y in ys]
    length = max(u*u for u in dx) + max(v*v for v in dy)
    low, high = [0]*5, [0]*5
    for h in idx:
        if h == k:
            continue
        ax = [x[k]-x[h] for x in xs]
        ay = [y[k]-y[h] for y in ys]
        high[h] = max(a*a for a in ax) + max(b*b for b in ay)
        low[h] = min(a*v-b*u for a, u in zip(ax, dx) for b, v in zip(ay, dy))
    return low[i] > 0 and all(2*low[i]*low[h] > length*high[h]
                              for h in idx if h != k)


def gap(a, b):
    return max(0, a[0]-b[-1], b[0]-a[-1])


def certify(code, x, y, xends, yends, witness):
    if code == 1:
        return any(gap(xends[i], xends[j])**2 + gap(yends[i], yends[j])**2 > N*N
                   for i in idx for j in range(i))
    xs, ys = list(product(*xends)), list(product(*yends))
    if len(xs) != 8 or len(ys) != 8:
        raise ArithmeticError('incomplete corner set')
    if code in (2, 3):
        normals = [direction(x[j]-x[i], y[j]-y[i]) for i, j in edges]
        if any(169*(u*u+v*v) > 16*W*W for u, v in normals):
            return False
        fx = [sum(normals[i][0]*(p[j]-p[i]) for i, j in edges) for p in xs]
        fy = [sum(normals[i][1]*(p[j]-p[i]) for i, j in edges) for p in ys]
        if code == 2:
            return min(fx)+min(fy) > N*W
        (i, t), = witness
        return small_distances(xs, ys, fx, fy, i, t)
    if code == 4:
        for i, j in edges:
            k = max(idx, key=lambda l: (y[j]-y[i])*x[l]-(x[j]-x[i])*y[l])
            if not foot_bounds(xs, ys, i, j, k):
                return False
        return True
    return False


def audit_subtree(task):
    d, initial, start, stop = task
    free = [i for i in idx if i not in (0, d)]
    totals, pending = [0]*5, []
    volume = 0
    deepest = 0

    def visit(box, depth):
        nonlocal volume, deepest
        if depth == stop:
            pending.append((d, box, depth, None))
            return
        deepest = max(deepest, depth)
        xends, yends = [(0,)]*5, [(0,)]*5
        xends[d] = (N,)
        for j, k in enumerate(free):
            xends[k], yends[k] = box[2*j:2*j+2]
        x = [(e[0]+e[-1])//2 for e in xends]
        y = [(e[0]+e[-1])//2 for e in yends]
        r = [x[i]-xends[i][0] for i in idx]
        s = [y[i]-yends[i][0] for i in idx]
        witness = []
        code = classify(x, y, r, s, witness)
        totals[code] += 1
        if code == 0:
            j = depth % 6
            a, b = box[j]
            if (b-a) % 4 or b <= a:
                raise ArithmeticError(box)
            mid = (a+b)//2
            for interval in [(a, mid), (mid, b)]:
                visit(box[:j]+(interval,)+box[j+1:], depth+1)
            return
        if not certify(code, x, y, xends, yends, witness):
            raise ArithmeticError((box, code, witness))
        volume += prod(b-a for a, b in box)

    visit(initial, start)
    return totals, volume, deepest, pending


def audit(d, pool):
    root = tuple(interval for i in idx if i not in (0, d)
                 for interval in [(0, N), (0, N) if i < d else (-N, 0)])
    totals, volume, deepest, pending = audit_subtree((d, root, 0, 12))
    for row, size, depth, remaining in pool.map(audit_subtree, pending, chunksize=4):
        if remaining:
            raise ArithmeticError('unfinished subtree')
        totals = [a+b for a, b in zip(totals, row)]
        volume += size
        deepest = max(deepest, depth)
    if totals != expected[d] or volume != N**6 or deepest != {1: 23, 2: 40}[d]:
        raise ArithmeticError((d, totals, volume, deepest))
    print('corner audit passed', d, totals, 'volume', volume, 'depth', deepest, flush=True)


if __name__ == '__main__':
    with ProcessPoolExecutor(max_workers=min(8, os.cpu_count() or 1)) as workers:
        audit(1, workers)
        audit(2, workers)

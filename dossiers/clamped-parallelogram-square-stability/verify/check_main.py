"""Integer certificate for clamped parallelogram stability. Run with Python 3."""
from functools import lru_cache

H, K, N, S = 64, 2, 128, 10**18
indices = range(-K, K+1)
modes = [(i, j) for i in indices for j in indices]


def ceil_div(a, b):
    return -((-a)//b)


def certify_positive(a):
    """Fraction-free elimination. Each pivot is a leading principal minor."""
    old = 1
    for i, row in enumerate(a):
        pivot = row[i]
        if pivot <= 0:
            raise ArithmeticError((i, pivot))
        for j in range(i+1, len(a)):
            for k in range(j, len(a)):
                a[j][k], rem = divmod(pivot*a[j][k]-row[j]*row[k], old)
                if rem:
                    raise ArithmeticError("inexact division")
        old = pivot


@lru_cache(None)
def node(x, y):
    if not (0 <= x <= 16 and 0 <= y <= 40):
        raise ValueError()
    target = 1295*H**2-895*(x*x+y*y) if x or y else 1294*H**2
    den = 100*H**2

    def weight(i, j):
        return 155854*((H+x)*i*i+(H-x)*j*j+2*y*i*j)**2-100*target

    a = [[0]*len(modes) for _ in modes]
    for b, (i, j) in enumerate(modes):
        a[b][b] = (S*weight(i, j))//den
    # Each line uses disjoint exterior coefficients.
    for axis in (0, 1):
        for m in indices:
            # S times an upper bound on the exterior Gram matrix.
            v = ceil_div(2*S, 2100*N**3)
            t = 0
            d = ceil_div(2*S, 700*N)
            for n in range(-N, N+1):
                if abs(n) <= K:
                    continue
                w = weight(n, m) if axis == 0 else weight(m, n)
                if w <= 0:
                    raise ArithmeticError()
                r = ceil_div(S*den, w)
                v += r
                t += n*r
                d += n*n*r
            det = v*d-t*t
            if det <= 0:
                raise ArithmeticError()
            # Round its rescaled inverse down in the matrix order.
            p = (S*S*d)//det-1
            q = (-S*S*t)//det
            r = (S*S*v)//det-1
            line = [(b, ij[axis]) for b, ij in enumerate(modes) if ij[1-axis] == m]
            for b, i in line:
                for c, j in line:
                    a[b][c] += p+q*(i+j)+r*i*j
    try:
        certify_positive(a)
    except ArithmeticError as e:
        print("failed at",x,y)
        raise e


if __name__ == '__main__':
    node(0, 0)
    cells = 0
    covered = set()
    for h in (1, 2, 4, 8):
        for x in range(0, 16, h):
            for y in range(0, 40, h):
                if 2*h <= max(x, y) and (max(x, y) < 4*h or h == 8):
                    cells += 1
                    covered.update((i, j) for i in range(x, x+h) for j in range(y, y+h))
                    for i in (x, x+h):
                        for j in (y, y+h):
                            node(i, j)
    if covered != {(i, j) for i in range(16) for j in range(40) if max(i, j) >= 2}:
        raise ArithmeticError("coverage")
    print("Passed", cells, "cells and", node.cache_info().currsize, "nodes including the origin.")

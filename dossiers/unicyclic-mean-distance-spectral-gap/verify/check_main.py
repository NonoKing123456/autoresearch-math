"""Exact certificate for the scalar lemma in PROOF_NOTE.md. Python 3, no dependencies."""
from fractions import Fraction as F
from collections import Counter


def certify(box):
    (x, X), (y, Y), (v, V) = box
    w = x*y*v
    d = 1-w
    # w is a lower bound and d an upper bound. Use the upper endpoints
    # X, Y to bound the nonnegative factor 1 - X_actual*Y_actual below.
    if d < F(1, 32) or (1-X*Y)*w > 4*X*d*d:
        return "outside"
    c = max(F(1, 32), 1-X*Y*V)
    t = (1-X*Y)/d
    u = x*y*(1-V)
    j = max(F(0), 1-V*X*(1+d)+v*c*t*t/(6*X))
    a = c*(c+u)
    b, B = v*(1-V), V*(1-v)
    R = F(82, 25)*x*x-1
    H = F(988, 25)*(1-x*x)
    q = a-H*B*Y*Y/16
    if q <= 0:
        return None
    if R > 0 and 256*R*q >= H*H*B*Y*Y:
        return "without_j"
    ell = 2*a*j-H*B*Y*d*d/4
    m = a*j*j+4*R*(b*c**4 if R >= 0 else B*d**4)
    if m >= 0 and (ell >= 0 or ell*ell <= 4*q*m):
        return "quadratic"
    return None


def main():
    stack = [(0, ((F(0), F(1)),)*3)]
    counts = Counter()
    deepest = 0
    while stack:
        depth, box = stack.pop()
        deepest = max(deepest, depth)
        tag = certify(box)
        if tag:
            counts[tag] += 1
            continue
        if depth >= 25:
            raise ArithmeticError(("uncertified", box))
        counts["split"] += 1
        i = depth % 3
        lo, hi = box[i]
        mid = (lo+hi)/2
        for child in ((lo, mid), (mid, hi)):
            stack.append((depth+1, box[:i]+(child,)+box[i+1:]))
    print("All boxes certified", dict(counts))
    print("Visited", sum(counts.values()), "maximum depth", deepest)


if __name__ == "__main__":
    main()

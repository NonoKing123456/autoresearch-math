"""Compute homogeneous spans directly, retaining an integer echelon basis."""
from math import gcd


def require(cond, *data):
    if not cond:
        print("FAILED", *data)
        raise SystemExit(1)


def insert(pivots, x):
    while x:
        k = min(x)
        if k not in pivots:
            divisor = gcd(*x.values())
            pivots[k] = {i: z // divisor for i, z in x.items()}
            return
        y = pivots[k]
        # Multiply x by a nonzero integer and subtract a multiple of y.
        x = {i: v for i in x.keys() | y.keys()
             if (v := y[k]*x.get(i, 0) - x[k]*y.get(i, 0))}


def left_product(letter, x):
    result = {}
    for (row, col), value in x.items():
        for dest, coeff in letter[row]:
            key = dest, col
            result[key] = result.get(key, 0) + coeff*value
    return {i: v for i, v in result.items() if v}


def run(n):
    if n == 1:
        letters = [[[(0, 1)]]]
    else:
        letters = [[[(i+1, 1)] if i+1 < n else [] for i in range(n)],
                   [[(0, 1)] if i >= n-2 else [] for i in range(n)]]
    basis = [{(i, i): 1 for i in range(n)}]
    N = n*(n-1)
    for k in range(1, N+2):
        pivots = {}
        for letter in letters:
            for x in basis:
                insert(pivots, left_product(letter, x))
        basis = list(pivots.values())
        if k == N:
            require(len(basis) == n*n-1, "penultimate", n, len(basis))
        require((len(basis) == n*n) == (k == N+1), n, k, len(basis))
    return k


if __name__ == "__main__":
    print("first full lengths for n=1..16:", [run(n) for n in range(1, 17)])
    print("codimension one at n(n-1) for every n=2..16")
    print("ALL CHECKS PASSED")

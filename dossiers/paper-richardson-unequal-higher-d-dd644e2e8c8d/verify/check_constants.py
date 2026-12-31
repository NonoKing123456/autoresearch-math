"""Independent spot checks for geometric traffic and interval inequalities."""
from fractions import Fraction as F
from itertools import product
from collections import Counter
from math import comb

def check(condition, detail):
    if not condition:
        print("FAILED", detail)
        raise SystemExit(1)

routes = 0
for d, p in [(3, 3), (3, 5), (4, 3), (5, 3)]:
    vertices = list(product(range(p), repeat=d))
    counts = Counter()
    for x, y in product(vertices, repeat=2):
        routes += 1
        z = list(x)
        counts[x] += 1
        for axis in range(d):
            while z[axis] != y[axis]:
                z[axis] += 1 if z[axis] < y[axis] else -1
                counts[tuple(z)] += 1
        check(tuple(z) == y, (x, y))
    for v in vertices:
        check(F(counts[v], p**(2*d)) <= F(d, p**(d-1)), (d, p, v))
    check((p-1)*p**(d-1)*5 > p**d, ("overlap", d, p))
print("ordered cube paths checked:", routes)

for k in range(1, 2001):
    ratio = 128 + F(k-1, 13)
    delta = 32/ratio
    check((1+delta)**2 <= 2, ("rate cap", ratio))
    check(-1 + delta*(ratio/2-1) >= 3, ("clock lead", ratio))
    check(ratio/2+4 < ratio, ("low-time cost", ratio))
    check((1+delta)**2-1-2*delta == delta**2, ("density", ratio))
print("exact budget ratios checked: 2000")

for n in range(1, 201):
    upper = sum((F(comb(n,k),16**k) for k in range((n+1)//2,n+1)), F(0))
    check(upper <= F(1,2**n), ("selection",n))
print("selection tail checked for N=1..200")
print("ALL CHECKS PASSED")


"""Rational bounds for the induction, plus all nonempty union-closed row systems on subsets of [4]."""
from fractions import Fraction as F
from math import factorial
from collections import Counter

def require(ok, data):
    if not ok:
        print("FAILED", data)
        raise SystemExit(1)

def ratio(C,d):
    return (C/2 + F(5,9) + d)/(1+d/2)

e_low=sum((F(1,factorial(j)) for j in range(5)), F(0))
l2_low=2*sum((F(1,(2*j+1)*3**(2*j+1)) for j in range(2)), F(0))
require(e_low>F(27,10) and l2_low==F(56,81) and 1/(e_low*l2_low)<F(5,9),"max q log(1/q)")
cap=F(5,4)
r2=ratio(F(0),F(1))
r3=ratio(r2,F(1,3))
require(r2==F(28,27) and r3==F(76,63) and r3<cap,(r2,r3))
# Residual cap*(1+d/2)-cap/2-5/9-d is affine on [0,1/7].
slacks=[]
for d in (F(0),F(1,7)):
    gap=cap*(1+d/2)-cap/2-F(5,9)-d
    slacks.append(gap)
    require(gap>=0,(d,gap))
size5=31*(cap+2/l2_low)
require(size5<129,size5)
print("k=2,3 ratios",r2,r3,"tail slacks",*slacks,"height-5 log cap",size5)

def ln_bounds(m):
    # ln m = 2 atanh(z), all terms positive. Bound the tail geometrically.
    z=F(m-1,m+1)
    n=48
    lo=2*sum((z**(2*i+1)/(2*i+1) for i in range(n)),F(0))
    return lo,lo+2*z**(2*n+1)/((2*n+1)*(1-z*z))

logs={i:ln_bounds(i) for i in range(1,16)}
counts=Counter()
for mask in range(1,1<<15):
    rows=[r for r in range(1,16) if (mask>>(r-1))&1]
    if any(not mask & (1<<((a|b)-1)) for a in rows for b in rows):
        continue
    m=len(rows)
    cols={frozenset(r for r in rows if r & (1<<i)) for i in range(4)}
    cols.discard(frozenset())
    maximal=[col for col in cols if not any(col<other for other in cols)]
    traces={frozenset(i for i,col in enumerate(maximal) if a in col) for a in rows}
    require(frozenset() not in traces,rows)
    depth={}
    for t in sorted(traces,key=len):
        depth[t]=1+max((d for u,d in depth.items() if u<t),default=0)
    h=max(depth.values())
    counts[h]+=1
    miss=1-F(max(map(len,cols)),m)
    # Move the RHS to the left and multiply by ln 2.
    coeff=2*miss-1+F(1,2**h-1)
    upper=max(coeff*end for end in logs[m])-miss*(h-1)-cap*logs[2][0]
    require(upper<=0,(rows,h,miss,upper))
print("nonempty systems examined",2**15-1,"closed by trace height",sorted(counts.items()))
print("ALL CHECKS PASSED")

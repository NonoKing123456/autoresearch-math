from fractions import Fraction as F
from math import factorial

def require(value, context):
    if not value:
        print("Failure", context)
        raise SystemExit(1)

e_lo = sum((F(1, factorial(i)) for i in range(5)), F(0))
ln2_lo = 2 * sum((F(1, (2*i+1)*3**(2*i+1)) for i in range(2)), F(0))
require(e_lo > F(27,10) and ln2_lo == F(56,81), 'series')
require(1 / (e_lo * ln2_lo) < F(5,9), 'entropy maximum')
threshold = 31 * (F(5,4) + 2 / ln2_lo)
require(threshold < 129, 'threshold')
print("Height five ceiling bound", threshold)
for d,c,target in [(F(1),F(0),F(28,27)),(F(1,3),F(28,27),F(5,4)),(F(0),F(5,4),F(5,4)),(F(1,7),F(5,4),F(5,4))]:
    margin = target*(2+d) - c - F(10,9) - 2*d
    require(margin >= 0 and target*(2+d) >= c, d)
    print("d", d, "margin", margin)

count = 0
for mask in range(1, 1 << 15):
    family = [x for x in range(1,16) if mask >> (x-1) & 1]
    if any((mask >> ((x|y)-1)) & 1 == 0 for x in family for y in family):
        continue
    count += 1
    columns = {frozenset(x for x in family if x & (1<<i)) for i in range(4)}
    maximal = {c for c in columns if not any(c < b for b in columns)}
    traces = {frozenset(c for c in maximal if x in c) for x in family}
    lengths = {}
    for trace in sorted(traces,key=len):
        lengths[trace] = 1 + max((v for t,v in lengths.items() if t<trace),default=0)
    h = max(lengths.values())
    m = len(family)
    p = F(max(map(len,maximal)),m)
    # Replace log_2(e) by 1 on the enlarged left side, clear log via powers.
    a = 1-2*p+F(1,2**h-1)
    b = F(5,4)+(1-p)*(h-1)
    if a>0:
        ratio = b/a
        require(m**ratio.denominator <= 2**ratio.numerator,(family,h,p))
require(count>0,'empty scan')
print("Closed nonempty families on subsets of four labels",count)
print("ALL CHECKS PASSED")


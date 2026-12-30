"""Fresh exact checks for cubic bridge renewal and the scale budget."""
from fractions import Fraction as Q
from itertools import product
import sys

def require(test, message):
    if not test:
        print('CHECK FAILED', message)
        raise SystemExit(1)

def budget():
    k = Q(1,10**6)
    n = Q(1,2)
    h, d = n + 2*k, n + 4*k
    W, t, P = 6*k, 8*k, 10*k
    # Positive powers below indicate decay after taking ratios.
    decay = {
        'conditioning': 1-k-h,
        'turn size slack': P-t-k,
        'early pair': t-W-k,
        'late pair': W/2-2*k,
        'total length': d-h-k,
        'middle length': h-n-k,
        'shortest scale': Q(1,16)-P,
        'sign concentration': n/2-P,
        'maximum scale': n-Q(1,8),
        'arm count': 1-h,
    }
    for tag, exponent in decay.items():
        require(exponent>0,tag)
    # C.4: log(5/4) >= 1/5, log(15/16) >= -1/15, log(5/3) <= 2/3.
    u = Q(3,4)
    require(1+u+u*u/2>2, 'exponential comparison')
    baseline = (Q(1,5) - Q(1,2)*Q(1,15))/8
    loss = Q(2,3) * 3 * 4 * k / 8
    gain = baseline/(16*3*u) - loss
    target = Q(1,4000)
    require(gain>target,'score bound')
    delta = 2*h + n - 8*P + target - (3*d+2*P)
    require(delta>0,'final mass contradiction')
    print('minimum decay =',min(decay.values()),'score lower bound =',gain,
          'final exponent gap =',delta)

DIRECTIONS = tuple(tuple(s if i==axis else 0 for i in range(3))
                   for axis,s in product(range(3),(-1,1)))
def paths(path, remaining):
    yield path
    if remaining:
        for direction in DIRECTIONS:
            end = tuple(a+b for a,b in zip(path[-1],direction))
            if end not in path:
                yield from paths(path+(end,),remaining-1)

def bridge(y):
    return len(y)>1 and min(y[1:])>y[0] and max(y)==y[-1]

def renewal():
    cap=7
    counts=[0]*(cap+1)
    indec=[0]*(cap+1)
    walks=0
    for path in paths(((0,0,0),),cap):
        walks+=1
        m=len(path)-1
        y=[p[0] for p in path]
        if not bridge(y):
            continue
        counts[m]+=1
        # Check every subset of internal cut positions directly.
        decompositions=[]
        for mask in range(1<<(m-1)):
            cuts=[0]+[i for i in range(1,m) if mask & (1<<(i-1))]+[m]
            if all(bridge(y[i:j+1]) for i,j in zip(cuts,cuts[1:])):
                decompositions.append(mask)
        top=0
        for mask in decompositions:
            top |= mask
        require(top in decompositions and len(decompositions)==1<<top.bit_count(),path)
        if top==0:
            indec[m]+=1
    for m in range(1,cap+1):
        expected=indec[m]+sum((indec[i]*counts[m-i] for i in range(1,m)),Q(0))
        require(counts[m]==expected,m)
    print('walks including empty =',walks,'bridge counts =',counts[1:],'atoms =',indec[1:])

if __name__=='__main__':
    if not sys.argv[1:]:
        budget()
        renewal()
    elif sys.argv[1:]==['budget']:
        budget()
    elif sys.argv[1:]==['renewal']:
        renewal()
    else:
        raise SystemExit('Use budget or renewal')
    print('ALL CHECKS PASSED')

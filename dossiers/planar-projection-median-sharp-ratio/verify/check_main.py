"""Integer certificate for the normalized triangle inequality in PROOF_NOTE.md.
Run with Python 3.9+ (standard library only). All intervals are closed.
"""
from math import isqrt

M = 2**16                 # pi in angular units
S = 2**32                 # one in scalar units
C = 11854470*S//10**7     # lower bound on c
GOAL = (877925*S + 10**7-1)//10**7  # upper bound on delta
TRIPLES = ((0,1,2), (1,2,0), (2,0,1))  # (k,i,j)

def ceildiv(a,b):
    return -((-a)//b)

def cosine_table():
    T = 10**20
    out = [0]*(2*M)
    for k in range(M//2 + 1):
        x = 314159265358979323846*k//M
        square = x*x//T
        value = term = T
        for n in range(1,14):
            term = term*square//(T*(2*n)*(2*n-1))
            value += (-1)**n * term
        z = value*S//T
        out[k] = out[-k] = z
        out[M-k] = out[M+k] = -z
    return out

COS = cosine_table()

def lower_cos(l,h):
    if (l-M)%(2*M) == 0 or (l-M)%(2*M)+h-l >= 2*M:
        return -S
    return max(-S, min(COS[l%(2*M)], COS[h%(2*M)]) - 2)

def cos(l,h):
    return lower_cos(l,h), -lower_cos(l+M,h+M)

def sin(l,h):
    return cos(l-M//2,h-M//2)

def add(a,b):
    return a[0]+b[0], a[1]+b[1]

def sub(a,b):
    return a[0]-b[1], a[1]-b[0]

def half(a):
    return a[0]//2, (a[1]+1)//2

def least_abs(a):
    return max(0,a[0],-a[1])

def most_abs(a):
    return max(-a[0],a[1])

def tangent_length(angle):
    t = half(angle)
    c,d = cos(*t)
    a,b = sin(*t)
    return max(c,0)*S//b, ceildiv(d*S,a) if a>0 else None

def split(box,index):
    l,h = box[index]
    mid = (l+h)//2
    if not l < mid < h:
        raise ArithmeticError(box)
    for part in [(l,mid),(mid,h)]:
        yield box[:index]+(part,)+box[index+1:]

def middle_test(angles,lengths):
    total = 0
    for k,i,j in TRIPLES:
        a,b = lengths[k]
        d,e = lengths[i]
        f,g = lengths[j]
        x = (b+e)*angles[i][1]
        y = (b+g)*angles[j][1]
        z = cos(*angles[k])[1]
        xy = x*y if z>=0 else (a+d)*angles[i][0]*(a+f)*angles[j][0]
        r = 1+isqrt((x*x+y*y+2*z*xy//S)//(M*M))
        total += C*(d+f)//(2*b) - ceildiv(r*S,2*d) - ceildiv(r*S,2*f)
    return total >= GOAL

def middle_certificate():
    stack = [((M//6, M//3+1), (M//6,5*M//12+1))]
    count = passed = 0
    while stack:
        box = a,b = stack.pop()
        count += 1
        if a[0]>b[1] or a[0]+2*b[0]>M:
            continue
        angles = a,b,sub((M,M),add(a,b))
        if middle_test(angles,tuple(map(tangent_length,angles))):
            passed += 1
        else:
            stack.extend(split(box, 0 if a[1]-a[0]>=b[1]-b[0] else 1))
    print("Middle case: visited, certified",count,passed,flush=True)

def b_bounds(t):
    x,y = COS[t], COS[M//2-t]
    return (6366197723*max(0,x-2)//10**10 + 2*t*max(0,y-2)//M,
            ceildiv(6366197724*(x+2),10**10) + ceildiv(2*t*(y+2),M))

def distance_mod_pi(x):
    return min(x%M,(-x)%M)

def pair_bound(vi,vj,edge):
    # m is the direction of the rotated mean angle relative to the edge.
    l,h = sub(add(half(add(vi,vj)),(M//2,M//2)),edge)
    d = sin(*half(sub(vi,vj)))
    r = cos(*half(sub(vi,vj)))
    a = cos(l,h)
    if (d[1]<=0<=a[0]) or (a[1]<=0<=d[0]):
        return C-S
    low = 0 if ceildiv(l,M)*M<=h else min(distance_mod_pi(l),distance_mod_pi(h))
    high = M//2 if ceildiv(l-M//2,M)*M+M//2<=h else max(distance_mod_pi(l),distance_mod_pi(h))
    amin,amax = least_abs(a),most_abs(a)
    blo,bhi = b_bounds(low)
    cross = max(0, least_abs(d)*blo-most_abs(r)*amax,
                least_abs(r)*amin-most_abs(d)*b_bounds(high)[1])
    deficit = max(0, C*C-amax*amax-bhi*bhi)
    return (deficit+cross*cross//(S*S))//(238*S//100+1)

def middle_optimal(v,lengths):
    # Twice the tilt times h_0.
    norm2 = 0
    for fun in (cos,sin):
        components = [fun(*t) for t in v]
        lo = hi = 0
        for k,i,j in TRIPLES:
            l,h = add(components[i],components[j])
            a,b = lengths[k]
            d,e = lengths[0]
            lo += l*e//a if l<0 else l*d//b
            hi += ceildiv(h*e,a) if h>0 else ceildiv(h*d,b)
        norm2 += max(-lo,hi)**2
    return norm2<=4*S*S

def sector(k,i,j,angles,v,ratio,N):
    a,b,c = angles
    start = ((M//2,M//2),sub((3*M//2,)*2,b),add((3*M//2,)*2,a))[k]
    low,high = angles[k]
    result = 0
    bounds = [(low*f//N,ceildiv(high*(f+1),N)) for f in range(N)]
    gaps = [max(0,lower_cos(l-M//2,h-M//2)) for l,h in bounds]
    for f,t in enumerate(bounds):
        u = add(start,t) if k!=1 else sub((3*M//2,)*2,bounds[N-1-f])
        vi = cos(*sub(v[i],u))
        vj = cos(*sub(v[j],u))
        vk = cos(*sub(v[k],u))
        si,sj,sk = add(vj,vk),add(vi,vk),add(vi,vj)
        g,bg = gaps[f],gaps[N-1-f]
        # Distances from i and j to k divided by each h, in units of S^2.
        gi,gj = g*(S+ratio[i][k]),bg*(S+ratio[j][k])
        yi,yj = g*(S+ratio[k][i]),bg*(S+ratio[k][j])
        zi,zj = g*(ratio[i][j]+ratio[k][j]),bg*(ratio[j][i]+ratio[k][i])
        ip,im = max(0,si[0]),max(0,-si[1])
        jp,jm = max(0,sj[0]),max(0,-sj[1])
        kp,km = max(0,sk[0]),max(0,-sk[1])
        left = (2*S-si[1])*yi + km*(gi+gj) + jm*zi + im*zj
        right = (2*S+sj[0])*yj + kp*(gi+gj) + jp*zi + ip*zj
        middle = kp*gi + km*gj + jp*zi + im*zj
        result += min(left,middle,right)
    return result*low//(N*M*S*S)

def certificate():
    stack = [((0,M//3+1),(0,M//2))+((0,2*M),)*3]
    counts = [0]*5
    while stack:
        box = stack.pop()
        (l,h),(r,s),*v = box
        if 3*l>M or l>s or l+2*r>M:
            counts[0] += 1
            continue
        a,b = (l,min(h,s,M-2*r)), (max(l,r),min(s,(M-l+1)//2))
        angles = a,b,sub((M,M),add(a,b))
        lengths = tuple(map(tangent_length,angles))
        ratio = [[0 if d is None else u*S//d for _,d in lengths] for u,_ in lengths]
        edges = (sub((0,0),b),a,(M,M))
        total = 0
        for k,i,j in TRIPLES:
            loss = pair_bound(v[i],v[j],edges[k])
            total += loss*(ratio[i][k]+ratio[j][k])//(2*S)
        if total>=GOAL:
            counts[1] += 1
            continue
        if l>=M//6 and middle_optimal(v,lengths):
            counts[2] += 1
            continue
        widths = [(y-x)*w for (x,y),w in zip(box,(4,3,1,1,1))]
        size = max(widths)
        if size<=M//4:
            N = 12 if size>=M//16 else 24 if size>=M//64 else 64
            for k,i,j in reversed(TRIPLES):
                total += sector(k,i,j,angles,v,ratio,N)
                if total>=GOAL:
                    break
            if total>=GOAL:
                counts[3] += 1
                continue
        counts[4] += 1
        stack.extend(split(box,widths.index(size)))
    print("All cases: empty, pair, middle, integral, split",counts)

if __name__ == "__main__":
    middle_certificate()
    certificate()

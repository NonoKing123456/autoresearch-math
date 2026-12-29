from fractions import Fraction as F
from functools import lru_cache
from itertools import product
from math import comb, factorial

from check_paths import require, total


MODES = ((2,4,0,0),(4,2,1,1),(3,3,0,1))


def add(*polys):
    return tuple(total(p[k] for p in polys if k<len(p)) for k in range(max(map(len,polys))))


def scale(poly,c):
    return tuple(c*v for v in poly)


def multiply(a,b):
    return tuple(total(a[i]*b[k-i] for i in range(len(a)) if 0<=k-i<len(b))
                 for k in range(len(a)+len(b)-1))


def affine_power(c,m,d):
    return tuple(F(comb(d,k))*c**(d-k)*m**k for k in range(d+1))


def evaluate(p,x):
    y = F(0)
    for c in reversed(p):
        y = y*x+c
    return y


def derivative(p,order=1):
    return tuple(p[k]*factorial(k)/factorial(k-order) for k in range(order,len(p))) or (F(0),)


def integrate(p,a,b):
    return total(c*(b**(k+1)-a**(k+1))/(k+1) for k,c in enumerate(p))


@lru_cache(maxsize=None)
def piece(d,k):
    """Polynomial in the global argument on (k,k+1), via box convolution."""
    if k<0 or k>d:
        return (F(0),)
    if d==0:
        return (F(1),)
    upper = (F(0),)+tuple(v/(i+1) for i,v in enumerate(piece(d-1,k)))
    lower_shifted = add(*[scale(affine_power(F(-1),F(1),i+1),v/(i+1))
                          for i,v in enumerate(piece(d-1,k-1))])
    constant = (integrate(piece(d-1,k-1),F(k-1),F(k))
                -evaluate(upper,F(k))+evaluate(lower_shifted,F(k)))
    return add(upper,scale(lower_shifted,-1),(constant,))


def spline(d,t,order=0):
    k = t//1
    return evaluate(derivative(piece(d,k),order),t)


def shifted(index,axis,step):
    i,j = index
    return (i+step,j) if axis==0 else (i,j+step)


def second(coefficient,index,a,b,step):
    x,y = shifted(index,a,step),shifted(index,b,step)
    return coefficient(shifted(x,b,step))-coefficient(x)-coefficient(y)+coefficient(index)


def splines():
    for d in range(1,5):
        for k in range(-1,d+2):
            # Degree d allows d+1 interior samples to certify each whole piece.
            for m in range(1,d+2):
                t = k+F(m,d+2)
                truncated = total(F((-1)**j*comb(d+1,j),factorial(d))*max(F(0),t-j)**d
                                  for j in range(d+2))
                require(spline(d,t)==truncated, f'box convolution piece d={d}, t={t}')
        for t in [F(m,16) for m in range(-32,97)]:
            indices = range(t//1-d-1,t//1+1)
            require(total(spline(d,t-i) for i in indices)==1
                    and total((i+F(d+1,2))*spline(d,t-i) for i in indices)==t,
                    f'partition and moment d={d}, t={t}')
    coeffs = {(i,j):F(2*i*i-3*i*j+j**3+5,7) for i,j in product(range(-2,3),repeat=2)}
    def a(index):
        return coeffs.get(index,F(0))
    grid = [F(k,4) for k in (-9,-5,-2,1,3,5,9,15,19)]
    for x,y in product(grid,repeat=2):
        for dx,dy,j,k in MODES:
            direct = total(c*spline(4,x-u,4-dx)*spline(4,y-v,4-dy) for (u,v),c in coeffs.items())
            differences = total(second(a,(u,v),j,k,-1)*spline(dx,x-u)*spline(dy,y-v)
                                for u,v in product(range(-2,5),repeat=2))
            require(direct==differences,f'Hessian mode {(j,k)}, at {(x,y)}')
    print('PASS box-convolution polynomial pieces, translate moments=516, Hessian entries=243')


def along(d,intercept,slope,t):
    p = piece(d,(intercept+slope*t)//1)
    return add(*[scale(affine_power(intercept,slope,k),v) for k,v in enumerate(p)])


def edge_moment(degrees,linear,alpha):
    """Integrate g along a normalized edge, splitting at every spline knot."""
    cuts = {F(0),alpha,F(1)}
    for d,(q,m) in zip(degrees,linear):
        if m:
            cuts.update(t for knot in range(d+2) if 0<(t:=(knot-q)/m)<1)
    parts = sorted(cuts)
    pieces = []
    for a,b in zip(parts,parts[1:]):
        mid = (a+b)/2
        phi = multiply(*(along(d,q,m,mid) for d,(q,m) in zip(degrees,linear)))
        g = (F(0),1-alpha) if mid<alpha else (alpha,-alpha)
        pieces.append(integrate(multiply(g,phi),a,b))
    return total(pieces)


def chord(values,alpha):
    return (1-alpha)*values[0]+alpha*values[2]-values[1]


def chords():
    for s in map(F,(2,3,6,12)):
        # Normalized b=1. In the parameter v, the physical x is -1/2+2v.
        # Absorb the common 1/sqrt(2) into the moments as a factor 1/8.
        linear = ((-1/(4*s),2/s),(3/(4*s),-2/s))
        edge_contractions = (2,2,-4)  # (b1-b0)^T A_mu (b1-b0)
        hits = [edge_moment((dx,dy),linear,F(1,2))*factor/8
                for (dx,dy,_,_),factor in zip(MODES,edge_contractions)]
        require(hits[0]==1/(47185920*s**6) and hits[1]==F(9,7)*hits[0]
                and total(hits)==0, f'grazing moments s={s}: {hits}')
        shifts = ((1,0),(2,0),(0,1),(0,2),(1,1))
        require(all(edge_moment((dx,dy),tuple((q-i,m) for (q,m),i in zip(linear,shift)),F(1,2))==0
                    for shift in shifts for dx,dy,_,_ in MODES),f'grazing shifted support s={s}')

    # A second edge crosses interior knots, with deliberately unrelated affine fits.
    begin, delta, alpha = (F(-1,3),F(7,2)),(F(17,4),F(-5,3)),F(4,11)
    nodes = (F(0),alpha,F(1))
    coeffs = {(i,j):F((i+2*j)**3-2*i+3,11) for i,j in product(range(-2,3),repeat=2)}
    def a(index):
        return coeffs.get(index,F(0))
    def field(v,idx,degree):
        return spline(degree[0],begin[0]+v*delta[0]-idx[0])*spline(degree[1],begin[1]+v*delta[1]-idx[1])
    original = [total(c*field(v,i,(4,4)) for i,c in coeffs.items()) for v in nodes]
    assembled = original[:]
    moments = {}
    for index in product(range(-2,5),repeat=2):
        for dx,dy,j,k in MODES:
            c = second(a,index,j,k,-1)
            i,l = index
            d = [F(i*i+l,3)+F(i-l,5)*v
                 - (begin[j]+v*delta[j]-index[j])*(begin[k]+v*delta[k]-index[k])/(2 if j==k else 1)
                 for v in nodes]
            correction = [dv*field(v,index,(dx,dy)) for v,dv in zip(nodes,d)]
            assembled = [w+c*dv for w,dv in zip(assembled,correction)]
            integral = edge_moment((dx,dy),tuple((q-n,m) for q,n,m in zip(begin,index,delta)),alpha)
            if c:
                moments[index,j,k] = chord(correction,alpha)+delta[j]*delta[k]*(1+(j!=k))*integral
    def sparse_moment(index,j,k):
        return moments.get((index,j,k),F(0))
    weighted = total(second(a,i,j,k,-1)*value for (i,j,k),value in moments.items())
    # Retain every moment in the stencil of any nonzero input coefficient.
    row = {i:total(second(lambda ix:sparse_moment(ix,j,k),i,j,k,1) for _,_,j,k in MODES)
           for i in product(range(-4,5),repeat=2)}
    reindexed = total(a(i)*v for i,v in row.items())
    require(weighted==reindexed==chord(assembled,alpha) and weighted!=0, 'assembled signed chord')
    require(all(total(v*factor(i) for i,v in row.items())==0
                for factor in (lambda i:1,lambda i:i[0],lambda i:i[1])), 'combined row affine nullspace')
    print('PASS grazing moments at 4 scales with exact cancellation, signed chord and affine-null row across knots')


def affine_buffer():
    def p(x,y):
        return 2+3*x-5*y
    def a(index):
        i,j = index
        inside = all((i+k)**2+(j+l)**2 <= 32**2 for k,l in product((2,3),repeat=2))
        return p(i+F(5,2),j+F(5,2)) if inside else F(i*i+7*j*j+i*j+11)
    points = [(F(0),F(0)),(F(16),F(0)),(F(-16),F(0)),(F(0),F(16)),(F(0),F(-16))]
    points.extend((i*F(48,5),j*F(64,5)) for i,j in product((-1,1),repeat=2))
    for x,y in points:
        indices = list(product(range(x//1-5,x//1+1),range(y//1-5,y//1+1)))
        value = total(a((i,j))*spline(4,x-i)*spline(4,y-j) for i,j in indices)
        require(value==p(x,y),f'affine reproduction {(x,y)}')
        for dx,dy,j,k in MODES:
            for i,l in indices:
                if spline(dx,x-i)*spline(dy,y-l):
                    require(second(a,(i,l),j,k,-1)==0,f'affine coefficient buffer {(x,y)}, {(i,l)}')
    # Geometry constants used in the assembly and the coefficient isolation proof.
    require(2*5**2<8**2 and 2*8**2<16**2 and 2*14**2<32**2,'strict spline buffers')
    require(16+2*11+1<=40,'local combined-score index count')
    print('PASS affine buffer at 9 points, spline support clearances and local combined-score index count')


def score_lower_bounds():
    # For arbitrary affine fits, terms containing either free coefficient have
    # degree at most one in x. Check their polynomial contribution separately.
    for k in range(3):
        phi = piece(2,k)
        quadratic = (F(0),F(0),F(-1,2))
        def cross_term(d):
            return add(multiply(d,derivative(phi,2)),
                       scale(multiply(derivative(d),derivative(phi)),2))
        c = cross_term(quadratic)[2]
        require(c == -5*phi[2] and abs(c)>=F(5,2), f'Gamma leading coefficient at knot {k}')
        for d in ((F(1),),(F(0),F(1))):
            require(all(v==0 for v in cross_term(d)[2:]), f'affine fit changes leading coefficient at {k}')
    x2_residual = (F(-1,12),F(0),F(1))
    a,b = F(-1,2),F(1,2)
    require(integrate(x2_residual,a,b)==0
            and integrate(multiply(x2_residual,(F(0),F(1))),a,b)==0
            and integrate(multiply(x2_residual,x2_residual),a,b)==F(1,180), 'Gamma projection constant')
    # On each side of the chord break, integration by parts reduces the
    # functional to endpoint values. Degree 8 covers every spline restriction.
    for alpha in (F(1,11),F(4,11),F(1,2),F(10,11)):
        for d in range(9):
            p = affine_power(F(0),F(1),d)
            second_derivative = derivative(p,2)
            left = integrate(multiply((F(0),1-alpha),second_derivative),F(0),alpha)
            right = integrate(multiply((alpha,-alpha),second_derivative),alpha,F(1))
            require(left+right==chord([evaluate(p,x) for x in (F(0),alpha,F(1))],alpha),
                    f'chord identity for degree {d}, alpha {alpha}')
    print('PASS Hessian-score leading coefficient -5A and projection constant 1/180, chord basis cases=36')

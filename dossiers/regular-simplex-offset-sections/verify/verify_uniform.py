
"""Certify the continuous multiplicity envelope using dyadic intervals."""
from fractions import Fraction as Q
from math import comb
from exact_intervals import Interval as I, cover, require


def lower_mean(k, d, e, R):
    delta = e*(R-d)
    basic = (2/(k+3+delta.positive_part())).lo
    if delta.hi >= 0:
        return I(basic,basic)
    g, ee = I(-delta.hi,-delta.hi), I(e.lo,e.lo)
    weight = I.point(1)
    mass, moment = weight, I.point(Q(2,k+3))
    for j in range(1,7):
        weight = (weight*(g+(j-1)*ee))*Q(j+1,j*(k+2+j))
        mass += weight
        moment += weight*Q(j+2,k+3+j)
    bound = max(basic,(moment/mass).lo)
    return I(bound,bound)


def eliminated(k, reflected, u, y, h):
    x = u*h
    e, eta = 1-y, y-u
    A = k+y-u
    H = k+y.square()+u*x
    A2 = A.square()
    if reflected:
        if A.lo>0 or (A2-2*H).hi<0 or (10*H-A2).hi<0:
            return True
    elif A.hi<0 or (A2-Q(119,100)**2*H).hi<0 or (4*H-A2).hi<0:
        return True
    Z = (-k*(k-1)*(k-2)+3*k*(1-k)*eta
         +(3*A*(y.square()+u*x)-((3*k+eta)*eta.square()+2*(y*y.square()-u*x.square()))))
    J = 3*(A2-H)
    if (Z-y*J).hi<0 or ((y+Q(2,k+3)*e)*J-Z).hi<0:
        return True
    xy = x+y
    one = 1+x
    q = xy/one
    a = q.square()*Q(1,k)
    b_factor = q/(u*one)
    b = e*b_factor
    C = e.square()/(u*one.square())
    if xy.lo == 0:
        return (((k+1)*a-2)+(u*e/(k*one.square())*xy+
                                ((k+3)*b+(e/one).square()))).hi<0
    R = u/xy
    ratio = x/xy
    M = (R-4).positive_part()
    B = M*a+(k+3+e*(M-2*ratio))*b_factor-Q(k+1,k)*(q+1)/one
    if (B if k==1 else Q(1-k,k)+e*B).hi<0:
        return True
    rho = e*ratio
    if (a+b-(1+a+rho*b)*lower_mean(k,4,e,R)).hi<0:
        return True
    if (Z*(1-e*lower_mean(k,3,e,R))-y*J).hi<0:
        return True
    return (y*(1+a+x*C)*J-Z*(1+y*(a-C))).hi<0


def check_cutoffs():
    k2 = lambda x: (8-10*x)**2/(8+10*x*x)
    witness = lambda x: comb(16,9)*Q(14,5)*x**7/(1+x)**17
    require(1+Q(9,16)+Q(4,20)<2, "small-slope multiplicity cutoff")
    require(1+Q(16,20)+(1+Q(18,20))*Q(19,320)<2, "large-slope multiplicity cutoff")
    require(Q(9,16)/(Q(1,20)+Q(1,400)+Q(1,32))>4, "original slope lower bound")
    require(k2(Q(1,5))>4 and k2(Q(1,2))<Q(119,100)**2 and k2(Q(7,25))>3,
            "witness brackets")
    require(witness(Q(1,5))>Q(1,64) and witness(Q(7,25))>Q(7,128),
            "witness strict density lower bounds")
    require(Q(19,20)**3-Q(19,20)+Q(2,9)-Q(3,800)-Q(1,16000)>Q(1,8),
            "reflected upper cutoff")
    print("Exact witness bounds and compact-range rational cutoffs passed", flush=True)


if __name__ == "__main__":
    check_cutoffs()
    for reflected, first, min_l in [(False,2,2),(True,1,3)]:
        counts = []
        for k in range(first,20):
            bounds = [(k,20*(k+1)) if reflected else (Q(1,32),k+1),
                      (0,1),(0,Q(1,max(min_l,17-k)))]
            counts.append(cover((reflected,k),bounds,
                          lambda u,y,h: eliminated(k,reflected,u,y,h),
                          weights=(1,1,4),visit_limit=600_000))
        print("Reflected" if reflected else "Original", len(counts),
              "rectangles closed, total visits",sum(v for v,d in counts),
              "maximum visits and depth",max(v for v,d in counts),max(d for v,d in counts),
              flush=True)
    print("ALL CHECKS PASSED")


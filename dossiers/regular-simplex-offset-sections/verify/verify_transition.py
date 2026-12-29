
"""Uniform tangent exclusions on both sides of K = 7/6."""
from fractions import Fraction as Q
from exact_intervals import Interval as I, cover, require


def tangent_threshold(k, p):
    return (2-k*k+p*(k-2*p))/(3*(k-p))


def cubic_threshold(k, upper):
    return (k*(3-k*k)-2*upper)/(3*(k*k-1))


def mixed(p, r, s, t):
    if s.lo <= 0 or (p-r).lo <= 0:
        return False
    a, b = r*(t-p), p*(t-r)
    g = p*r*(p-r).square()
    return all(value.lo > 0 for value in (
        s*(a*r.square()+b*p.square())-g*t,
        2*s*(a*r+b*p)-g,
        a+b,
    ))


def transition(p, q, r):
    p, q, r = (I(max(p.lo,q.lo,r.lo),p.hi), I(max(q.lo,r.lo),min(q.hi,p.hi)),
               I(r.lo,min(r.hi,q.hi,p.hi)))
    if any(v.lo > v.hi for v in (p,q,r)):
        return True
    p2, q2, r2 = p.square(), q.square(), r.square()
    if (p2+q2+r2-1).lo > 0:
        return True
    rem = (1-p2).positive_part()
    B = I(0, min(p.hi, (p*p2+rem*rem.sqrt()).hi,
                 (p*p2+q*q2+r*(1-p2-q2).positive_part()).hi))
    B = I(B.hi,B.hi)
    k = Q(7,6)
    lower = max(tangent_threshold(k,q).lo, cubic_threshold(k,B).lo)
    if (Q(6,7)-p).lo > 0:
        lower = max(lower,tangent_threshold(k,p).lo)
    t = I(lower,lower)
    if lower <= 0:
        return False
    if (t-p).lo > 0 or ((t-q).lo > 0 and (4*p-5*q).lo >= 0 and (p-q).lo > 0):
        return True
    if ((q-r).square()*q*r*(t-p)+(p-r).square()*p*r*(t-q)
            +(p-q).square()*p*q*(t-r)).lo > 0:
        return True
    return mixed(p,r,p+q+r-k,t)


def extension(p, r):
    p, r = I(max(p.lo,r.lo),p.hi), I(r.lo,min(r.hi,p.hi))
    if p.lo>p.hi or r.lo>r.hi or (2*p.square()+r.square()-1).lo>0:
        return True
    k = Q(119,100)
    upper = min(p.hi,(2*p*p.square()+r*(1-2*p.square()).positive_part()).hi)
    lower = max(tangent_threshold(k,p).lo,cubic_threshold(k,I(upper,upper)).lo)
    t = I(lower,lower)
    return lower>0 and ((t-p).lo>0 or mixed(p,r,2*p+r-k,t))


if __name__ == "__main__":
    print("Transition tangent exclusion, boxes and depth:",
          cover("through 7/6", [(0,1)]*3, transition))
    print("Extension tangent exclusion, boxes and depth:",
          cover("through 119/100", [(0,Q(71,100)),(0,Q(3,5))], extension))
    print("ALL CHECKS PASSED")


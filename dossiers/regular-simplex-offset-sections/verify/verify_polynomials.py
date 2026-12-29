
"""Exact symbolic derivatives, resultants, Bernstein signs, and branch comparisons."""
from fractions import Fraction as Q
from itertools import product
from math import comb
from sympy import Poly, QQ, cancel, diff, expand, resultant, sqrt, symbols
from exact_intervals import require

x,y,w,z,j,t,s,u,v,k,m,p,r = symbols("x y w z j t s u v k m p r")


def same(lhs,rhs,description):
    require(cancel(lhs-rhs)==0,description)


def to_fraction(c):
    return Q(int(c.p),int(c.q))


def bernstein(expr,variables,degrees):
    polynomial=Poly(expr,*variables,domain=QQ)
    require(polynomial.degree_list()==degrees,("coordinate degrees",polynomial.degree_list(),degrees))
    basis=[range(d+1) for d in degrees]
    contributions={}
    for powers,c in polynomial.terms():
        ratios=[[Q(comb(i,b),comb(d,b)) if i>=b else Q(0)
                 for i in range(d+1)] for d,b in zip(degrees,powers)]
        contributions[powers]=(to_fraction(c),ratios)
    for index in product(*basis):
        result=Q(0)
        for coeff,ratios in contributions.values():
            term=coeff
            for row,i in zip(ratios,index):
                term*=row[i]
                if not term:
                    break
            result+=term
        yield result


def equal_pair():
    h=2+y*y+2*x*x
    a=2+y-2*x
    d=x*y+2*x+y*y+2
    v=x*x+x*y-y+1
    same((2*h*diff(a,y)-a*diff(h,y))/(2*h*diff(a,x)-a*diff(h,x)),-v/d,
         "equal-pair fixed offset derivative")
    f=a*x*x/((x+1)**2*(x+y))*(2/(x+1)+y/(x+y))
    g=(1-x)*y*y-4*x*x*y-x**3*(1-x)
    same(diff(f,y)+v*diff(f,x)/d,
         6*x*(y-1)*(2*x-y-2)*g/((x+1)**4*(x+y)**3*d),"equal-pair derivative")
    curvature=d*diff(g,y)+v*diff(g,x)
    bracket=x**6-11*x**5+9*x**4-2*x**3+176*x**2-105*x+16
    same(resultant(g,curvature,y),x**3*(x-1)*(x+1)**4*bracket,
         "equal-pair resultant")
    require(9-11*Q(3,5)>0 and 4*Q(874,5)*16>105**2,"resultant bracket positivity")
    print("Equal-pair fixed-offset derivative and factored resultant reproduced",flush=True)


def unequal_pair():
    a=2+y-x
    h=2+y*y+x*x-2*w
    g=(y+2)*w*w+(2*x*y+x-y)*w+x*x*y
    d=(w+x+1)**2*(w+x*y+y*y)
    num=a*g
    grad={}
    for variable,motion in [(x,a*x+h),(y,a*y-h)]:
        derivative=(a*diff(num,variable)+motion*diff(num,w))*d \
                   -num*(a*diff(d,variable)+motion*diff(d,w))
        grad[variable]=cancel(derivative/((w+x+1)*a))
        require(Poly(grad[variable],x,y,w,domain=QQ).is_univariate is False,
                ("derivative polynomial",variable))
    combined=((x*(y*y+2)+4*(1-y))*grad[x]+2*(y*y+2)*grad[y]).subs(w,x*x*j/4)
    combined=cancel(combined/x)
    final=combined.subs(x,(9*y+z*(10+y))/20)
    coeffs=list(bernstein(final,(z,y,j),(8,11,4)))
    require(len(coeffs)==540 and sum(c>0 for c in coeffs)==483 and coeffs[-1]>0
            and all(c>=0 for c in coeffs),"unequal-pair Bernstein signs")
    require(Q(11,5)-Q(841,400)>0 and 334**2-4*185*369<0,
            "unequal-pair rectangle coverage bounds")
    print("Unequal-pair Bernstein coefficients: 483 positive, 57 zero, corner positive",flush=True)


def outer_pair():
    big_d=Q(10,9)*s*s-Q(1,2)
    shift=t+s/3
    big_p=shift**3*(2-5*s*s/3)+3*shift*big_d*(2*s*s/3-Q(1,2)-s*t+t*t)
    derivative=expand(big_d*diff(big_p,s)-3*big_p*diff(big_d,s))
    rows=[("0.365","0.385","1.064"),("0.385","0.395","1.070"),
          ("0.395","0.401","1.073"),("0.401","0.404","1.074")]
    for left,right,bottom in rows:
        a,b,c=map(Q,(left,right,bottom))
        require(4*c-3*a>0 and 12-15*a*a>(4*c-3*a)**2,("outer rectangle coverage",left))
        changed=derivative.subs({s:c+(Q(11,10)-c)*u,t:a+(b-a)*v})
        coeffs=list(bernstein(changed,(u,v),(6,3)))
        require(len(coeffs)==28 and min(coeffs)>0,("outer signs",left))
    offset=Q(101,250)
    require(Q("0.365")**2<Q(2,15) and Q(11,10)**2>Q(6,5), "outer chart endpoints")
    require(Q("0.8944")**2<Q(4,5)<Q("0.8945")**2 and
            12-15*offset**2<(4*Q("0.6717")+offset)**2,"outer radical bounds")
    require(-Q("0.1777")/(Q("0.2677")*Q("0.4905"))+1/Q("0.762")<0,
            "outer integral ratio decreases")
    require(offset**2<Q(3,10)<Q("0.5478")**2 and
            108*(Q("0.5478")-offset)**2*(offset+2*Q("0.5478")/3)
            <16*(Q("0.8944")-offset)**3,"outer branches ordered at 101/250")
    print("Outer comparison: 112 positive Bernstein coefficients, all exact endpoint bounds passed",
          flush=True)


def two_negative_profile():
    span=k+z
    gap=z/3
    pair=v/2+k*z+2*z*z/3
    numerator=gap*(3*pair**2+3*pair*span*gap+(span**2-pair)*gap**2)
    denominator=pair+span*gap+gap**2
    derivative=diff(numerator,z)*denominator-3*numerator*diff(denominator,z)
    expected=[v**3/8,k*v*v/2,v*(2*v+3)/6,-4*k*v/3,-(163*v+108)/54,
              -200*k/81,-Q(550,729)]
    actual=expand(derivative-sum((a*z**i for i,a in enumerate(expected)),Q(0)))
    require(Poly(actual,k).rem(Poly(k*k-v-1,k)).is_zero,"dimension-four scalar stationarity")
    same((numerator/denominator**3).subs({k:1,v:0}),
         (999+1404*z+495*z*z)/(12+10*z)**3,"dimension-four facet profile")
    fac={k:(2-3*r)/sqrt(2+3*r*r),z:3*r/sqrt(2+3*r*r)}
    same(expand(derivative.subs(v,k*k-1)).subs(fac,simultaneous=True),
         (1-r)*(1+r)**3*(r*r-8*r+1)/(2+3*r*r)**3,"equal-negative endpoint n=4")
    a,b,c=1+u/2,u/6,u/2+2*u*u/3
    nn=b*(3*c*c+3*c*a*b+(a*a-c)*b*b)
    dd=c+a*b+b*b
    same(8*(2+11*u/5)*nn-9*dd**3,u**3*(3*u+2)*(71*u*u+132*u+60)/1620,
         "dimension-four first witness")
    require(Q(29,12)*Q(15,32)**2+Q(15,32)-1==-Q(1,4096),"witness discriminant")
    test=(264*r)**2*(2-12*r+6*r*r)-(45*(1+r)**4-240*r*(2-3*r))**2
    coeffs=Poly(test,r,domain=QQ)
    require(all(coeffs.nth(i)<0 for i in range(2,9)), "second witness concavity")
    for a,integer in [(Q(21,200),32964640148176953975),(Q(16,125),6163304948476809975)]:
        require(coeffs.eval(a)*a.denominator**8==integer and integer>0,
                ("second witness endpoint",a))
    require(1024*(2*125**2+3*16**2)-799*(2*125-3*16)**2==184036,"witness overlap")
    require(Q(7,6)**2<Q(113569,81323) and Q(15,11)<Q(113569,81323)<Q(5,3),
            "witness overlaps lower branch comparison")
    cubic=m*(m-1)*(m-2)*r**3-9*m*(m-1)*r*r+18*m*r-6
    endpoint=(1-m*r)/(m*p*r*(1+r))+((m-1)*r-2)/(2*p*(1+r)) \
             - (6-6*(m-1)*r+(m-1)*(m-2)*r*r)/(6*p*(1+r))
    same(endpoint,-cubic/(6*m*p*r*(1+r)),"general transition endpoint derivative")
    require(Q(3,8)**3-9*Q(3,4)*Q(3,8)**2+18*Q(3,8)-6<0
            and -9*Q(1,2)**2+18*Q(1,2)-6>0
            and Q(9,4)>2+Q(1,16) and Q(13,8)**2<2*Q(7,6)**2,
            "general transition root brackets")
    require(Q(15,32)+Q(13,2)*Q(35,512)+Q(169,16)*Q(7,1024)<1,
            "general transition strict concavity constant")
    print("Scalar polynomial, endpoint derivatives, concavity bound, and dimension-four witnesses passed",
          flush=True)


def branch_comparison():
    a=sqrt(Q(3,10))
    b=2*a/3
    c=2/sqrt(5)
    first=Q(16,25)*(c-t)**3
    second=3*(a-t)**2*(b+t)/(a+b)**4
    third=3*(b-t)*(a+t)**2/(a+b)**4
    same(second,Q(108,25)*(a-t)**2*(b+t),"B2 normalization")
    same(third-second,6*t*(Q(1,10)-t*t)/(a+b)**4,"B3-B2 crossing")
    gamma=symbols("gamma")
    quotient=(1-u)**2*(u+Q(2,3))/(gamma-u)**3
    same(diff(quotient,u)/quotient*(1-u)*(u+Q(2,3))*(gamma-u),
         2-gamma/3+(Q(4,3)-3*gamma)*u,"outer branch derivative sign")
    same((second/first).subs(t,a*u),Q(27,4)*quotient.subs(gamma,c/a),"outer branch ratio")
    require(Q(8,3)>Q(16,11)**2 and 6<Q(5,2)**2,"outer branch monotonicity and crossing bracket")
    print("Dimension-four branch identities and strict crossing conditions passed",flush=True)


if __name__=="__main__":
    equal_pair()
    unequal_pair()
    outer_pair()
    two_negative_profile()
    branch_comparison()
    print("ALL CHECKS PASSED")


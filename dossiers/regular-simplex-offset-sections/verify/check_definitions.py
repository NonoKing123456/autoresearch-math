"""Check density formulas against independent exact Laplace inversion."""
from collections import Counter
from fractions import Fraction as Q
from itertools import product
from math import comb, factorial, prod

from sympy import cancel, symbols
from dyadic import require


def laplace_inverse(scales):
    """Return (rate, degree, coefficient) for exponential-monomial terms."""
    multiplicity = Counter(1/h for h in scales)
    normalizer = prod((rate**m for rate,m in multiplicity.items()), start=Q(1))
    for rate, m in multiplicity.items():
        series = [normalizer]+[Q(0)]*(m-1)
        for other,n in multiplicity.items():
            if other == rate:
                continue
            delta = other-rate
            factor = [Q((-1)**j*comb(n+j-1,j))/delta**(n+j) for j in range(m)]
            series = [sum((series[i]*factor[j-i] for i in range(j+1)), Q(0))
                      for j in range(m)]
        for j, value in enumerate(series):
            degree = m-j-1
            yield rate,degree,value/factorial(degree)


def density(negatives, positives):
    return sum((a*b*factorial(i+j)/(r+s)**(i+j+1)
                for (r,i,a),(s,j,b) in product(laplace_inverse(negatives),
                                             laplace_inverse(positives))), Q(0))


def profile(k,l,p,d,y):
    m = k+l-2
    base = comb(m,l-1)*p**(l-1)*d**(k-1)/(p+d)**(m+1)
    if y == 0:
        return base
    h,g,count = (d,p,l) if y<0 else (p,d,k)
    w = abs(y)
    z = (p+d)*w/(g*(h+w))
    return base*h/(h+w)*sum((Q(comb(count-1,i),comb(m,i))*z**i
                             for i in range(count)), Q(0))


def check_density():
    scales = [Q(1,5),Q(2,3),Q(1),Q(7,4)]
    checks = 0
    for k,l,p,d in product(range(1,7),range(1,7),scales,scales):
        for y in (-p,-2*p/3,-p/5,Q(0),d/4,3*d/4,d):
            negative,positive = [p]*k,[d]*l
            if y<0:
                negative.append(-y)
            if y>0:
                positive.append(y)
            actual = density(negative,positive)
            expected = profile(k,l,p,d,y)
            require(actual == expected and actual > 0,
                    f"finite sum at {(k,l,p,d,y)}: {actual} != {expected}")
            checks += 1
    print(f"PASS three-level finite sum at {checks} exhaustive rational test points")

    checks = 0
    for m,p,q,d in product(range(3,11),scales,scales,scales):
        expected = (m*d*p**(m-1)/(p+d)**(m+1) if p == q else
                    ((p/(p+d))**m-(q/(q+d))**m)/(p-q))
        actual = density([p,q],[d]*m)
        require(actual == expected, f"scalar divided difference at {(m,p,q,d)}")
        checks += 1
    print(f"PASS scalar profile against Laplace inversion at {checks} rational test points")


def algebra():
    def eq(left, right, name):
        residual = cancel(left-right)
        require(residual == 0, f"{name}: {residual}")

    k,l,y,K,T,p = symbols("k l y K T p")
    n = k+l
    M = n+1
    a,d = (K+y+l*T)/n,(-K-y+k*T)/n
    eq(-k*a+y+l*d,-K,"three-level sum")
    eq(k*a*a+y*y+l*d*d-1,
       (k*l*T*T-n*(1-y*y)+(K+y)**2)/n,"three-level norm")
    u = symbols("u")
    eq(n*(1-y*y)-(K+y)**2,
       ((M-K*K)*n-(K+M*y)**2)/M,"three-level interval normalization")
    eq((n-u*u)*l/(M*k)-u*u,n*(l-(k+1)*u*u)/(M*k),"lower ordering endpoint")
    eq((n-u*u)*k/(M*l)-u*u,n*(k-(l+1)*u*u)/(M*l),"upper ordering endpoint")

    m,r = symbols("m r")
    L = (1-m*r)/(m*p*r*(1+r)) + ((m-1)*r-2)/(2*p*(1+r))
    L -= (6-6*(m-1)*r+(m-1)*(m-2)*r*r)/(6*p*(1+r))
    cub = m*(m-1)*(m-2)*r**3-9*m*(m-1)*r*r+18*m*r-6
    eq(6*m*p*r*(1+r)*L,-cub,"transition endpoint cubic")

    x,z = symbols("x z")
    A,H = k+y-l*x,k+y*y+l*x*x
    D = k*(1+x)+x*y+y*y
    V = k*(1-y)+l*x*(x+y)
    eq(H+A*x,D,"fixed-offset x derivative")
    eq(H-A*y,V,"fixed-offset y derivative")
    eq(x*V+y*D,(x+y)*H,"fixed-offset norm derivative")

    F,c,B = symbols("F c B")
    delta = 2*(K*F-c*B)+K*c
    eq((2-K*K)*c-2*F+K*delta,2*((K*K-1)*F+(1-K*B)*c),
       "tilt and homogeneity")
    numer = A*(3*H-A*A)-2*(k+y**3-l*x**3)
    eta = y-l*x
    expanded = (-k*(k-1)*(k-2)+3*k*(1-k)*eta+3*A*(y*y+l*x*x)
                -(3*k+eta)*eta*eta-2*(y**3-l*x**3))
    eq(numer,expanded,"uniform cancellation of the stationary numerator")
    q,e = (x+y)/(1+x),1-y
    aa, b, rho = q*q/k,e*q/(l*x*(1+x)),e*x/(x+y)
    L4 = symbols("L4")
    factor = L4*aa+(k+3+e*(L4-2*x/(x+y)))*q/(l*x*(1+x))
    factor -= (k+1)*(q+1)/(k*(1+x))
    eq((k+e*L4+1)*aa+(k+e*L4+3-2*rho)*b-2,
       (1-k)/k+e*factor,"factored uniform curvature inequality")
    C = e*e/(l*x*(1+x)**2)
    eq(y*(1-z/y+(1-z)*aa+(1+z/x)*e*e/(l*(1+x)**2)),
       y*(1+aa+x*C)-z*(1+y*(aa-C)),"uniform stationary curvature test")
    w = symbols("w")
    transformed = y/(1-e*w)
    eq(1-transformed,e*(1-w)/(1-e*w),"weighted mean outer negative factor")
    eq(transformed-y,y*e*w/(1-e*w),"weighted mean singleton factor")
    eq(x+transformed,(x+y)*(1-rho*w)/(1-e*w),"weighted mean positive factor")
    eq(1-transformed/y+(1-transformed)*aa+(1+transformed/x)*e*e/(l*(1+x)**2),
       e*(-w+aa*(1-w)+b*(1-rho*w))/(1-e*w),"weighted curvature integrand")

    R,tau,S,ell = symbols("R tau S ell")
    a,b,g = R*(tau-p),p*(tau-R),p*R*(p-R)**2
    v = (ell+R)/(p-R)
    tangent = (tau/p-1)*v*v+(tau/R-1)*(1+v)**2-(ell+tau)/S
    eq(S*g*tangent, S*(a*R*R+b*p*p)-g*tau
       +(2*S*(a*R+b*p)-g)*ell+S*(a+b)*ell*ell,"mixed-tangent certificate coefficients")

    best = Q(1,100000)
    require(1-3*best-(1+403*best)*Q(99,100)>0,"facet tangent bound for p <= 99/100")
    require(1-Q(99,100)**2<Q(3,20)**2
            and (2-Q(101,100)**2)/(3*Q(101,100))>Q(3,10),"facet tangent bound for p > 99/100")
    s_min,s_max,d,w_min,w_max = Q(103,100),Q(1031,1000),Q(1,100),Q(306,10000),Q(316305,10**7)
    require(2-s_max*s_max-6*d*d>0 and w_max+s_max*d+d*d<Q(421,10000),"facet witness feasibility")
    require(2*d*(3*w_min*w_min+3*w_min*s_min*d)>Q(421,10000)**3,"facet witness density")
    m4_limit = 1-Q(3,4)**3
    require(m4_limit == Q(37,64) and Q(2,6)*m4_limit==Q(37,192),"dimension-four facet limit")
    print("PASS symbolic constraint, tilt, curvature, and transition identities and rational facet bounds")


if __name__ == "__main__":
    check_density()
    algebra()
    print("ALL CHECKS PASSED")

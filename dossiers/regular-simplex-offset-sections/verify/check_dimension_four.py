"""Verify the four-dimensional identities by independent symbolic expansion."""
from collections import Counter
from fractions import Fraction as Q
from itertools import product
from math import comb

from sympy import Matrix, Poly, Rational, cancel, expand, sqrt, symbols
from dyadic import require

x, y, w = symbols("x y w")


def identity(left, right, name):
    difference = cancel(left-right)
    require(difference == 0, f"{name}: difference {difference}")


def equal_pair():
    L, H = 2+y-2*x, 2+y*y+2*x*x
    D, N = x*y+2*x+y*y+2, x*x+x*y-y+1
    G = L*x*x/((x+1)**2*(x+y))*(2/(x+1)+y/(x+y))
    P = (1-x)*y*y-4*x*x*y-x**3*(1-x)
    identity(G.diff(y)+N/D*G.diff(x),
             6*x*(y-1)*(2*x-y-2)*P/((1+x)**4*(x+y)**3*D),
             "equal-pair derivative")
    hp = expand(D*P.diff(y)+N*P.diff(x))
    a, b = Poly(P,y).all_coeffs(), Poly(hp,y).all_coeffs()
    rows = []
    for coeff, repeats in ((a, len(b)-1), (b, len(a)-1)):
        for j in range(repeats):
            rows.append([0]*j+coeff+[0]*(repeats-1-j))
    determinant = Matrix(rows).det(method="domain-ge")
    identity(determinant, x**3*(x-1)*(x+1)**4
             *(x**6-11*x**5+9*x**4-2*x**3+176*x*x-105*x+16), "equal-pair resultant")
    require(9-11*Q(3,5)>0 and 4*Q(874,5)*16>105**2, "resultant bracket bound")
    print("PASS equal-pair derivative, Sylvester determinant, and resultant sign")


def unequal_pair():
    L, H = 2+y-x, 2+y*y+x*x-2*w
    U = (y+2)*w*w+(2*x*y+x-y)*w+x*x*y
    V = (w+x+1)**2*(w+x*y+y*y)
    E = []
    for coord, tangent in ((x, L*x+H), (y, L*y-H)):
        numerator = ((L*(L*U).diff(coord)+tangent*(L*U).diff(w))*V
                     -(L*U)*(L*V.diff(coord)+tangent*V.diff(w)))
        quotient, remainder = Poly(numerator,x,y,w).div(Poly((w+x+1)*L,x,y,w))
        require(remainder.is_zero, f"exact derivative division in {coord}")
        E.append(quotient.as_expr())
    Z,Y,J = symbols("Z Y J")
    expression = ((x*(y*y+2)+4*(1-y))*E[0]+2*(y*y+2)*E[1]).subs(w,x*x*J/4)
    expression, remainder = Poly(expression,x,y,J).div(Poly(x,x,y,J))
    require(remainder.is_zero, "exact division by x after w substitution")
    C = Poly(expression.as_expr().subs(x,(9*y+Z*(10+y))/20).subs(y,Y),Z,Y,J)
    degrees = C.degree_list()
    require(degrees == (8,11,4), f"coordinate degrees {degrees}")
    terms = [(indices,Q(c)) for indices,c in C.terms()]
    coeffs = {}
    for i in product(*(range(d+1) for d in degrees)):
        coeffs[i] = sum((c*Q(comb(i[0],a),comb(degrees[0],a))
                         *Q(comb(i[1],b),comb(degrees[1],b))
                         *Q(comb(i[2],j),comb(degrees[2],j))
                         for (a,b,j),c in terms if a<=i[0] and b<=i[1] and j<=i[2]), Q(0))
    counts = Counter((c>0)-(c<0) for c in coeffs.values())
    require(counts == {1:483,0:57} and coeffs[degrees]>0, f"Bernstein signs {counts}")
    require(C.eval({Z:1,Y:1,J:1}) == coeffs[degrees], "Bernstein corner")
    print("PASS unequal-pair degrees (8, 11, 4), Bernstein signs 483 positive and 57 zero")
    print(f"PASS unequal-pair Bernstein corner {coeffs[degrees]}")


def one_positive():
    m = symbols("m", integer=True, positive=True)
    D, N = m*x+m+x*y+y*y, m-m*y+x*x+x*y
    B = 3*x*x-(m-2)*x+(x-m)*y
    deriv = ((1-N/D)/(m+y-x) + m*N/(D*x) - m*N/(D*(1+x))
             -(1+N/D)/(x+y))
    identity(deriv, m*(y-1)*B/(x*(1+x)*(x+y)*D), "one-positive derivative")
    bracket = (7*m+2)*x*x-(5*m*m-2*m)*x+m**3-m*m
    identity((D*B.diff(y)+N*B.diff(x)).subs(y,x*(3*x-m+2)/(m-x)),
             2*(x+1)*bracket/(x-m), "one-positive stationary curvature")
    identity((5*m*m-2*m)**2-4*(7*m+2)*(m**3-m*m), -3*m*m*(m*m-4),
             "one-positive discriminant")
    print("PASS one-positive derivative and curvature identities for symbolic multiplicity")


def branch_and_witnesses():
    K,z,v,r,u = symbols("K z v r u")

    def numerator(s,d,w):
        return d*(3*w*w+3*w*s*d+(s*s-w)*d*d)

    s,d,W = K+z,z/3,(K*K-1)/2+K*z+2*z*z/3
    J = W+s*d+d*d
    N = numerator(s,d,W)
    E = expand(N.diff(z)*J-3*N*J.diff(z))
    cs = [v**3/8,K*v*v/2,v*(2*v+3)/6,-4*K*v/3,-(163*v+108)/54,
          -200*K/81,-Rational(550,729)]
    identity(Poly(E-sum((coefficient*z**j for j,coefficient in enumerate(cs)),Q(0)),K)
             .rem(Poly(K*K-v-1,K)).as_expr(),0,"dimension four branch coefficients")
    p = (2+3*r*r)**(-Rational(1,2))
    identity(E.subs({K:p*(2-3*r),z:3*p*r}, simultaneous=True),
             (1-r)*(1+r)**3*(r*r-8*r+1)/(2+3*r*r)**3,"endpoint derivative factor")
    identity((N/J**3).subs(K,1),(999+1404*z+495*z*z)/(12+10*z)**3,"facet profile")
    identity(37*(12+10*z)**3-64*(999+1404*z+495*z*z),
             69984*z+101520*z*z+37000*z**3,"facet strict inequality coefficients")
    hs,hd,hw = 1+u/2,u/6,u/2+2*u*u/3
    hJ = hw+hs*hd+hd*hd
    identity(8*(2+11*u/5)*numerator(hs,hd,hw)-9*hJ**3,
             u**3*(3*u+2)*(71*u*u+132*u+60)/1620,"small-offset witness")
    squared = Poly((264*r)**2*(2-12*r+6*r*r)-(45*(1+r)**4-240*r*(2-3*r))**2,r)
    require(all(squared.nth(j)<0 for j in range(2,9)), "squared witness concavity")
    for exact_r, value in ((Q(21,200),32964640148176953975),(Q(16,125),6163304948476809975)):
        require(exact_r.denominator**8*squared.eval(exact_r) == value and value>0,
                f"witness endpoint at r={exact_r}")
    require(Q(29,12)*Q(15,32)**2+Q(15,32)-1 == -Q(1,4096), "small witness feasibility")
    require(1024*(2*125**2+3*16**2)-799*(2*125-3*16)**2 == 184036, "witness overlap")
    require((4-Q(16,125))**2<15<(4-Q(21,200))**2, "witness brackets transition")
    print("PASS dimension-four scalar derivative, facet limit, and both witness comparisons")

    a = sqrt(Rational(3,10))
    b, c = 2*a/3, 2/sqrt(5)
    t = symbols("t")
    first = (c-t)**3/(5*c/4)**4
    second, third = 3*(a-t)**2*(t+b)/(a+b)**4, 3*(b-t)*(t+a)**2/(a+b)**4
    identity(third-second,6*t*(Rational(1,10)-t*t)/(a+b)**4,"branch 3 minus branch 2")
    gamma = c/a
    ratio = Rational(27,4)*(1-u)**2*(u+Rational(2,3))/(gamma-u)**3
    identity((second/first).subs(t,a*u),ratio,"branch ratio")
    identity(ratio.diff(u)/ratio*(1-u)*(u+Rational(2,3))*(gamma-u),
             2-gamma/3+(Rational(4,3)-3*gamma)*u,"branch log derivative")
    require(Q(8,3)>Q(16,11)**2 and 6<Q(5,2)**2
            and Q(15,11)<Q(113569,81323)<Q(5,3), "branch root and endpoint bounds")
    print("PASS exact two-level crossing identities and sign bounds")


if __name__ == "__main__":
    one_positive()
    equal_pair()
    unequal_pair()
    branch_and_witnesses()
    print("ALL CHECKS PASSED")

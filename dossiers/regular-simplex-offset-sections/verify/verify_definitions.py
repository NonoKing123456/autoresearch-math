
"""Cross-check gamma profiles against bilateral Laplace residues in exact arithmetic."""
from collections import Counter
from fractions import Fraction as Q
from itertools import product
from math import comb, factorial
from sympy import cancel, diff, symbols
from exact_intervals import require


def laplace_density(values):
    # For positive-side density, sum residues at negative poles of
    # the bilateral Laplace transform prod(1+s*b)^(-multiplicity).
    groups = Counter(Q(value) for value in values if value)
    result = Q(0)
    for a,m in groups.items():
        if a<=0:
            continue
        series=[a**(-m)]+[Q(0)]*(m-1)
        for b,r in groups.items():
            if a==b:
                continue
            const=1-b/a
            coefficients=[const**(-r)*comb(r+j-1,j)*(-b/const)**j for j in range(m)]
            series=[sum((series[j]*coefficients[i-j] for j in range(i+1)),Q(0))
                    for i in range(m)]
        result+=series[-1]
    return result


def gamma_formula(k,l,p,d,y):
    degree=k+l-2
    base=comb(degree,l-1)*p**(l-1)*d**(k-1)/(p+d)**(degree+1)
    if y==0:
        return base
    h,g,count=(d,p,l) if y<0 else (p,d,k)
    a=abs(y)
    powers=sum((Q(comb(count-1,i),comb(degree,i))*((p+d)*a/(g*(h+a)))**i
                for i in range(count)),Q(0))
    return base*h/(h+a)*powers


def check_profiles():
    total=0
    for k,l in product(range(1,7),repeat=2):
        if k+l<4:
            continue
        for p,d in product([Q(1,3),Q(2),Q(7,4)],repeat=2):
            for y in (-p,-p/2,Q(0),d/3,d):
                values=[-p]*k+[y]+[d]*l
                target=gamma_formula(k,l,p,d,y)
                require(laplace_density(values)==target and laplace_density([-a for a in values])==target,
                        ("gamma profile versus residues",k,l,p,d,y))
                total+=1
    print(f"Gamma density matched independent Laplace residues in {total} rational profiles and their reflections")


def symbolic_checks():
    x,y,k,l,u,h,e,w,p,q,r,tau,Eta,c,mu,K,F,B = symbols(
        "x y k l u h e w p q r tau Eta c mu K F B")
    same=lambda a,b,claim: require(cancel(a-b)==0,claim)
    A=k+y-u
    H=k+y*y+u*x
    Z=A*(3*H-A*A)-2*(k+y**3-u*x*x)
    eta=y-u
    Z_factored=-k*(k-1)*(k-2)+3*k*(1-k)*eta+3*A*(y*y+u*x) \
               -((3*k+eta)*eta*eta+2*(y**3-u*x*x))
    same(Z,Z_factored,"uniform factored tilt numerator")
    d0=1+x
    rho=(1-y)*x/(x+y)
    b0=(1-y)*(x+y)/(u*d0*d0)
    a=(x+y)**2/(k*d0*d0)
    z=y/(1-(1-y)*w)
    hessian=1-z/y+(1-z)*a+(1+z/x)*(1-y)**2*x/(u*d0*d0)
    same(hessian,(1-y)*(-w+a*(1-w)+b0*(1-rho*w))/(1-(1-y)*w),
         "uniform changed-variable tangent")
    cc=(1-y)**2/(u*d0*d0)
    same(hessian*y,y*(1+a+x*cc)-z*(1+y*(a-cc)),"uniform cross-multiplied tangent")
    bb=(k+3+(1-y)*(Eta-2*x/(x+y)))*(x+y)/(u*d0*d0)+Eta*a \
        -(k+1)*(1+(x+y)/d0)/(k*d0)
    same((k+(1-y)*Eta+1)*a+(k+(1-y)*Eta+3-2*rho)*b0-2,
         (1-k)/k+(1-y)*bb,"uniform factored curvature bound")
    same((1-y)*u/(x+y)*b0,((1-y)/d0)**2,"uniform division-free cancellation")

    tangent_z=(x+y)/(k*(1+x))
    tangent_x=(1-y)/(l*(1+x))
    same(1-k*tangent_z-l*tangent_x,0,"three-level tangent sum")
    same(-y+k*tangent_z-l*x*tangent_x,0,"three-level tangent dot product")
    tangent_weight=(q-r)**2/p+(p-r)**2/q+(p-q)**2/r
    same(tangent_weight-((q-r)**2+(p-r)**2+(p-q)**2)/q,
         (q-r)*(p-q)*(p*(p-q)-r*(q-r))/(p*q*r),"third-negative reciprocal comparison")
    S,L=symbols("S L")
    mixed=(tau/p-1)*((L+r)/(p-r))**2+(tau/r-1)*((L+p)/(p-r))**2-(L+tau)/S
    a0,b1,g=r*(tau-p),p*(tau-r),p*r*(p-r)**2
    same(mixed*S*g,S*(a0*r*r+b1*p*p)-g*tau+(2*S*(a0*r+b1*p)-g)*L+
         S*(a0+b1)*L*L,"mixed tangent polynomial")
    same(k+l-(k*p-l*q)**2-k*l*(p+q)**2,(k+l)*(1-k*p*p-l*q*q),
         "one-zero level-constant tangent norm identity")
    tilt=mu+c*B-K*F
    homogeneous=2*F-(2-K*K)*c-K*Eta
    definition=2*mu+K*c-Eta
    same(2*tilt+K*homogeneous-definition,(1-K*K)*Eta-(K*(3-K*K)-2*B)*c,
         "tilt multiplier elimination")

    n=m=symbols("m")
    A=m+y-x
    D=m*(1+x)+x*y+y*y
    V=m*(1-y)+x*(x+y)
    log_gradient=lambda var: diff(A,var)/A+m*diff(x,var)/x-m*diff(1+x,var)/(1+x) \
                             -diff(x+y,var)/(x+y)
    P=3*x*x-(m-2)*x+(x-m)*y
    same(log_gradient(y)+V/D*log_gradient(x),m*(y-1)*P/(x*(1+x)*(x+y)*D),
         "one-positive stationarity")
    quad=(7*m+2)*x*x-(5*m*m-2*m)*x+m**3-m*m
    same((D*diff(P,y)+V*diff(P,x)).subs(y,x*(3*x-m+2)/(m-x)),2*(x+1)*quad/(x-m),
         "one-positive curvature")
    same((5*m*m-2*m)**2-4*(7*m+2)*(m**3-m*m),-3*m*m*(m*m-4),
         "one-positive negative discriminant")
    print("Exact tilt, uniform mean substitutions, tangent, and one-positive curvature identities passed")



def check_dim_four_density():
    a,b,offset,s,y = symbols("a b offset s y")
    def same(left,right,claim):
        require(cancel(left-right)==0,claim)

    total, moment = a+b,a*b
    frac=lambda v: v**3/((v+1)**2*(v+y))
    direct=(frac(a)-frac(b))/(a-b)
    numerator=(y+2)*moment**2+(2*total*y+total-y)*moment+total**2*y
    denominator=(moment+total+1)**2*(moment+total*y+y*y)
    same(direct,numerator/denominator,"unequal-positive divided difference")

    shift=offset+total/3
    D=(a+total/3)*(b+total/3)
    A=(a-offset)/(a+total/3)
    B=(b-offset)/(b+total/3)
    same((A**3-B**3)/(a-b)*D**3,
         shift**3*(total**2-4*moment)+3*shift*D*(moment-total*offset+offset**2),
         "outer-four divided difference")
    m=symbols("m")
    symbolic_d=m+4*s*s/9
    same(D,symbolic_d.subs({s:total,m:moment}),"outer-four denominator")
    same(symbolic_d.subs(m,2*s*s/3-Q(1,2)),10*s*s/9-Q(1,2),
         "outer-four denominator on the norm constraint")
    print("Dimension-four unequal-pair and outer density expressions derived directly from divided differences")


def rational_bounds():
    require(18**2*2<26**2 and 49*20>29**2 and Q(8,3)**2>2,"outer offset threshold")
    require(Q(900,89)>10 and Q(3481,341)>10 and Q(12675,1261)>10,
            "middle multiplicity slope bounds")
    require(1+Q(18,100)+Q(68,100)*(1+Q(20,100))<2 and
            1+Q(47,100)+Q(12,100)*(1+Q(49,100))<2,"large multiplicity bounds")
    require(Q(249,76)<Q(10,3) and Q(50,51)<1 and Q(4900,2409)>2 and
            Q(11881,12360)<1,"secondary multiplicity bounds")
    t=Q(3,20)
    for k,(lo,hi,upper) in enumerate([(894,895,265),(1095,1096,353),
                                       (1095,1096,453),(894,895,730)],1):
        lo,hi,upper=Q(lo,1000),Q(hi,1000),Q(upper,1000)
        require(lo*lo<Q(k*(5-k),5)<hi*hi,"two-level radical bracket")
        bound=hi*comb(3,k-1)*(Q(k,5)+t*hi)**(k-1)*(1-Q(k,5)-t*lo)**(4-k)
        require(bound<upper,"two-level comparison upper")
        if k==4:
            require(lo*(Q(k,5)+t*lo)**3>Q(728,1000),"two-level comparison lower")
    require(Q(80,133)>Q(77,100)**2,"through-facet witness")
    eps=Q(1,100000)
    require(1-3*eps-(1+403*eps)*Q(99,100)>0 and 1-Q(99,100)**2<Q(3,20)**2
            and (2-Q(101,100)**2)/(3*Q(101,100))>Q(3,10),"superfacet tangent bounds")
    require(Q("0.0000750924")>Q("0.0421")**3,"superfacet five-coordinate witness")
    require(1-Q(3,4)**3==Q(37,64) and Q(37,64)/3==Q(37,192),"dimension-four facet limit")
    print("Exact upper-offset, multiplicity, superfacet, and through-facet rational comparisons passed")


if __name__=="__main__":
    check_profiles()
    symbolic_checks()
    check_dim_four_density()
    rational_bounds()
    print("ALL CHECKS PASSED")



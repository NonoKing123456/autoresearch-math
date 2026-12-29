
"""Derive stationary polynomials from gamma convolution and certify curvature."""
from fractions import Fraction as Q
from math import comb
from sympy import Poly, QQ, symbols
from exact_intervals import Interval as I, cover, require

x,y = symbols("x y")


def poly(value):
    return Poly(value,x,y,domain=QQ)


px,py = poly(x),poly(y)


def polynomials(k,l):
    d = k*(1+px)+px*py+py**2
    v = k*(1-py)+l*px*(px+py)
    h = k+py**2+l*px**2
    a = k+py-l*px
    rate = lambda f: v*f.diff(x)+l*d*f.diff(y)
    require(2*h*a.diff(x)-a*h.diff(x)==-2*l*d, ("offset x derivative",k,l))
    require(2*h*a.diff(y)-a*h.diff(y)==2*v, ("offset y derivative",k,l))
    require(rate(h)==2*l*(px+py)*h, ("norm derivative",k,l))
    # Integrating the monomials of the convolution gives the binomial ratios here.
    b = poly(0)
    for i in range(l):
        b += Q(comb(l-1,i),comb(k+l-2,i))*((1+px)*py)**i*(px+py)**(l-1-i)
    # Apply the product rule to sqrt(H) times x**k B/[(1+x)**(k+l-1)(x+y)**l].
    f = (1+px)*(px+py)
    u = (f*(px*rate(b)+k*v*b+l*px*(px+py)*b)
         -px*b*((k+l-1)*v*(px+py)+l*(v+l*d)*(1+px)))
    p, rem = u.div(py-1)
    require(rem.is_zero and not p.is_zero, ("stationary factor",k,l))
    p = p.clear_denoms(convert=True)[1].primitive()[1]
    w = rate(p)
    if k==1:
        w,rem = (w-2*l*l*(1+px)*p).div(1-py)
        require(rem.is_zero, ("curvature factor",k,l))
    return p,w


def transform(p, chart):
    terms = p.as_dict()
    if chart=="reciprocal":
        dx=max(i for i,j in terms)
        return Poly.from_dict({(dx-i,j):c for (i,j),c in terms.items()},(x,y),domain=QQ)
    if chart in ("x-major","y-major"):
        degree=min(i+j for i,j in terms)
        return Poly.from_dict({(i+j-degree,j if chart=="x-major" else i):c
                               for (i,j),c in terms.items()},(x,y),domain=QQ)
    return p


def evaluator(p):
    # All chart coordinates are nonnegative. Specialize Horner multiplication
    # to that domain and keep endpoints as integers throughout evaluation.
    dx = int(p.degree(x))
    terms = p.as_dict()
    rows = []
    for i in range(dx,-1,-1):
        top = max((j for a,j in terms if a==i),default=-1)
        row = []
        for j in range(top,-1,-1):
            c = terms.get((i,j),0)
            enclosure = I.point(Q(c))
            row.append((enclosure.lo,enclosure.hi))
        rows.append(tuple(row))

    def evaluate(u,v):
        ul,uh,vl,vh = u.lo,u.hi,v.lo,v.hi
        outer_lo=outer_hi=0
        for row in rows:
            outer_lo = (outer_lo*(uh if outer_lo<0 else ul)) >> 48
            outer_hi = -((-outer_hi*(uh if outer_hi>0 else ul)) >> 48)
            if row:
                lo,hi = row[0]
                for coeff_lo,coeff_hi in row[1:]:
                    lo = ((lo*(vh if lo<0 else vl)) >> 48) + coeff_lo
                    hi = -((-hi*(vh if hi>0 else vl)) >> 48) + coeff_hi
                outer_lo += lo
                outer_hi += hi
        return I(outer_lo,outer_hi)
    return evaluate


def certify(n,k,l,chart,bounds,reflected,p,w):
    pp,ww=transform(p,chart),transform(w,chart)
    jstar=None
    if chart=="x-major" and k==2:
        j=py*ww-l*l*pp
        face={(a,b):c for (a,b),c in j.as_dict().items() if a==0}
        require(set(face)=={(0,l)} and face[(0,l)]<0,("boundary face",n,k,face))
        jj,rem=(j-face[(0,l)]*py**l).div(px)
        require(rem.is_zero,("boundary quotient",n,k))
        jstar=evaluator(jj)
    ep,ew=evaluator(pp),evaluator(ww)
    alpha=2 if reflected else Q(119,100)**2

    def closed(u,v):
        if chart=="reciprocal":
            a,h=u*(k+v)-l,u.square()*(k+v.square())+l
        else:
            xx,yy={"x-major":(u,u*v),"y-major":(u*v,u)}.get(chart,(u,v))
            a,h=k+yy-l*xx,k+yy.square()+l*xx.square()
        if (a.lo>0 if reflected else a.hi<0):
            return True
        a2=a.square()
        if (a2-alpha*h).hi<0 or (n!=4 and (a2-(n-2)*h).lo>0):
            return True
        pval=ep(u,v)
        return pval.lo>0 or pval.hi<0 or ew(u,v).hi<0 or (
            jstar is not None and jstar(u,v).hi<0)
    return cover((n,k,l,chart,reflected),[bounds,(0,1)],closed,
                 depth_limit=60,visit_limit=1_000_000)


def middle(n):
    results=[]
    for k in range(1,n-1):
        l=n-k
        p,w=polynomials(k,l)
        if k>=2:
            for chart in ("x-major","y-major"):
                results.append(certify(n,k,l,chart,(0,1),False,p,w))
            if k+1>l:
                results.append(certify(n,k,l,"direct",(1,Q(k+1,l)),False,p,w))
        if l>=3:
            if k<l:
                results.append(certify(n,k,l,"direct",(Q(k,l),1),True,p,w))
            results.append(certify(n,k,l,"reciprocal",(0,min(1,Q(l,k))),True,p,w))
    require(len(results)==4*n-11,("rectangle count",n,len(results)))
    return results


def five():
    named = {
        (1,4): 2*x**7*(y+1)-3*x**6*y**2+4*x**6*y-3*x**6-18*x**5*(y**2+y)
               -45*x**4*y**2+24*x**2*y**3+4*x*(y**4+y**3)-y**4,
        (2,3): x**6-3*x**5*y-6*x**5-18*x**4*y+3*x**4+15*x**3*y
               +30*x**2*y**2+6*x*y**3-4*y**3,
        (3,2): 3*x**4-6*x**3-16*x**2*y+x**2-4*x*y**2+4*x*y+6*y**2,
    }
    results=[]
    for (k,l),name in named.items():
        p,w=polynomials(k,l)
        expected=poly(name)
        require(p.to_field()==(expected if (k,l)!=(3,2) else -expected),
                ("dimension five stationary polynomial",k,l,p))
        if k>=2:
            cutoff=Q(1,400) if k==2 else Q(1,16)
            results.append(certify(5,k,l,"direct",(cutoff,Q(k+1,l)),False,p,w))
        if l>=3:
            for chart,bounds in (("direct",(Q(k,l),1)),("reciprocal",(0,1))):
                results.append(certify(5,k,l,chart,bounds,True,p,w))
    require(1-6*Q(1,16)>0 and 1-4*Q(1,16)>0 and 6-4*Q(1,16)>0,
            "dimension five small x P32")
    b=Q(1,400)
    require(3-6*b>0 and 15-18*b-3*b*b>12 and b/3<Q(1,30)**2,
            "dimension five small x stationary bounds")
    require(2*b*b+4+Q(45,30)+60*b+6<12 and 5+Q(60,30)+18*b-12<-Q(49,10)
            and 2+3*b*(b+1)<Q(21,10) and Q(21,10)*12-6*Q(49,10)<0,
            "dimension five small x curvature bounds")
    return results


if __name__=="__main__":
    p,w=polynomials(1,3)
    outer=[certify(4,1,3,"direct",(Q(1,3),1),True,p,w),
           certify(4,1,3,"reciprocal",(0,1),True,p,w)]
    print("Outer dimension four, both curvature charts closed:",outer,flush=True)
    print("Dimension five, all six charts closed and small-x inequalities checked:",five(),flush=True)
    count=0
    for n in range(6,17):
        results=middle(n)
        count+=len(results)
        print(f"Dimension {n}: {len(results)} charts closed, {sum(v for v,d in results)} visits"
              f", maximum depth {max(d for v,d in results)}",flush=True)
    require(count==363,("total middle charts",count))
    print("All 363 middle-range curvature charts closed")
    print("ALL CHECKS PASSED")




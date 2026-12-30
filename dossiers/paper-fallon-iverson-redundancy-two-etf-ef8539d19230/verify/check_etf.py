"""Exact algebra checks for Sections 2-6. Run with python3 -I -S verify/check_etf.py."""
from fractions import Fraction
from itertools import product
from math import prod


class Poly(dict):
    """Sparse Laurent polynomials over Q, keyed by sorted (name, exponent) pairs."""

    def __add__(self, other):
        result = self.copy()
        for key, value in poly(other).items():
            result[key] = result.get(key, 0) + value
            if not result[key]:
                del result[key]
        return Poly(result)

    __radd__ = __add__

    def __neg__(self):
        return Poly({key: -v for key, v in self.items()})

    def __sub__(self, other):
        return self + (-other)

    def __rsub__(self, other):
        return other + (-self)

    def __mul__(self, other):
        result = Poly()
        for left, a in self.items():
            for right, b in poly(other).items():
                exponents = dict(left)
                for name, power in right:
                    exponents[name] = exponents.get(name, 0) + power
                key = tuple(sorted((n, p) for n, p in exponents.items() if p))
                result[key] = result.get(key, 0) + a*b
                if not result[key]:
                    del result[key]
        return result

    __rmul__ = __mul__

    def __pow__(self, power):
        if power < 0:
            # Only invert a monomial.
            ((key, value),) = self.items()
            return Poly({tuple((n, p*power) for n, p in key): Fraction(value)**power})
        return prod([self]*power, start=poly(1))

    def sub(self, **values):
        return sum((prod((poly(values.get(n, var(n)))**p for n, p in key),
                         start=poly(v)) for key, v in self.items()), poly(0))

    def diff(self, name):
        return sum((dict(key).get(name, 0)*Poly({key: v}) for key, v in self.items()),
                   poly(0))*var(name)**-1

    def reduce_square(self, name, square):
        """Reduce powers of a variable using name**2 = square."""
        result = poly(0)
        for key, v in self.items():
            powers = dict(key)
            count, rest = divmod(powers.pop(name, 0), 2)
            result += Poly({tuple(powers.items()): v})*poly(square)**count*var(name)**rest
        return result


def poly(x):
    return x if isinstance(x, Poly) else Poly({(): x} if x else {})


def var(name):
    return Poly({((name, 1),): 1})


def same(label, rows, expected):
    if len(rows) != len(expected):
        raise AssertionError(label)
    for i, (row, target) in enumerate(zip(rows, expected)):
        diff = poly(row)-target
        if diff:
            raise AssertionError((label, i, diff))


def det(rows):
    if not rows:
        return poly(1)
    return sum((-1)**j*v*det([r[:j]+r[j+1:] for r in rows[1:]])
               for j, v in enumerate(rows[0]) if v)


def dot(u, v):
    return sum(a*b for a, b in zip(u, v))


def add(u, v, scale):
    return [a+scale*b for a, b in zip(u, v)]


a,b,f,g,c,h,x,T,z,s,m = map(var, "a b f g c h x T z s m".split())
px,pt,pz,wr,wi,y,yi,cr,ci,hr,hi = map(var, "px pt pz wr wi y yi cr ci hr hi".split())


def blocks(j, e, unit=1):
    # Three coordinates for the first block and the two coefficients of 1,i
    # in the second block, prior to evaluating j,e.
    return ([c*j+h*e, unit*y+cr*j+hr*e, unit*yi+ci*j+hi*e],
            [unit*x+T*(a*j+b*e), 0, z*(g*j+f*e)],
            [unit*px+pt*(a*j+b*e), unit*wr+pz*(f*j-g*e), unit*wi])


I = var("i")


def norm(v):
    return (v*v.sub(i=-I)).reduce_square("i", -1)


for sig, tau in product((0,-1,1), repeat=2):
    M,P,U = blocks(int(bool(sig)), I*sig, int(not sig))
    A,br,bi = M if not tau else add([s*p for p in P], U, I*tau)
    if not tau:
        na = c**2+h**2 if sig else 0
        nb = (cr-sig*hi)**2+(ci+sig*hr)**2 if sig else y**2+yi**2
    elif not sig:
        na,nb = s**2*x**2+px**2,wr**2+wi**2
    else:
        na,nb = (a**2+b**2)*(s**2*T**2+pt**2),(f**2+g**2)*(s**2*z**2+pz**2)
    same(("entry",sig,tau), [norm(A),norm(br+I*bi)], [na,nb])


def residual(j, e, **values):
    M,P,U = [[poly(v).sub(**values) for v in group] for group in blocks(j,e)]
    S,order = values.get("s",s), values.get("m",m)
    X = add(M,P,-S)
    L = add([S*v for v in M],P,1-S**2)
    return (dot(U,U)+S**2*(1+dot(X,X))-2*order, dot(U,X), dot(L,L)+S**2-2*order)


j,e = var("j"),var("e")
M,P,U = blocks(j,e)
F,G,W = residual(j,e)
for sign in (0,-1,1):
    J,E = (-1,sign*s**-1) if sign else (s**-2-1,0)
    Z = add(add(M,P,s*J),U,E)
    same(("spectral",sign), [s**2*(dot(Z,Z)+1)-2*m], [W if not sign else F+2*s*sign*G])
print("9 entry types and 3 spectral identities passed")

# Keep the smooth radical remainders as independent indeterminates.
t,k,A,B,l,u,D,R,L = map(var, "t k alpha beta ell u delta R L".split())
large = dict(m=t**-4,s=k*t**2,a=A*t**2,f=B*t**2,z=D*t**2,
             wr=1-l*t**2,wi=t*var("rw"),cr=0,ci=0,hr=u)
large.update({name: 1+t**4*var("r"+name) for name in ("b","g","px","pt","pz")})
F0,G0,W0 = residual(m-1,0,**large)
Fp,Gp,Wp = residual(-1,t**-2,**large)
Fm,Gm,Wm = residual(-1,-t**-2,**large)
half = Fraction(1,2)
scaled = [t**6*G0,t**4*F0,(Fp-Fm)*half**2,t**4*(Gp+Gm)*half,
          t**2*(Gp-Gm)*half,t**4*(Wp+Wm)*half,t**2*(Wp-Wm)*half**2,t**4*W0]
for i,row in enumerate(scaled):
    if any(dict(key).get("t",0) < 0 for key in row):
        raise AssertionError(("pole",i))
limits = [v.sub(t=0) for v in scaled]
same("limits",limits,[c*A,A**2+B**2+k**2*c**2-2,B-A+l,h-u,h+u-c-y,
                      T**2-2,T*x,(k*c+T*A)**2+D**2-2])
# L stands for sqrt(2).
base = dict(alpha=0,beta=-R,ell=R,u=h,y=0,T=L,x=0,delta=R)
same("large zero", [v.sub(**base).sub(c=2*h).reduce_square("L",2)
                    .reduce_square("R",2-4*k**2*h**2) for v in limits], [0]*8)
jac = [[v.diff(name).sub(**base) for name in base] for v in limits]
same("pivots",[jac[i][i] for i in range(8)],[c,-2*R,1,-1,-1,2*L,L,2*R])
same("upper triangle",[jac[i][j] for i in range(8) for j in range(i+1,8)],[0]*28)
same("large determinant",[det(jac).reduce_square("L",2)],[-16*c*R**2])
print("8 pole-free large-order rows, limiting zero and Jacobian determinant passed")

n = var("n")
fixed = dict(s=0,wr=1,wi=0,px=1,pt=1,pz=1,ci=0,hi=0)
const = residual(m-1,0,**fixed)
pos,neg = residual(-1,n,**fixed),residual(-1,-n,**fixed)
avg = [((p+v)*half).reduce_square("n",m) for p,v in zip(pos,neg)]
odd = [((p-v)*half*n**-1).reduce_square("n",m) for p,v in zip(pos,neg)]
ab = dict(f=a,g=b)


def root(v):
    # a=1/(1+n) is equivalent to n=a^-1-1.
    return v.sub(m=n**2).sub(n=a**-1-1)


Frows = [const[0],odd[0]]
same("fixed F",[root(v.sub(**ab)) for v in Frows],[0,0])
JF = [[(b*v.diff("a")-a*v.diff("b")).sub(**ab),
       (g*v.diff("f")-f*v.diff("g")).sub(**ab)] for v in Frows]
same("fixed F angle determinant",[root(det(JF))],[root(8*n*(m-1)*b*(b**2+a*(1-a)))])

Grows = [v.sub(**ab) for v in (const[1],avg[1],odd[1])]
rho = (1-a)*b**-1


def phase(v):
    return v.sub(cr=-c,hr=h,y=0).sub(c=h*rho)


same("fixed G",[phase(v) for v in Grows],[0]*3)
JG = [[phase(v.diff("c")-c*h**-1*v.diff("h")),
       phase(v.diff("cr")-cr*hr**-1*v.diff("hr")),phase(v.diff("y"))] for v in Grows]
same("fixed G determinant",[det(JG)],[-4*m*(1-a)*(1+a*(m-1))*(b+(1-a)*rho)])
print("Fixed-order F and G zeros and Jacobian determinants passed")

xi,lam,omega = map(var, ("xi","lam","omega"))


def normalized(v):
    # Replace -2m after dividing each individual W value by T^2.
    return ((v.sub(**ab)+2*m).sub(x=T*xi).reduce_square("z",T**2*lam)*T**-2)-omega


H = [odd[2].sub(**ab).sub(x=T*xi).reduce_square("z",T**2*lam)*half*b**-1*T**-2,
     (normalized(const[2])-normalized(avg[2]))*m**-1,normalized(avg[2])]
den = (m-2)*b**2+a**2
same("odd W",[H[0]],[xi-a*(1+lam)])
same("reduced W",[v.sub(xi=a*(1+lam)) for v in H],
     [0,m*a**2-b**2+lam*den,(m+lam)*(b**2+lam*a**2)-omega])
same("W determinant",[det([[v.diff(w) for w in ("xi","lam","omega")] for v in H])],[-den])
same("lambda numerator",[root(1-a**2-m*a**2-2*n*a**2)],[0])
print("Fixed-order normalized W equations and determinant passed")
print("ALL CHECKS PASSED")

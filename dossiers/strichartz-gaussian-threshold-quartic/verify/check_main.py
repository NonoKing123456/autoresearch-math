"""Exact independent checks using only the Python standard library.
Run python verify/check_main.py. All polynomial coefficients are Gaussian rationals.
"""
from dataclasses import dataclass
from fractions import Fraction as F
from math import comb, factorial as fac


@dataclass(frozen=True)
class Gaussian:
    real: F
    imag: F

    def conjugate(self):
        return Gaussian(self.real,-self.imag)

    def __add__(self,other):
        return Gaussian(self.real+other.real,self.imag+other.imag)

    __radd__ = __add__

    def __mul__(self,other):
        return Gaussian(self.real*other.real-self.imag*other.imag,
                        self.imag*other.real+self.real*other.imag)

    __rmul__ = __mul__

    def __bool__(self):
        return bool(self.real or self.imag)


def square(z):
    return z.real**2+z.imag**2


def moment(p, q):
    return F(fac(p), 3**p) if p == q else F(0)


def hermite(p, q):
    # Unnormalized coefficient polynomial in zeta and its conjugate.
    return {(p-j, q-j): (-1)**j*fac(j)*comb(p,j)*comb(q,j)
            for j in range(min(p,q)+1)}


def spectrum(p, q):
    a = F(sum(comb(p,j)*comb(q,j)*4**j for j in range(min(p,q)+1)), 3**(p+q))
    b = F(-2,3)**p if p == q else F(0)
    return F(3,2) - F(9,2)*a + F(9,4)*b*b


def check_spectrum():
    for n in range(1, 101):
        for p in range(n+1):
            q = n-p
            lam = spectrum(p,q)
            if (p,q) in [(0,1),(1,0),(1,1),(1,2),(2,1)]:
                assert lam == 0
            else:
                assert F(1,9) <= lam <= F(3,2)
            if n <= 14:
                h = hermite(p,q)
                mean = sum(c*moment(i,j) for (i,j),c in h.items())
                square = sum(c*d*moment(i+l,j+k) for (i,j),c in h.items()
                             for (k,l),d in h.items())
                assert lam == F(3,2) - F(9,2)*(square-mean**2/2)/(fac(p)*fac(q))
    print("Spectrum checked through degree 100, direct integration through 14.")


# Truncated polynomials keyed by (s power, time frequency, zeta power, bar power).
def multiply(u,v):
    out = {}
    for (m,t,i,j),c in u.items():
        for (n,r,k,l),d in v.items():
            if m+n <= 4:
                key = (m+n,t+r,i+k,j+l)
                out[key] = out.get(key,0) + c*d
    return {k:v for k,v in out.items() if v}


def constant(c):
    return {(0,0,0,0): F(c)}


def add(out,term,scale=1):
    for k,c in term.items():
        out[k] = out.get(k,0)+scale*c


def binomial(u,exponent):
    # u has zero constant term.
    out = constant(1)
    power = constant(1)
    factor = F(1)
    for k in range(1,5):
        factor *= (exponent-k+1)/k
        power = multiply(power,u)
        add(out,power,factor)
    return out


def direct(a,b,w):
    # f/g = 1+s(a B21+b B12)+s^2 sum w_pq Bpq.
    f = constant(1)
    for order,poly in [(1,{(2,1):a,(1,2):b}),(2,w)]:
        for (p,q),amp in poly.items():
            for (i,j),coef in hermite(p,q).items():
                add(f,{(order,p+q,i,j): amp*coef})
    f3 = multiply(multiply(f,f),f)
    six = multiply(f3,{(m,-t,j,i):c.conjugate() for (m,t,i,j),c in f3.items()})
    avg = constant(-1)
    for (m,t,i,j),c in six.items():
        add(avg,{(m,t,0,0): c*moment(i,j)})
    root = binomial(avg,F(1,2))
    norm = {(2,0,0,0):2*(square(a)+square(b)),
            (4,0,0,0):sum(square(c)*fac(p)*fac(q) for (p,q),c in w.items())}
    deficit = binomial(norm,F(3,2))
    add(deficit,root,-1)
    assert all(not deficit.get((m,0,0,0),0) for m in range(4))
    result = deficit.get((4,0,0,0),0)
    assert result.imag == 0
    return result.real


def check_fourth():
    cases = 0
    for a,b in [(1,0),(0,1),(1,1),(2,-3),(F(2,3),F(1,5)),(0,0),
                (Gaussian(2,1),0),(Gaussian(1,-2),Gaussian(3,4))]:
        optimal = {(4,2):F(11,38)*a*a,(2,4):F(11,38)*b*b,(3,3):F(7,15)*a*b}
        base = F(43,342)*(2*(square(a)+square(b)))**2 + F(461,2565)*square(4*a*b)
        for w in [{},optimal,{(p,6-p):F(p-2,7) for p in range(7)},
                  {(2,0):2,(2,2):1,(0,3):-1,(4,2):F(2,5),(5,4):1},
                  {(4,2):Gaussian(1,2),(2,4):Gaussian(0,-3),(3,3):Gaussian(2,5)}]:
            expected = base + sum(spectrum(p,q)*fac(p)*fac(q)*
                                 square(w.get((p,q),0)+(-1)*optimal.get((p,q),0))
                                 for p,q in w.keys() | optimal.keys())
            actual = direct(a,b,w)
            assert actual == expected, (a,b,w,expected,actual)
            cases += 1
    print(f"Direct expansion agrees with completed squares in {cases} cases.")


if __name__ == "__main__":
    check_spectrum()
    check_fourth()

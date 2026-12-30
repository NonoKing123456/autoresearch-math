"""Reproduce the exact identities and certificates in PROOF_NOTE.md.

Run with Python 3.8+ using only the standard library.
"""

from fractions import Fraction as R
from math import comb


if not __debug__:
    raise RuntimeError("Run without -O so all certificate assertions are checked.")


class Poly:
    """Sparse bivariate polynomial with rational coefficients."""

    def __init__(self, terms):
        self.terms = {key: R(c) for key, c in terms.items() if c}

    def __add__(self, other):
        if not isinstance(other, Poly):
            other = Poly({(0, 0): other})
        terms = self.terms.copy()
        for key, c in other.terms.items():
            terms[key] = terms.get(key, 0) + c
        return Poly(terms)

    __radd__ = __add__

    def __neg__(self):
        return self * -1

    def __sub__(self, other):
        return self + (-other)

    def __rsub__(self, other):
        return -self + other

    def __mul__(self, other):
        if not isinstance(other, Poly):
            other = Poly({(0, 0): other})
        terms = {}
        for (i, j), c in self.terms.items():
            for (k, d), z in other.terms.items():
                key = (i+k, j+d)
                terms[key] = terms.get(key, 0) + c*z
        return Poly(terms)

    __rmul__ = __mul__

    def __pow__(self, n):
        assert isinstance(n, int) and n >= 0
        result = Poly({(0, 0): 1})
        for _ in range(n):
            result = result*self
        return result

    def __call__(self, x, y):
        return sum(c*x**i*y**j for (i, j), c in self.terms.items())

    def dx(self):
        return Poly({(i-1, j): i*c for (i, j), c in self.terms.items() if i})

    def dy(self):
        return Poly({(i, j-1): j*c for (i, j), c in self.terms.items() if j})

    def divide_linear(self, root):
        """Exact division by x-root, checked separately at each y degree."""
        terms = {}
        n, m = self.degrees()
        for j in range(m+1):
            carry = R(0)
            for i in range(n, 0, -1):
                carry = self.terms.get((i, j), 0) + root*carry
                terms[i-1, j] = carry
            assert self.terms.get((0, j), 0) + root*carry == 0
        return Poly(terms)

    def degrees(self):
        return tuple(max(indices) for indices in zip(*self.terms))


def P(x):
    return R(15, 7)*x**4 - 2*x**5


def H(u, v):
    return P(v-u) + 30*u*(v-u)**2*(1-v)**2


def T(v):
    return (1-v)**4*(R(13, 56) + R(11, 8)*v)


x, y = Poly({(1, 0): 1}), Poly({(0, 1): 1})
r, v = x, y
b = R(1, 7)
lo, hi = R(35, 100), R(38, 100)
a = R(11, 30)


def identity(expr):
    assert not expr.terms, expr.terms


s = x+y
identity(30*(1-s)*x**2*y**2 + P(x)+P(y)-P(s)
         - 10*x*y*(x-y)**2*(s-6*b))
identity(P(1-v) + R(10, 16)*(1-v)**4*(b-v) - T(v))
assert R(1, 2) < R(5, 7)**2

G = 30*r*(1-r)**2*(1-v)**2 + R(15, 7)*v*(1-r)**4 - 2*v**2*(1-r)**5
identity(H(r*v, v) - v**3*G)
q = R(6270, 1351) - R(2530515, 293027)*v + R(5382358, 1270471)*v**2
E = G + r**3*q(r, r*v) - q
identity(E(a, v))
Q = E.divide_linear(1).divide_linear(a)
identity(E + (1-r)*(r-a)*Q)
W = T(v) + v**3*q
Hu, Hv = H(x, y).dx(), H(x, y).dy()
Tp = T(v).dy()
identity(Hu + P(x).dx()(v-r, v) - 30*(v-r)*(v-3*r)*(1-v)**2)
identity(Hv - P(x).dx()(v-r, v) - 60*r*(v-r)*(1-v)*(1-2*v+r))
identity(Tp - R(5, 56)*(v-1)**3*(77*v-5))
K = (60*(1-2*r)*(1-v)**2 - 60*v*(1-r)*(1-3*r)*(1-v)
     - R(180, 7)*v*(1-r)**2 + 40*v**2*(1-r)**3)
identity(Hu.dy()(r*v, v) - v*K)

# The sign of the derivative of the limiting objective determines rho.
num, den = r*(1-r), 1+r+r**2
sign = 1-2*r-2*r**2
identity(num.dx()*den - num*den.dx() - sign)
identity(2*sign - (3-(2*r+1)**2))
assert sign(lo, 0) > 0 > sign(hi, 0)


def certify(name, expr, degrees, lower, upper, left=lo, right=hi):
    """Check all tensor Bernstein coefficients on [left,right] x [0,b]."""
    poly = expr(left+(right-left)*x, b*y)
    n, m = degrees
    assert poly.degrees() == (n, m)
    values = []
    for i in range(n+1):
        for j in range(m+1):
            coef = sum(c*R(comb(i, k), comb(n, k))*R(comb(j, l), comb(m, l))
                       for (k, l), c in poly.terms.items() if k <= i and l <= j)
            assert lower <= coef <= upper, (name, i, j, coef)
            values.append(coef)
    print(name, "coefficient range", min(values), max(values))


certify("Q_r", Q.dx(), (2, 2), 20, 35, 0, 1)
certify("Q(a,v)", Q(a, v), (0, 2), 0, R(3, 50))
certify("E_rr", E.dx().dx(), (3, 2), -48, -28)
certify("E_rv", E.dx().dy(), (4, 1), -2, 2)
certify("E_vv", E.dy().dy(), (5, 0), -R(1, 10), R(1, 10))
certify("W''", W.dy().dy(), (0, 3), -9, -1)
certify("K", K, (3, 2), 9, 18)
certify("q", q, (0, 2), 3, R(47, 10))
certify("3q+vq'", 3*q+v*q.dy(), (0, 2), 9, 14)

L = R(2, 5)
M = R(1, 10**4)
assert R(1, 75)*(R(20, 75)-R(3, 50)) > R(1, 500)
assert R(2, 15)*(R(40, 15)-R(3, 50)) > R(1, 3)
assert min(a-lo, hi-a) == R(1, 75) and max(a-lo, hi-a) == R(1, 60)
assert hi < L and -(1-L)/500 + L**3*M < 0
assert R(3, 50)**2/80 + L**3*M < M
assert 6*L*M + 6*L**2*b/10 + L**3*b**2 < 3
assert 2 + 4*L**3/10 + L**4*b < 3
assert R(2, 60) + L**4/10 < R(1, 10)
assert R(1, 10) + L**5 + R(9, 25) < 1
assert 6*b*M + 6*b**2/10 + b**3 < R(1, 2)
assert W.dy()(0, 0) == R(25, 56) and W.dy()(0, b) < -R(1, 10)
assert 3*b**2*M + b**3/10 < R(1, 100)

numerators = [
    776373940105712148, 283944022274728022, 103902488485603182,
    38027272285250868, 13918459891368292, 5094444788671830,
    1864687499033218, 682521828178851, 249820171485973,
    91440508207503, 33469546134329, 12250703762561,
    4484068740996, 1641283064776, 600751295606,
    219890235427, 80485412194, 29459705495,
    10783000599, 3946852148, 1444648151,
]
t = [R(i, 10**19) for i in numerators]
m = len(t)-1
assert m == 20 and t[0] < b and R(1, 10**10) < t[m] < R(2, 10**10)
assert all(lo < t[i+1]/t[i] < hi for i in range(m))
B = T(t[0]) + sum(H(t[i+1], t[i]) for i in range(m))
residuals = [Tp(0, t[0])] + [R(0)]*m
for i in range(m):
    residuals[i] += Hv(t[i+1], t[i])
    residuals[i+1] += Hu(t[i+1], t[i])
D = sum(map(abs, residuals)) + 20*t[m]**2
assert (10**27*B)//1 == 247155027605782346639433549
assert (10**20*D)//1 == 87
assert D < R(1, 10**18)
lower = R(2471550276057823466394335, 10**25)
assert lower + R(49, 10**27) < B < lower + R(50, 10**27)
error = 5*t[m]**3 + D**2*(1 + sum(1/(50*z) for z in t[:-1]))
assert error < R(5, 10**27)
assert lower < B < B+error < lower + R(1, 10**25)
print("floor(10^27 B) =", (10**27*B)//1)
print("floor(10^20 D) =", (10**20*D)//1)
print("All exact checks passed.")

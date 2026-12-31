"""Exact algebra checks for PROOF_NOTE.md using the Python 3 standard library."""
from collections import defaultdict
from fractions import Fraction as Q


class Poly(dict):
    """Sparse polynomials over the rationals, with I^2 = -1 and R^2 = 10.

    A monomial is a sorted string of one-letter symbols, with repetitions
    for powers. The empty string is the constant monomial.
    """

    def __init__(self, value=0):
        if isinstance(value, dict):
            super().__init__((m, c) for m, c in value.items() if c)
        else:
            super().__init__({"": Q(value)} if value else {})

    def __add__(self, other):
        out = defaultdict(int, self)
        for m, c in Poly(other).items():
            out[m] += c
        return Poly(out)

    __radd__ = __add__

    def __neg__(self):
        return Poly({m: -c for m, c in self.items()})

    def __sub__(self, other):
        return self + (-other)

    def __rsub__(self, other):
        return other + (-self)

    def __mul__(self, other):
        out = defaultdict(int)
        other = Poly(other)
        for a, ca in self.items():
            for b, cb in other.items():
                m = "".join(sorted(a + b))
                c = ca * cb
                # Both inputs already have at most one I and one R.
                if "II" in m:
                    m, c = m.replace("II", ""), -c
                if "RR" in m:
                    m, c = m.replace("RR", ""), 10*c
                out[m] += c
        return Poly(out)

    __rmul__ = __mul__

    def __pow__(self, n):
        out = Poly(1)
        for _ in range(n):
            out *= self
        return out

    def coeff(self, symbol, degree):
        return Poly({m.replace(symbol, ""): c for m, c in self.items()
                     if m.count(symbol) == degree})


def symbols(names):
    return tuple(Poly({name: Q(1)}) for name in names)


def identities():
    v, h, c, d, r, l, u, a = symbols("vhcdrlua")

    def P(y):
        return (y**2-1)*(y**2+h-1) + c*y + d

    def F(y):
        return 4*y**3 + 2*h*y + c

    def G(y):
        return 3*y**4 + (h-4)*y**2

    assert P(v+r)-P(v-r) == 2*r*(F(v)+4*v*(r**2-1))
    assert P(v+1)+P(v-1) == 2*(v*F(v)+d-G(v))
    shift = G(l+u)-G(l)-l*(F(l+u)-F(l))
    assert shift == -8*l*u+(h+6*l**2-4)*u**2+8*l*u**3+3*u**4
    plus, minus = [P(y)+a*y*(y**2-1) for y in (u+1, u-1)]
    Fa = F(u)+3*a*u**2
    Ga = G(u)+2*a*u**3-2*a*u
    assert plus-minus == 2*Fa
    assert plus+minus == 2*(u*Fa+d-Ga)


def top_modes(L, t, b, e):
    # At total index k, frequency k uses only positive top frequencies.
    z, = symbols("z")
    U = Poly()
    for k in (3, 5, 7, 9):
        error = (1+b*z**2)*U+Q(3, 2)*t*z*U**2+2*U**3-e*z**3
        U -= error.coeff("z", k)*z**k
    K = -2*t*z*U+(L-4+L*b*z**2)*U**2+2*L*t*z*U**3+3*L*U**4
    return tuple(K.coeff("z", k) for k in (6, 8, 10))


def obstruction():
    L, b, t, e = symbols("Lbte")
    k6, k8, k10 = top_modes(L, t, b, e)
    assert k6 == 2*t*b*e+(L-4)*e**2
    assert k8 == -2*t*b**2*e+3*t**2*e**2+(8-L)*b*e**2
    assert k10 == 2*t*b**3*e+(L-12)*b**2*e**2-9*b*t**2*e**2+(16-L)*t*e**3
    # In (19) replace t by (L-4)t to clear all denominators involving L.
    T = (L-4)*t
    k6, k8, k10 = top_modes(L, T, -Q(3, 4)*T**2, Q(3, 2)*(L-4)**2*t**3)
    assert not k6 and not k8
    assert k10 == Q(27, 16)*(L+20)*(L-4)**7*t**10
    print("Tenth mode confirmed: 27*(L+20)*t^10/(16*(L-4)^3)")


def example():
    x, root = symbols("xR")
    L = 2-Q(1, 2)*root
    inv = Q(1, 3)*(4-L)
    assert 2*L*inv == Poly(1)
    h = L-Q(3, 4)*x**2
    u = Poly()
    for k in (3, 5, 7, 9):
        F = 4*u**3-3*x*u**2+2*h*u-2*L*x**3
        u -= inv*F.coeff("x", k)*x**k
    assert u.coeff("x", 3) == Poly(1)
    G = 3*u**4-2*x*u**3+(h-4)*u**2+2*x*u
    residual = G-2*x**4+Q(1, 6)*(83+20*root)*x**10
    assert all(m.count("x") >= 12 for m in residual), residual
    print("Example confirmed: G = 2*x^4 - (83+20*sqrt(10))*x^10/6 + O(x^12)")


def determinant(matrix):
    if len(matrix) == 1:
        return matrix[0][0]
    return sum(((-1)**j * a * determinant([r[:j]+r[j+1:] for r in matrix[1:]])
                for j, a in enumerate(matrix[0]) if a), Poly())


def pencil():
    p, q, r, X, Y, y, I = symbols("pqrXYyI")
    H = [[Poly() for _ in range(4)] for _ in range(4)]
    for i, weight in enumerate((p, q, r)):
        H[i][i+1] = (X+I*Y)*weight
        H[i+1][i] = (X-I*Y)*weight
    indices = range(4)
    char = determinant([[(y if i == j else 0)-H[i][j] for j in indices]
                        for i in indices])
    radius2 = X**2+Y**2
    assert char == y**4-radius2*(p**2+q**2+r**2)*y**2+radius2**2*p**2*r**2

    # Drop jX in the trace differential and double the diagonal directions.
    entries = [(0, 0), (1, 1), (0, 2), (0, 1), (1, 2), (0, 3)]
    rows = []
    M = [[Poly(int(i == j)) for j in indices] for i in indices]
    for k in indices:
        for j in range(0, k+1, 2):
            rows.append([(M[a][b]+M[b][a]).coeff("Y", j).coeff("X", k-j)
                         for a, b in entries])
        M = [[sum(M[i][a]*H[a][j] for a in indices) for j in indices]
             for i in indices]
    assert determinant(rows) == 512*p**3*q**5*r**3
    print("Scaled trace minor confirmed: 512*p^3*q^5*r^3")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O so that assertions are enabled.")
    identities()
    obstruction()
    example()
    pencil()
    print("All exact checks passed.")

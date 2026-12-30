"""Exact algebra and polygon checks using only the Python 3.8+ standard library."""
from fractions import Fraction
from functools import lru_cache
from itertools import combinations, product
from math import comb, factorial


class Poly:
    """Sparse rational polynomials. A sorted string like 'uvv' denotes u*v**2."""

    def __init__(self, terms):
        self.terms = {key: c for key, c in terms.items() if c}

    def __add__(self, other):
        terms = self.terms.copy()
        for key, c in as_poly(other).terms.items():
            terms[key] = terms.get(key, 0) + c
        return Poly(terms)

    __radd__ = __add__

    def __neg__(self):
        return self * (-1)

    def __sub__(self, other):
        return self + (-other)

    def __rsub__(self, other):
        return (-self) + other

    def __mul__(self, other):
        right = as_poly(other).terms
        terms = {}
        for x, a in self.terms.items():
            for y, b in right.items():
                key = ''.join(sorted(x + y))
                terms[key] = terms.get(key, 0) + a*b
        return Poly(terms)

    __rmul__ = __mul__

    def __pow__(self, n):
        assert isinstance(n, int) and n >= 0
        result = as_poly(1)
        for _ in range(n):
            result *= self
        return result


def as_poly(x):
    return x if isinstance(x, Poly) else Poly({'': x})


def variables(names):
    return tuple(Poly({name: 1}) for name in names)


def determinant(A, u, v, w, a, b, c, d, e):
    s = (u, v, w)
    fourth = (a, b, c, d, e)
    G = ((0, 0, 20), (0, -10, 0), (20, 0, 0))
    L = u*w - v**2
    N = [[24*s[i]*s[j] - L*G[i][j] - 10*A*fourth[i+j]
          for j in range(3)] for i in range(3)]
    p, q, r = N[0]
    h, k, l = N[1]
    x, y, z = N[2]
    return (p*(k*z-l*y) - q*(h*z-l*x) + r*(h*y-k*x)) * Fraction(1, 200)


def algebra():
    A, u, v, w, a, b, c, d, e = symbols = variables("Auvwabcde")
    L = u*w-v**2
    P = a*w**2-4*b*v*w+2*c*u*w+4*c*v**2-4*d*u*v+e*u**2
    Q = (12*a*c*w**2-24*a*d*v*w+5*a*e*u*w+7*a*e*v**2-12*b**2*w**2
         +24*b*c*v*w+4*b*d*u*w+20*b*d*v**2-24*b*e*u*v-9*c**2*u*w
         -27*c**2*v**2+24*c*d*u*v+12*c*e*u**2-12*d**2*u**2)
    R = a*c*e-a*d**2-b**2*e+2*b*c*d-c**3
    residual = determinant(*symbols)-L*(28*L**2-12*A*P)-A**2*(Q-5*A*R)
    assert not residual.terms, residual.terms
    print("determinant identity verified")


def moment(edges, i, j):
    # Triangulate the oriented half-boundary with the origin. Endpoints
    # are doubled, absorbing the 2**(i+j) scale in the monomial.
    X, Y = (-sum(coords) for coords in zip(*edges))
    answer = 0
    for dx, dy in edges:
        U, V = X+2*dx, Y+2*dy
        for p in range(i+1):
            for q in range(j+1):
                # integral of s**(p+q) t**(i+j-p-q) on s+t<=1
                # The doubled endpoints scale area by four. Opposite
                # triangles contribute equally, leaving a factor of 1/2.
                beta = Fraction(factorial(p+q)*factorial(i+j-p-q), 2*factorial(i+j+2))
                answer += (X*V-Y*U)*beta*comb(i,p)*comb(j,q)*X**p*U**(i-p)*Y**q*V**(j-q)
        X, Y = U, V
    return answer


@lru_cache(maxsize=None)
def word_moment(word, i, j):
    return moment([(1-bit, bit) for bit in word], i, j)


def binary():
    for k in (2, 4, 6):
        for word in product((0, 1), repeat=k):
            for j in range(k-1):
                i = k-2-j
                # Inclusion-exclusion keeps exactly the terms using all k
                # variables. Degree k forces each to occur once. Setting
                # unused variables to zero deletes the corresponding edges.
                # The empty list has moment zero.
                actual = sum((-1)**(k-r) * word_moment(subword, i, j)
                             for r in range(1, k+1)
                             for subword in combinations(word, r))
                expected = 0
                if sum(word) == j+1:
                    expected = factorial(i)*factorial(j)*(sum(word[1::2])-sum(word[::2]))
                assert actual == expected, (word, i, j, actual, expected)
    print("binary moment formula verified on lengths 2, 4, 6")


def geometry():
    x, y, z = variables("xyz")
    for edges in ([(x,0),(0,z)], [(x,0),(y,y),(0,z)]):
        values = [moment(edges, k-j, j) for k in (0,2,4) for j in range(k+1)]
        F = determinant(*values).terms
        if len(edges)==2:
            assert not F, F
            print("parallelogram determinant vanishes")
        else:
            assert all(len(key) == 24 and c > 0 for key, c in F.items())
            triple = F['x'*8 + 'y'*8 + 'z'*8]*factorial(8)**3
            assert triple==580666408304640, triple
            print("hexagon has",len(F),"positive terms and triple coefficient",triple)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O so all assertions are enabled")
    algebra()
    geometry()
    binary()

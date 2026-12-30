"""Exact algebra and finite graphon checks using only the Python standard library."""

import itertools
from fractions import Fraction as F
from random import Random


class Poly:
    """Sparse rational polynomial. Sorted letters encode a monomial, e.g. 'ppv'."""

    def __init__(self, terms):
        self.terms = {key: value for key, value in terms.items() if value}

    @staticmethod
    def coerce(x):
        return x if isinstance(x, Poly) else Poly({"": F(x)})

    def __add__(self, other):
        result = self.terms.copy()
        for key, value in self.coerce(other).terms.items():
            result[key] = result.get(key, 0) + value
        return Poly(result)

    __radd__ = __add__

    def __neg__(self):
        return Poly({key: -value for key, value in self.terms.items()})

    def __sub__(self, other):
        return self + (-other)

    def __rsub__(self, other):
        return -self + other

    def __mul__(self, other):
        other = self.coerce(other)
        result = {}
        for left, x in self.terms.items():
            for right, y in other.terms.items():
                key = "".join(sorted(left + right))
                result[key] = result.get(key, 0) + x*y
        return Poly(result)

    __rmul__ = __mul__

    def __pow__(self, n):
        assert isinstance(n, int) and n >= 0
        result = self.coerce(1)
        for _ in range(n):
            result *= self
        return result

    def __truediv__(self, n):
        return self * F(1, n)


def algebra():
    p, v, w, z, y, t = (Poly({name: F(1)}) for name in "pvwzyt")
    b = p**2
    c, a = 1 - b, 1 - 2*b
    e, ell = b*c, p - b
    r = e - 2*v
    h = r - ell**2
    lam = ell*(p - F(1, 2))
    # Basis 1, g, Lg, L^2 g. Only apply A when the last coefficient is 0.
    gram = [[1, 0, 0, 0], [0, v, w, z], [0, w, z, y], [0, z, y, t]]
    one = (1, 0, 0, 0)

    def check(expr):
        residual = Poly.coerce(expr).terms
        assert not residual, residual

    def dot(X, Y):
        return sum(X[i]*gram[i][j]*Y[j] for i in range(4) for j in range(4))

    def A(X):
        i, j, k, last = X
        check(last)
        return (b*i + v*j + w*k, i, j, k)

    def B(X):
        return tuple(X[0]*s - a for s, a in zip(one, A(X)))

    d, q = A(one), B(one)
    u = A(d)
    U, V = B(d), A(q)
    D, E, H = dot(d, U), dot(q, V), dot(U, V)
    check(D - (b*r - w))
    check(D + E - r)
    check(H - (e**2 - 3*e*v + v**2 - a*w + z))
    path = dot(A(u), B(B(B(one))))
    f = e**3 + e*(2 - 5*e)*v + (6*e - 1)*v**2 - v**3
    check(path - (f + a*(1-2*e+3*v)*w - w**2 - (1-3*e+2*v)*z + a*y - t))
    gap = b**2*c*(1-p) - path
    T = p*dot(u, u) - dot(u, A(u))
    R = dot(U, A(U))
    X = tuple(i - p*j for i, j in zip(A(u), u))
    check(p*(gap - ((b+p-1)**2+v)*D - b*H - dot(X, X))
          - (1-3*b)*T - (1-b-p)*R)
    X = (0, -lam, -a/2, 1)
    J = (4*p**4-4*p**3+4*b+4*p+1)/16
    check(gap - dot(X, X) - (F(3, 4)-ell-h)*H + D*E
          - a*((1+2*ell)/4+h/2)*D + b*a*h/4 - J*h**2 - h**3/8)
    P = v*z - w**2
    check(P - v*H - D*E + a*(b*(1-p)+h/2)*D
          + b**2*ell*h + b*(3*p-1)*h**2/4 - h**3/8)
    # Clear the denominator of m = a/scale throughout (5) and Section 4.
    scale = 4*b*ell
    scaled_K = scale*(F(3, 4)-ell-h) - a*v
    scaled_Q0 = a*(scale*(1+2*ell)/4 + a*b*(1-p))
    scaled_Z = scale*J + a*b*(3*p-1)/4 + (scale-a)*h/8
    check(scale*(gap - dot(X, X)) - a*P - scaled_K*H - scaled_Z*h**2
          - (scaled_Q0 + a*(scale+a)*h/2)*D + (scale+a)*D*E)
    check(scaled_K - scale*(c/2 + (2*p-1)**2*(2*b+1)/4) - (2*scale-a)*v)
    check(scaled_Q0 - (scale/2+a)*ell**2 - scale*(p-1)*(p**3+3*b-p-1)/2)
    # Check N = N_0 + (1-m/2)h/c after multiplying by scale*c*(1+a).
    check((scale*c - scaled_K - (scale-a/2)*h)*(1+a)
          - scale*c*(2*ell-F(1, 2)+3*a/2))
    print("All symbolic identities passed.")


def finite(weights, matrix):
    n = len(weights)
    one = [F(1)] * n

    def dot(x, y):
        return sum(a*i*j for a, i, j in zip(weights, x, y))

    def step(x, color):
        return [dot(row, x) for row in color]

    def complement(color):
        return [[1-x for x in row] for row in color]

    def rooted(color):
        d = step(one, color)
        opp = step(d, complement(color))
        return d, opp, step(step(d, color), color)

    d, U, red = rooted(matrix)
    q, V, blue = rooted(complement(matrix))
    b = dot(one, d)
    if b > F(1, 2):
        b, d, q, U, V = 1-b, q, d, V, U
    c = 1-b
    D, E, H = dot(d, U), dot(q, V), dot(U, V)
    assert 0 <= D*E <= c*H
    target = b**2*c
    gap_constant = target - dot(red, blue)

    def check_bonus(x, y=0):
        # Compare the gap with x+y*sqrt(b) by exact signed squaring.
        lhs, rhs = gap_constant-x, target+y
        if rhs >= 0:
            assert lhs >= 0 and lhs**2 >= b*rhs**2
        else:
            assert lhs >= 0 or lhs**2 <= b*rhs**2

    if b <= F(4, 9):
        check_bonus(D/162)
    if b >= F(4, 9):
        # h = D+E-(sqrt(b)-b)^2 = i+j*sqrt(b).
        i, j = D+E-b-b*b, 2*b
        check_bonus(F(3, 20)*(1-2*b)*D + D*E/100 + (i*i+b*j*j)/120, i*j/60)
    if b == c:
        s = min(D, E)
        check_bonus((b+b*b)*s/400, -2*b*s/400)
    tight = gap_constant**2 == b*target**2
    assert tight == (D == 0 or (b == c and E == 0))
    return tight


def examples():
    rng = Random(2601)
    total = tight = 0
    for entries in itertools.product((0, 1), repeat=10):
        W = [[0]*4 for _ in range(4)]
        for (i, j), x in zip(itertools.combinations_with_replacement(range(4), 2), entries):
            W[i][j] = W[j][i] = x
        tight += finite([F(1, 4)]*4, W)
        total += 1
    for _ in range(300):
        sizes = [rng.randrange(1, 41) for _ in range(5)]
        W = [[0]*5 for _ in range(5)]
        for i, j in itertools.combinations_with_replacement(range(5), 2):
            W[i][j] = W[j][i] = F(rng.randrange(21), 20)
        tight += finite([F(k, sum(sizes)) for k in sizes], W)
        total += 1
    for i in range(101):
        x = F(i, 100)
        for eps in [F(0), F(1, 10**7)]:
            tight += finite([x, 1-x], [[1-eps, eps], [eps, 0]])
            total += 1
    print(f"Passed {total} exact finite graphon checks, including {tight} equalities.")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O so the checks are enabled.")
    algebra()
    examples()
